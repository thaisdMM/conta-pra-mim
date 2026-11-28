from datetime import date

import pytest

from desafio.datas import (
    ANO_DA_PLANILHA,
    achar_dia_fora_da_ordem,
    achar_fora_da_ordem,
    achar_mes_diferente_das_datas_em_volta,
    achar_mes_fora_do_periodo,
    ler_data,
    organizar_datas,
)
from desafio.ficha import Volta


def datas_do_ano_da_planilha(
    dias_e_meses: dict[int, tuple[int, int]],
) -> dict[int, date]:
    """Monta datas do ano da planilha pelo número da linha, a partir de (dia, mês)."""
    return {
        linha: date(ANO_DA_PLANILHA, mes, dia)
        for linha, (dia, mes) in dias_e_meses.items()
    }


def test_data_com_uma_leitura_so_fica_escrita() -> None:
    """Uma data como 2026-08-06 só muda de formato e fica escrita."""
    lida = ler_data("2026-08-06")

    assert lida is not None
    assert (lida.data, lida.aviso.tipo) == (date(2026, 8, 6), "escrito")


def test_data_com_ano_e_leitura_unica_fica_escrita() -> None:
    """Uma data como 8/16/26, que só existe como mês/dia, fica escrita."""
    lida = ler_data("8/16/26")

    assert lida is not None
    assert (lida.data, lida.aviso.tipo) == (date(2026, 8, 16), "escrito")


def test_data_sem_ano_recebe_o_ano_da_planilha() -> None:
    """Uma data como 28/08 vira 28/08/2026, deduzida."""
    lida = ler_data("28/08")

    assert lida is not None
    assert (lida.data, lida.aviso.tipo) == (date(2026, 8, 28), "deduzido")


def test_duas_leituras_ficam_com_a_de_setembro() -> None:
    """Uma data como 9/5/26 vira 05/09/2026, a leitura em setembro."""
    lida = ler_data("9/5/26")

    assert lida is not None
    assert (lida.data, lida.aviso.tipo) == (date(2026, 9, 5), "deduzido")


def test_duas_leituras_ficam_com_a_de_agosto_lida_como_mes_dia() -> None:
    """Uma data como 8/6/26 vira 06/08/2026, a leitura em agosto, deduzida."""
    lida = ler_data("8/6/26")

    assert lida is not None
    assert (lida.data, lida.aviso.tipo) == (date(2026, 8, 6), "deduzido")


def test_duas_leituras_ficam_com_a_de_agosto_quando_a_outra_e_outubro() -> None:
    """Uma data como 8/10/26 vira 10/08/2026, não 08/10/2026, deduzida."""
    lida = ler_data("8/10/26")

    assert lida is not None
    assert (lida.data, lida.aviso.tipo) == (date(2026, 8, 10), "deduzido")


def test_data_brasileira_com_duas_leituras_fica_deduzida() -> None:
    """Uma data como 04/08/2026, que também seria 08/04, fica deduzida."""
    lida = ler_data("04/08/2026")

    assert lida is not None
    assert (lida.data, lida.aviso.tipo) == (date(2026, 8, 4), "deduzido")


def test_marco_sem_ano_e_lido_como_dia_mes() -> None:
    """Uma data como 12/3 vira 12/03/2026, lida como dia/mês."""
    lida = ler_data("12/3")

    assert lida is not None
    assert (lida.data, lida.aviso.tipo) == (date(2026, 3, 12), "deduzido")


def test_marco_por_extenso_e_lido() -> None:
    """A data "12 de marco" vira 12/03/2026, deduzida."""
    lida = ler_data("12 de marco")

    assert lida is not None
    assert (lida.data, lida.aviso.tipo) == (date(2026, 3, 12), "deduzido")


def test_palavra_sem_data_nao_e_lida() -> None:
    """Um texto como "ontem" não é lido como data."""
    assert ler_data("ontem") is None


def test_data_que_nao_existe_nao_e_lida() -> None:
    """Uma data como 31/02/2026 não é lida."""
    assert ler_data("31/02/2026") is None


def test_primeira_volta_acha_o_mes_fora_do_periodo() -> None:
    """Uma data de março entre datas de agosto é achada na primeira volta."""
    datas = datas_do_ano_da_planilha({2: (10, 8), 3: (12, 3), 4: (11, 8)})

    assert achar_mes_fora_do_periodo(datas) == [3]


