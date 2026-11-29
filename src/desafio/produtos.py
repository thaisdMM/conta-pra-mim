"""Lê, grava e muda a lista de produtos e preços que a tela usa nas vendas novas.

A lista fica num arquivo próprio: mudar um produto nunca mexe nas vendas já
registradas.
"""

import os
from collections.abc import Mapping
from decimal import Decimal
from pathlib import Path

from openpyxl import Workbook, load_workbook

from desafio.planilha import DADOS
from desafio.valor import formatar_reais, ler_reais
from desafio.vendas import ler_vendas, precos_sugeridos, sem_acento

PRODUTOS = DADOS / "produtos.xlsx"
COLUNAS_DOS_PRODUTOS = ("Produto", "Preço")

Produtos = dict[str, Decimal]


def ler_produtos(caminho: Path) -> Produtos:
    """Lê a lista de produtos com o preço de cada um.

    Args:
        caminho: O arquivo dos produtos.

    Returns:
        O preço de cada produto, na ordem do arquivo; vazio se o arquivo não existe.
    """
    if not caminho.exists():
        return {}
    pasta = load_workbook(caminho, read_only=True)
    linhas = pasta.worksheets[0].iter_rows(min_row=2, values_only=True)
    produtos = {
        str(nome): ler_reais(str(preco)) or Decimal(0) for nome, preco in linhas
    }
    pasta.close()
    return produtos


def gravar_produtos(produtos: Mapping[str, Decimal], caminho: Path) -> None:
    """Grava a lista de produtos em ordem alfabética, no lugar do que estava lá.

    Grava primeiro num arquivo temporário e só depois troca pelo verdadeiro,
    para o arquivo nunca ficar pela metade.

    Args:
        produtos: O preço de cada produto.
        caminho: O arquivo dos produtos.
    """
    pasta = Workbook()
    aba = pasta.worksheets[0]
    aba.title = "Produtos"
    aba.append(COLUNAS_DOS_PRODUTOS)
    for nome in sorted(produtos, key=sem_acento):
        aba.append([nome, formatar_reais(produtos[nome])])
    temporario = caminho.with_name(f"{caminho.name}.tmp")
    pasta.save(temporario)
    os.replace(temporario, caminho)


def criar_lista_de_produtos(caminho: Path, vendas: Path) -> None:
    """Cria a lista de produtos com os preços das vendas, quando ela ainda não existe.

    Args:
        caminho: O arquivo dos produtos.
        vendas: O arquivo das vendas, que só é lido.
    """
    if not caminho.exists():
        gravar_produtos(precos_sugeridos(ler_vendas(vendas)), caminho)


def nome_que_ja_existe(produtos: Mapping[str, Decimal], nome: str) -> str | None:
    """Acha o produto com o mesmo nome, sem ligar para maiúscula, acento e espaços.

    Args:
        produtos: O preço de cada produto.
        nome: O nome que ela escreveu.

    Returns:
        O nome como está na lista, ou None quando o produto é novo.
    """
    procurado = sem_acento(nome.strip())
    return next(
        (produto for produto in produtos if sem_acento(produto) == procurado), None
    )


def trocar_produto(
    produtos: Mapping[str, Decimal], antigo: str, novo: str, preco: Decimal
) -> Produtos:
    """Troca o nome e o preço de um produto da lista.

    Args:
        produtos: O preço de cada produto.
        antigo: O nome do produto como está na lista.
        novo: O nome que fica.
        preco: O preço que fica.

    Returns:
        A lista com o produto trocado.
    """
    trocados = {nome: valor for nome, valor in produtos.items() if nome != antigo}
    return trocados | {novo.strip(): preco}


def tirar_produto(produtos: Mapping[str, Decimal], nome: str) -> Produtos:
    """Tira um produto da lista.

    Args:
        produtos: O preço de cada produto.
        nome: O nome do produto como está na lista.

    Returns:
        A lista sem o produto.
    """
    return {produto: valor for produto, valor in produtos.items() if produto != nome}


def guardar_produto_novo(caminho: Path, nome: str, preco: Decimal) -> None:
    """Acrescenta à lista um produto que ainda não está nela.

    Args:
        caminho: O arquivo dos produtos.
        nome: O nome que ela escreveu.
        preco: O preço da venda.
    """
    produtos = ler_produtos(caminho)
    if nome_que_ja_existe(produtos, nome) is None:
        gravar_produtos(produtos | {nome.strip(): preco}, caminho)
