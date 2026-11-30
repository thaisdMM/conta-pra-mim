from dataclasses import replace
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import pytest

from desafio.planilha import COLUNAS_DAS_VENDAS, ORIGINAL
from desafio.vendas import (
    VENDAS,
    EscolhasDaVenda,
    Total,
    Venda,
    achar_posicoes,
    contar_sem_data,
    corrigir_vendas,
    criar_arquivo_das_vendas,
    datas_para_conferir,
    dia_no_brasil,
    gravar_arquivo_das_vendas,
    gravar_venda_nova,
    ler_vendas,
    meses_com_vendas,
    montar_venda_nova,
    precos_sugeridos,
    salvar_correcoes,
    total_vendido,
    vendas_antigas,
)

ANEL_NO_PIX = EscolhasDaVenda(
    dia=date(2026, 11, 28),
    produto="anel",
    pra_quem="Helena",
    valor=Decimal(25),
    como_pagou="Pix",
)
AGOSTO = (date(2026, 8, 1), date(2026, 8, 31))


def venda(**colunas: str) -> Venda:
    """Monta uma venda com todas as colunas vazias, menos as dadas."""
    vazia = dict.fromkeys(COLUNAS_DAS_VENDAS, "")
    vazia.update({"Tipo": "Venda", "Data duvidosa": "não"})
    return vazia | {
        coluna.replace("_", " "): valor for coluna, valor in colunas.items()
    }


def test_venda_nova_tem_a_data_o_valor_e_a_linha_nova() -> None:
    """A venda nova tem a data do dia, o valor com vírgula, o tipo Venda e a linha "nova"."""
    montada = montar_venda_nova(ANEL_NO_PIX)

    assert (
        montada["Data"],
        montada["Data duvidosa"],
        montada["Tipo"],
        montada["Valor"],
        montada["Linha original"],
    ) == ("28/11/2026", "não", "Venda", "25,00", "nova")


def test_venda_nova_fora_do_cartao_diz_nao_foi_no_cartao() -> None:
    """No Pix, a bandeira e as vezes ficam "não foi no cartão"."""
    montada = montar_venda_nova(ANEL_NO_PIX)

    assert (montada["Bandeira do cartão"], montada["Vezes"]) == (
        "não foi no cartão",
        "não foi no cartão",
    )


@pytest.mark.parametrize(
    ("como_pagou", "bandeira", "vezes", "esperado"),
    [
        ("Cartão de crédito", "Visa", "3", ("Visa", "3")),
        ("Cartão de crédito", "", "2", ("bandeira não informada", "2")),
        ("Cartão de débito", "Master", "", ("Master", "1")),
    ],
)
def test_venda_nova_no_cartao_organiza_bandeira_e_vezes(
    como_pagou: str, bandeira: str, vezes: str, esperado: tuple[str, str]
) -> None:
    """No cartão, a bandeira vazia fica "não informada"; o débito é 1 vez."""
    montada = montar_venda_nova(
        replace(
            ANEL_NO_PIX, como_pagou=como_pagou, bandeira_do_cartao=bandeira, vezes=vezes
        )
    )

    assert (montada["Bandeira do cartão"], montada["Vezes"]) == esperado


@pytest.mark.parametrize(
    ("entrega", "como_entregou", "como_foi_a_outra", "rastreio", "esperado"),
    [
        ("Loja", "", "", "", ("não se aplica", "não se aplica")),
        ("Entrega", "Correios", "", "AA1BR", ("Correios", "AA1BR")),
        ("Entrega", "Sedex", "", "", ("Sedex", "não informado")),
        ("Entrega", "Motoboy", "", "", ("Motoboy", "não se aplica")),
        (
            "Entrega",
            "Outra",
            "a filha levou",
            "",
            ("Outra: a filha levou", "não se aplica"),
        ),
    ],
)
def test_venda_nova_organiza_como_entregou_e_rastreio(
    entrega: str,
    como_entregou: str,
    como_foi_a_outra: str,
    rastreio: str,
    esperado: tuple[str, str],
) -> None:
    """O rastreio só existe em Correios e Sedex; em Outra fica o que ela escreveu."""
    montada = montar_venda_nova(
        replace(
            ANEL_NO_PIX,
            entrega_ou_loja=entrega,
            como_entregou=como_entregou,
            como_foi_a_outra=como_foi_a_outra,
            rastreio=rastreio,
        )
    )

    assert (montada["Como entregou"], montada["Rastreio"]) == esperado


