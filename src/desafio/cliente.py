"""Regras fixas que organizam o campo "pra quem"."""

import re

from desafio.ficha import Aviso, CampoOrganizado, campo_como_escrito

CODIGO_DE_RASTREIO = re.compile(r"[A-Z]{2}\d{9}[A-Z]{2}")
TELEFONE = re.compile(r"\d{10,11}")
NOME_NA_OBSERVACAO = re.compile(r"era (?:a|o) (\w+)", re.IGNORECASE)


def organizar_pra_quem(
    pra_quem: str, observacao: str, onde_conferir: str
) -> CampoOrganizado:
    """Organiza para quem foi a venda, lendo a observação primeiro.

    Args:
        pra_quem: O que ela escreveu em "pra quem".
        observacao: O que ela escreveu em "obs".
        onde_conferir: Onde a Maria confere, pela forma de pagamento.

    Returns:
        O nome da observação, deduzido, quando "pra quem" traz um código de
        rastreio; o telefone, com o nome a confirmar; senão, como escrito.
    """
    texto = pra_quem.strip()
    if CODIGO_DE_RASTREIO.fullmatch(texto):
        nome = NOME_NA_OBSERVACAO.search(observacao)
        inicio = f'Em "pra quem" estava {texto}, com cara de código de rastreio'
        if nome is None:
            return CampoOrganizado(
                valor="",
                aviso=Aviso(
                    tipo="a confirmar",
                    motivo=f"{inicio}, e o nome não foi anotado.",
                    onde_conferir=onde_conferir,
                ),
            )
        return CampoOrganizado(
            valor=nome[1],
            aviso=Aviso(
                tipo="deduzido",
                motivo=f'{inicio}, e a observação diz "{observacao.strip()}".',
                onde_conferir=onde_conferir,
            ),
        )
    if TELEFONE.fullmatch(texto):
        return CampoOrganizado(
            valor=texto,
            aviso=Aviso(
                tipo="a confirmar",
                motivo=f'Em "pra quem" está um telefone, {texto}, sem o nome.',
                onde_conferir=onde_conferir,
            ),
        )
    return campo_como_escrito(pra_quem)


def rastreio_em_pra_quem(pra_quem: str, onde_conferir: str) -> CampoOrganizado | None:
    """Acha um código de rastreio escrito em "pra quem".

    Args:
        pra_quem: O que ela escreveu em "pra quem".
        onde_conferir: Onde a Maria confere, pela forma de pagamento.

    Returns:
        O rastreio, deduzido, ou None quando "pra quem" não traz um código.
    """
    texto = pra_quem.strip()
    if CODIGO_DE_RASTREIO.fullmatch(texto) is None:
        return None
    return CampoOrganizado(
        valor=texto,
        aviso=Aviso(
            tipo="deduzido",
            motivo=f'O código {texto} estava em "pra quem".',
            onde_conferir=onde_conferir,
        ),
    )
