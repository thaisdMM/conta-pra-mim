"""Lê, monta, grava, procura e soma as vendas que a tela mostra, sem Streamlit."""

import unicodedata
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from openpyxl import Workbook, load_workbook

from desafio.entrega import NAO_SE_APLICA, organizar_rastreio
from desafio.pagamento import (
    BANDEIRA_NAO_INFORMADA,
    CARTAO_DE_CREDITO,
    CARTAO_DE_DEBITO,
    NAO_FOI_NO_CARTAO,
)
from desafio.planilha import COLUNAS_DAS_VENDAS, linha_das_vendas, organizar
from desafio.tipo import VENDA
from desafio.valor import formatar_reais, ler_reais

VENDAS = Path("dados/vendas.xlsx")
VENDAS_NOVAS = Path("dados/vendas_novas.xlsx")
TITULO_DA_ABA = "Vendas"
LINHA_DA_VENDA_NOVA = "nova"
LOJA = "Loja"
ENTREGA = "Entrega"
OUTRA_ENTREGA = "Outra"

Venda = dict[str, str]


@dataclass(frozen=True)
class EscolhasDaVenda:
    """O que a Maria escolheu na tela para registrar uma venda.

    Attributes:
        dia: O dia da venda.
        produto: O que foi vendido.
        pra_quem: Para quem foi vendido; pode ficar vazio.
        valor: Quanto foi.
        como_pagou: Pix, Dinheiro, Cartão de crédito, Cartão de débito ou Fiado.
        bandeira_do_cartao: A bandeira, só no cartão; vazia quando não escolhida.
        vezes: Em quantas vezes, só no crédito.
        entrega_ou_loja: Loja ou Entrega.
        como_entregou: Correios, Sedex, Motoboy ou Outra, só na entrega.
        como_foi_a_outra: Como foi a entrega, quando ela escolhe Outra.
        rastreio: O código de rastreio, só em Correios e Sedex.
        observacao: O que mais ela quis anotar.
    """

    dia: date
    produto: str
    pra_quem: str
    valor: Decimal
    como_pagou: str
    bandeira_do_cartao: str = ""
    vezes: str = ""
    entrega_ou_loja: str = LOJA
    como_entregou: str = ""
    como_foi_a_outra: str = ""
    rastreio: str = ""
    observacao: str = ""


@dataclass(frozen=True)
class Total:
    """Quanto ela vendeu num período.

    Attributes:
        valor: A soma dos valores das vendas, sem o frete.
        quantidade: Quantas vendas há no período.
        com_data_duvidosa: Quantas dessas vendas têm a data duvidosa.
        sem_valor: Quantas dessas vendas estão sem valor e ficaram fora da soma.
    """

    valor: Decimal
    quantidade: int
    com_data_duvidosa: int
    sem_valor: int


def vendas_antigas(caminho: Path) -> list[Venda]:
    """Organiza a planilha original e devolve as anotações como na aba de vendas.

    Args:
        caminho: O arquivo .xlsx original, que nunca é alterado.

    Returns:
        Uma venda por anotação, na ordem da planilha, com as colunas de
        COLUNAS_DAS_VENDAS.
    """
    return [
        dict(zip(COLUNAS_DAS_VENDAS, map(str, linha_das_vendas(ficha))))
        for ficha in organizar(caminho)
    ]


def ler_vendas(caminho: Path) -> list[Venda]:
    """Lê as vendas de um arquivo .xlsx com as colunas de COLUNAS_DAS_VENDAS.

    Args:
        caminho: O arquivo das vendas.

    Returns:
        As vendas na ordem do arquivo; vazio se o arquivo não existe.
    """
    if not caminho.exists():
        return []
    pasta = load_workbook(caminho, read_only=True)
    linhas = pasta.worksheets[0].iter_rows(values_only=True)
    cabecalho = [str(valor) for valor in next(linhas)]
    vendas = [
        dict(zip(cabecalho, ("" if valor is None else str(valor) for valor in linha)))
        for linha in linhas
    ]
    pasta.close()
    return vendas


def gravar_vendas(vendas: Sequence[Venda], caminho: Path) -> None:
    """Grava todas as vendas no arquivo, no lugar do que estava lá.

    Args:
        vendas: As vendas, com as colunas de COLUNAS_DAS_VENDAS.
        caminho: O arquivo das vendas.
    """
    pasta = Workbook()
    aba = pasta.worksheets[0]
    aba.title = TITULO_DA_ABA
    aba.append(COLUNAS_DAS_VENDAS)
    for venda in vendas:
        aba.append([venda[coluna] for coluna in COLUNAS_DAS_VENDAS])
    pasta.save(caminho)


