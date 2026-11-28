from desafio.ficha import Aviso, DataOrganizada, Ficha, LinhaOriginal
from desafio.organizar import montar_ficha
from desafio.tipo import VENDA, marcar_repetidas, organizar_tipo


def ficha_da_linha(linha: int, colunas: dict[str, str]) -> Ficha:
    """Monta a ficha de uma linha com as colunas dadas."""
    data = DataOrganizada(
        valor="05/09/2026", aviso=Aviso(tipo="escrito", motivo="Escrita.")
    )
    return montar_ficha(LinhaOriginal(linha, colunas), data)


PULSEIRA_NO_PIX = {"data": "05/09", "oq vendeu": "pulseira", "como pagou": "pix"}


def test_compra_de_estoque_na_observacao_vira_o_tipo() -> None:
    """A observação "nao e venda, e compra de estoque" vira Compra de estoque."""
    tipo = organizar_tipo("nao e venda, e compra de estoque")

    assert (tipo.valor, tipo.aviso.tipo) == ("Compra de estoque", "escrito")


def test_devolucao_na_observacao_vira_o_tipo() -> None:
    """A observação "devolveu e pegou o dinheiro de volta" vira Devolução."""
    assert organizar_tipo("devolveu e pegou o dinheiro de volta").valor == "Devolução"


def test_lancamento_sem_observacao_e_venda() -> None:
    """Sem observação que diga outra coisa, o lançamento é Venda."""
    assert organizar_tipo("pediu embrulho").valor == VENDA


def test_linhas_iguais_em_tudo_ficam_a_confirmar() -> None:
    """Duas linhas iguais em tudo ficam com o tipo a confirmar."""
    fichas = [ficha_da_linha(16, PULSEIRA_NO_PIX), ficha_da_linha(17, PULSEIRA_NO_PIX)]

    assert [ficha.tipo.aviso.tipo for ficha in marcar_repetidas(fichas)] == [
        "a confirmar",
        "a confirmar",
    ]


def test_linhas_iguais_em_tudo_continuam_vendas() -> None:
    """As linhas iguais continuam Venda: só a Maria sabe se é uma ou duas."""
    fichas = [ficha_da_linha(16, PULSEIRA_NO_PIX), ficha_da_linha(17, PULSEIRA_NO_PIX)]

    assert marcar_repetidas(fichas)[0].tipo.valor == VENDA


def test_linha_igual_diz_qual_e_a_outra() -> None:
    """O motivo da linha 16 cita a linha 17."""
    fichas = [ficha_da_linha(16, PULSEIRA_NO_PIX), ficha_da_linha(17, PULSEIRA_NO_PIX)]

    assert marcar_repetidas(fichas)[0].tipo.aviso.motivo == (
        "Esta anotação é igual em tudo à da linha 17: pode ser uma venda só, "
        "anotada duas vezes, ou duas vendas iguais."
    )


def test_linhas_diferentes_nao_ficam_a_confirmar() -> None:
    """Linhas com algum campo diferente continuam com o tipo escrito."""
    outra = PULSEIRA_NO_PIX | {"como pagou": "dinheiro"}
    fichas = [ficha_da_linha(16, PULSEIRA_NO_PIX), ficha_da_linha(17, outra)]

    assert marcar_repetidas(fichas)[0].tipo.aviso.tipo == "escrito"
