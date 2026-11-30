from desafio.ficha import Aviso, DataOrganizada, Ficha, LinhaOriginal, Volta
from desafio.organizar import montar_ficha
from desafio.relatorio import (
    ANO_DEDUZIDO,
    DATAS_PELAS_ANOTACOES_EM_VOLTA,
    DIA_E_MES_TROCAVEIS,
    DIA_FORA_DA_ORDEM,
    ENTREGA,
    SITUACOES,
    SO_SEPARADOS,
    ItemParaConferir,
    descrever_venda,
    montar_leia_primeiro,
    montar_para_conferir,
)

DATA_ESCRITA = DataOrganizada(
    valor="04/08/2026", aviso=Aviso(tipo="escrito", motivo="Escrita.")
)
DATA_SEM_ANO = DataOrganizada(
    valor="28/08/2026",
    aviso=Aviso(tipo="deduzido", motivo="A data 28/08 estava sem ano."),
    ano_deduzido=True,
)
DATA_VAZIA_DEDUZIDA = DataOrganizada(
    valor="11/08/2026",
    aviso=Aviso(tipo="deduzido", motivo="Estava sem data. Ficou 11/08/2026."),
)
BOLSA_NA_LOJA = {
    "data": "28/08",
    "oq vendeu": "bolsa pequena",
    "pra quem": "Helena",
    "valor": "120",
    "como pagou": "pix",
    "entrega ou loja": "loja",
}
VENDA_DA_BOLSA = "bolsa pequena para Helena, R$ 120,00, Pix"
NO_PIX = "No extrato do Pix da conta."


def ficha(
    linha: int,
    colunas: dict[str, str] = BOLSA_NA_LOJA,
    data: DataOrganizada = DATA_ESCRITA,
) -> Ficha:
    """Monta a ficha de uma linha com as colunas e a data dadas."""
    return montar_ficha(LinhaOriginal(linha, colunas), data)


def test_descrever_venda_junta_produto_cliente_valor_e_pagamento() -> None:
    """A venda é descrita pelo produto, para quem, o valor e a forma de pagamento."""
    assert descrever_venda(ficha(14)) == VENDA_DA_BOLSA


def test_descrever_venda_deixa_de_fora_o_que_esta_vazio() -> None:
    """Sem pra quem e sem valor, a descrição fica só com o resto."""
    colunas = {"oq vendeu": "presilha", "como pagou": "dinheiro"}

    assert descrever_venda(ficha(55, colunas)) == "presilha, Dinheiro"


def test_linha_escrita_nao_vai_para_conferir() -> None:
    """Uma linha com tudo escrito não gera nenhum item."""
    partes = montar_para_conferir([ficha(5)])

    assert all(not itens for itens in partes.values())


def test_ano_deduzido_vai_para_a_lista_do_ano() -> None:
    """A data sem ano vira um item curto na lista "Ano que eu coloquei: 2026"."""
    partes = montar_para_conferir([ficha(38, data=DATA_SEM_ANO)])

    assert partes[ANO_DEDUZIDO] == [
        ItemParaConferir(38, VENDA_DA_BOLSA, '"28/08" ficou 28/08/2026', NO_PIX)
    ]


def test_dia_e_mes_trocaveis_vai_para_a_lista_da_troca() -> None:
    """A data que podia ser dia/mês ou mês/dia mostra também a outra leitura."""
    data = DataOrganizada(
        valor="06/08/2026",
        aviso=Aviso(tipo="deduzido", motivo="Pode ser 08/06 ou 06/08."),
        dia_e_mes_trocaveis=True,
    )

    itens = montar_para_conferir([ficha(6, {"data": "8/6/26"}, data)])

    assert [item.o_que_ficou for item in itens[DIA_E_MES_TROCAVEIS]] == [
        '"8/6/26" ficou 06/08/2026, e não 08/06/2026'
    ]


def test_data_fora_da_ordem_mostra_o_que_ela_escreveu() -> None:
    """Na situação da volta, a data lida aparece só como escrita e como ficou."""
    data = DataOrganizada(
        valor="28/08/2026",
        aviso=DATA_SEM_ANO.aviso,
        volta=Volta.DIA_FORA_DA_ORDEM,
        ano_deduzido=True,
    )

    itens = montar_para_conferir([ficha(12, data=data)])[DIA_FORA_DA_ORDEM]

    assert [item.o_que_ficou for item in itens] == ['"28/08" ficou 28/08/2026']


def test_data_deduzida_pelas_anotacoes_em_volta_leva_o_motivo() -> None:
    """A data vazia deduzida pelas anotações em volta leva o motivo inteiro."""
    partes = montar_para_conferir([ficha(14, data=DATA_VAZIA_DEDUZIDA)])

    assert [item.o_que_ficou for item in partes[DATAS_PELAS_ANOTACOES_EM_VOLTA]] == [
        "Estava sem data. Ficou 11/08/2026."
    ]


def test_mesmo_aviso_em_tres_colunas_vira_um_item() -> None:
    """A entrega vazia a confirmar nas três colunas vira um item só."""
    colunas = {"oq vendeu": "anel", "valor": "25", "como pagou": "dinheiro"}

    assert len(montar_para_conferir([ficha(7, colunas)])[ENTREGA]) == 1


def test_campo_separado_vai_para_o_que_eu_so_separei() -> None:
    """O "credito 3x visa" vai para "O que eu só separei", sem onde conferir."""
    colunas = {**BOLSA_NA_LOJA, "como pagou": "credito 3x visa"}

    itens = montar_para_conferir([ficha(21, colunas)])[SO_SEPARADOS]

    assert [item.onde_conferir for item in itens] == [""]


def test_situacoes_ficam_na_ordem_do_relatorio() -> None:
    """As situações saem das datas mais graves até o que só foi separado."""
    assert list(montar_para_conferir([])) == list(SITUACOES)


def test_leia_primeiro_soma_so_as_vendas() -> None:
    """O total conta só as vendas, sem a devolução."""
    devolucao = {**BOLSA_NA_LOJA, "valor": "-40", "obs": "devolveu"}

    texto = montar_leia_primeiro([ficha(14), ficha(52, devolucao)])

    assert "Vendas: 1, somando R$ 120,00, sem o frete." in texto


def test_leia_primeiro_mostra_a_devolucao_a_parte() -> None:
    """A devolução aparece fora das vendas, com a linha e o tipo."""
    devolucao = {**BOLSA_NA_LOJA, "valor": "-40", "obs": "devolveu"}

    texto = montar_leia_primeiro([ficha(14), ficha(52, devolucao)])

    assert "- Linha 52: Devolução, bolsa pequena para Helena, R$ -40,00, Pix." in texto


def test_leia_primeiro_lista_as_linhas_vazias() -> None:
    """A linha que falta entre duas anotações aparece como vazia."""
    texto = montar_leia_primeiro([ficha(40), ficha(42)])

    assert "Linhas vazias, deixadas de fora: 41." in texto


def test_leia_primeiro_pergunta_se_o_ano_e_os_meses_sao_esses() -> None:
    """A aba Leia primeiro pergunta antes de falar das datas confusas."""
    texto = montar_leia_primeiro([ficha(14)])

    assert "Antes, confira: é isso mesmo?" in texto