def gravar_venda_nova(venda: Venda, caminho: Path) -> None:
    """Acrescenta uma venda ao fim do arquivo das vendas, criando-o se não existe.

    Args:
        venda: A venda, com as colunas de COLUNAS_DAS_VENDAS.
        caminho: O arquivo das vendas.
    """
    gravar_vendas([*ler_vendas(caminho), venda], caminho)


def abrir_vendas(caminho: Path, original: Path, vendas_novas: Path) -> list[Venda]:
    """Lê o arquivo único das vendas, criando-o na primeira vez.

    Na primeira vez, o arquivo recebe as vendas antigas, organizadas a partir
    da planilha original, e depois as vendas novas que já estavam gravadas.

    Args:
        caminho: O arquivo único das vendas.
        original: A planilha original, que nunca é alterada.
        vendas_novas: O arquivo antigo das vendas registradas pela tela.

    Returns:
        Todas as vendas, na ordem do arquivo único.
    """
    if not caminho.exists():
        gravar_vendas([*vendas_antigas(original), *ler_vendas(vendas_novas)], caminho)
    return ler_vendas(caminho)


def bandeira_e_vezes(escolhas: EscolhasDaVenda) -> tuple[str, str]:
    """Organiza a bandeira e as vezes pela forma de pagamento.

    Args:
        escolhas: O que ela escolheu na tela.

    Returns:
        A bandeira e as vezes: "não foi no cartão" fora do cartão; no débito, 1
        vez; no crédito, as vezes escolhidas.
    """
    if escolhas.como_pagou not in (CARTAO_DE_CREDITO, CARTAO_DE_DEBITO):
        return NAO_FOI_NO_CARTAO, NAO_FOI_NO_CARTAO
    bandeira = escolhas.bandeira_do_cartao or BANDEIRA_NAO_INFORMADA
    if escolhas.como_pagou == CARTAO_DE_DEBITO:
        return bandeira, "1"
    return bandeira, escolhas.vezes


def como_entregou_e_rastreio(escolhas: EscolhasDaVenda) -> tuple[str, str]:
    """Organiza o "como entregou" e o rastreio pela entrega escolhida.

    Args:
        escolhas: O que ela escolheu na tela.

    Returns:
        Na loja, "não se aplica" nos dois; em Outra, o que ela escreveu; o
        rastreio só em Correios e Sedex, e "não informado" quando vazio.
    """
    if escolhas.entrega_ou_loja == LOJA:
        return NAO_SE_APLICA, NAO_SE_APLICA
    como_entregou = escolhas.como_entregou
    if como_entregou == OUTRA_ENTREGA and escolhas.como_foi_a_outra.strip():
        como_entregou = f"{OUTRA_ENTREGA}: {escolhas.como_foi_a_outra.strip()}"
    rastreio = organizar_rastreio(escolhas.como_entregou, escolhas.rastreio)
    return como_entregou, rastreio.valor


def montar_venda_nova(escolhas: EscolhasDaVenda) -> Venda:
    """Monta a venda nova com as colunas e os valores da planilha organizada.

    Args:
        escolhas: O que ela escolheu na tela.

    Returns:
        A venda, com a data de certeza, o tipo Venda e a linha "nova".
    """
    bandeira, vezes = bandeira_e_vezes(escolhas)
    como_entregou, rastreio = como_entregou_e_rastreio(escolhas)
    valores = (
        f"{escolhas.dia:%d/%m/%Y}",
        "não",
        VENDA,
        escolhas.produto.strip(),
        escolhas.pra_quem.strip(),
        formatar_reais(escolhas.valor),
        "",
        escolhas.como_pagou,
        bandeira,
        vezes,
        escolhas.entrega_ou_loja,
        como_entregou,
        rastreio,
        escolhas.observacao.strip(),
        LINHA_DA_VENDA_NOVA,
    )
    return dict(zip(COLUNAS_DAS_VENDAS, valores))


def sem_acento(texto: str) -> str:
    """Tira os acentos e deixa minúsculo, para a busca achar "lenco" e "lenço".

    Args:
        texto: O texto a simplificar.

    Returns:
        O texto sem acentos, em letras minúsculas.
    """
    decomposto = unicodedata.normalize("NFKD", texto)
    return "".join(
        letra for letra in decomposto if not unicodedata.combining(letra)
    ).lower()


def achar_posicoes(vendas: Sequence[Venda], palavra: str) -> list[int]:
    """Acha onde estão as vendas que têm a palavra, sem ligar para acento.

    Args:
        vendas: As vendas.
        palavra: O que ela escreveu na busca.

    Returns:
        A posição de cada venda achada na lista; todas, quando a palavra está vazia.
    """
    procurada = sem_acento(palavra.strip())
    return [
        posicao
        for posicao, venda in enumerate(vendas)
        if any(procurada in sem_acento(valor) for valor in venda.values())
    ]


