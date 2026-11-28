"""Lista a data e os campos de cada lançamento da planilha real, para conferir."""

from pathlib import Path

from desafio.datas import organizar_datas
from desafio.ficha import COLUNA_DA_DATA, CampoOrganizado, Ficha, ler_linhas
from desafio.organizar import montar_fichas

ORIGINAL = Path("dados/planilha_original_maria.xlsx")
NOMES_DOS_CAMPOS = {
    "tipo": "Tipo",
    "produto": "Produto",
    "pra_quem": "Pra quem",
    "valor": "Valor",
    "frete": "Frete",
    "como_pagou": "Como pagou",
    "bandeira_do_cartao": "Bandeira do cartão",
    "vezes": "Vezes",
    "entrega_ou_loja": "Entrega ou loja",
    "como_entregou": "Como entregou",
    "rastreio": "Rastreio",
}


def descrever(ficha: Ficha) -> str:
    """Escreve a data de uma ficha numa linha de texto.

    Args:
        ficha: A ficha do lançamento.

    Returns:
        A linha, a data original, a organizada, se é duvidosa, a volta e o
        motivo, separados por " | ".
    """
    data = ficha.data
    partes = [
        f"linha {ficha.linha}",
        f'"{ficha.original.get(COLUNA_DA_DATA, "")}"',
        data.valor or "(vazia)",
        "duvidosa" if data.duvidosa else "certa",
        data.volta.value if data.volta else "na ordem",
        data.aviso.motivo,
    ]
    if data.outras_possiveis:
        partes.append(f"outras possíveis: {', '.join(data.outras_possiveis)}")
    return " | ".join(partes)


def descrever_campo(nome: str, campo: CampoOrganizado) -> str:
    """Escreve um campo da ficha, com o aviso quando não é escrito.

    Args:
        nome: O nome da coluna.
        campo: O campo organizado.

    Returns:
        O nome e o valor; fora do escrito, também o tipo, o motivo e onde
        conferir.
    """
    texto = f"{nome}: {campo.valor or '(vazio)'}"
    if campo.aviso.tipo == "escrito":
        return texto
    partes = [texto, campo.aviso.tipo, campo.aviso.motivo]
    if campo.aviso.onde_conferir:
        partes.append(f"onde conferir: {campo.aviso.onde_conferir}")
    return " | ".join(partes)


def main() -> None:
    """Lê a planilha original e mostra a data e os campos de cada lançamento."""
    linhas = ler_linhas(ORIGINAL)
    datas = organizar_datas(
        {linha.linha: linha.colunas.get(COLUNA_DA_DATA, "") for linha in linhas}
    )
    fichas = montar_fichas(linhas, datas)
    for ficha in fichas:
        print(descrever(ficha))
        for atributo, nome in NOMES_DOS_CAMPOS.items():
            print(f"    {descrever_campo(nome, getattr(ficha, atributo))}")
    print(f"Lançamentos: {len(fichas)}")


if __name__ == "__main__":
    main()
