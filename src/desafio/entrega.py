"""Regras fixas que organizam a entrega e o código de rastreio."""

from dataclasses import dataclass

from desafio.ficha import Aviso, CampoOrganizado, campo_como_escrito

NAO_SE_APLICA = "não se aplica"
NAO_INFORMADO = "não informado"
ENTREGAS = {
    "loja": ("Loja", NAO_SE_APLICA),
    "presencial": ("Loja", NAO_SE_APLICA),
    "ela veio buscar": ("Loja", NAO_SE_APLICA),
    "correios": ("Entrega", "Correios"),
    "sedex": ("Entrega", "Sedex"),
    "motoboy": ("Entrega", "Motoboy"),
}
ENTREGAS_COM_RASTREIO = ("Correios", "Sedex")


@dataclass(frozen=True)
class Entrega:
    """Os três campos organizados da entrega.

    Attributes:
        entrega_ou_loja: Loja ou Entrega.
        como_entregou: Correios, Sedex, Motoboy ou "não se aplica".
        rastreio: O código de rastreio, "não se aplica" ou "não informado".
    """

    entrega_ou_loja: CampoOrganizado
    como_entregou: CampoOrganizado
    rastreio: CampoOrganizado


def organizar_rastreio(como_entregou: str, rastreio: str) -> CampoOrganizado:
    """Organiza o código de rastreio pelo jeito de entregar.

    Args:
        como_entregou: O jeito de entregar já organizado.
        rastreio: O que ela escreveu em "rastreio".

    Returns:
        "não se aplica" fora de Correios e Sedex; o código escrito; ou "não
        informado" quando o código não foi anotado.
    """
    if como_entregou not in ENTREGAS_COM_RASTREIO:
        return CampoOrganizado(
            valor=NAO_SE_APLICA,
            aviso=Aviso(
                tipo="escrito", motivo="Só Correios e Sedex têm código de rastreio."
            ),
        )
    if rastreio.strip():
        return campo_como_escrito(rastreio.strip())
    return CampoOrganizado(
        valor=NAO_INFORMADO,
        aviso=Aviso(tipo="escrito", motivo="O código de rastreio não foi anotado."),
    )


def organizar_entrega(texto: str, rastreio: str, onde_conferir: str) -> Entrega:
    """Organiza a entrega em duas colunas e o rastreio.

    Args:
        texto: O que ela escreveu em "entrega ou loja".
        rastreio: O que ela escreveu em "rastreio".
        onde_conferir: Onde a Maria confere, pela forma de pagamento.

    Returns:
        Os três campos; todos vazios e a confirmar quando a entrega está vazia
        ou não é uma das conhecidas.
    """
    limpo = texto.strip()
    if limpo.lower() in ENTREGAS:
        entrega_ou_loja, como_entregou = ENTREGAS[limpo.lower()]
        aviso = Aviso(tipo="escrito", motivo=f'Ela escreveu "{limpo}".')
        return Entrega(
            entrega_ou_loja=CampoOrganizado(valor=entrega_ou_loja, aviso=aviso),
            como_entregou=CampoOrganizado(valor=como_entregou, aviso=aviso),
            rastreio=organizar_rastreio(como_entregou, rastreio),
        )
    motivo = (
        "Ela não escreveu se foi na loja ou entregue."
        if not limpo
        else f'Ela escreveu "{limpo}" na entrega, e a planilha não diz o que isso '
        "quer dizer."
    )
    a_confirmar = CampoOrganizado(
        valor="",
        aviso=Aviso(tipo="a confirmar", motivo=motivo, onde_conferir=onde_conferir),
    )
    return Entrega(
        entrega_ou_loja=a_confirmar, como_entregou=a_confirmar, rastreio=a_confirmar
    )
