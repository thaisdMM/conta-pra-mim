"""Monta as abas "Leia primeiro" e "Para conferir" a partir das fichas."""

from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal

from desafio.ficha import COLUNA_DA_DATA, CampoOrganizado, Ficha, Volta
from desafio.pagamento import onde_conferir
from desafio.tipo import VENDA
from desafio.valor import formatar_reais, ler_reais


@dataclass(frozen=True)
class Situacao:
    """Um grupo de dúvidas parecidas na aba "Para conferir".

    Attributes:
        titulo: O nome da situação.
        explicacao: Uma frase que explica a situação uma vez só.
    """

    titulo: str
    explicacao: str


@dataclass(frozen=True)
class ItemParaConferir:
    """Uma dúvida de uma anotação, numa linha da aba "Para conferir".

    Attributes:
        linha: O número da linha na planilha original.
        venda: A anotação resumida.
        o_que_ficou: O que foi posto no campo e por quê.
        onde_conferir: Onde a Maria pode conferir.
    """

    linha: int
    venda: str
    o_que_ficou: str
    onde_conferir: str = ""


MES_FORA_DO_PERIODO = Situacao(
    "Datas fora de agosto e setembro",
    "As outras datas são de agosto e setembro; estas ficaram como ela escreveu.",
)
MES_DIFERENTE = Situacao(
    "Datas com o mês diferente das de cima e de baixo",
    "Ela anota uma linha abaixo da outra, e estas datas têm outro mês que as "
    "anotações em volta; ficaram como ela escreveu.",
)
DIA_FORA_DA_ORDEM = Situacao(
    "Datas com o dia fora da ordem",
    "Estas datas não ficam entre a data de cima e a de baixo, no mesmo mês; "
    "ficaram como ela escreveu.",
)
DATAS_PELAS_ANOTACOES_EM_VOLTA = Situacao(
    "Datas deduzidas pelas anotações de cima e de baixo",
    'A data estava vazia ou escrita em palavras, como "segunda"; ficou a data '
    "que as anotações em volta indicam.",
)
REPETIDAS = Situacao(
    "Anotações repetidas",
    "Anotações iguais em tudo: pode ser uma venda só, anotada duas vezes, ou "
    "duas vendas iguais.",
)
VALORES = Situacao(
    "Valores para conferir",
    "Valores diferentes do preço de sempre do produto, ou que estavam vazios.",
)
PRA_QUEM = Situacao(
    "Pra quem",
    'O nome da cliente não estava escrito em "pra quem".',
)
ENTREGA = Situacao(
    "Entrega e rastreio",
    "Não dá para saber se a venda foi na loja ou entregue, ou o código de "
    "rastreio estava em outra coluna.",
)
PAGAMENTO = Situacao(
    "Pagamento",
    "A forma de pagamento foi deduzida ou não foi escrita.",
)
ANO_DEDUZIDO = Situacao(
    "Ano deduzido: 2026",
    "Estas datas estavam sem ano; ficou 2026, o ano de todas as datas escritas "
    "com ano.",
)
DIA_E_MES_TROCAVEIS = Situacao(
    "Dia e mês que podiam ser trocados",
    "Ela escreve datas dos dois jeitos: 8/16/26 é mês/dia, e 16/08 é dia/mês. "
    "Nestas, as duas leituras existem; ficou a que cai em agosto ou setembro.",
)
SO_SEPARADOS = Situacao(
    "O que eu só separei",
    "Ela escreveu junto, e a planilha separou em colunas; nada mudou.",
)
SITUACOES = (
    MES_FORA_DO_PERIODO,
    MES_DIFERENTE,
    DIA_FORA_DA_ORDEM,
    DATAS_PELAS_ANOTACOES_EM_VOLTA,
    REPETIDAS,
    VALORES,
    PRA_QUEM,
    ENTREGA,
    PAGAMENTO,
    ANO_DEDUZIDO,
    DIA_E_MES_TROCAVEIS,
    SO_SEPARADOS,
)
SITUACAO_DA_VOLTA = {
    Volta.MES_FORA_DO_PERIODO: MES_FORA_DO_PERIODO,
    Volta.MES_DIFERENTE_DAS_DATAS_EM_VOLTA: MES_DIFERENTE,
    Volta.DIA_FORA_DA_ORDEM: DIA_FORA_DA_ORDEM,
}
SITUACAO_DO_CAMPO = {
    "tipo": REPETIDAS,
    "valor": VALORES,
    "frete": VALORES,
    "pra_quem": PRA_QUEM,
    "entrega_ou_loja": ENTREGA,
    "como_entregou": ENTREGA,
    "rastreio": ENTREGA,
    "como_pagou": PAGAMENTO,
    "bandeira_do_cartao": PAGAMENTO,
    "vezes": PAGAMENTO,
}


def descrever_venda(ficha: Ficha) -> str:
    """Descreve a anotação pelo produto, para quem, o valor e o pagamento.

    Args:
        ficha: A ficha da anotação.

    Returns:
        As partes preenchidas, separadas por vírgula, como "bolsa pequena para
        Helena, R$ 120,00, Pix".
    """
    para_quem = f" para {ficha.pra_quem.valor}" if ficha.pra_quem.valor else ""
    valor = f"R$ {ficha.valor.valor}" if ficha.valor.valor else ""
    partes = [f"{ficha.produto.valor}{para_quem}", valor, ficha.como_pagou.valor]
    return ", ".join(parte for parte in partes if parte)


