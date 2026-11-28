"""Regra fixa que corrige a grafia dos produtos."""

from desafio.ficha import Aviso, CampoOrganizado, campo_como_escrito

GRAFIAS = {
    "brinc argola": "brinco argola",
    "lenco": "lenço",
    "cordao": "cordão",
    "brinco perola": "brinco pérola",
}


def organizar_produto(texto: str) -> CampoOrganizado:
    """Corrige a grafia do produto pela lista fixa.

    Args:
        texto: O que ela escreveu em "oq vendeu".

    Returns:
        O produto com a grafia corrigida, ou como ela escreveu; sempre escrito.
    """
    corrigido = GRAFIAS.get(texto.strip().lower())
    if corrigido is None:
        return campo_como_escrito(texto)
    return CampoOrganizado(
        valor=corrigido,
        aviso=Aviso(
            tipo="escrito",
            motivo=f'Estava escrito "{texto.strip()}"; só mudou a grafia.',
        ),
    )
