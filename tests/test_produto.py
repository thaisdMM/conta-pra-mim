import pytest

from desafio.produto import organizar_produto


@pytest.mark.parametrize(
    ("escrito", "corrigido"),
    [
        ("brinc argola", "brinco argola"),
        ("lenco", "lenço"),
        ("cordao", "cordão"),
        ("brinco perola", "brinco pérola"),
    ],
)
def test_produto_da_lista_de_grafias_e_corrigido(escrito: str, corrigido: str) -> None:
    """Cada grafia da lista fixa vira a grafia certa."""
    assert organizar_produto(escrito).valor == corrigido


def test_produto_corrigido_fica_escrito() -> None:
    """A correção da grafia é só formato: o campo fica escrito."""
    assert organizar_produto("cordao").aviso.tipo == "escrito"


def test_produto_fora_da_lista_fica_como_escrito() -> None:
    """Um produto fora da lista de grafias fica como ela escreveu."""
    assert organizar_produto("tiara").valor == "tiara"
