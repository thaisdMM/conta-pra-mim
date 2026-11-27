from desafio.regras import ano_da_data, normalizar_data, normalizar_valor


def test_data_brasileira_fica_escrita() -> None:
    """Uma data DD/MM/AAAA fica igual, como escrita."""
    campo = normalizar_data("04/08/2026", None)

    assert (campo.valor, campo.origem) == ("04/08/2026", "escrito")


def test_data_iso_vira_data_brasileira() -> None:
    """Uma data AAAA-MM-DD vira DD/MM/AAAA, como escrita."""
    campo = normalizar_data("2026-08-06", None)

    assert (campo.valor, campo.origem) == ("06/08/2026", "escrito")


def test_data_americana_e_lida_como_mes_dia_ano() -> None:
    """Uma data como 8/16/26 vira 16/08/2026, como deduzida."""
    campo = normalizar_data("8/16/26", None)

    assert (campo.valor, campo.origem) == ("16/08/2026", "deduzido")


def test_data_sem_ano_recebe_o_ano_da_planilha() -> None:
    """Uma data como 4/8 recebe o ano da planilha, como deduzida."""
    campo = normalizar_data("4/8", 2026)

    assert (campo.valor, campo.origem) == ("04/08/2026", "deduzido")


def test_data_sem_ano_falta_quando_o_ano_e_desconhecido() -> None:
    """Sem o ano da planilha, uma data como 4/8 fica faltando."""
    assert normalizar_data("4/8", None).origem == "falta"


def test_data_em_texto_livre_falta() -> None:
    """Uma data como "ontem" fica faltando, para a dona dizer."""
    assert normalizar_data("ontem", 2026).origem == "falta"


def test_data_que_nao_existe_falta() -> None:
    """Uma data como 31/02/2026 fica faltando."""
    assert normalizar_data("31/02/2026", None).origem == "falta"


def test_ano_da_data_americana_tem_quatro_digitos() -> None:
    """O ano de 8/16/26 é 2026."""
    assert ano_da_data("8/16/26") == 2026


def test_ano_da_data_sem_ano_e_none() -> None:
    """Uma data como 4/8 não traz ano."""
    assert ano_da_data("4/8") is None


def test_valor_com_cifrao_vira_reais_com_centavos() -> None:
    """O valor "R$ 35" vira "35,00"."""
    assert normalizar_valor("R$ 35").valor == "35,00"


def test_valor_com_virgula_fica_igual() -> None:
    """O valor "28,00" fica "28,00"."""
    assert normalizar_valor("28,00").valor == "28,00"


def test_valor_com_frete_falta() -> None:
    """O valor "35+12 frete" fica faltando, para a dona dizer."""
    assert normalizar_valor("35+12 frete").origem == "falta"


def test_valor_vazio_falta() -> None:
    """Um valor vazio fica faltando."""
    assert normalizar_valor("").origem == "falta"
