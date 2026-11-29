"""Regras fixas que organizam a forma de pagamento, a bandeira e as vezes."""

import re
from dataclasses import dataclass

from desafio.ficha import Aviso, CampoOrganizado, campo_como_escrito

CARTAO_DE_CREDITO = "Cartão de crédito"
CARTAO_DE_DEBITO = "Cartão de débito"
FORMAS_DE_PAGAMENTO = {
    "pix": "Pix",
    "dinheiro": "Dinheiro",
    "credito": CARTAO_DE_CREDITO,
    "debito": CARTAO_DE_DEBITO,
    "fiado": "Fiado",
    "depois paga": "Fiado",
}
FORMAS_FORA_DO_CARTAO = ("Pix", "Dinheiro", "Fiado")
PALAVRAS_DE_MAQUININHA = ("maquininha", "maquinha")
ONDE_CONFERIR_NO_CARTAO = "Na fatura do cartão ou na maquininha."
ONDE_CONFERIR = {
    "Pix": "No extrato do Pix da conta.",
    CARTAO_DE_CREDITO: ONDE_CONFERIR_NO_CARTAO,
    CARTAO_DE_DEBITO: ONDE_CONFERIR_NO_CARTAO,
    "Fiado": "Com a pessoa que está devendo.",
    "Dinheiro": "Não tem onde conferir: foi em dinheiro.",
}
SEM_ONDE_CONFERIR = (
    "Não dá para saber onde conferir: a forma de pagamento não foi escrita."
)
NAO_FOI_NO_CARTAO = "não foi no cartão"
BANDEIRA_NAO_INFORMADA = "bandeira não informada"
FORA_DO_CARTAO = CampoOrganizado(
    valor=NAO_FOI_NO_CARTAO,
    aviso=Aviso(tipo="escrito", motivo="A venda não foi no cartão."),
)
PAGAMENTO_NA_OBSERVACAO = re.compile(r"pagou (?:no|na|em|com) (.+)")
PAGAMENTO_JUNTO = re.compile(r"(\w+) (\d+)x (\w+)")


@dataclass(frozen=True)
class PagamentoLido:
    """O que ela escreveu sobre o pagamento, já separado em três partes.

    Attributes:
        forma: A forma de pagamento, em minúsculas e sem espaços nas pontas.
        bandeira: A bandeira do cartão, como ela escreveu.
        vezes: As vezes, como ela escreveu.
        aviso: De onde veio o que foi lido: escrito ou separado.
    """

    forma: str
    bandeira: str
    vezes: str
    aviso: Aviso


@dataclass(frozen=True)
class Pagamento:
    """Os três campos organizados do pagamento.

    Attributes:
        como_pagou: A forma de pagamento.
        bandeira_do_cartao: A bandeira do cartão.
        vezes: Em quantas vezes.
    """

    como_pagou: CampoOrganizado
    bandeira_do_cartao: CampoOrganizado
    vezes: CampoOrganizado


def onde_conferir(como_pagou: CampoOrganizado) -> str:
    """Diz onde a Maria pode conferir um campo, pela forma de pagamento.

    Args:
        como_pagou: A forma de pagamento organizada.

    Returns:
        O lugar em que ela acha a resposta; sem forma conhecida, o que o
        aviso da forma diz.
    """
    return ONDE_CONFERIR.get(como_pagou.valor, como_pagou.aviso.onde_conferir)


def ler_pagamento(
    como_pagou: str, bandeira: str, vezes: str, observacao: str
) -> PagamentoLido:
    """Lê o pagamento, primeiro pela observação e depois pela coluna.

    Args:
        como_pagou: O que ela escreveu em "como pagou".
        bandeira: O que ela escreveu em "cartao".
        vezes: O que ela escreveu em "vezes".
        observacao: O que ela escreveu em "obs".

    Returns:
        A forma, a bandeira e as vezes, com de onde vieram.
    """
    na_observacao = PAGAMENTO_NA_OBSERVACAO.search(observacao.strip().lower())
    if na_observacao is not None and na_observacao[1] in FORMAS_DE_PAGAMENTO:
        aviso = Aviso(
            tipo="escrito", motivo=f'A observação diz "{observacao.strip()}".'
        )
        return PagamentoLido(na_observacao[1], bandeira, vezes, aviso)
    texto = como_pagou.strip().lower()
    junto = PAGAMENTO_JUNTO.fullmatch(texto)
    if junto is not None:
        motivo = (
            f'Ela escreveu junto "{como_pagou.strip()}"; ficou separado em forma '
            "de pagamento, bandeira e vezes."
        )
        return PagamentoLido(
            junto[1], junto[3], junto[2], Aviso(tipo="separado", motivo=motivo)
        )
    return PagamentoLido(
        texto, bandeira, vezes, Aviso(tipo="escrito", motivo="Como ela escreveu.")
    )


