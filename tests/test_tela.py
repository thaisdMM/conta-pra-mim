from datetime import timedelta
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from desafio import produtos, vendas

TELA = Path(__file__).parent.parent / "src" / "desafio" / "tela.py"
BOTAO_DE_SALVAR = "salvar"


@pytest.fixture
def tela(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> AppTest:
    """Abre a tela com o arquivo único das vendas numa pasta temporária."""
    monkeypatch.setattr(vendas, "VENDAS", tmp_path / "vendas.xlsx")
    monkeypatch.setattr(vendas, "VENDAS_NOVAS", tmp_path / "vendas_novas.xlsx")
    monkeypatch.setattr(produtos, "PRODUTOS", tmp_path / "produtos.xlsx")
    return AppTest.from_file(str(TELA), default_timeout=30).run()


def avisos(tela: AppTest) -> list[str]:
    """Junta os textos dos avisos azuis, amarelos e verdes da tela."""
    return [aviso.value for aviso in [*tela.info, *tela.warning, *tela.success]]


def escolher_anel_no_pix_na_loja(tela: AppTest) -> None:
    """Escolhe uma venda completa: anel, no Pix, na loja."""
    tela.radio(key="produto").set_value("anel").run()
    tela.radio(key="como_pagou").set_value("Pix").run()
    tela.radio(key="entrega_ou_loja").set_value("Loja").run()


def abrir_produtos_e_escolher(tela: AppTest, produto: str) -> None:
    """Abre a parte Produtos e escolhe um produto da lista."""
    tela.button(key="abrir_📦 Produtos").click().run()
    tela.radio(key="o_que_fazer").set_value("✏️ Mudar ou apagar um produto").run()
    tela.radio(key="produto_da_lista").set_value(produto).run()


def escrever_produto_novo(tela: AppTest, nome: str, preco: float) -> None:
    """Abre a parte Produtos, escolhe Novo produto e escreve o nome e o preço."""
    tela.button(key="abrir_📦 Produtos").click().run()
    tela.radio(key="o_que_fazer").set_value("➕ Novo produto").run()
    tela.text_input(key="nome_novo").input(nome).run()
    tela.number_input(key="preco_novo").set_value(preco).run()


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


@pytest.mark.parametrize(
    "parte", ["🔎 Procurar venda", "💰 Quanto vendi", "❓ Para conferir"]
)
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

    assert "brinco de pena" in tela.radio(key="1_produto").options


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


TELAS_DE_REGISTRAR = [
    ("abrir_🛍️ Registrar venda", ""),
    ("abrir_↩️ Registrar devolução", "devolucao_"),
    ("abrir_🧾 Registrar compra de estoque", "compra_"),
]


@pytest.mark.parametrize(
    ("botao", "prefixo"), TELAS_DE_REGISTRAR, ids=["venda", "devolucao", "compra"]
)
def test_outro_dia_vai_ate_hoje_no_brasil(
    tela: AppTest, botao: str, prefixo: str
) -> None:
    """O calendário de "Outro dia" não deixa escolher um dia depois de hoje."""
    tela.button(key=botao).click().run()

    tela.radio(key=f"{prefixo}quando").set_value("📅 Outro dia").run()

    assert tela.date_input(key=f"{prefixo}dia").proto.max == vendas.hoje().isoformat()


@pytest.mark.parametrize(
    ("botao", "prefixo"), TELAS_DE_REGISTRAR, ids=["venda", "devolucao", "compra"]
)
def test_outro_dia_comeca_sem_data(tela: AppTest, botao: str, prefixo: str) -> None:
    """O calendário começa vazio, para nenhum dia valer sem ela escolher."""
    tela.button(key=botao).click().run()

    tela.radio(key=f"{prefixo}quando").set_value("📅 Outro dia").run()

    assert tela.date_input(key=f"{prefixo}dia").value is None


def escolher_outro_dia_sem_data(tela: AppTest) -> None:
    """Escolhe uma venda completa com "Outro dia" e o calendário vazio."""
    escolher_anel_no_pix_na_loja(tela)
    tela.radio(key="quando").set_value("📅 Outro dia").run()


def test_venda_sem_o_dia_nao_e_salva(tela: AppTest) -> None:
    """Sem o dia no calendário, a venda não vai para o arquivo como se fosse hoje."""
    quantas_antes = len(vendas.ler_vendas(vendas.VENDAS))
    escolher_outro_dia_sem_data(tela)

    tela.button(key=BOTAO_DE_SALVAR).click().run()

    assert len(vendas.ler_vendas(vendas.VENDAS)) == quantas_antes


def test_salvar_sem_o_dia_diz_que_falta_o_dia(tela: AppTest) -> None:
    """Ao tocar em salvar com o calendário vazio, a tela diz que falta o dia."""
    escolher_outro_dia_sem_data(tela)

    tela.button(key=BOTAO_DE_SALVAR).click().run()

    assert any("Falta escolher: o dia." in aviso for aviso in avisos(tela))


def test_calendario_vazio_pede_um_dia_ate_hoje(tela: AppTest) -> None:
    """Com o calendário vazio, a tela explica em português que dia escolher."""
    escolher_outro_dia_sem_data(tela)

    assert any("Escolha um dia até hoje" in aviso for aviso in avisos(tela))


def test_venda_com_o_dia_escolhido_e_salva_nesse_dia(tela: AppTest) -> None:
    """O dia escolhido no calendário é o dia gravado."""
    anteontem = vendas.hoje() - timedelta(days=2)
    escolher_outro_dia_sem_data(tela)
    tela.date_input(key="dia").set_value(anteontem).run()

    tela.button(key=BOTAO_DE_SALVAR).click().run()

    assert vendas.ler_vendas(vendas.VENDAS)[-1]["Data"] == f"{anteontem:%d/%m/%Y}"


def test_para_conferir_pergunta_se_o_ano_e_os_meses_sao_esses(tela: AppTest) -> None:
    """A parte Para conferir pergunta antes de falar das datas confusas."""
    tela.button(key="abrir_❓ Para conferir").click().run()

    assert any("é isso mesmo?" in aviso for aviso in avisos(tela))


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


def test_produto_editado_aparece_no_registrar_com_o_preco_novo(tela: AppTest) -> None:
    """O nome e o preço trocados em Produtos são os do Registrar venda."""
    abrir_produtos_e_escolher(tela, "anel")
    tela.text_input(key="nome_anel").input("anel prata").run()
    tela.number_input(key="preco_anel").set_value(32.0).run()
    tela.button(key="salvar_produto").click().run()

    tela.button(key="abrir_🛍️ Registrar venda").click().run()
    tela.radio(key="produto").set_value("anel prata").run()

    assert "anel" not in tela.radio(key="produto").options
    assert tela.number_input(key="valor_anel prata").value == 32.0


def test_produto_editado_nao_muda_as_vendas(tela: AppTest) -> None:
    """Trocar o nome e o preço de um produto deixa as vendas como estavam."""
    antes = vendas.ler_vendas(vendas.VENDAS)
    abrir_produtos_e_escolher(tela, "anel")
    tela.text_input(key="nome_anel").input("anel prata").run()
    tela.number_input(key="preco_anel").set_value(32.0).run()

    tela.button(key="salvar_produto").click().run()

    assert vendas.ler_vendas(vendas.VENDAS) == antes


def test_nome_de_outro_produto_nao_e_salvo(tela: AppTest) -> None:
    """Trocar o nome para um que já existe, em maiúscula, não salva e avisa."""
    lista_antes = produtos.ler_produtos(produtos.PRODUTOS)
    abrir_produtos_e_escolher(tela, "anel")
    tela.text_input(key="nome_anel").input("COLAR").run()

    tela.button(key="salvar_produto").click().run()

    assert produtos.ler_produtos(produtos.PRODUTOS) == lista_antes
    assert any("Esse produto já existe: **colar**" in aviso for aviso in avisos(tela))


def test_preco_do_produto_nao_fica_abaixo_de_zero(tela: AppTest) -> None:
    """O campo do preço em Produtos não aceita valor abaixo de zero."""
    abrir_produtos_e_escolher(tela, "anel")

    assert tela.number_input(key="preco_anel").min == 0


def test_produto_tirado_sai_do_registrar(tela: AppTest) -> None:
    """O produto tirado da lista não aparece mais no Registrar venda."""
    abrir_produtos_e_escolher(tela, "anel")
    tela.button(key="apagar_produto").click().run()
    tela.button(key="sim_apagar").click().run()

    tela.button(key="abrir_🛍️ Registrar venda").click().run()

    assert "anel" not in tela.radio(key="produto").options


def test_outro_com_nome_que_ja_existe_usa_o_da_lista(tela: AppTest) -> None:
    """O "ANEL" escrito em Outro é salvo como "anel", sem produto novo na lista."""
    tela.radio(key="produto").set_value("✏️ Outro").run()
    tela.text_input(key="outro_produto").input("ANEL").run()
    tela.radio(key="como_pagou").set_value("Pix").run()
    tela.radio(key="entrega_ou_loja").set_value("Loja").run()
    lista_antes = produtos.ler_produtos(produtos.PRODUTOS)

    tela.button(key=BOTAO_DE_SALVAR).click().run()

    assert vendas.ler_vendas(vendas.VENDAS)[-1]["Produto"] == "anel"
    assert produtos.ler_produtos(produtos.PRODUTOS) == lista_antes


def test_procurar_avisa_que_a_correcao_muda_a_venda(tela: AppTest) -> None:
    """A parte de procurar avisa que corrigir muda a venda já registrada."""
    tela.button(key="abrir_🔎 Procurar venda").click().run()

    assert any("muda a venda já registrada" in aviso for aviso in avisos(tela))


def test_produto_novo_aparece_no_registrar_com_o_preco(tela: AppTest) -> None:
    """O produto novo salvo em Produtos é uma opção do Registrar, com o preço."""
    escrever_produto_novo(tela, "pulseira de prata", 22.0)
    tela.button(key="salvar_produto_novo").click().run()

    tela.button(key="abrir_🛍️ Registrar venda").click().run()
    tela.radio(key="produto").set_value("pulseira de prata").run()

    assert tela.number_input(key="valor_pulseira de prata").value == 22.0


def test_produto_novo_com_nome_que_ja_existe_nao_e_salvo(tela: AppTest) -> None:
    """Um produto novo com o nome de outro, em maiúscula, não salva e avisa."""
    lista_antes = produtos.ler_produtos(produtos.PRODUTOS)
    escrever_produto_novo(tela, "ANEL", 30.0)

    tela.button(key="salvar_produto_novo").click().run()

    assert produtos.ler_produtos(produtos.PRODUTOS) == lista_antes
    assert any("Esse produto já existe: **anel**" in aviso for aviso in avisos(tela))


def test_produto_novo_sem_nome_nao_e_salvo(tela: AppTest) -> None:
    """Um produto novo sem nome não salva e pede o nome."""
    lista_antes = produtos.ler_produtos(produtos.PRODUTOS)
    escrever_produto_novo(tela, "  ", 30.0)

    tela.button(key="salvar_produto_novo").click().run()

    assert produtos.ler_produtos(produtos.PRODUTOS) == lista_antes
    assert any("Escreva o nome do produto" in aviso for aviso in avisos(tela))


def test_preco_do_produto_novo_nao_fica_abaixo_de_zero(tela: AppTest) -> None:
    """O campo do preço do produto novo não aceita valor abaixo de zero."""
    tela.button(key="abrir_📦 Produtos").click().run()
    tela.radio(key="o_que_fazer").set_value("➕ Novo produto").run()

    assert tela.number_input(key="preco_novo").min == 0


def test_apagar_pergunta_antes_e_nao_apaga_sozinho(tela: AppTest) -> None:
    """Tocar em apagar só abre a pergunta; o produto continua na lista."""
    abrir_produtos_e_escolher(tela, "anel")

    tela.button(key="apagar_produto").click().run()

    assert any(
        "Tem certeza que quer apagar **anel**" in texto.value for texto in tela.markdown
    )
    assert "anel" in produtos.ler_produtos(produtos.PRODUTOS)


def test_responder_nao_deixa_o_produto_na_lista(tela: AppTest) -> None:
    """Responder "Não" na pergunta deixa o produto na lista."""
    abrir_produtos_e_escolher(tela, "anel")
    tela.button(key="apagar_produto").click().run()

    tela.button(key="nao_apagar").click().run()

    assert "anel" in produtos.ler_produtos(produtos.PRODUTOS)


def test_salvar_sem_mudar_nada_avisa_que_nada_mudou(tela: AppTest) -> None:
    """Salvar o produto com o mesmo nome e o mesmo preço avisa e não diz salvo."""
    abrir_produtos_e_escolher(tela, "anel")

    tela.button(key="salvar_produto").click().run()

    assert any("Nada mudou" in aviso for aviso in avisos(tela))
    assert not any("Produto salvo" in aviso for aviso in avisos(tela))


def test_trocar_so_a_maiuscula_do_proprio_produto_salva(tela: AppTest) -> None:
    """Trocar "anel" por "Anel" corrige a grafia do mesmo produto."""
    abrir_produtos_e_escolher(tela, "anel")
    tela.text_input(key="nome_anel").input("Anel").run()

    tela.button(key="salvar_produto").click().run()

    assert "Anel" in produtos.ler_produtos(produtos.PRODUTOS)


PARA_CONFERIR = "abrir_❓ Para conferir"
VER_A_PRIMEIRA_DUVIDA = "ver_📅 Datas fora de agosto e setembro_0"


def test_para_conferir_explica_as_duvidas_da_planilha_antiga(tela: AppTest) -> None:
    """A parte Para conferir começa com a introdução azul sobre a planilha antiga."""
    tela.button(key=PARA_CONFERIR).click().run()

    assert "Na sua planilha antiga" in tela.info[0].value


def test_para_conferir_mostra_os_tres_grupos_em_ordem(tela: AppTest) -> None:
    """Os grupos aparecem do mais importante para o só aviso."""
    tela.button(key=PARA_CONFERIR).click().run()

    assert [titulo.value for titulo in tela.subheader] == [
        ":red[🔴 Confira primeiro]",
        ":orange[🟡 Confira quando puder]",
        ":gray[⚪ Só aviso]",
    ]


def test_ver_esta_venda_abre_a_tabela_so_com_ela(tela: AppTest) -> None:
    """O botão do cartão abre Procurar venda com uma venda só, sem a busca."""
    tela.button(key=PARA_CONFERIR).click().run()

    tela.button(key=VER_A_PRIMEIRA_DUVIDA).click().run()

    assert tela.title[1].value == "🔎 Procurar venda"
    assert any("Mostrando só a venda nº" in aviso for aviso in avisos(tela))
    assert len(tela.data_editor[0].value) == 1
    assert not tela.text_input


def test_procurar_outras_vendas_volta_para_a_busca(tela: AppTest) -> None:
    """Depois de ver uma venda do cartão, o botão volta à busca com todas."""
    tela.button(key=PARA_CONFERIR).click().run()
    tela.button(key=VER_A_PRIMEIRA_DUVIDA).click().run()

    tela.button(key="procurar_outras").click().run()

    assert tela.text_input(key="procura").value == ""


ABRIR_DEVOLUCAO = "abrir_↩️ Registrar devolução"
ABRIR_COMPRA = "abrir_🧾 Registrar compra de estoque"


def registrar_devolucao_de_anel(tela: AppTest) -> None:
    """Abre Registrar devolução, escolhe anel no Pix e salva."""
    tela.button(key=ABRIR_DEVOLUCAO).click().run()
    tela.radio(key="devolucao_produto").set_value("anel").run()
    tela.radio(key="devolucao_como_pagou").set_value("Pix").run()
    tela.button(key="devolucao_salvar").click().run()


def comprar_anel(tela: AppTest, total: float) -> None:
    """Abre a compra de estoque, escolhe anel com o total, no Pix, e salva."""
    tela.button(key=ABRIR_COMPRA).click().run()
    tela.radio(key="compra_produto").set_value("anel").run()
    tela.number_input(key="compra_valor_anel").set_value(total).run()
    tela.radio(key="compra_como_pagou").set_value("Pix").run()
    tela.button(key="compra_salvar").click().run()


def test_devolucao_salva_vai_para_o_arquivo(tela: AppTest) -> None:
    """A devolução registrada fica no arquivo com o tipo Devolução."""
    registrar_devolucao_de_anel(tela)

    assert vendas.ler_vendas(vendas.VENDAS)[-1]["Tipo"] == "Devolução"


def test_depois_de_salvar_a_devolucao_continua_na_mesma_parte(tela: AppTest) -> None:
    """Salvar a devolução não volta a tela para Registrar venda."""
    registrar_devolucao_de_anel(tela)

    assert tela.title[1].value == "↩️ Registrar devolução"


def test_devolucao_nao_pergunta_da_entrega(tela: AppTest) -> None:
    """A tela de devolução não tem o passo da loja ou entrega."""
    tela.button(key=ABRIR_DEVOLUCAO).click().run()

    assert all(campo.key != "entrega_ou_loja" for campo in tela.radio)


def test_valor_da_compra_comeca_em_zero(tela: AppTest) -> None:
    """Na compra, o campo do total não vem com o preço de venda."""
    tela.button(key=ABRIR_COMPRA).click().run()
    tela.radio(key="compra_produto").set_value("anel").run()

    assert tela.number_input(key="compra_valor_anel").value == 0


def test_compra_sem_o_total_pede_o_total(tela: AppTest) -> None:
    """Salvar a compra sem o total mostra que ele falta."""
    tela.button(key=ABRIR_COMPRA).click().run()
    tela.radio(key="compra_produto").set_value("anel").run()
    tela.radio(key="compra_como_pagou").set_value("Pix").run()

    tela.button(key="compra_salvar").click().run()

    assert any("o total pago" in aviso for aviso in avisos(tela))


def test_compra_salva_vai_para_o_arquivo(tela: AppTest) -> None:
    """A compra registrada fica no arquivo com o tipo e o total pago."""
    comprar_anel(tela, 200.0)

    salva = vendas.ler_vendas(vendas.VENDAS)[-1]
    assert (salva["Tipo"], salva["Valor"]) == ("Compra de estoque", "200,00")


def test_produto_novo_da_compra_nao_entra_na_lista(tela: AppTest) -> None:
    """Um produto escrito em "Outro" na compra não muda a lista de produtos."""
    lista_antes = produtos.ler_produtos(produtos.PRODUTOS)
    tela.button(key=ABRIR_COMPRA).click().run()
    tela.radio(key="compra_produto").set_value("✏️ Outro").run()
    tela.text_input(key="compra_outro_produto").input("fecho").run()
    tela.number_input(key="compra_valor_✏️ Outro").set_value(10.0).run()
    tela.radio(key="compra_como_pagou").set_value("Pix").run()

    tela.button(key="compra_salvar").click().run()

    assert produtos.ler_produtos(produtos.PRODUTOS) == lista_antes


def test_frete_nao_aparece_antes_de_escolher_a_entrega(tela: AppTest) -> None:
    """Sem escolher Entregou, não há campo de frete."""
    assert all(campo.key != "frete" for campo in tela.number_input)


def test_frete_aparece_em_zero_quando_entregou(tela: AppTest) -> None:
    """Ao escolher Entregou, o campo do frete aparece em zero."""
    tela.radio(key="entrega_ou_loja").set_value("Entrega").run()

    assert tela.number_input(key="frete").value == 0


def test_quanto_vendi_mostra_o_frete_do_mes(tela: AppTest) -> None:
    """No mês com frete, a tela mostra o valor do frete."""
    tela.button(key="abrir_💰 Quanto vendi").click().run()

    tela.radio(key="periodo").set_value("Agosto 2026").run()

    assert any("**Frete (1):** R$ 12,00" in texto.value for texto in tela.markdown)


def test_quanto_vendi_mostra_a_devolucao_do_mes(tela: AppTest) -> None:
    """No mês com devolução, a tela mostra quantas foram e o valor."""
    tela.button(key="abrir_💰 Quanto vendi").click().run()

    tela.radio(key="periodo").set_value("Setembro 2026").run()

    assert any(
        "**Devoluções (1):** − R$ 40,00" in texto.value for texto in tela.markdown
    )


def test_compra_sem_quantidade_fica_com_a_coluna_vazia(tela: AppTest) -> None:
    """A quantidade deixada em zero não é gravada."""
    comprar_anel(tela, 200.0)

    assert vendas.ler_vendas(vendas.VENDAS)[-1]["Quantidade"] == ""


def test_depois_de_salvar_os_campos_sao_novos(tela: AppTest) -> None:
    """Depois de salvar, nenhum campo de escolha é o mesmo de antes na tela."""
    escolher_anel_no_pix_na_loja(tela)
    antes = {campo.id for campo in tela.radio}

    tela.button(key=BOTAO_DE_SALVAR).click().run()

    assert antes.isdisjoint(campo.id for campo in tela.radio)


def test_trocar_o_produto_da_compra_zera_a_quantidade(tela: AppTest) -> None:
    """A quantidade escrita para um produto não passa para outro."""
    tela.button(key=ABRIR_COMPRA).click().run()
    tela.radio(key="compra_produto").set_value("anel").run()
    tela.number_input[0].set_value(20).run()

    tela.radio(key="compra_produto").set_value("colar").run()

    assert tela.number_input[0].value == 0


def test_devolucao_sem_valor_nao_e_salva(tela: AppTest) -> None:
    """Uma devolução de zero reais não vai para o arquivo."""
    quantas_antes = len(vendas.ler_vendas(vendas.VENDAS))
    tela.button(key=ABRIR_DEVOLUCAO).click().run()
    tela.radio(key="devolucao_produto").set_value("anel").run()
    tela.number_input(key="devolucao_valor_anel").set_value(0.0).run()
    tela.radio(key="devolucao_como_pagou").set_value("Pix").run()

    tela.button(key="devolucao_salvar").click().run()

    assert len(vendas.ler_vendas(vendas.VENDAS)) == quantas_antes


def test_resumo_da_devolucao_comeca_pela_devolucao(tela: AppTest) -> None:
    """O resumo diz "devolução de" antes do produto."""
    tela.button(key=ABRIR_DEVOLUCAO).click().run()
    tela.radio(key="devolucao_produto").set_value("pulseira").run()
    tela.radio(key="devolucao_como_pagou").set_value("Pix").run()

    assert any("devolução de **pulseira**" in aviso for aviso in avisos(tela))


def test_quanto_vendi_avisa_da_devolucao_sem_valor(tela: AppTest) -> None:
    """A devolução sem valor é avisada, porque não é descontada."""
    todas = vendas.ler_vendas(vendas.VENDAS)
    sem_valor = [
        venda | {"Valor": ""} if venda["Tipo"] == "Devolução" else venda
        for venda in todas
    ]
    vendas.gravar_arquivo_das_vendas(sem_valor, vendas.VENDAS)
    tela.button(key="abrir_💰 Quanto vendi").click().run()

    tela.radio(key="periodo").set_value("Setembro 2026").run()

    assert any("devolução(ões) sem valor" in aviso for aviso in avisos(tela))
