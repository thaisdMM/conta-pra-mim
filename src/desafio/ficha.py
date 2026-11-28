"""A ficha de um lançamento: cada campo da linha pelo nome, com o seu aviso."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Literal

from openpyxl import load_workbook

TipoDoAviso = Literal["escrito", "deduzido", "a confirmar"]

COLUNA_DA_DATA = "data"
COLUNAS_DOS_CAMPOS = {
    "produto": "oq vendeu",
    "pra_quem": "pra quem",
    "valor": "valor",
    "como_pagou": "como pagou",
    "cartao": "cartao",
    "vezes": "vezes",
    "entrega_ou_loja": "entrega ou loja",
    "rastreio": "rastreio",
    "observacao": "obs",
}


class Volta(Enum):
    """As voltas que acham as datas fora da ordem, da mais grave para a menos."""

    MES_FORA_DO_PERIODO = "Mês fora do período da planilha"
    MES_DIFERENTE_DAS_DATAS_EM_VOLTA = "Mês diferente das datas de cima e de baixo"
    DIA_FORA_DA_ORDEM = "Dia fora da ordem no mesmo mês"


@dataclass(frozen=True)
class Aviso:
    """De onde veio o valor de um campo.

    Attributes:
        tipo: "escrito", "deduzido" ou "a confirmar".
        motivo: Uma frase simples dizendo de onde veio o valor.
        onde_conferir: O lugar em que a Maria pode achar a resposta.
    """

    tipo: TipoDoAviso
    motivo: str
    onde_conferir: str = ""


@dataclass(frozen=True)
class CampoOrganizado:
    """Um campo da ficha, com o valor organizado e o aviso.

    Attributes:
        valor: O valor organizado, em texto.
        aviso: De onde veio o valor.
    """

    valor: str
    aviso: Aviso


@dataclass(frozen=True)
class DataOrganizada:
    """A data da ficha, com o aviso e a volta em que foi achada fora da ordem.

    Attributes:
        valor: A data em DD/MM/AAAA, ou vazio quando não há como deduzir.
        aviso: De onde veio a data.
        volta: A volta em que a data foi achada fora da ordem, se foi.
        outras_possiveis: Outras datas possíveis, em DD/MM/AAAA.
    """

    valor: str
    aviso: Aviso
    volta: Volta | None = None
    outras_possiveis: tuple[str, ...] = ()

    @property
    def duvidosa(self) -> bool:
        """Diz se a data foi deduzida ou achada fora da ordem.

        Returns:
            True quando a data é marcada como duvidosa na tabela.
        """
        return self.aviso.tipo != "escrito" or self.volta is not None


@dataclass(frozen=True)
class LinhaOriginal:
    """Uma linha da planilha original, como a Maria escreveu.

    Attributes:
        linha: O número da linha no Excel.
        colunas: O texto de cada coluna, com o cabeçalho como chave.
    """

    linha: int
    colunas: dict[str, str]


@dataclass(frozen=True)
class Ficha:
    """Um lançamento, com cada campo pelo nome e o seu aviso.

    Attributes:
        linha: O número da linha no Excel.
        original: O texto de cada coluna, como a Maria escreveu.
        data: A data organizada.
        produto: O que foi vendido.
        pra_quem: Para quem foi vendido.
        valor: Quanto foi.
        como_pagou: A forma de pagamento.
        cartao: A bandeira do cartão.
        vezes: Em quantas vezes.
        entrega_ou_loja: Se foi entregue ou na loja.
        rastreio: O código de rastreio.
        observacao: A observação da Maria.
    """

    linha: int
    original: dict[str, str]
    data: DataOrganizada
    produto: CampoOrganizado
    pra_quem: CampoOrganizado
    valor: CampoOrganizado
    como_pagou: CampoOrganizado
    cartao: CampoOrganizado
    vezes: CampoOrganizado
    entrega_ou_loja: CampoOrganizado
    rastreio: CampoOrganizado
    observacao: CampoOrganizado


def ler_linhas(caminho: Path) -> list[LinhaOriginal]:
    """Lê a primeira aba da planilha, deixando de fora as linhas vazias.

    Args:
        caminho: O arquivo .xlsx original, que nunca é alterado.

    Returns:
        As linhas com algum texto, com o número da linha no Excel e o texto
        como a Maria escreveu.
    """
    pasta = load_workbook(caminho, read_only=True)
    linhas = pasta.worksheets[0].iter_rows(values_only=True)
    cabecalho = [str(valor).strip() for valor in next(linhas)]
    lidas = []
    for numero, valores in enumerate(linhas, start=2):
        textos = ["" if valor is None else str(valor) for valor in valores]
        if any(texto.strip() for texto in textos):
            lidas.append(LinhaOriginal(numero, dict(zip(cabecalho, textos))))
    pasta.close()
    return lidas


def campo_como_escrito(texto: str) -> CampoOrganizado:
    """Monta um campo que fica como a Maria escreveu.

    Args:
        texto: O texto da coluna.

    Returns:
        O campo com o texto sem mudança e o aviso "escrito".
    """
    return CampoOrganizado(
        valor=texto, aviso=Aviso(tipo="escrito", motivo="Como ela escreveu.")
    )


def montar_ficha(linha: LinhaOriginal, data: DataOrganizada) -> Ficha:
    """Monta a ficha de uma linha, com a data já organizada.

    Args:
        linha: A linha original.
        data: A data organizada da linha.

    Returns:
        A ficha, com os outros campos como ela escreveu.
    """
    campos = {
        nome: campo_como_escrito(linha.colunas.get(coluna, ""))
        for nome, coluna in COLUNAS_DOS_CAMPOS.items()
    }
    return Ficha(linha=linha.linha, original=dict(linha.colunas), data=data, **campos)


def montar_fichas(
    linhas: Sequence[LinhaOriginal], datas: Mapping[int, DataOrganizada]
) -> list[Ficha]:
    """Monta uma ficha por linha, na ordem da planilha.

    Args:
        linhas: As linhas originais.
        datas: A data organizada de cada linha, pelo número da linha.

    Returns:
        As fichas.
    """
    return [montar_ficha(linha, datas[linha.linha]) for linha in linhas]
