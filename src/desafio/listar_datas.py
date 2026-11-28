"""Lista a data de cada lançamento da planilha real, para conferir as regras."""

from pathlib import Path

from desafio.datas import organizar_datas
from desafio.ficha import COLUNA_DA_DATA, Ficha, ler_linhas, montar_fichas

ORIGINAL = Path("dados/planilha_original_maria.xlsx")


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


def main() -> None:
    """Lê a planilha original e mostra a data de cada lançamento."""
    linhas = ler_linhas(ORIGINAL)
    datas = organizar_datas(
        {linha.linha: linha.colunas.get(COLUNA_DA_DATA, "") for linha in linhas}
    )
    fichas = montar_fichas(linhas, datas)
    for ficha in fichas:
        print(descrever(ficha))
    print(f"Lançamentos: {len(fichas)}")


if __name__ == "__main__":
    main()
