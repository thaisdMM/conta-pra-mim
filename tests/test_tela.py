from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from desafio import vendas

TELA = Path(__file__).parent.parent / "src" / "desafio" / "tela.py"
BOTAO_DE_SALVAR = "salvar"


@pytest.fixture
def tela(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> AppTest:
    """Abre a tela com as vendas novas gravadas num arquivo temporário."""
    monkeypatch.setattr(vendas, "VENDAS_NOVAS", tmp_path / "vendas_novas.xlsx")
    return AppTest.from_file(str(TELA), default_timeout=30).run()


def avisos(tela: AppTest) -> list[str]:
    """Junta os textos dos avisos azuis, amarelos e verdes da tela."""
    return [aviso.value for aviso in [*tela.info, *tela.warning, *tela.success]]


def escolher_anel_no_pix_na_loja(tela: AppTest) -> None:
    """Escolhe uma venda completa: anel, no Pix, na loja."""
    tela.radio(key="produto").set_value("anel").run()
    tela.radio(key="como_pagou").set_value("Pix").run()
    tela.radio(key="entrega_ou_loja").set_value("Loja").run()


def test_tela_aberta_nao_mostra_o_que_falta(tela: AppTest) -> None:
    """Antes de ela tocar em salvar, a tela não diz o que falta escolher."""
    assert not any("Falta escolher" in aviso for aviso in avisos(tela))


def test_salvar_com_algo_faltando_mostra_o_que_falta(tela: AppTest) -> None:
    """Ao tocar em salvar sem o produto, a tela diz o que falta escolher."""
    tela.button(key=BOTAO_DE_SALVAR).click().run()

    assert any("Falta escolher: o produto" in aviso for aviso in avisos(tela))


def test_depois_de_salvar_mostra_venda_salva(tela: AppTest) -> None:
    """Depois de salvar, fica a mensagem de venda salva com a venda resumida."""
    escolher_anel_no_pix_na_loja(tela)

    tela.button(key=BOTAO_DE_SALVAR).click().run()

    assert any("Venda salva: **anel**" in aviso for aviso in avisos(tela))


def test_depois_de_salvar_nao_mostra_o_que_falta(tela: AppTest) -> None:
    """Depois de salvar, as escolhas ficam vazias sem o aviso do que falta."""
    escolher_anel_no_pix_na_loja(tela)

    tela.button(key=BOTAO_DE_SALVAR).click().run()

    assert not any("Falta escolher" in aviso for aviso in avisos(tela))
