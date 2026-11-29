import pytest

from desafio.relatorio import VALORES, ItemParaConferir
from desafio.tela_para_conferir import (
    contar_duvidas,
    duvidas_com_venda,
    numeros_das_vendas,
)

DUVIDA_DA_LINHA_DOIS = ItemParaConferir(2, "anel, R$ 25,00, Pix", "Valor vazio.")
DUVIDA_DA_LINHA_TRES = ItemParaConferir(3, "colar, Pix", "Valor vazio.")


def test_numeros_das_vendas_liga_a_linha_antiga_ao_numero() -> None:
    """Cada linha da planilha antiga aponta para o número da venda na tabela."""
    vendas = [{"Número": "1", "Linha original": "2"}]

    assert numeros_das_vendas(vendas) == {"2": "1"}


def test_duvida_de_venda_apagada_nao_aparece() -> None:
    """A dúvida cuja venda foi apagada da tabela fica de fora."""
    duvidas = {VALORES: [DUVIDA_DA_LINHA_DOIS, DUVIDA_DA_LINHA_TRES]}

    assert duvidas_com_venda(duvidas, {"2": "1"}) == {VALORES: [DUVIDA_DA_LINHA_DOIS]}


@pytest.mark.parametrize(("quantas", "texto"), [(1, "1 dúvida"), (3, "3 dúvidas")])
def test_contar_duvidas_usa_o_singular_so_para_uma(quantas: int, texto: str) -> None:
    """Uma dúvida fica no singular; as outras quantidades, no plural."""
    assert contar_duvidas(quantas) == texto
