"""Lê a planilha original da Maria e grava a planilha organizada."""

import os
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from openpyxl import Workbook, load_workbook

from desafio.leitor_llm import (
    ErroLeituraLLM,
    criar_cliente_gemini,
    criar_gerador_gemini,
    deduzir_data,
)
from desafio.regras import ano_da_data, normalizar_data, normalizar_valor
from desafio.venda import Campo, Origem

ORIGINAL = Path("dados/planilha_original_maria.xlsx")
ORGANIZADA = Path("dados/planilha_organizada.xlsx")
COLUNA_LINHA = "linha original"
MARCA_DEDUZIDO = "*"
DIAS_DA_SEMANA = (
    "segunda",
    "terça",
    "quarta",
    "quinta",
    "sexta",
    "sábado",
    "domingo",
)

DeduzirData = Callable[[Mapping[str, str], Sequence[Mapping[str, str]]], Campo]
Quem = Literal["regra", "Gemini"]


@dataclass
class Lancamento:
    """Uma linha da planilha original.

    Attributes:
        linha: O número da linha no Excel, para a dona achar a original.
        colunas: As colunas da linha, com o cabeçalho da planilha como chave.
    """

    linha: int
    colunas: dict[str, str]


@dataclass
class Mudanca:
    """O que aconteceu com um campo de uma linha.

    Attributes:
        linha: O número da linha no Excel.
        campo: O nome da coluna, como "data" ou "valor".
        original: O texto que a dona escreveu.
        novo: O valor organizado, ou None quando falta.
        origem: "escrito", "deduzido" ou "falta".
        quem: "regra" ou "Gemini".
    """

    linha: int
    campo: str
    original: str
    novo: str | None
    origem: Origem
    quem: Quem


@dataclass
class Resultado:
    """A planilha organizada, antes de ser gravada.

    Attributes:
        cabecalho: Os nomes das colunas da aba "Vendas".
        vendas: As linhas da aba "Vendas", na ordem da original.
        para_conferir: Pares de linha original e frase para a dona.
        mudancas: O que aconteceu com a data e o valor de cada linha.
        linhas_repetidas: As linhas iguais a uma linha anterior.
        linhas_vazias: As linhas totalmente vazias, deixadas de fora.
    """

    cabecalho: list[str]
    vendas: list[list[str]] = field(default_factory=list)
    para_conferir: list[tuple[int, str]] = field(default_factory=list)
    mudancas: list[Mudanca] = field(default_factory=list)
    linhas_repetidas: list[int] = field(default_factory=list)
    linhas_vazias: list[int] = field(default_factory=list)


def ler_lancamentos(caminho: Path) -> tuple[list[str], list[Lancamento], list[int]]:
    """Lê a primeira aba da planilha, separando as linhas totalmente vazias.

    Args:
        caminho: O arquivo .xlsx original, que nunca é alterado.

    Returns:
        O cabeçalho, os lançamentos e os números das linhas vazias.
    """
    pasta = load_workbook(caminho, read_only=True)
    aba = pasta.worksheets[0]
    linhas = aba.iter_rows(values_only=True)
    cabecalho = [str(valor).strip() for valor in next(linhas)]
    lancamentos = []
    vazias = []
    for numero, valores in enumerate(linhas, start=2):
        textos = ["" if valor is None else str(valor).strip() for valor in valores]
        if any(textos):
            lancamentos.append(Lancamento(numero, dict(zip(cabecalho, textos))))
        else:
            vazias.append(numero)
    pasta.close()
    return cabecalho, lancamentos, vazias


def descobrir_ano(lancamentos: Sequence[Lancamento]) -> int | None:
    """Acha o ano das datas sem ano pela primeira e pela última data com ano.

    Args:
        lancamentos: Os lançamentos da planilha.

    Returns:
        O ano, se a primeira e a última data com ano são do mesmo ano; senão, None.
    """
    anos = [
        ano
        for lancamento in lancamentos
        if (ano := ano_da_data(lancamento.colunas["data"])) is not None
    ]
    if anos and anos[0] == anos[-1]:
        return anos[0]
    return None


