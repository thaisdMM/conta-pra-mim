import pytest

from desafio.ficha import Aviso, CampoOrganizado
from desafio.pagamento import (
    CARTAO_DE_CREDITO,
    CARTAO_DE_DEBITO,
    NAO_FOI_NO_CARTAO,
    ONDE_CONFERIR_NO_CARTAO,
    SEM_ONDE_CONFERIR,
    onde_conferir,
    organizar_pagamento,
)


def test_pagamento_vazio_com_pix_na_observacao_fica_pix_escrito() -> None:
    """Pagamento vazio e observação "pagou no pix" viram Pix, escrito."""
    como_pagou = organizar_pagamento("", "", "", "pagou no pix").como_pagou

    assert (como_pagou.valor, como_pagou.aviso.tipo) == ("Pix", "escrito")


def test_credito_vira_cartao_de_credito() -> None:
    """O "credito" que ela escreveu vira Cartão de crédito."""
    como_pagou = organizar_pagamento("credito", "visa", "2", "").como_pagou

    assert como_pagou.valor == CARTAO_DE_CREDITO


def test_depois_paga_vira_fiado() -> None:
    """O "depois paga" que ela escreveu vira Fiado."""
    como_pagou = organizar_pagamento("depois paga", "", "", "").como_pagou

    assert como_pagou.valor == "Fiado"


def test_maquininha_com_mais_de_uma_vez_vira_credito_deduzido() -> None:
    """Maquininha em 3 vezes vira Cartão de crédito, deduzido."""
    como_pagou = organizar_pagamento("maquinha", "visa", "3", "").como_pagou

    assert (como_pagou.valor, como_pagou.aviso.tipo) == (
        CARTAO_DE_CREDITO,
        "deduzido",
    )


def test_maquininha_com_uma_vez_fica_a_confirmar() -> None:
    """Maquininha em 1 vez fica a confirmar: pode ser crédito ou débito."""
    como_pagou = organizar_pagamento("maquinha", "visa", "1", "").como_pagou

    assert (como_pagou.valor, como_pagou.aviso.tipo) == ("", "a confirmar")


def test_maquininha_a_confirmar_diz_para_conferir_no_cartao() -> None:
    """A maquininha a confirmar aponta a fatura do cartão ou a maquininha."""
    como_pagou = organizar_pagamento("maquinha", "visa", "1", "").como_pagou

    assert onde_conferir(como_pagou) == ONDE_CONFERIR_NO_CARTAO


def test_debito_sem_vezes_fica_uma_vez_deduzida() -> None:
    """No débito sem vezes escritas, as vezes ficam 1, deduzidas."""
    vezes = organizar_pagamento("debito", "master", "", "").vezes

    assert (vezes.valor, vezes.aviso.tipo) == ("1", "deduzido")


def test_pagamento_junto_separa_a_forma() -> None:
    """Em "credito 3x visa", a forma sai como Cartão de crédito, separada."""
    como_pagou = organizar_pagamento("credito 3x visa", "", "", "").como_pagou

    assert (como_pagou.valor, como_pagou.aviso.tipo) == (
        CARTAO_DE_CREDITO,
        "separado",
    )


def test_pagamento_junto_separa_a_bandeira() -> None:
    """Em "credito 3x visa", a bandeira sai como Visa, separada."""
    bandeira = organizar_pagamento("credito 3x visa", "", "", "").bandeira_do_cartao

    assert (bandeira.valor, bandeira.aviso.tipo) == ("Visa", "separado")


def test_pagamento_junto_separa_as_vezes() -> None:
    """Em "credito 3x visa", as vezes saem como 3, separadas."""
    vezes = organizar_pagamento("credito 3x visa", "", "", "").vezes

    assert (vezes.valor, vezes.aviso.tipo) == ("3", "separado")


def test_bandeira_escrita_no_cartao_fica_com_letra_maiuscula() -> None:
    """No cartão, a bandeira "master" fica Master."""
    bandeira = organizar_pagamento("debito", "master", "1", "").bandeira_do_cartao

    assert bandeira.valor == "Master"


def test_cartao_sem_bandeira_fica_bandeira_nao_informada() -> None:
    """No cartão sem bandeira escrita, fica "bandeira não informada"."""
    bandeira = organizar_pagamento("credito", "", "2", "").bandeira_do_cartao

    assert bandeira.valor == "bandeira não informada"


@pytest.mark.parametrize("campo", ["bandeira_do_cartao", "vezes"])
def test_fora_do_cartao_fica_nao_foi_no_cartao(campo: str) -> None:
    """No Pix, a bandeira e as vezes ficam "não foi no cartão"."""
    pagamento = organizar_pagamento("pix", "", "", "")

    assert getattr(pagamento, campo).valor == NAO_FOI_NO_CARTAO


def test_pagamento_vazio_sem_observacao_fica_a_confirmar() -> None:
    """Sem pagamento escrito nem observação, a forma fica a confirmar."""
    como_pagou = organizar_pagamento("", "", "", "").como_pagou

    assert (como_pagou.valor, como_pagou.aviso.tipo) == ("", "a confirmar")


def test_pagamento_vazio_diz_que_nao_da_para_saber_onde_conferir() -> None:
    """Sem forma de pagamento, a mensagem diz que não dá para saber onde conferir."""
    como_pagou = organizar_pagamento("", "", "", "").como_pagou

    assert onde_conferir(como_pagou) == SEM_ONDE_CONFERIR


@pytest.mark.parametrize(
    ("forma", "onde"),
    [
        ("Pix", "No extrato do Pix da conta."),
        (CARTAO_DE_CREDITO, ONDE_CONFERIR_NO_CARTAO),
        (CARTAO_DE_DEBITO, ONDE_CONFERIR_NO_CARTAO),
        ("Fiado", "Com a pessoa que está devendo."),
        ("Dinheiro", "Não tem onde conferir: foi em dinheiro."),
    ],
)
def test_onde_conferir_pela_forma_de_pagamento(forma: str, onde: str) -> None:
    """Cada forma de pagamento diz onde a Maria confere."""
    como_pagou = CampoOrganizado(forma, Aviso(tipo="escrito", motivo="Escrito."))

    assert onde_conferir(como_pagou) == onde
