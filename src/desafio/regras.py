"""Regras fixas que organizam a data e o valor de um lançamento, sem o LLM."""

import re
from datetime import date

from desafio.venda import Campo, Origem

DATA_BRASILEIRA = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")
DATA_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
DATA_AMERICANA = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{2})")
DATA_SEM_ANO = re.compile(r"(\d{1,2})/(\d{1,2})")
VALOR = re.compile(r"(?:R\$)?\s*(\d+)(?:,(\d{2}))?")


def montar_data(dia: str, mes: str, ano: int) -> str | None:
    """Monta a data no formato DD/MM/AAAA, conferindo que ela existe.

    Args:
        dia: O dia, em texto.
        mes: O mês, em texto.
        ano: O ano com quatro dígitos.

    Returns:
        A data em DD/MM/AAAA, ou None se a data não existe (como 31/02).
    """
    try:
        return date(ano, int(mes), int(dia)).strftime("%d/%m/%Y")
    except ValueError:
        return None


def ano_da_data(texto: str) -> int | None:
    """Devolve o ano de uma data escrita com ano.

    Args:
        texto: A data como está na planilha.

    Returns:
        O ano com quatro dígitos, ou None se a data não traz o ano.
    """
    if achado := DATA_BRASILEIRA.fullmatch(texto):
        return int(achado[3])
    if achado := DATA_ISO.fullmatch(texto):
        return int(achado[1])
    if achado := DATA_AMERICANA.fullmatch(texto):
        return 2000 + int(achado[3])
    return None


def falta_data(texto: str) -> Campo:
    """Monta o campo de uma data que as regras não entendem.

    Args:
        texto: A data como está na planilha.

    Returns:
        O campo com origem "falta" e a frase para a dona.
    """
    if not texto:
        return Campo(valor=None, origem="falta", motivo="A data está vazia.")
    return Campo(
        valor=None,
        origem="falta",
        motivo=f'Não deu para entender a data "{texto}". Qual é o dia?',
    )


def normalizar_data(texto: str, ano: int | None) -> Campo:
    """Passa a data para DD/MM/AAAA e diz de onde ela veio.

    Args:
        texto: A data como está na planilha.
        ano: O ano usado nas datas sem ano, ou None se não dá para saber.

    Returns:
        O campo da data: escrito, deduzido ou falta.
    """
    origem: Origem
    if achado := DATA_BRASILEIRA.fullmatch(texto):
        valor = montar_data(achado[1], achado[2], int(achado[3]))
        motivo = "A data estava escrita."
        origem = "escrito"
    elif achado := DATA_ISO.fullmatch(texto):
        valor = montar_data(achado[3], achado[2], int(achado[1]))
        motivo = "A data estava escrita, em outro formato."
        origem = "escrito"
    elif achado := DATA_AMERICANA.fullmatch(texto):
        valor = montar_data(achado[2], achado[1], 2000 + int(achado[3]))
        motivo = f"A data {texto} foi lida como mês/dia/ano e virou {valor}."
        origem = "deduzido"
    elif (achado := DATA_SEM_ANO.fullmatch(texto)) and ano is not None:
        valor = montar_data(achado[1], achado[2], ano)
        motivo = (
            f"A data {texto} estava sem ano e virou {valor}, porque as datas "
            f"com ano da planilha são de {ano}."
        )
        origem = "deduzido"
    else:
        return falta_data(texto)
    if valor is None:
        return falta_data(texto)
    return Campo(valor=valor, origem=origem, motivo=motivo)


def normalizar_valor(texto: str) -> Campo:
    """Passa o valor para reais com vírgula e duas casas, como 35,00.

    Args:
        texto: O valor como está na planilha.

    Returns:
        O campo do valor: escrito ou falta.
    """
    if not texto:
        return Campo(valor=None, origem="falta", motivo="O valor está vazio.")
    achado = VALOR.fullmatch(texto)
    if achado is None:
        return Campo(
            valor=None,
            origem="falta",
            motivo=f'Não deu para entender o valor "{texto}". Quanto foi?',
        )
    centavos = achado[2] or "00"
    return Campo(
        valor=f"{int(achado[1])},{centavos}",
        origem="escrito",
        motivo="O valor estava escrito.",
    )
