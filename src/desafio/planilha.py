"""Lê a planilha original da Maria e grava a planilha organizada."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

from openpyxl import Workbook, load_workbook

from desafio.regras import ano_da_data, normalizar_data, normalizar_valor

ORIGINAL = Path("dados/planilha_original_maria.xlsx")
ORGANIZADA = Path("dados/planilha_organizada.xlsx")
COLUNA_LINHA = "linha original"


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
class Resultado:
    """A planilha organizada, antes de ser gravada.

    Attributes:
        cabecalho: Os nomes das colunas da aba "Vendas".
        vendas: As linhas da aba "Vendas", na ordem da original.
        para_conferir: Pares de linha original e frase para a dona.
    """

    cabecalho: list[str]
    vendas: list[list[str]] = field(default_factory=list)
    para_conferir: list[tuple[int, str]] = field(default_factory=list)


def ler_lancamentos(caminho: Path) -> tuple[list[str], list[Lancamento]]:
    """Lê a primeira aba da planilha, ignorando as linhas totalmente vazias.

    Args:
        caminho: O arquivo .xlsx original, que nunca é alterado.

    Returns:
        O cabeçalho e os lançamentos, com o número da linha no Excel.
    """
    pasta = load_workbook(caminho, read_only=True)
    aba = pasta.worksheets[0]
    linhas = aba.iter_rows(values_only=True)
    cabecalho = [str(valor).strip() for valor in next(linhas)]
    lancamentos = []
    for numero, valores in enumerate(linhas, start=2):
        textos = ["" if valor is None else str(valor).strip() for valor in valores]
        if any(textos):
            lancamentos.append(Lancamento(numero, dict(zip(cabecalho, textos))))
    pasta.close()
    return cabecalho, lancamentos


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


def organizar(cabecalho: list[str], lancamentos: Sequence[Lancamento]) -> Resultado:
    """Aplica as regras de data e valor e junta as dúvidas para a dona.

    Args:
        cabecalho: Os nomes das colunas da planilha original.
        lancamentos: Os lançamentos da planilha.

    Returns:
        As vendas organizadas e as frases da aba "Para conferir".
    """
    ano = descobrir_ano(lancamentos)
    resultado = Resultado(cabecalho=[COLUNA_LINHA, *cabecalho])
    primeira_vez: dict[tuple[str, ...], int] = {}
    for lancamento in lancamentos:
        colunas = dict(lancamento.colunas)
        campos = {
            "data": normalizar_data(colunas["data"], ano),
            "valor": normalizar_valor(colunas["valor"]),
        }
        for nome, campo in campos.items():
            if campo.valor is not None:
                colunas[nome] = campo.valor
            if campo.origem != "escrito":
                resultado.para_conferir.append((lancamento.linha, campo.motivo))
        chave = tuple(lancamento.colunas.values())
        if chave in primeira_vez:
            frase = (
                f"Esta linha é igual à linha {primeira_vez[chave]}. "
                "É a mesma venda anotada duas vezes?"
            )
            resultado.para_conferir.append((lancamento.linha, frase))
        else:
            primeira_vez[chave] = lancamento.linha
        resultado.vendas.append(
            [str(lancamento.linha), *(colunas[nome] for nome in cabecalho)]
        )
    return resultado


def gravar(resultado: Resultado, caminho: Path) -> None:
    """Grava a planilha organizada com as abas "Vendas" e "Para conferir".

    Args:
        resultado: As vendas e as dúvidas.
        caminho: O arquivo .xlsx que será criado.
    """
    pasta = Workbook()
    vendas = pasta.active
    assert vendas is not None
    vendas.title = "Vendas"
    vendas.append(resultado.cabecalho)
    for linha in resultado.vendas:
        vendas.append(linha)
    conferir = pasta.create_sheet("Para conferir")
    conferir.append([COLUNA_LINHA, "o que conferir"])
    for numero, frase in resultado.para_conferir:
        conferir.append([numero, frase])
    pasta.save(caminho)


def main() -> None:
    """Organiza a planilha real da Maria e mostra o resumo."""
    cabecalho, lancamentos = ler_lancamentos(ORIGINAL)
    resultado = organizar(cabecalho, lancamentos)
    gravar(resultado, ORGANIZADA)
    linhas_para_conferir = {numero for numero, _ in resultado.para_conferir}
    print(f"Vendas gravadas em {ORGANIZADA}: {len(resultado.vendas)}")
    print(f"Linhas em 'Para conferir': {len(linhas_para_conferir)}")


if __name__ == "__main__":
    main()