def com_dia_da_semana(colunas: Mapping[str, str]) -> dict[str, str]:
    """Acrescenta o dia da semana a uma linha com data em DD/MM/AAAA.

    Args:
        colunas: A linha organizada.

    Returns:
        A linha com a chave "dia da semana", quando a data é válida.
    """
    linha = dict(colunas)
    try:
        dia = datetime.strptime(linha["data"], "%d/%m/%Y")
    except ValueError:
        return linha
    linha["dia da semana"] = DIAS_DA_SEMANA[dia.weekday()]
    return linha


def vizinhas_de(
    organizadas: Sequence[Mapping[str, str]], posicao: int
) -> list[dict[str, str]]:
    """Pega as duas linhas de cima e as duas de baixo, já organizadas.

    Args:
        organizadas: Todas as linhas organizadas, na ordem da planilha.
        posicao: A posição da linha na lista.

    Returns:
        As linhas vizinhas, com o dia da semana.
    """
    inicio = max(posicao - 2, 0)
    return [
        com_dia_da_semana(organizadas[indice])
        for indice in range(inicio, min(posicao + 3, len(organizadas)))
        if indice != posicao
    ]


def frase_da_mudanca(mudanca: Mudanca, campo: Campo) -> str:
    """Monta a frase de "Para conferir" para um campo que não estava escrito.

    Args:
        mudanca: O que aconteceu com o campo.
        campo: O campo organizado, com o motivo.

    Returns:
        A frase para a dona.
    """
    if mudanca.quem == "Gemini":
        return (
            f'A data "{mudanca.original}" virou {mudanca.novo} (deduzida pelo '
            f"Gemini): {campo.motivo}"
        )
    return campo.motivo


def organizar(
    cabecalho: list[str],
    lancamentos: Sequence[Lancamento],
    deduzir: DeduzirData | None = None,
) -> Resultado:
    """Aplica as regras, pede ao LLM as datas que faltam e junta as dúvidas.

    Args:
        cabecalho: Os nomes das colunas da planilha original.
        lancamentos: Os lançamentos da planilha.
        deduzir: A função que pede ao LLM a data que falta; sem ela, as datas
            que faltam ficam para a dona.

    Returns:
        As vendas organizadas, as mudanças e as frases da aba "Para conferir".
    """
    ano = descobrir_ano(lancamentos)
    campos = [
        {
            "data": normalizar_data(lancamento.colunas["data"], ano),
            "valor": normalizar_valor(lancamento.colunas["valor"]),
        }
        for lancamento in lancamentos
    ]
    quem: list[dict[str, Quem]] = [
        {"data": "regra", "valor": "regra"} for _ in lancamentos
    ]
    organizadas = [
        {
            **lancamento.colunas,
            **{nome: campo.valor for nome, campo in linha.items() if campo.valor},
        }
        for lancamento, linha in zip(lancamentos, campos)
    ]
    if deduzir is not None:
        for posicao, lancamento in enumerate(lancamentos):
            if campos[posicao]["data"].origem != "falta":
                continue
            try:
                campo = deduzir(lancamento.colunas, vizinhas_de(organizadas, posicao))
            except ErroLeituraLLM:
                continue
            if campo.origem == "deduzido" and campo.valor is not None:
                campos[posicao]["data"] = campo
                quem[posicao]["data"] = "Gemini"
                organizadas[posicao]["data"] = campo.valor
    return montar_resultado(cabecalho, lancamentos, campos, quem, organizadas)