def test_segunda_volta_acha_o_trecho_de_outro_mes() -> None:
    """Duas datas de setembro entre datas de agosto são achadas juntas."""
    datas = datas_do_ano_da_planilha({2: (10, 8), 3: (5, 9), 4: (5, 9), 5: (11, 8)})

    assert achar_mes_diferente_das_datas_em_volta(datas) == [3, 4]


def test_segunda_volta_nao_acha_a_virada_do_mes() -> None:
    """A passagem normal de agosto para setembro não é achada."""
    datas = datas_do_ano_da_planilha({2: (30, 8), 3: (31, 8), 4: (2, 9), 5: (3, 9)})

    assert achar_mes_diferente_das_datas_em_volta(datas) == []


def test_data_certa_entre_duas_erradas_nao_e_achada() -> None:
    """Uma data de agosto entre duas de setembro, no meio de agosto, fica certa."""
    datas = datas_do_ano_da_planilha(
        {2: (17, 8), 3: (18, 8), 4: (14, 9), 5: (20, 8), 6: (15, 9), 7: (21, 8)}
    )

    assert achar_mes_diferente_das_datas_em_volta(datas) == [4, 6]


def test_terceira_volta_acha_o_dia_fora_da_ordem() -> None:
    """Uma data de 28/08 entre 10/08 e 11/08 é achada na terceira volta."""
    datas = datas_do_ano_da_planilha({2: (10, 8), 3: (28, 8), 4: (11, 8), 5: (12, 8)})

    assert achar_dia_fora_da_ordem(datas) == [3]


def test_terceira_volta_nao_acha_a_data_logo_abaixo_de_uma_achada() -> None:
    """A data logo abaixo de um dia fora da ordem não é achada junto."""
    datas = datas_do_ano_da_planilha({2: (3, 9), 3: (16, 9), 4: (4, 9), 5: (5, 9)})

    assert achar_dia_fora_da_ordem(datas) == [3]


def test_voltas_vao_da_mais_grave_para_a_menos_grave() -> None:
    """Cada linha achada recebe a volta em que foi achada."""
    datas = datas_do_ano_da_planilha(
        {
            2: (10, 8),
            3: (12, 3),
            4: (11, 8),
            5: (5, 9),
            6: (12, 8),
            7: (28, 8),
            8: (13, 8),
            9: (14, 8),
        }
    )

    assert achar_fora_da_ordem(datas) == {
        3: Volta.MES_FORA_DO_PERIODO,
        5: Volta.MES_DIFERENTE_DAS_DATAS_EM_VOLTA,
        7: Volta.DIA_FORA_DA_ORDEM,
    }


def test_data_fora_da_ordem_fica_como_escrita() -> None:
    """Uma data fora da ordem fica com o valor e o aviso de escrita."""
    datas = organizar_datas(
        {2: "10/08/2026", 3: "28/08/2026", 4: "11/08/2026", 5: "12/08/2026"}
    )

    assert (datas[3].valor, datas[3].aviso.tipo) == ("28/08/2026", "escrito")


def test_data_fora_da_ordem_fica_duvidosa() -> None:
    """Uma data fora da ordem, mesmo escrita, fica marcada como duvidosa."""
    datas = organizar_datas(
        {2: "10/08/2026", 3: "28/08/2026", 4: "11/08/2026", 5: "12/08/2026"}
    )

    assert datas[3].duvidosa is True


def test_hj_fica_com_a_data_logo_abaixo() -> None:
    """O "hj" fica com a data da venda logo abaixo."""
    datas = organizar_datas(
        {2: "06/08/2026", 3: "10/09/2026", 4: "ontem", 5: "hj", 6: "11/09/2026"}
    )

    assert datas[5].valor == "11/09/2026"


def test_ontem_fica_com_o_dia_antes_do_hj() -> None:
    """O "ontem" logo acima de um "hj" fica com o dia anterior a ele."""
    datas = organizar_datas(
        {2: "06/08/2026", 3: "10/09/2026", 4: "ontem", 5: "hj", 6: "11/09/2026"}
    )

    assert datas[4].valor == "10/09/2026"


TRECHO_DE_SETEMBRO_COM_HJ_E_ONTEM = {
    2: "06/08/2026",
    3: "10/09/2026",
    4: "ontem",
    5: "hj",
    6: "11/09/2026",
    7: "10/08/2026",
}


def test_hj_vai_junto_com_o_trecho_fora_da_ordem() -> None:
    """O "hj" deduzido de um trecho fora da ordem leva a volta dele."""
    datas = organizar_datas(TRECHO_DE_SETEMBRO_COM_HJ_E_ONTEM)

    assert datas[5].volta == Volta.MES_DIFERENTE_DAS_DATAS_EM_VOLTA


