from decimal import Decimal

from desafio.ficha import Aviso, DataOrganizada, Ficha, LinhaOriginal
from desafio.organizar import montar_ficha
from desafio.valor import conferir_valores, escrever_reais_na_tela, organizar_valor

ONDE_CONFERIR = "Não tem onde conferir: foi em dinheiro."


def ficha_de_venda(
    linha: int, produto: str, valor: str, como_pagou: str = "pix"
) -> Ficha:
    """Monta a ficha de uma venda com produto, valor e forma de pagamento."""
    data = DataOrganizada(
        valor="04/08/2026", aviso=Aviso(tipo="escrito", motivo="Escrita.")
    )
    colunas = {"oq vendeu": produto, "valor": valor, "como pagou": como_pagou}
    return montar_ficha(LinhaOriginal(linha, colunas), data)


def test_valor_com_cifrao_vira_reais_com_centavos() -> None:
    """O "R$ 35" vira 35,00, escrito."""
    valor = organizar_valor("R$ 35", ONDE_CONFERIR).valor

    assert (valor.valor, valor.aviso.tipo) == ("35,00", "escrito")


def test_valor_com_sinal_de_menos_fica_negativo() -> None:
    """O "-40" da devolução vira -40,00, e não um valor a confirmar."""
    valor = organizar_valor("-40", ONDE_CONFERIR).valor

    assert (valor.valor, valor.aviso.tipo) == ("-40,00", "escrito")


def test_valor_com_frete_junto_separa_o_valor_da_venda() -> None:
    """Em "35+12 frete", o valor da venda fica 35,00, separado."""
    valor = organizar_valor("35+12 frete", ONDE_CONFERIR).valor

    assert (valor.valor, valor.aviso.tipo) == ("35,00", "separado")


def test_valor_com_frete_junto_separa_o_frete() -> None:
    """Em "35+12 frete", o frete fica 12,00, separado."""
    frete = organizar_valor("35+12 frete", ONDE_CONFERIR).frete

    assert (frete.valor, frete.aviso.tipo) == ("12,00", "separado")


def test_valor_com_frete_junto_explica_o_total() -> None:
    """O motivo do frete separado traz a venda, o frete e o total."""
    frete = organizar_valor("35+12 frete", ONDE_CONFERIR).frete

    assert frete.aviso.motivo == (
        'Ela escreveu "35+12 frete": R$ 35,00 da venda, mais R$ 12,00 de '
        "frete, total R$ 47,00."
    )


def test_valor_sem_frete_deixa_o_frete_vazio() -> None:
    """Sem frete escrito, o frete fica vazio."""
    assert organizar_valor("89", ONDE_CONFERIR).frete.valor == ""


def test_valor_vazio_fica_a_confirmar() -> None:
    """Sem valor escrito, o valor fica vazio e a confirmar, sem dedução."""
    valor = organizar_valor("", ONDE_CONFERIR).valor

    assert (valor.valor, valor.aviso.tipo) == ("", "a confirmar")


def test_valor_vazio_diz_onde_conferir() -> None:
    """O valor a confirmar leva onde conferir, pelo pagamento."""
    valor = organizar_valor("", ONDE_CONFERIR).valor

    assert valor.aviso.onde_conferir == ONDE_CONFERIR


def presilhas_com_uma_sem_valor(segundo_valor: str) -> list[Ficha]:
    """Monta três vendas de presilha, a última sem valor e em dinheiro."""
    return [
        ficha_de_venda(7, "presilha", "15"),
        ficha_de_venda(23, "presilha", segundo_valor),
        ficha_de_venda(55, "presilha", "", "dinheiro"),
    ]


def test_valor_vazio_fica_com_o_valor_unico_do_produto() -> None:
    """Quando as outras presilhas custam R$ 15,00, o valor vazio fica 15,00."""
    valor = conferir_valores(presilhas_com_uma_sem_valor("15"))[2].valor

    assert valor.valor == "15,00"


def test_valor_vazio_com_valor_unico_fica_deduzido() -> None:
    """O valor preenchido pelas outras vendas do produto fica deduzido."""
    valor = conferir_valores(presilhas_com_uma_sem_valor("15"))[2].valor

    assert valor.aviso.tipo == "deduzido"


def test_valor_vazio_deduzido_explica_de_onde_veio() -> None:
    """O motivo diz que o valor é o de todas as outras vendas do produto."""
    valor = conferir_valores(presilhas_com_uma_sem_valor("15"))[2].valor

    assert valor.aviso.motivo == (
        "Estava sem valor. Ficou R$ 15,00, o valor de todas as outras vendas "
        "de presilha."
    )


def test_valor_vazio_deduzido_diz_onde_conferir() -> None:
    """O valor deduzido de uma venda em dinheiro diz que não tem onde conferir."""
    valor = conferir_valores(presilhas_com_uma_sem_valor("15"))[2].valor

    assert valor.aviso.onde_conferir == "Não tem onde conferir: foi em dinheiro."


def test_valor_vazio_com_valores_diferentes_fica_a_confirmar() -> None:
    """Quando as outras presilhas têm valores diferentes, o valor fica vazio."""
    valor = conferir_valores(presilhas_com_uma_sem_valor("20"))[2].valor

    assert (valor.valor, valor.aviso.tipo) == ("", "a confirmar")


def test_valor_vazio_com_valores_diferentes_lista_os_valores() -> None:
    """O motivo lista os valores diferentes das outras vendas do produto."""
    valor = conferir_valores(presilhas_com_uma_sem_valor("20"))[2].valor

    assert valor.aviso.motivo == (
        "Estava sem valor. As outras vendas de presilha têm valores "
        "diferentes: R$ 15,00 e R$ 20,00."
    )


def test_preco_diferente_do_mesmo_produto_fica_a_confirmar() -> None:
    """O anel de R$ 50,00 entre anéis de R$ 25,00 fica a confirmar."""
    fichas = [
        ficha_de_venda(5, "anel", "25"),
        ficha_de_venda(12, "anel", "50", "fiado"),
        ficha_de_venda(21, "anel", "25"),
    ]

    valor = conferir_valores(fichas)[1].valor

    assert (valor.valor, valor.aviso.tipo) == ("50,00", "a confirmar")


def test_preco_comum_do_produto_fica_escrito() -> None:
    """O anel de R$ 25,00, o preço mais comum, continua escrito."""
    fichas = [
        ficha_de_venda(5, "anel", "25"),
        ficha_de_venda(12, "anel", "50"),
        ficha_de_venda(21, "anel", "25"),
    ]

    assert conferir_valores(fichas)[0].valor.aviso.tipo == "escrito"


def test_preco_diferente_compara_pela_grafia_corrigida() -> None:
    """O "brinc argola" é comparado com as vendas de "brinco argola"."""
    fichas = [
        ficha_de_venda(2, "brinco argola", "35"),
        ficha_de_venda(4, "brinco argola", "35"),
        ficha_de_venda(10, "brinc argola", "40"),
    ]

    assert conferir_valores(fichas)[2].valor.aviso.tipo == "a confirmar"


def test_escrever_reais_na_tela_poe_o_ponto_do_milhar() -> None:
    """Na tela, R$ 1273 aparece como R$ 1.273,00."""
    assert escrever_reais_na_tela(Decimal(1273)) == "R$ 1.273,00"