def test_ler_vendas_sem_arquivo_devolve_vazio(tmp_path: Path) -> None:
    """Sem o arquivo, não há vendas."""
    assert ler_vendas(tmp_path / "vendas.xlsx") == []


def test_gravar_venda_nova_acrescenta_sem_apagar_as_anteriores(tmp_path: Path) -> None:
    """Cada venda gravada fica no arquivo depois das que já estavam lá."""
    caminho = tmp_path / "vendas.xlsx"
    primeira = montar_venda_nova(ANEL_NO_PIX)
    segunda = montar_venda_nova(replace(ANEL_NO_PIX, produto="tiara"))

    gravar_venda_nova(primeira, caminho)
    gravar_venda_nova(segunda, caminho)

    assert ler_vendas(caminho) == [
        primeira | {"Número": "1"},
        segunda | {"Número": "2"},
    ]


def test_venda_nova_recebe_o_numero_depois_do_maior(tmp_path: Path) -> None:
    """Depois de uma venda apagada, a nova não repete o número de outra."""
    caminho = tmp_path / "vendas.xlsx"
    gravar_arquivo_das_vendas([venda(Número="1"), venda(Número="5")], caminho)

    gravar_venda_nova(montar_venda_nova(ANEL_NO_PIX), caminho)

    assert ler_vendas(caminho)[-1]["Número"] == "6"


def test_gravar_arquivo_nao_deixa_o_arquivo_temporario(tmp_path: Path) -> None:
    """Depois de gravar, na pasta só fica o arquivo das vendas."""
    caminho = tmp_path / "vendas.xlsx"

    gravar_arquivo_das_vendas([venda(Número="1")], caminho)

    assert [arquivo.name for arquivo in tmp_path.iterdir()] == ["vendas.xlsx"]


def test_gravar_arquivo_aceita_venda_sem_alguma_coluna(tmp_path: Path) -> None:
    """Uma venda sem alguma coluna é gravada com essa coluna vazia."""
    caminho = tmp_path / "vendas.xlsx"

    gravar_arquivo_das_vendas([{"Número": "1", "Produto": "anel"}], caminho)

    assert ler_vendas(caminho)[0]["Data"] == ""


def test_ler_vendas_numera_o_arquivo_sem_numero(tmp_path: Path) -> None:
    """Um arquivo antigo, sem a coluna Número, é lido com as vendas numeradas."""
    caminho = tmp_path / "vendas.xlsx"
    gravar_arquivo_das_vendas([venda(), venda()], caminho)

    assert [lida["Número"] for lida in ler_vendas(caminho)] == ["1", "2"]


def test_criar_arquivo_junta_as_antigas_e_as_novas(tmp_path: Path) -> None:
    """O arquivo único nasce com as vendas antigas e depois as novas, numeradas."""
    caminho = tmp_path / "vendas.xlsx"
    vendas_novas = tmp_path / "vendas_novas.xlsx"
    nova = montar_venda_nova(replace(ANEL_NO_PIX, produto="cinto"))
    gravar_venda_nova(nova, vendas_novas)

    criar_arquivo_das_vendas(caminho, ORIGINAL, vendas_novas)

    antigas = vendas_antigas(ORIGINAL)
    assert ler_vendas(caminho) == [
        *(
            antiga | {"Número": str(numero)}
            for numero, antiga in enumerate(antigas, start=1)
        ),
        nova | {"Número": str(len(antigas) + 1)},
    ]


def test_criar_arquivo_nao_mexe_no_arquivo_que_ja_existe(tmp_path: Path) -> None:
    """Se o arquivo único já existe, ele fica como está."""
    caminho = tmp_path / "vendas.xlsx"
    corrigida = venda(Número="1", Produto="anel")
    gravar_arquivo_das_vendas([corrigida], caminho)

    criar_arquivo_das_vendas(caminho, ORIGINAL, tmp_path / "vendas_novas.xlsx")

    assert ler_vendas(caminho) == [corrigida]


