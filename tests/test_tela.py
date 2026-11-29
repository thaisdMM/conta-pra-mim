from datetime import timedelta
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from desafio import vendas

TELA = Path(__file__).parent.parent / "src" / "desafio" / "tela.py"
BOTAO_DE_SALVAR = "salvar"


@pytest.fixture
def tela(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> AppTest:
    """Abre a tela com o arquivo único das vendas numa pasta temporária."""
    monkeypatch.setattr(vendas, "VENDAS", tmp_path / "vendas.xlsx")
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


def test_tela_abre_em_registrar_venda(tela: AppTest) -> None:
    """Ao abrir, a tela mostra a parte de registrar a venda."""
    assert tela.title[1].value == "🛍️ Registrar venda"


@pytest.mark.parametrize("parte", ["🔎 Procurar venda", "💰 Quanto vendi"])
def test_tocar_no_botao_abre_a_parte(tela: AppTest, parte: str) -> None:
    """Tocar num botão mostra só a parte daquele botão."""
    tela.button(key=f"abrir_{parte}").click().run()

    assert tela.title[1].value == parte
    assert all(botao.key != BOTAO_DE_SALVAR for botao in tela.button)


def test_quanto_vendi_mostra_o_periodo_embaixo_do_total(tela: AppTest) -> None:
    """O período fica numa linha embaixo de "Total vendido:", sem cortar."""
    tela.button(key="abrir_💰 Quanto vendi").click().run()

    tela.radio(key="periodo").set_value("Agosto 2026").run()

    assert any(
        texto.value == "**Total vendido:**  \nAgosto 2026" for texto in tela.markdown
    )
    assert tela.metric[0].value == "R$ 1.273,00"


def test_mensagem_de_venda_salva_some_ao_trocar_de_parte(tela: AppTest) -> None:
    """A venda salva aparece uma vez só e some quando ela toca noutro botão."""
    escolher_anel_no_pix_na_loja(tela)
    tela.button(key=BOTAO_DE_SALVAR).click().run()

    tela.button(key="abrir_🔎 Procurar venda").click().run()
    tela.button(key="abrir_🛍️ Registrar venda").click().run()

    assert not any("Venda salva" in aviso for aviso in avisos(tela))


def test_produto_salvo_pela_tela_aparece_na_lista(tela: AppTest) -> None:
    """Um produto escrito em "Outro" e salvo vira uma opção na próxima vez."""
    tela.radio(key="produto").set_value("✏️ Outro").run()
    tela.text_input(key="outro_produto").input("brinco de pena").run()
    tela.radio(key="como_pagou").set_value("Pix").run()
    tela.radio(key="entrega_ou_loja").set_value("Loja").run()
    tela.button(key=BOTAO_DE_SALVAR).click().run()

    assert "brinco de pena" in tela.radio(key="produto").options


def test_procurar_mostra_a_tabela_com_todas_as_vendas(tela: AppTest) -> None:
    """Sem palavra na busca, a tabela para corrigir mostra todas as vendas."""
    tela.button(key="abrir_🔎 Procurar venda").click().run()

    assert len(tela.data_editor(key="tabela__").value) == len(
        vendas.ler_vendas(vendas.VENDAS)
    )


def test_procurar_mostra_o_botao_de_baixar(tela: AppTest) -> None:
    """A parte de procurar tem o botão para baixar as vendas."""
    tela.button(key="abrir_🔎 Procurar venda").click().run()

    assert tela.download_button(key="baixar").label == "⬇️ Baixar minhas vendas"


def test_venda_salva_vai_para_o_arquivo_unico(tela: AppTest) -> None:
    """A venda registrada fica no fim do arquivo único das vendas."""
    escolher_anel_no_pix_na_loja(tela)

    tela.button(key=BOTAO_DE_SALVAR).click().run()

    assert vendas.ler_vendas(vendas.VENDAS)[-1]["Produto"] == "anel"


def test_procurar_mostra_so_as_devolucoes(tela: AppTest) -> None:
    """Ao escolher Devoluções, a tabela mostra só as devoluções."""
    tela.button(key="abrir_🔎 Procurar venda").click().run()

    tela.radio(key="o_que_mostrar").set_value("Devolução").run()

    assert set(tela.data_editor(key="tabela_Devolução_").value["Tipo"]) == {"Devolução"}


def test_outro_dia_vai_ate_hoje_no_brasil(tela: AppTest) -> None:
    """O calendário de "Outro dia" não deixa escolher um dia depois de hoje."""
    tela.radio(key="quando").set_value("📅 Outro dia").run()

    assert tela.date_input(key="dia").proto.max == vendas.hoje().isoformat()


def test_correcao_com_data_depois_de_hoje_nao_e_salva(tela: AppTest) -> None:
    """Uma data corrigida para depois de hoje não vai para o arquivo e gera aviso."""
    tela.button(key="abrir_🔎 Procurar venda").click().run()
    amanha = vendas.hoje() + timedelta(days=1)
    data_antes = vendas.ler_vendas(vendas.VENDAS)[0]["Data"]
    tela.session_state["tabela__"] = {
        "edited_rows": {0: {"Data": f"{amanha:%d/%m/%Y}"}},
        "added_rows": [],
        "deleted_rows": [],
    }

    tela.button(key="salvar_correcoes").click().run()

    assert vendas.ler_vendas(vendas.VENDAS)[0]["Data"] == data_antes
    assert any("Nada foi salvo" in aviso for aviso in avisos(tela))
