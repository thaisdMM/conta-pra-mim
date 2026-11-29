from decimal import Decimal
from pathlib import Path

import pytest

from desafio.produtos import (
    criar_lista_de_produtos,
    gravar_produtos,
    guardar_produto_novo,
    ler_produtos,
    nome_que_ja_existe,
    tirar_produto,
    trocar_produto,
)
from desafio.vendas import Venda, gravar_arquivo_das_vendas, ler_vendas

LISTA = {"anel": Decimal(25), "boné": Decimal(40), "presilha": Decimal(10)}


def venda(produto: str, valor: str) -> Venda:
    """Monta uma venda com o produto, o valor e o tipo Venda."""
    return {"Número": "1", "Tipo": "Venda", "Produto": produto, "Valor": valor}


def test_lista_gravada_volta_igual_em_ordem_alfabetica(tmp_path: Path) -> None:
    """A lista gravada é lida com os mesmos preços, em ordem alfabética."""
    caminho = tmp_path / "produtos.xlsx"

    gravar_produtos({"presilha": Decimal("10.50"), "anel": Decimal(25)}, caminho)

    assert list(ler_produtos(caminho).items()) == [
        ("anel", Decimal(25)),
        ("presilha", Decimal("10.50")),
    ]


def test_lista_nasce_com_o_preco_mais_comum_das_vendas(tmp_path: Path) -> None:
    """Na primeira vez, cada produto recebe o valor mais comum das suas vendas."""
    vendas = tmp_path / "vendas.xlsx"
    gravar_arquivo_das_vendas(
        [venda("anel", "25,00"), venda("anel", "25,00"), venda("anel", "50,00")],
        vendas,
    )

    criar_lista_de_produtos(tmp_path / "produtos.xlsx", vendas)

    assert ler_produtos(tmp_path / "produtos.xlsx") == {"anel": Decimal(25)}


def test_criar_lista_nao_mexe_na_lista_que_ja_existe(tmp_path: Path) -> None:
    """Se a lista já existe, ela fica como está, mesmo com outras vendas."""
    caminho = tmp_path / "produtos.xlsx"
    vendas = tmp_path / "vendas.xlsx"
    gravar_produtos({"anel": Decimal(30)}, caminho)
    gravar_arquivo_das_vendas([venda("anel", "25,00")], vendas)

    criar_lista_de_produtos(caminho, vendas)

    assert ler_produtos(caminho) == {"anel": Decimal(30)}


@pytest.mark.parametrize(
    ("escrito", "da_lista"),
    [("PRESILHA", "presilha"), (" Presilha ", "presilha"), ("bone", "boné")],
)
def test_nome_que_ja_existe_ignora_maiuscula_acento_e_espacos(
    escrito: str, da_lista: str
) -> None:
    """O nome escrito de outro jeito é achado como está na lista."""
    assert nome_que_ja_existe(LISTA, escrito) == da_lista


def test_nome_que_ja_existe_nao_acha_produto_novo() -> None:
    """Um nome que não está na lista não é achado."""
    assert nome_que_ja_existe(LISTA, "pulseira") is None


def test_trocar_produto_troca_o_nome_e_o_preco() -> None:
    """O produto sai com o nome antigo e fica com o nome e o preço novos."""
    trocada = trocar_produto(LISTA, "presilha", " presilha de cabelo ", Decimal(12))

    assert trocada == {
        "anel": Decimal(25),
        "boné": Decimal(40),
        "presilha de cabelo": Decimal(12),
    }


def test_tirar_produto_tira_so_ele() -> None:
    """Só o produto escolhido sai da lista."""
    assert tirar_produto(LISTA, "boné") == {
        "anel": Decimal(25),
        "presilha": Decimal(10),
    }


def test_produto_novo_entra_na_lista_com_o_preco(tmp_path: Path) -> None:
    """Um produto que não está na lista entra com o preço da venda."""
    caminho = tmp_path / "produtos.xlsx"
    gravar_produtos({"anel": Decimal(25)}, caminho)

    guardar_produto_novo(caminho, " pulseira ", Decimal(15))

    assert ler_produtos(caminho) == {"anel": Decimal(25), "pulseira": Decimal(15)}


def test_produto_que_ja_existe_nao_muda_de_preco(tmp_path: Path) -> None:
    """Uma venda de "ANEL" por outro valor não muda o preço de "anel" na lista."""
    caminho = tmp_path / "produtos.xlsx"
    gravar_produtos({"anel": Decimal(25)}, caminho)

    guardar_produto_novo(caminho, "ANEL", Decimal(30))

    assert ler_produtos(caminho) == {"anel": Decimal(25)}


def test_mudar_a_lista_nao_mexe_nas_vendas(tmp_path: Path) -> None:
    """Trocar e tirar produtos da lista deixa o arquivo das vendas como estava."""
    vendas = tmp_path / "vendas.xlsx"
    caminho = tmp_path / "produtos.xlsx"
    gravar_arquivo_das_vendas([venda("anel", "25,00")], vendas)
    criar_lista_de_produtos(caminho, vendas)
    antes = ler_vendas(vendas)

    trocada = trocar_produto(ler_produtos(caminho), "anel", "anel dourado", Decimal(9))
    gravar_produtos(tirar_produto(trocada, "anel dourado"), caminho)

    assert ler_vendas(vendas) == antes