def test_achar_posicoes_acha_parte_do_codigo_em_qualquer_coluna() -> None:
    """ "AA123" acha a venda com o rastreio AA123456789BR."""
    vendas = [venda(Produto="anel"), venda(Rastreio="AA123456789BR")]

    assert achar_posicoes(vendas, "aa123") == [1]


def test_achar_posicoes_ignora_acento() -> None:
    """ "lenco" acha a venda de lenço."""
    assert achar_posicoes([venda(Produto="lenço")], "lenco") == [0]


def test_achar_posicoes_mostra_so_o_tipo_escolhido() -> None:
    """Com o tipo Devolução, a busca mostra só as devoluções."""
    vendas = [venda(Produto="anel"), venda(Produto="anel", Tipo="Devolução")]

    assert achar_posicoes(vendas, "", "Devolução") == [1]


def test_corrigir_vendas_muda_a_venda_pelo_numero() -> None:
    """A correção na linha da tabela vai para a venda com o mesmo número."""
    vendas = [venda(Número="1"), venda(Número="2", Valor="30,00")]

    corrigidas = corrigir_vendas(vendas, ["2"], {0: {"Valor": "35,00"}}, [])

    assert corrigidas == [vendas[0], vendas[1] | {"Valor": "35,00"}]


def test_corrigir_vendas_tira_a_venda_apagada() -> None:
    """A linha apagada na tabela sai da lista completa, e as outras ficam."""
    vendas = [venda(Número="1"), venda(Número="2")]

    assert corrigir_vendas(vendas, ["1", "2"], {}, [0]) == [vendas[1]]


def test_corrigir_vendas_acha_a_venda_mesmo_com_outra_apagada_antes() -> None:
    """Se outra venda saiu do arquivo antes de salvar, a correção não muda de venda."""
    vendas_na_hora_de_salvar = [venda(Número="2"), venda(Número="3")]

    corrigidas = corrigir_vendas(
        vendas_na_hora_de_salvar, ["1", "2", "3"], {2: {"Produto": "tiara"}}, []
    )

    assert [corrigida["Produto"] for corrigida in corrigidas] == ["", "tiara"]


def test_corrigir_a_data_tira_a_duvida() -> None:
    """Quando ela corrige a data para uma data válida, a data deixa de ser duvidosa."""
    duvidosa = venda(Número="1", Data="10/08/2026", Data_duvidosa="sim")

    corrigidas = corrigir_vendas([duvidosa], ["1"], {0: {"Data": "11/08/2026"}}, [])

    assert (corrigidas[0]["Data"], corrigidas[0]["Data duvidosa"]) == (
        "11/08/2026",
        "não",
    )


@pytest.mark.parametrize("data", ["", "11/8"])
def test_corrigir_para_data_invalida_mantem_a_duvida(data: str) -> None:
    """Uma data vazia ou fora do formato DD/MM/AAAA continua duvidosa."""
    duvidosa = venda(Número="1", Data="10/08/2026", Data_duvidosa="sim")

    corrigidas = corrigir_vendas([duvidosa], ["1"], {0: {"Data": data}}, [])

    assert corrigidas[0]["Data duvidosa"] == "sim"


def test_corrigir_vendas_deixa_vazia_a_celula_apagada() -> None:
    """Quando ela apaga o texto de uma célula, a coluna fica vazia."""
    corrigidas = corrigir_vendas(
        [venda(Número="1", Rastreio="AA1")], ["1"], {0: {"Rastreio": None}}, []
    )

    assert corrigidas[0]["Rastreio"] == ""


def test_salvar_correcoes_grava_no_arquivo(tmp_path: Path) -> None:
    """As correções salvas ficam no arquivo das vendas."""
    caminho = tmp_path / "vendas.xlsx"
    gravar_arquivo_das_vendas([venda(Número="1", Produto="anel")], caminho)

    salvar_correcoes(caminho, ["1"], {0: {"Produto": "tiara"}}, [])

    assert ler_vendas(caminho)[0]["Produto"] == "tiara"