def procurar(vendas: Sequence[Venda], palavra: str) -> list[Venda]:
    """Acha as vendas que têm a palavra em qualquer coluna, sem ligar para acento.

    Args:
        vendas: As vendas.
        palavra: O que ela escreveu na busca.

    Returns:
        As vendas que têm a palavra; todas, quando a palavra está vazia.
    """
    return [vendas[posicao] for posicao in achar_posicoes(vendas, palavra)]


def corrigir_vendas(
    vendas: Sequence[Venda],
    mostradas: Sequence[int],
    corrigidas: Mapping[int, Mapping[str, object]],
    apagadas: Sequence[int],
) -> list[Venda]:
    """Aplica as correções e as vendas apagadas na tabela da tela.

    A data corrigida deixa de ser duvidosa.

    Args:
        vendas: Todas as vendas.
        mostradas: A posição, em vendas, de cada linha mostrada na tabela.
        corrigidas: As colunas mudadas em cada linha da tabela.
        apagadas: As linhas apagadas da tabela.

    Returns:
        Todas as vendas, com as correções e sem as apagadas.
    """
    corrigidas_por_posicao = {
        mostradas[linha]: colunas for linha, colunas in corrigidas.items()
    }
    apagadas_por_posicao = {mostradas[linha] for linha in apagadas}
    resultado = []
    for posicao, venda in enumerate(vendas):
        if posicao in apagadas_por_posicao:
            continue
        colunas = corrigidas_por_posicao.get(posicao, {})
        corrigida = venda | {
            coluna: "" if valor is None else str(valor)
            for coluna, valor in colunas.items()
        }
        if "Data" in colunas:
            corrigida["Data duvidosa"] = "não"
        resultado.append(corrigida)
    return resultado


def precos_sugeridos(vendas: Sequence[Venda]) -> dict[str, Decimal]:
    """Acha o preço de cada produto: o valor mais comum nas suas vendas.

    Args:
        vendas: As vendas.

    Returns:
        O preço de cada produto, com os produtos em ordem alfabética.
    """
    valores: defaultdict[str, list[Decimal]] = defaultdict(list)
    for venda in vendas:
        valor = ler_reais(venda["Valor"])
        if venda["Tipo"] == VENDA and venda["Produto"] and valor is not None:
            valores[venda["Produto"]].append(valor)
    return {
        produto: Counter(valores[produto]).most_common(1)[0][0]
        for produto in sorted(valores, key=sem_acento)
    }


def ler_data(texto: str) -> date | None:
    """Lê uma data DD/MM/AAAA da coluna Data.

    Args:
        texto: A data como está na coluna.

    Returns:
        A data, ou None quando a coluna está vazia ou não é uma data.
    """
    try:
        return datetime.strptime(texto, "%d/%m/%Y").date()
    except ValueError:
        return None


def meses_com_vendas(vendas: Sequence[Venda]) -> list[tuple[int, int]]:
    """Lista os meses que têm vendas com data.

    Args:
        vendas: As vendas.

    Returns:
        O ano e o mês de cada mês com vendas, do mais antigo para o mais novo.
    """
    datas = (ler_data(venda["Data"]) for venda in vendas if venda["Tipo"] == VENDA)
    return sorted({(dia.year, dia.month) for dia in datas if dia is not None})


def total_vendido(vendas: Sequence[Venda], inicio: date, fim: date) -> Total:
    """Soma as vendas de um período, sem a compra de estoque e a devolução.

    Args:
        vendas: As vendas.
        inicio: O primeiro dia do período.
        fim: O último dia do período.

    Returns:
        A soma, a quantidade, quantas têm a data duvidosa e quantas estão sem valor.
    """
    no_periodo = [
        venda
        for venda in vendas
        if venda["Tipo"] == VENDA
        and (dia := ler_data(venda["Data"])) is not None
        and inicio <= dia <= fim
    ]
    valores = [ler_reais(venda["Valor"]) for venda in no_periodo]
    return Total(
        valor=sum((valor for valor in valores if valor is not None), Decimal(0)),
        quantidade=len(no_periodo),
        com_data_duvidosa=sum(venda["Data duvidosa"] == "sim" for venda in no_periodo),
        sem_valor=valores.count(None),
    )


def contar_sem_data(vendas: Sequence[Venda]) -> int:
    """Conta as vendas sem data, que não entram em nenhum período.

    Args:
        vendas: As vendas.

    Returns:
        Quantas vendas estão sem data.
    """
    return sum(
        venda["Tipo"] == VENDA and ler_data(venda["Data"]) is None for venda in vendas
    )