def montar_resultado(
    cabecalho: list[str],
    lancamentos: Sequence[Lancamento],
    campos: Sequence[Mapping[str, Campo]],
    quem: Sequence[Mapping[str, Quem]],
    organizadas: Sequence[Mapping[str, str]],
) -> Resultado:
    """Monta as linhas das abas, marcando com asterisco o que foi deduzido.

    Args:
        cabecalho: Os nomes das colunas da planilha original.
        lancamentos: Os lançamentos da planilha.
        campos: A data e o valor organizados de cada linha.
        quem: Quem organizou cada campo de cada linha.
        organizadas: As linhas organizadas, sem o asterisco.

    Returns:
        As vendas, as mudanças, as linhas repetidas e as frases para a dona.
    """
    resultado = Resultado(cabecalho=[COLUNA_LINHA, *cabecalho])
    primeira_vez: dict[tuple[str, ...], int] = {}
    for posicao, lancamento in enumerate(lancamentos):
        colunas = dict(organizadas[posicao])
        for nome, campo in campos[posicao].items():
            mudanca = Mudanca(
                linha=lancamento.linha,
                campo=nome,
                original=lancamento.colunas[nome],
                novo=campo.valor,
                origem=campo.origem,
                quem=quem[posicao][nome],
            )
            resultado.mudancas.append(mudanca)
            if campo.origem == "deduzido":
                colunas[nome] = f"{campo.valor}{MARCA_DEDUZIDO}"
            if campo.origem != "escrito":
                resultado.para_conferir.append(
                    (lancamento.linha, frase_da_mudanca(mudanca, campo))
                )
        chave = tuple(lancamento.colunas.values())
        if chave in primeira_vez:
            frase = (
                f"Esta linha é igual à linha {primeira_vez[chave]}. "
                "É a mesma venda anotada duas vezes?"
            )
            resultado.para_conferir.append((lancamento.linha, frase))
            resultado.linhas_repetidas.append(lancamento.linha)
        else:
            primeira_vez[chave] = lancamento.linha
        resultado.vendas.append(
            [str(lancamento.linha), *(colunas[nome] for nome in cabecalho)]
        )
    return resultado


def numeros_das_linhas(
    resultado: Resultado, condicao: Callable[[Mudanca], bool]
) -> str:
    """Lista as linhas cujas mudanças atendem à condição.

    Args:
        resultado: A planilha organizada.
        condicao: A pergunta feita a cada mudança.

    Returns:
        "linhas" e os números separados por vírgula, ou "nenhuma linha".
    """
    numeros = [
        str(mudanca.linha) for mudanca in resultado.mudancas if condicao(mudanca)
    ]
    return f"linhas {', '.join(numeros)}" if numeros else "nenhuma linha"


def montar_relatorio(resultado: Resultado) -> list[str]:
    """Monta o texto da aba "Leia primeiro", com tudo o que mudou.

    Args:
        resultado: A planilha organizada.

    Returns:
        As frases do relatório, uma por linha da aba.
    """
    linhas_para_conferir = {numero for numero, _ in resultado.para_conferir}
    vazias = ", ".join(str(numero) for numero in resultado.linhas_vazias)
    repetidas = ", ".join(str(numero) for numero in resultado.linhas_repetidas)
    return [
        "Relatório da organização da planilha",
        f"A planilha original ({ORIGINAL.name}) não foi alterada.",
        f"Vendas na aba Vendas: {len(resultado.vendas)}.",
        f"Linhas com algo para conferir: {len(linhas_para_conferir)}.",
        "O número da coluna 'linha original' é a linha na planilha original.",
        (
            f"Um asterisco ({MARCA_DEDUZIDO}) depois de uma data quer dizer que "
            "ela foi deduzida: confira na aba Para conferir."
        ),
        "",
        "Corrigido só o formato, sem mudar a informação:",
        "- Datas passadas para dia/mês/ano, como 2026-08-06 para 06/08/2026: "
        + numeros_das_linhas(
            resultado,
            lambda mudanca: (
                mudanca.campo == "data"
                and mudanca.origem == "escrito"
                and mudanca.novo != mudanca.original
            ),
        ),
        "- Valores passados para reais com centavos, como R$ 35 para 35,00: "
        + numeros_das_linhas(
            resultado,
            lambda mudanca: (
                mudanca.campo == "valor"
                and mudanca.origem == "escrito"
                and mudanca.novo != mudanca.original
            ),
        ),
        "",
        "Deduzido (confira):",
        "- Datas sem ano ou no formato mês/dia/ano, pelas regras: "
        + numeros_das_linhas(
            resultado,
            lambda mudanca: mudanca.origem == "deduzido" and mudanca.quem == "regra",
        ),
        "- Datas que as regras não entenderam, pelo Gemini, olhando as linhas vizinhas: "
        + numeros_das_linhas(
            resultado,
            lambda mudanca: mudanca.origem == "deduzido" and mudanca.quem == "Gemini",
        ),
        "",
        "Falta a Maria dizer:",
        "- Datas: "
        + numeros_das_linhas(
            resultado,
            lambda mudanca: mudanca.campo == "data" and mudanca.origem == "falta",
        ),
        "- Valores: "
        + numeros_das_linhas(
            resultado,
            lambda mudanca: mudanca.campo == "valor" and mudanca.origem == "falta",
        ),
        "",
        f"Linhas repetidas, mantidas para conferir: {repetidas or 'nenhuma'}.",
        f"Linhas vazias, deixadas de fora: {vazias or 'nenhuma'}.",
    ]