def test_precos_sugeridos_usa_o_valor_mais_comum_em_ordem_alfabetica() -> None:
    """O preço é o valor mais comum do produto, e os produtos vêm em ordem."""
    vendas = [
        venda(Produto="tiara", Valor="30,00"),
        venda(Produto="anel", Valor="25,00"),
        venda(Produto="anel", Valor="25,00"),
        venda(Produto="anel", Valor="50,00"),
    ]

    assert precos_sugeridos(vendas) == {"anel": Decimal(25), "tiara": Decimal(30)}


def test_total_vendido_soma_so_as_vendas_do_periodo() -> None:
    """Fica fora a compra de estoque, a venda de outro mês e a sem valor."""
    vendas = [
        venda(Data="10/08/2026", Valor="35,00", Data_duvidosa="sim"),
        venda(Data="11/08/2026", Valor="20,00"),
        venda(Data="12/08/2026", Valor=""),
        venda(Data="12/08/2026", Valor="-40,00", Tipo="Compra de estoque"),
        venda(Data="02/09/2026", Valor="99,00"),
    ]

    assert total_vendido(vendas, *AGOSTO) == Total(
        valor=Decimal(55), quantidade=3, com_data_duvidosa=1, sem_valor=1
    )


def test_meses_com_vendas_lista_do_mais_antigo_para_o_mais_novo() -> None:
    """Os meses vêm sem repetir, em ordem, e a data vazia fica de fora."""
    vendas = [
        venda(Data="02/09/2026"),
        venda(Data="10/08/2026"),
        venda(Data="11/08/2026"),
        venda(Data=""),
    ]

    assert meses_com_vendas(vendas) == [(2026, 8), (2026, 9)]


def test_contar_sem_data_conta_so_as_vendas_sem_data() -> None:
    """A venda sem data conta; a com data e a compra de estoque sem data, não."""
    vendas = [
        venda(Data=""),
        venda(Data="10/08/2026"),
        venda(Data="", Tipo="Compra de estoque"),
    ]

    assert contar_sem_data(vendas) == 1


def test_vendas_antigas_acham_o_rastreio_da_planilha_real() -> None:
    """Na planilha real da Maria, "AA123" acha a venda com AA123456789BR."""
    antigas = vendas_antigas(ORIGINAL)

    posicoes = achar_posicoes(antigas, "AA123")

    assert [antigas[posicao]["Rastreio"] for posicao in posicoes] == ["AA123456789BR"]


def test_total_de_agosto_bate_com_a_planilha_real() -> None:
    """Na planilha real da Maria, agosto soma R$ 1.273,00 em 30 vendas."""
    total = total_vendido(vendas_antigas(ORIGINAL), *AGOSTO)

    assert (total.valor, total.quantidade) == (Decimal("1273.00"), 30)


def test_de_madrugada_em_londres_ainda_e_ontem_no_brasil() -> None:
    """À 1h da manhã no horário de Londres, no Brasil ainda é o dia anterior."""
    madrugada_em_londres = datetime(2026, 11, 30, 1, 0, tzinfo=UTC)

    assert dia_no_brasil(madrugada_em_londres) == date(2026, 11, 29)


@pytest.mark.parametrize("data", ["", "31/8", "30/11/2026"])
def test_datas_para_conferir_acha_a_data_errada(data: str) -> None:
    """A data corrigida vazia, fora do formato ou depois de hoje vai para conferir."""
    corrigidas = {0: {"Data": data}}

    assert datas_para_conferir(["7"], corrigidas, date(2026, 11, 29)) == ["7"]


def test_datas_para_conferir_aceita_a_data_de_hoje() -> None:
    """A data corrigida para o dia de hoje pode ser salva."""
    corrigidas = {0: {"Data": "29/11/2026"}}

    assert datas_para_conferir(["7"], corrigidas, date(2026, 11, 29)) == []


def test_datas_para_conferir_ignora_a_linha_sem_data_mudada() -> None:
    """Uma correção que não mexe na data não vai para conferir."""
    corrigidas = {0: {"Produto": "tiara"}}

    assert datas_para_conferir(["7"], corrigidas, date(2026, 11, 29)) == []


def test_arquivo_das_vendas_fica_na_pasta_dados_do_projeto() -> None:
    """O arquivo das vendas é achado pela pasta do projeto, de onde for aberto."""
    projeto = Path(__file__).resolve().parents[1]

    assert VENDAS == projeto / "dados" / "vendas.xlsx"


