import pytest

from desafio.entrega import NAO_INFORMADO, NAO_SE_APLICA, organizar_entrega

ONDE_CONFERIR = "No extrato do Pix da conta."


def test_ela_veio_buscar_vira_loja() -> None:
    """O "ela veio buscar" vira Loja em "Entrega ou loja"."""
    entrega = organizar_entrega("ela veio buscar", "", ONDE_CONFERIR)

    assert entrega.entrega_ou_loja.valor == "Loja"


def test_na_loja_como_entregou_nao_se_aplica() -> None:
    """Na loja, "Como entregou" fica "não se aplica"."""
    entrega = organizar_entrega("presencial", "", ONDE_CONFERIR)

    assert entrega.como_entregou.valor == NAO_SE_APLICA


def test_sedex_vira_entrega() -> None:
    """O "sedex" vira Entrega em "Entrega ou loja"."""
    entrega = organizar_entrega("sedex", "LB456789123HK", ONDE_CONFERIR)

    assert entrega.entrega_ou_loja.valor == "Entrega"


def test_sedex_fica_em_como_entregou() -> None:
    """O "sedex" fica Sedex em "Como entregou"."""
    entrega = organizar_entrega("sedex", "LB456789123HK", ONDE_CONFERIR)

    assert entrega.como_entregou.valor == "Sedex"


def test_rastreio_escrito_nos_correios_fica_como_escrito() -> None:
    """Nos correios, o código de rastreio escrito fica igual."""
    entrega = organizar_entrega("correios", "AA123456789BR", ONDE_CONFERIR)

    assert entrega.rastreio.valor == "AA123456789BR"


def test_correios_sem_rastreio_fica_nao_informado() -> None:
    """Nos correios sem código, o rastreio fica "não informado"."""
    entrega = organizar_entrega("correios", "", ONDE_CONFERIR)

    assert entrega.rastreio.valor == NAO_INFORMADO


def test_rastreio_no_motoboy_nao_se_aplica() -> None:
    """No motoboy, o rastreio fica "não se aplica"."""
    entrega = organizar_entrega("motoboy", "", ONDE_CONFERIR)

    assert entrega.rastreio.valor == NAO_SE_APLICA


def test_rastreio_na_loja_nao_se_aplica() -> None:
    """Na loja, o rastreio fica "não se aplica"."""
    entrega = organizar_entrega("loja", "", ONDE_CONFERIR)

    assert entrega.rastreio.valor == NAO_SE_APLICA


@pytest.mark.parametrize("campo", ["entrega_ou_loja", "como_entregou", "rastreio"])
def test_entrega_vazia_fica_a_confirmar(campo: str) -> None:
    """Sem entrega escrita, as duas colunas e o rastreio ficam a confirmar."""
    entrega = organizar_entrega("", "", ONDE_CONFERIR)

    assert getattr(entrega, campo).aviso.tipo == "a confirmar"


def test_entrega_a_confirmar_diz_onde_conferir() -> None:
    """A entrega a confirmar leva onde conferir, pelo pagamento."""
    entrega = organizar_entrega("", "", ONDE_CONFERIR)

    assert entrega.entrega_ou_loja.aviso.onde_conferir == ONDE_CONFERIR


def test_entrega_desconhecida_fica_a_confirmar() -> None:
    """Uma entrega como " 2", que a planilha não explica, fica a confirmar."""
    entrega = organizar_entrega(" 2", "", ONDE_CONFERIR)

    assert entrega.entrega_ou_loja.aviso.tipo == "a confirmar"