def gravar(resultado: Resultado, caminho: Path) -> None:
    """Grava a planilha com as abas "Leia primeiro", "Vendas" e "Para conferir".

    Args:
        resultado: As vendas, as mudanças e as dúvidas.
        caminho: O arquivo .xlsx que será criado.
    """
    pasta = Workbook()
    relatorio = pasta.active
    assert relatorio is not None
    relatorio.title = "Leia primeiro"
    relatorio.column_dimensions["A"].width = 110
    for frase in montar_relatorio(resultado):
        relatorio.append([frase])
    vendas = pasta.create_sheet("Vendas")
    vendas.append(resultado.cabecalho)
    for linha in resultado.vendas:
        vendas.append(linha)
    conferir = pasta.create_sheet("Para conferir")
    conferir.column_dimensions["B"].width = 110
    conferir.append([COLUNA_LINHA, "o que conferir"])
    for numero, frase in sorted(resultado.para_conferir, key=lambda par: par[0]):
        conferir.append([numero, frase])
    pasta.save(caminho)


def criar_deduzir_data_gemini() -> DeduzirData | None:
    """Cria a função que pede ao Gemini real as datas que faltam.

    Returns:
        A função, ou None quando falta GEMINI_MODELO no .env.
    """
    load_dotenv(".env")
    modelo = os.environ.get("GEMINI_MODELO")
    if not modelo:
        return None
    gerador = criar_gerador_gemini(criar_cliente_gemini(), modelo)

    def deduzir(
        lancamento: Mapping[str, str], vizinhas: Sequence[Mapping[str, str]]
    ) -> Campo:
        """Pede ao Gemini a data de um lançamento.

        Args:
            lancamento: As colunas da linha.
            vizinhas: As linhas próximas já organizadas.

        Returns:
            O campo da data, deduzido ou falta.
        """
        return deduzir_data(lancamento, vizinhas, gerador)

    return deduzir


def main() -> None:
    """Organiza a planilha real da Maria e mostra o resumo."""
    deduzir = criar_deduzir_data_gemini()
    if deduzir is None:
        print("Falta GEMINI_MODELO no .env: as datas que faltam ficam para a Maria.")
    cabecalho, lancamentos, vazias = ler_lancamentos(ORIGINAL)
    resultado = organizar(cabecalho, lancamentos, deduzir)
    resultado.linhas_vazias = vazias
    gravar(resultado, ORGANIZADA)
    for frase in montar_relatorio(resultado):
        print(frase)


if __name__ == "__main__":
    main()
