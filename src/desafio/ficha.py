"""A ficha de um lançamento: cada campo da linha pelo nome, com o seu aviso."""

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Literal

from openpyxl import load_workbook

TipoDoAviso = Literal["escrito", "separado", "deduzido", "a confirmar"]

COLUNA_DA_DATA = "data"
COLUNA_DO_PRODUTO = "oq vendeu"
COLUNA_DE_PRA_QUEM = "pra quem"
COLUNA_DO_VALOR = "valor"
COLUNA_DE_COMO_PAGOU = "como pagou"
COLUNA_DO_CARTAO = "cartao"
COLUNA_DAS_VEZES = "vezes"
COLUNA_DA_ENTREGA = "entrega ou loja"
COLUNA_DO_RASTREIO = "rastreio"
COLUNA_DA_OBSERVACAO = "obs"


class Volta(Enum):
    """As voltas que acham as datas fora da ordem, da mais grave para a menos."""

    MES_FORA_DO_PERIODO = "Mês fora do período da planilha"
    MES_DIFERENTE_DAS_DATAS_EM_VOLTA = "Mês diferente das datas de cima e de baixo"
    DIA_FORA_DA_ORDEM = "Dia fora da ordem no mesmo mês"


@dataclass(frozen=True)
class Aviso:
    """De onde veio o valor de um campo.

    Attributes:
        tipo: "escrito", "separado" (escrito junto e separado pelo código, sem
            marca na tabela), "deduzido" ou "a confirmar".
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
        ano_deduzido: Se a data foi escrita sem ano e ficou com o ano da planilha.
        dia_e_mes_trocaveis: Se a data existe lida como dia/mês e como mês/dia.
    """

    valor: str
    aviso: Aviso
    volta: Volta | None = None
    outras_possiveis: tuple[str, ...] = ()
    ano_deduzido: bool = False
    dia_e_mes_trocaveis: bool = False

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
        tipo: Venda, Compra de estoque ou Devolução.
        produto: O que foi vendido.
        pra_quem: Para quem foi vendido.
        valor: Quanto foi, sem o frete.
        frete: O valor da entrega.
        como_pagou: A forma de pagamento.
        bandeira_do_cartao: A bandeira do cartão.
        vezes: Em quantas vezes.
        entrega_ou_loja: Loja ou Entrega.
        como_entregou: Correios, Sedex, Motoboy ou "não se aplica".
        rastreio: O código de rastreio.
        observacao: A observação da Maria.
    """

    linha: int
    original: dict[str, str]
    data: DataOrganizada
    tipo: CampoOrganizado
    produto: CampoOrganizado
    pra_quem: CampoOrganizado
    valor: CampoOrganizado
    frete: CampoOrganizado
    como_pagou: CampoOrganizado
    bandeira_do_cartao: CampoOrganizado
    vezes: CampoOrganizado
    entrega_ou_loja: CampoOrganizado
    como_entregou: CampoOrganizado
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
