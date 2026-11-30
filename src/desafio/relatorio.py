"""Monta as abas "Leia primeiro" e "Para conferir" a partir das fichas."""

from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal

from desafio.ficha import COLUNA_DA_DATA, CampoOrganizado, Ficha, Volta
from desafio.pagamento import onde_conferir
from desafio.tipo import VENDA
from desafio.valor import formatar_reais, ler_reais

PERGUNTA_DAS_DATAS = "Antes, confira: é isso mesmo?"
O_QUE_CONFIRMAR = (
    "O ano das suas anotações é **2026**?",
    "Suas anotações são só de **agosto e setembro**?",
)
SE_FOR_SIM = "Se for sim, algumas datas ficaram confusas:"
DATAS_CONFUSAS = (
    "**Março:** 2 datas no meio das de agosto.",
    "**Dias de setembro** no meio do mês de agosto.",
    "**Dia fora da ordem:** por exemplo, depois de 31/08 vem 12/09 e depois 02/09.",
    "**Sem ano:** coloquei 2026.",
    (
        '**Vazias ou em palavras** (como "ontem" ou "segunda"): coloquei a data '
        "pelas linhas de cima e de baixo."
    ),
)
LEIA_PARA_CONFERIR = (
    "Leia a aba Para conferir para ver as dúvidas encontradas. Para corrigir, use "
    "Procurar venda, na tela."
)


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
    "📅 Datas fora de agosto e setembro",
    "Estas datas não são de agosto nem de setembro; deixei como você escreveu.",
)
DATAS_PELAS_ANOTACOES_EM_VOLTA = Situacao(
    "📅 Datas que eu deduzi",
    'A data estava vazia ou escrita em palavras, como "segunda". Coloquei a data '
    "que as linhas de cima e de baixo indicam.",
)
MES_DIFERENTE = Situacao(
    "📅 Datas com o mês diferente das linhas de cima e de baixo",
    "Você anota uma venda embaixo da outra. Nestas, o mês é diferente do das "
    "linhas de cima e de baixo; deixei como você escreveu.",
)
REPETIDAS = Situacao(
    "👯 Anotações repetidas",
    "Duas linhas iguais em tudo: pode ser uma venda anotada duas vezes ou duas "
    "vendas iguais.",
)
VALORES = Situacao(
    "💲 Valores diferentes do preço de sempre",
    "O valor é diferente das outras vendas do mesmo produto, ou estava vazio.",
)
DIA_FORA_DA_ORDEM = Situacao(
    "📅 Datas com o dia fora da ordem",
    "O dia não fica entre o da linha de cima e o da linha de baixo, no mesmo "
    "mês; deixei como você escreveu.",
)
PRA_QUEM = Situacao(
    "👤 Nome da cliente",
    'O nome não estava escrito em "pra quem".',
)
ENTREGA = Situacao(
    "📦 Entrega e rastreio",
    "Não diz se foi na loja ou entregue, ou o código de rastreio estava em outra "
    "coluna.",
)
PAGAMENTO = Situacao(
    "💳 Pagamento",
    "A forma de pagamento foi deduzida ou não foi escrita.",
)
ANO_DEDUZIDO = Situacao(
    "📅 Ano que eu coloquei: 2026",
    "Estas datas estavam sem ano; coloquei 2026, o ano das outras datas.",
)
DIA_E_MES_TROCAVEIS = Situacao(
    "📅 Dia e mês que podiam ser trocados",
    "Você escreve datas dos dois jeitos, 8/16/26 e 16/08. Nestas, as duas "
    "leituras existem; ficou a que cai em agosto ou setembro.",
)
SO_SEPARADOS = Situacao(
    "✂️ O que eu só separei",
    "Você escreveu junto, e eu separei em colunas; nada mudou.",
)
SITUACOES = (
    MES_FORA_DO_PERIODO,
    DATAS_PELAS_ANOTACOES_EM_VOLTA,
    MES_DIFERENTE,
    REPETIDAS,
    VALORES,
    DIA_FORA_DA_ORDEM,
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


def montar_pergunta_das_datas() -> list[str]:
    """Monta a pergunta sobre o ano e os meses para a aba "Leia primeiro".

    Returns:
        A pergunta, as datas confusas e onde ver e corrigir, sem as marcas de
        negrito da tela.
    """
    frases = [
        PERGUNTA_DAS_DATAS,
        *(f"{numero}. {frase}" for numero, frase in enumerate(O_QUE_CONFIRMAR, 1)),
        SE_FOR_SIM,
        *(f"- {frase}" for frase in DATAS_CONFUSAS),
        LEIA_PARA_CONFERIR,
    ]
    return [frase.replace("**", "") for frase in frases]


def montar_leia_primeiro(fichas: Sequence[Ficha]) -> list[str]:
    """Monta o texto da aba "Leia primeiro".

    Args:
        fichas: As fichas, na ordem da planilha.

    Returns:
        As frases, uma por linha da aba: a pergunta sobre as datas, o total só
        das vendas, o que ficou fora delas e como ler as outras abas.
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
        *montar_pergunta_das_datas(),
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
        'A coluna "Linha original" é o número da linha na planilha original.',
        f"Linhas vazias, deixadas de fora: {vazias or 'nenhuma'}.",
    ]