def itens_da_data(ficha: Ficha) -> list[tuple[Situacao, ItemParaConferir]]:
    """Separa as dúvidas da data de uma ficha nas suas situações.

    Args:
        ficha: A ficha da anotação.

    Returns:
        Cada situação da data com o seu item; vazio quando a data é certa.
    """
    data = ficha.data
    if not data.duvidosa:
        return []
    escrita = f'"{ficha.original.get(COLUNA_DA_DATA, "").strip()}" ficou {data.valor}'
    lida = data.aviso.tipo == "escrito" or data.ano_deduzido or data.dia_e_mes_trocaveis
    o_que_ficou = escrita if lida else data.aviso.motivo
    textos = []
    if data.volta is not None:
        textos.append((SITUACAO_DA_VOLTA[data.volta], o_que_ficou))
    elif not lida:
        textos.append((DATAS_PELAS_ANOTACOES_EM_VOLTA, o_que_ficou))
    if data.ano_deduzido:
        textos.append((ANO_DEDUZIDO, escrita))
    if data.dia_e_mes_trocaveis:
        dia, mes, ano = data.valor.split("/")
        textos.append((DIA_E_MES_TROCAVEIS, f"{escrita}, e não {mes}/{dia}/{ano}"))
    venda = descrever_venda(ficha)
    onde = onde_conferir(ficha.como_pagou)
    return [
        (situacao, ItemParaConferir(ficha.linha, venda, texto, onde))
        for situacao, texto in textos
    ]


def itens_dos_campos(ficha: Ficha) -> list[tuple[Situacao, ItemParaConferir]]:
    """Separa as dúvidas dos outros campos de uma ficha nas suas situações.

    Args:
        ficha: A ficha da anotação.

    Returns:
        Cada situação com o seu item; o que só foi separado vai para "O que eu
        só separei".
    """
    venda = descrever_venda(ficha)
    onde_da_venda = onde_conferir(ficha.como_pagou)
    itens = []
    for nome, situacao in SITUACAO_DO_CAMPO.items():
        campo: CampoOrganizado = getattr(ficha, nome)
        aviso = campo.aviso
        if aviso.tipo == "separado":
            item = ItemParaConferir(ficha.linha, venda, aviso.motivo)
            itens.append((SO_SEPARADOS, item))
        elif aviso.tipo != "escrito":
            item = ItemParaConferir(
                ficha.linha, venda, aviso.motivo, aviso.onde_conferir or onde_da_venda
            )
            itens.append((situacao, item))
    return itens


def montar_para_conferir(
    fichas: Sequence[Ficha],
) -> dict[Situacao, list[ItemParaConferir]]:
    """Junta as dúvidas das fichas por situação, sem repetir.

    Args:
        fichas: As fichas, na ordem da planilha.

    Returns:
        Os itens de cada situação, na ordem de SITUACOES, da mais grave para a
        menos grave.
    """
    partes: dict[Situacao, list[ItemParaConferir]] = {
        situacao: [] for situacao in SITUACOES
    }
    for ficha in fichas:
        for situacao, item in itens_da_data(ficha) + itens_dos_campos(ficha):
            if item not in partes[situacao]:
                partes[situacao].append(item)
    return partes


def linhas_vazias(fichas: Sequence[Ficha]) -> list[int]:
    """Acha as linhas vazias entre a primeira e a última anotação.

    Args:
        fichas: As fichas, na ordem da planilha.

    Returns:
        Os números das linhas que não viraram ficha.
    """
    if not fichas:
        return []
    com_ficha = {ficha.linha for ficha in fichas}
    return [
        linha
        for linha in range(fichas[0].linha, fichas[-1].linha)
        if linha not in com_ficha
    ]


def montar_leia_primeiro(fichas: Sequence[Ficha]) -> list[str]:
    """Monta o texto da aba "Leia primeiro".

    Args:
        fichas: As fichas, na ordem da planilha.

    Returns:
        As frases, uma por linha da aba: o total só das vendas, o que ficou
        fora delas e como ler as outras abas.
    """
    vendas = [ficha for ficha in fichas if ficha.tipo.valor == VENDA]
    valores = [
        valor for ficha in vendas if (valor := ler_reais(ficha.valor.valor)) is not None
    ]
    fora_das_vendas = [
        f"- Linha {ficha.linha}: {ficha.tipo.valor}, {descrever_venda(ficha)}."
        for ficha in fichas
        if ficha.tipo.valor != VENDA
    ]
    total = formatar_reais(sum(valores, Decimal(0)))
    vazias = ", ".join(str(linha) for linha in linhas_vazias(fichas))
    return [
        "Planilha organizada",
        "A planilha original não foi alterada.",
        f"Vendas: {len(vendas)}, somando R$ {total}, sem o frete.",
        "Fora das vendas e fora da soma:",
        *(fora_das_vendas or ["- nenhuma anotação."]),
        (
            'As abas "Vendas por data" e "Vendas na ordem dela" têm as mesmas '
            "anotações, em ordens diferentes."
        ),
        (
            'A coluna "Data duvidosa" diz "sim" quando a data foi deduzida ou '
            "está fora da ordem."
        ),
        (
            "Na aba Para conferir, as dúvidas estão separadas por situação, da "
            "mais importante para a menos importante, com onde conferir."
        ),
        'A coluna "Linha original" é o número da linha na planilha original.',
        f"Linhas vazias, deixadas de fora: {vazias or 'nenhuma'}.",
    ]
