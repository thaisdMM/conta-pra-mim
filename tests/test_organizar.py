from desafio.ficha import Aviso, DataOrganizada, LinhaOriginal
from desafio.organizar import montar_ficha, montar_fichas


def data_escrita() -> DataOrganizada:
    """Monta uma data escrita para as fichas de teste."""
    return DataOrganizada(
        valor="04/08/2026", aviso=Aviso(tipo="escrito", motivo="Escrita.")
    )


def test_ficha_guarda_a_data_organizada() -> None:
    """A ficha leva a data organizada que recebeu."""
    linha = LinhaOriginal(2, {"data": "04/08/2026", "oq vendeu": "anel"})

    assert montar_ficha(linha, data_escrita()).data == data_escrita()


def test_ficha_guarda_o_texto_original_de_cada_coluna() -> None:
    """A ficha guarda o texto original de todas as colunas da linha."""
    colunas = {"data": "4/8", "oq vendeu": "colar", "entrega ou loja": " 2"}

    assert montar_ficha(LinhaOriginal(3, colunas), data_escrita()).original == colunas


def test_ficha_com_coluna_que_falta_fica_vazia() -> None:
    """Uma coluna que não existe na linha entra vazia na ficha."""
    linha = LinhaOriginal(2, {"data": "04/08/2026"})

    assert montar_ficha(linha, data_escrita()).observacao.valor == ""


def test_ficha_usa_o_codigo_de_pra_quem_como_rastreio() -> None:
    """O código em "pra quem" vira o rastreio da ficha."""
    colunas = {
        "pra quem": "AA998877665BR",
        "entrega ou loja": "correios",
        "obs": "era a Juliana",
    }

    rastreio = montar_ficha(LinhaOriginal(27, colunas), data_escrita()).rastreio

    assert rastreio.valor == "AA998877665BR"


def test_ficha_diz_onde_conferir_pelo_pagamento() -> None:
    """A entrega a confirmar de uma venda no Pix aponta o extrato do Pix."""
    colunas = {"como pagou": "pix", "entrega ou loja": ""}

    entrega = montar_ficha(LinhaOriginal(7, colunas), data_escrita()).entrega_ou_loja

    assert entrega.aviso.onde_conferir == "No extrato do Pix da conta."


def test_fichas_marcam_as_linhas_repetidas() -> None:
    """As fichas de duas linhas iguais saem com o tipo a confirmar."""
    colunas = {"data": "05/09", "oq vendeu": "pulseira", "como pagou": "pix"}
    linhas = [LinhaOriginal(16, colunas), LinhaOriginal(17, colunas)]

    fichas = montar_fichas(linhas, {16: data_escrita(), 17: data_escrita()})

    assert fichas[0].tipo.aviso.tipo == "a confirmar"


def test_fichas_conferem_os_valores_pelo_produto() -> None:
    """As fichas saem com o preço diferente do mesmo produto a confirmar."""
    linhas = [
        LinhaOriginal(5, {"oq vendeu": "anel", "valor": "25"}),
        LinhaOriginal(6, {"oq vendeu": "anel", "valor": "25", "obs": "outro"}),
        LinhaOriginal(12, {"oq vendeu": "anel", "valor": "50"}),
    ]
    datas = {numero: data_escrita() for numero in (5, 6, 12)}

    assert montar_fichas(linhas, datas)[2].valor.aviso.tipo == "a confirmar"