def test_ontem_vai_junto_com_o_trecho_fora_da_ordem() -> None:
    """O "ontem" deduzido de um trecho fora da ordem leva a volta dele."""
    datas = organizar_datas(TRECHO_DE_SETEMBRO_COM_HJ_E_ONTEM)

    assert datas[4].volta == Volta.MES_DIFERENTE_DAS_DATAS_EM_VOLTA


def test_data_vazia_entre_dois_dias_fica_com_o_mais_antigo() -> None:
    """Uma data vazia entre 11/08 e 12/08 fica 11/08/2026, deduzida."""
    datas = organizar_datas({2: "11/8", 3: "", 4: "2026-08-12"})

    assert (datas[3].valor, datas[3].aviso.tipo) == ("11/08/2026", "deduzido")


def test_data_vazia_na_virada_do_mes_fica_com_a_de_baixo() -> None:
    """Uma data vazia entre 31/08 e 02/09 fica 02/09/2026."""
    datas = organizar_datas({2: "30/08/2026", 3: "31/8", 4: "", 5: "9/2/26"})

    assert datas[4].valor == "02/09/2026"


def test_data_vazia_nao_usa_a_data_fora_da_ordem() -> None:
    """Uma data vazia logo abaixo de um dia fora da ordem usa a data de antes dele."""
    datas = organizar_datas(
        {2: "10/08", 3: "11/08", 4: "28/08", 5: "", 6: "12/08", 7: "13/08"}
    )

    assert datas[5].valor == "11/08/2026"


def test_segunda_fica_com_a_segunda_antes_das_datas_em_volta() -> None:
    """A "segunda" entre 12/08 e 15/08 fica 10/08/2026."""
    datas = organizar_datas(
        {2: "11/8", 3: "2026-08-12", 4: "05/09/2026", 5: "segunda", 6: "15/08"}
    )

    assert datas[5].valor == "10/08/2026"


def test_segunda_traz_as_outras_segundas_possiveis() -> None:
    """A "segunda" traz a segunda seguinte e a mais perto da data fora da ordem."""
    datas = organizar_datas(
        {2: "11/8", 3: "2026-08-12", 4: "05/09/2026", 5: "segunda", 6: "15/08"}
    )

    assert datas[5].outras_possiveis == ("17/08/2026", "07/09/2026")


def test_segunda_sem_data_fora_da_ordem_traz_so_a_seguinte() -> None:
    """Sem data fora da ordem em volta, a outra possível é só a segunda seguinte."""
    datas = organizar_datas({2: "11/8", 3: "segunda", 4: "15/08"})

    assert datas[3].outras_possiveis == ("17/08/2026",)


def test_data_sem_nenhuma_data_em_volta_fica_a_confirmar() -> None:
    """Uma data vazia sem nenhuma data na planilha fica vazia, a confirmar."""
    datas = organizar_datas({2: ""})

    assert (datas[2].valor, datas[2].aviso.tipo) == ("", "a confirmar")


def test_data_escrita_nao_e_duvidosa() -> None:
    """Uma data escrita e na ordem não é marcada como duvidosa."""
    datas = organizar_datas({2: "2026-08-05", 3: "2026-08-06", 4: "2026-08-07"})

    assert datas[3].duvidosa is False


def test_motivo_cita_os_meses_da_planilha_pelo_nome() -> None:
    """A frase das duas leituras cita os meses da planilha por extenso."""
    lida = ler_data("9/5/26")

    assert lida is not None
    assert "agosto ou setembro" in lida.aviso.motivo


@pytest.mark.parametrize(
    ("texto", "ano_deduzido", "dia_e_mes_trocaveis"),
    [
        ("28/08", True, False),
        ("8/6/26", False, True),
        ("4/8", True, True),
        ("12 de marco", True, False),
        ("8/16/26", False, False),
    ],
)
def test_data_lida_marca_o_ano_e_a_troca_de_dia_e_mes(
    texto: str, ano_deduzido: bool, dia_e_mes_trocaveis: bool
) -> None:
    """A data lida diz se ganhou o ano e se o dia e o mês podiam ser trocados."""
    lida = organizar_datas({2: texto})[2]

    assert (lida.ano_deduzido, lida.dia_e_mes_trocaveis) == (
        ano_deduzido,
        dia_e_mes_trocaveis,
    )