def forma_na_maquininha(vezes: str) -> CampoOrganizado:
    """Organiza a forma de uma venda na maquininha, pelas vezes.

    Args:
        vezes: As vezes, como ela escreveu.

    Returns:
        Cartão de crédito, deduzido, com mais de 1 vez; senão, a confirmar.
    """
    if vezes.strip().isdigit() and int(vezes) > 1:
        motivo = (
            f"Foi na maquininha em {vezes.strip()} vezes: mais de 1 vez é no crédito."
        )
        return CampoOrganizado(
            valor=CARTAO_DE_CREDITO,
            aviso=Aviso(
                tipo="deduzido", motivo=motivo, onde_conferir=ONDE_CONFERIR_NO_CARTAO
            ),
        )
    motivo = (
        "Foi na maquininha, e não dá para saber se foi no crédito ou no débito, "
        "que têm taxas diferentes."
    )
    return CampoOrganizado(
        valor="",
        aviso=Aviso(
            tipo="a confirmar", motivo=motivo, onde_conferir=ONDE_CONFERIR_NO_CARTAO
        ),
    )


def organizar_forma(lido: PagamentoLido) -> CampoOrganizado:
    """Organiza a forma de pagamento com os nomes da tela.

    Args:
        lido: O pagamento lido.

    Returns:
        Pix, Dinheiro, Cartão de crédito, Cartão de débito ou Fiado; vazio e
        a confirmar quando não dá para saber.
    """
    if lido.forma in FORMAS_DE_PAGAMENTO:
        return CampoOrganizado(valor=FORMAS_DE_PAGAMENTO[lido.forma], aviso=lido.aviso)
    if lido.forma in PALAVRAS_DE_MAQUININHA:
        return forma_na_maquininha(lido.vezes)
    motivo = (
        "Ela não escreveu a forma de pagamento."
        if not lido.forma
        else f'Não deu para ler a forma de pagamento "{lido.forma}".'
    )
    return CampoOrganizado(
        valor="",
        aviso=Aviso(tipo="a confirmar", motivo=motivo, onde_conferir=SEM_ONDE_CONFERIR),
    )


def organizar_bandeira(lido: PagamentoLido, forma: CampoOrganizado) -> CampoOrganizado:
    """Organiza a bandeira do cartão.

    Args:
        lido: O pagamento lido.
        forma: A forma de pagamento já organizada.

    Returns:
        "não foi no cartão" fora do cartão; a bandeira com letra maiúscula;
        "bandeira não informada" no cartão sem bandeira; senão, como escrito.
    """
    if forma.valor in FORMAS_FORA_DO_CARTAO:
        return FORA_DO_CARTAO
    if lido.bandeira.strip():
        return CampoOrganizado(
            valor=lido.bandeira.strip().capitalize(), aviso=lido.aviso
        )
    if lido.forma in PALAVRAS_DE_MAQUININHA or forma.valor in (
        CARTAO_DE_CREDITO,
        CARTAO_DE_DEBITO,
    ):
        return CampoOrganizado(
            valor=BANDEIRA_NAO_INFORMADA,
            aviso=Aviso(tipo="escrito", motivo="Ela não escreveu a bandeira."),
        )
    return campo_como_escrito(lido.bandeira)


def organizar_vezes(lido: PagamentoLido, forma: CampoOrganizado) -> CampoOrganizado:
    """Organiza em quantas vezes foi pago.

    Args:
        lido: O pagamento lido.
        forma: A forma de pagamento já organizada.

    Returns:
        "não foi no cartão" fora do cartão; as vezes escritas; 1, deduzida,
        no débito; senão, vazio e a confirmar.
    """
    if forma.valor in FORMAS_FORA_DO_CARTAO:
        return FORA_DO_CARTAO
    if lido.vezes.strip():
        return CampoOrganizado(valor=lido.vezes.strip(), aviso=lido.aviso)
    if forma.valor == CARTAO_DE_DEBITO:
        return CampoOrganizado(
            valor="1",
            aviso=Aviso(
                tipo="deduzido",
                motivo="No débito é sempre 1 vez.",
                onde_conferir=ONDE_CONFERIR_NO_CARTAO,
            ),
        )
    return CampoOrganizado(
        valor="",
        aviso=Aviso(
            tipo="a confirmar",
            motivo="Ela não escreveu em quantas vezes.",
            onde_conferir=onde_conferir(forma),
        ),
    )


def organizar_pagamento(
    como_pagou: str, bandeira: str, vezes: str, observacao: str
) -> Pagamento:
    """Organiza a forma de pagamento, a bandeira do cartão e as vezes.

    Args:
        como_pagou: O que ela escreveu em "como pagou".
        bandeira: O que ela escreveu em "cartao".
        vezes: O que ela escreveu em "vezes".
        observacao: O que ela escreveu em "obs".

    Returns:
        Os três campos organizados.
    """
    lido = ler_pagamento(como_pagou, bandeira, vezes, observacao)
    forma = organizar_forma(lido)
    return Pagamento(
        como_pagou=forma,
        bandeira_do_cartao=organizar_bandeira(lido, forma),
        vezes=organizar_vezes(lido, forma),
    )
