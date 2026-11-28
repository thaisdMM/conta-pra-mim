from desafio.cliente import organizar_pra_quem, rastreio_em_pra_quem

ONDE_CONFERIR = "No extrato do Pix da conta."


def test_rastreio_em_pra_quem_com_nome_na_observacao_vira_o_nome() -> None:
    """Código em "pra quem" e "era a Juliana" na observação viram Juliana."""
    pra_quem = organizar_pra_quem("AA998877665BR", "era a Juliana", ONDE_CONFERIR)

    assert (pra_quem.valor, pra_quem.aviso.tipo) == ("Juliana", "deduzido")


def test_rastreio_em_pra_quem_sem_nome_fica_a_confirmar() -> None:
    """Código em "pra quem" sem nome na observação fica a confirmar."""
    pra_quem = organizar_pra_quem("AA998877665BR", "", ONDE_CONFERIR)

    assert (pra_quem.valor, pra_quem.aviso.tipo) == ("", "a confirmar")


def test_telefone_em_pra_quem_fica_com_o_nome_a_confirmar() -> None:
    """Um telefone em "pra quem" fica, com o nome a confirmar."""
    pra_quem = organizar_pra_quem("31988887777", "nao anotei o nome", ONDE_CONFERIR)

    assert (pra_quem.valor, pra_quem.aviso.tipo) == ("31988887777", "a confirmar")


def test_nome_em_pra_quem_fica_como_escrito() -> None:
    """Um nome em "pra quem" fica como ela escreveu."""
    pra_quem = organizar_pra_quem("Ana", "", ONDE_CONFERIR)

    assert (pra_quem.valor, pra_quem.aviso.tipo) == ("Ana", "escrito")


def test_codigo_em_pra_quem_vira_o_rastreio_deduzido() -> None:
    """O código em "pra quem" vira o rastreio, deduzido."""
    rastreio = rastreio_em_pra_quem("AA998877665BR", ONDE_CONFERIR)

    assert rastreio is not None
    assert (rastreio.valor, rastreio.aviso.tipo) == ("AA998877665BR", "deduzido")


def test_nome_em_pra_quem_nao_vira_rastreio() -> None:
    """Um nome em "pra quem" não vira rastreio."""
    assert rastreio_em_pra_quem("Ana", ONDE_CONFERIR) is None