def test_devolucao_nova_tem_o_valor_negativo() -> None:
    """O valor escrito na devolução é gravado com o sinal de menos."""
    escolhas = replace(ANEL_NO_PIX, tipo="Devolução")

    assert montar_venda_nova(escolhas)["Valor"] == "-25,00"


@pytest.mark.parametrize("tipo", ["Devolução", "Compra de estoque"])
def test_devolucao_e_compra_ficam_sem_entrega(tipo: str) -> None:
    """Fora da venda, as três colunas da entrega ficam "não se aplica"."""
    montada = montar_venda_nova(replace(ANEL_NO_PIX, tipo=tipo))

    assert (
        montada["Entrega ou loja"],
        montada["Como entregou"],
        montada["Rastreio"],
    ) == ("não se aplica", "não se aplica", "não se aplica")


def test_compra_nova_grava_a_quantidade() -> None:
    """A quantidade da compra vai para a coluna Quantidade."""
    escolhas = replace(ANEL_NO_PIX, tipo="Compra de estoque", quantidade=20)

    assert montar_venda_nova(escolhas)["Quantidade"] == "20"


@pytest.mark.parametrize(
    ("entrega_ou_loja", "frete"), [("Entrega", "12,00"), ("Loja", "")]
)
def test_frete_so_fica_na_venda_entregue(entrega_ou_loja: str, frete: str) -> None:
    """O frete é gravado na venda entregue e descartado na venda na loja."""
    escolhas = replace(ANEL_NO_PIX, entrega_ou_loja=entrega_ou_loja, frete=Decimal(12))

    assert montar_venda_nova(escolhas)["Frete"] == frete


VENDA_E_DEVOLUCAO = [
    venda(Data="10/08/2026", Valor="100,00"),
    venda(Data="11/08/2026", Valor="-40,00", Tipo="Devolução"),
]
VENDA_COM_FRETE = [venda(Data="10/08/2026", Valor="35,00", Frete="12,00")]


def test_devolucao_nao_muda_o_total_vendido() -> None:
    """O total vendido continua sendo só o das vendas."""
    assert total_vendido(VENDA_E_DEVOLUCAO, *AGOSTO).valor == Decimal(100)


def test_total_conta_as_devolucoes() -> None:
    """O total diz quantas devoluções há no período."""
    assert total_vendido(VENDA_E_DEVOLUCAO, *AGOSTO).devolucoes == 1


def test_total_soma_o_devolvido_sem_sinal() -> None:
    """O valor devolvido é somado sem o sinal de menos."""
    assert total_vendido(VENDA_E_DEVOLUCAO, *AGOSTO).devolvido == Decimal(40)


def test_total_desconta_a_devolucao_do_que_ficou() -> None:
    """O que ficou é o total vendido menos o devolvido."""
    assert total_vendido(VENDA_E_DEVOLUCAO, *AGOSTO).ficou == Decimal(60)


@pytest.mark.parametrize("valor", ["", "40.00"])
def test_total_conta_a_devolucao_sem_valor(valor: str) -> None:
    """A devolução com valor vazio ou ilegível é contada como sem valor."""
    vendas = [venda(Data="11/08/2026", Valor=valor, Tipo="Devolução")]

    assert total_vendido(vendas, *AGOSTO).devolucoes_sem_valor == 1


def test_frete_nao_entra_no_total_vendido() -> None:
    """O total vendido é sem o frete."""
    assert total_vendido(VENDA_COM_FRETE, *AGOSTO).valor == Decimal(35)


def test_total_conta_as_vendas_com_frete() -> None:
    """O total diz quantas vendas do período têm frete."""
    assert total_vendido(VENDA_COM_FRETE, *AGOSTO).com_frete == 1


def test_total_soma_o_frete_a_parte() -> None:
    """O frete do período é somado num campo próprio."""
    assert total_vendido(VENDA_COM_FRETE, *AGOSTO).frete == Decimal(12)


def test_mes_so_com_devolucao_aparece_nos_meses() -> None:
    """Um mês sem venda, só com devolução, entra na lista de meses."""
    vendas = [venda(Data="10/10/2026", Tipo="Devolução")]

    assert meses_com_vendas(vendas) == [(2026, 10)]
