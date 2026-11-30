"""Lê, monta, grava, procura e soma as vendas que a tela mostra, sem Streamlit."""

import os
import unicodedata
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

from openpyxl import Workbook, load_workbook

from desafio.entrega import NAO_SE_APLICA, organizar_rastreio
from desafio.pagamento import (
    BANDEIRA_NAO_INFORMADA,
    CARTAO_DE_CREDITO,
    CARTAO_DE_DEBITO,
    NAO_FOI_NO_CARTAO,
)
from desafio.planilha import (
    COLUNAS_DAS_VENDAS,
    DADOS,
    DATA_DUVIDOSA,
    NAO,
    SIM,
    linha_das_vendas,
    organizar,
)
from desafio.tipo import DEVOLUCAO, VENDA
from desafio.valor import formatar_reais, ler_reais

VENDAS = DADOS / "vendas.xlsx"
VENDAS_NOVAS = DADOS / "vendas_novas.xlsx"
BRASIL = ZoneInfo("America/Sao_Paulo")
NUMERO = "Número"
COLUNAS_DO_ARQUIVO = (NUMERO, *COLUNAS_DAS_VENDAS)
LINHA_DA_VENDA_NOVA = "nova"
LOJA = "Loja"
ENTREGA = "Entrega"
OUTRA_ENTREGA = "Outra"

Venda = dict[str, str]


@dataclass(frozen=True)
class EscolhasDaVenda:
    """O que a Maria escolheu na tela para registrar uma anotação.

    Attributes:
        dia: O dia da venda.
        produto: O que foi vendido.
        pra_quem: Para quem foi vendido; pode ficar vazio.
        valor: Quanto foi.
        como_pagou: Pix, Dinheiro, Cartão de crédito, Cartão de débito ou Fiado.
        bandeira_do_cartao: A bandeira, só no cartão; vazia quando não escolhida.
        vezes: Em quantas vezes, só no crédito.
        entrega_ou_loja: Loja ou Entrega.
        como_entregou: Correios, Sedex, Motoboy ou Outra, só na entrega.
        como_foi_a_outra: Como foi a entrega, quando ela escolhe Outra.
        rastreio: O código de rastreio, só em Correios e Sedex.
        observacao: O que mais ela quis anotar.
        tipo: Venda, Devolução ou Compra de estoque.
        frete: O valor do frete, só na venda entregue.
        quantidade: Quantos itens, só na compra de estoque.
    """

    dia: date
    produto: str
    pra_quem: str
    valor: Decimal
    como_pagou: str
    bandeira_do_cartao: str = ""
    vezes: str = ""
    entrega_ou_loja: str = LOJA
    como_entregou: str = ""
    como_foi_a_outra: str = ""
    rastreio: str = ""
    observacao: str = ""
    tipo: str = VENDA
    frete: Decimal | None = None
    quantidade: int | None = None


@dataclass(frozen=True)
class Total:
    """Quanto ela vendeu num período.

    Attributes:
        valor: A soma dos valores das vendas, sem o frete.
        quantidade: Quantas vendas há no período.
        com_data_duvidosa: Quantas dessas vendas têm a data duvidosa.
        sem_valor: Quantas dessas vendas estão sem valor e ficaram fora da soma.
        devolucoes: Quantas devoluções há no período.
        devolvido: A soma do que ela devolveu, sem sinal.
        com_frete: Quantas vendas do período têm frete.
        frete: A soma dos fretes, que não entra no valor.
        devolucoes_sem_valor: Quantas devoluções não têm um valor que dê para ler.
    """

    valor: Decimal
    quantidade: int
    com_data_duvidosa: int
    sem_valor: int
    devolucoes: int = 0
    devolvido: Decimal = Decimal(0)
    com_frete: int = 0
    frete: Decimal = Decimal(0)
    devolucoes_sem_valor: int = 0

    @property
    def ficou(self) -> Decimal:
        """O total vendido menos o que foi devolvido."""
        return self.valor - self.devolvido


def vendas_antigas(caminho: Path) -> list[Venda]:
    """Organiza a planilha original e devolve as anotações como na aba de vendas.

    Args:
        caminho: O arquivo .xlsx original, que nunca é alterado.

    Returns:
        Uma venda por anotação, na ordem da planilha, com as colunas de
        COLUNAS_DAS_VENDAS.
    """
    return [
        dict(zip(COLUNAS_DAS_VENDAS, map(str, linha_das_vendas(ficha))))
        for ficha in organizar(caminho)
    ]


def texto_da_celula(valor: object) -> str:
    """Escreve o valor de uma célula como texto.

    Args:
        valor: O valor da célula.

    Returns:
        O valor em texto; vazio quando a célula está vazia.
    """
    return "" if valor is None else str(valor)


def numerar(vendas: Sequence[Venda]) -> list[Venda]:
    """Dá um número às vendas que ainda não têm, depois do maior número usado.

    Args:
        vendas: As vendas.

    Returns:
        As vendas na mesma ordem, cada uma com o seu número.
    """
    usados = [int(venda[NUMERO]) for venda in vendas if venda.get(NUMERO)]
    proximo = max(usados, default=0) + 1
    numeradas = []
    for venda in vendas:
        if not venda.get(NUMERO):
            venda = venda | {NUMERO: str(proximo)}
            proximo += 1
        numeradas.append(venda)
    return numeradas


def ler_vendas(caminho: Path) -> list[Venda]:
    """Lê as vendas do arquivo único, cada uma com o seu número.

    Args:
        caminho: O arquivo das vendas.

    Returns:
        As vendas na ordem do arquivo; vazio se o arquivo não existe.
    """
    if not caminho.exists():
        return []
    pasta = load_workbook(caminho, read_only=True)
    linhas = pasta.worksheets[0].iter_rows(values_only=True)
    cabecalho = [str(valor) for valor in next(linhas)]
    vendas = [dict(zip(cabecalho, map(texto_da_celula, linha))) for linha in linhas]
    pasta.close()
    return numerar(vendas)


def gravar_arquivo_das_vendas(vendas: Sequence[Venda], caminho: Path) -> None:
    """Grava todas as vendas no arquivo, no lugar do que estava lá.

    Grava primeiro num arquivo temporário e só depois troca pelo verdadeiro,
    para o arquivo nunca ficar pela metade.

    Args:
        vendas: As vendas, com as colunas de COLUNAS_DO_ARQUIVO.
        caminho: O arquivo das vendas.
    """
    pasta = Workbook()
    aba = pasta.worksheets[0]
    aba.title = "Vendas"
    aba.append(COLUNAS_DO_ARQUIVO)
    for venda in vendas:
        aba.append([venda.get(coluna, "") for coluna in COLUNAS_DO_ARQUIVO])
    temporario = caminho.with_name(f"{caminho.name}.tmp")
    pasta.save(temporario)
    os.replace(temporario, caminho)


def gravar_venda_nova(venda: Venda, caminho: Path) -> None:
    """Acrescenta uma venda ao fim do arquivo das vendas, com o próximo número.

    Args:
        venda: A venda, com as colunas de COLUNAS_DAS_VENDAS.
        caminho: O arquivo das vendas.
    """
    gravar_arquivo_das_vendas(numerar([*ler_vendas(caminho), venda]), caminho)


def criar_arquivo_das_vendas(caminho: Path, original: Path, vendas_novas: Path) -> None:
    """Cria o arquivo único das vendas, quando ele ainda não existe.

    O arquivo recebe as vendas antigas, organizadas a partir da planilha
    original, e depois as vendas novas que já estavam gravadas.

    Args:
        caminho: O arquivo único das vendas.
        original: A planilha original, que nunca é alterada.
        vendas_novas: O arquivo antigo das vendas registradas pela tela.
    """
    if not caminho.exists():
        novas = [
            {coluna: valor for coluna, valor in venda.items() if coluna != NUMERO}
            for venda in ler_vendas(vendas_novas)
        ]
        todas = [*vendas_antigas(original), *novas]
        gravar_arquivo_das_vendas(numerar(todas), caminho)


def bandeira_e_vezes(escolhas: EscolhasDaVenda) -> tuple[str, str]:
    """Organiza a bandeira e as vezes pela forma de pagamento.

    Args:
        escolhas: O que ela escolheu na tela.

    Returns:
        A bandeira e as vezes: "não foi no cartão" fora do cartão; no débito, 1
        vez; no crédito, as vezes escolhidas.
    """
    if escolhas.como_pagou not in (CARTAO_DE_CREDITO, CARTAO_DE_DEBITO):
        return NAO_FOI_NO_CARTAO, NAO_FOI_NO_CARTAO
    bandeira = escolhas.bandeira_do_cartao or BANDEIRA_NAO_INFORMADA
    if escolhas.como_pagou == CARTAO_DE_DEBITO:
        return bandeira, "1"
    return bandeira, escolhas.vezes


def como_entregou_e_rastreio(escolhas: EscolhasDaVenda) -> tuple[str, str]:
    """Organiza o "como entregou" e o rastreio pela entrega escolhida.

    Args:
        escolhas: O que ela escolheu na tela.

    Returns:
        Na loja, "não se aplica" nos dois; em Outra, o que ela escreveu; o
        rastreio só em Correios e Sedex, e "não informado" quando vazio.
    """
    if escolhas.entrega_ou_loja == LOJA:
        return NAO_SE_APLICA, NAO_SE_APLICA
    como_entregou = escolhas.como_entregou
    if como_entregou == OUTRA_ENTREGA and escolhas.como_foi_a_outra.strip():
        como_entregou = f"{OUTRA_ENTREGA}: {escolhas.como_foi_a_outra.strip()}"
    rastreio = organizar_rastreio(escolhas.como_entregou, escolhas.rastreio)
    return como_entregou, rastreio.valor


def frete_da_venda(escolhas: EscolhasDaVenda) -> str:
    """Escreve o frete, que só existe na venda entregue.

    Args:
        escolhas: O que ela escolheu na tela.

    Returns:
        O frete com vírgula; vazio sem frete ou fora da venda entregue.
    """
    entregue = escolhas.tipo == VENDA and escolhas.entrega_ou_loja == ENTREGA
    return formatar_reais(escolhas.frete) if entregue and escolhas.frete else ""


def montar_venda_nova(escolhas: EscolhasDaVenda) -> Venda:
    """Monta a anotação nova com as colunas e os valores da planilha organizada.

    Args:
        escolhas: O que ela escolheu na tela.

    Returns:
        A anotação, com a data de certeza e a linha "nova". A devolução fica com
        o valor negativo; a devolução e a compra ficam sem entrega.
    """
    bandeira, vezes = bandeira_e_vezes(escolhas)
    entrega_ou_loja = escolhas.entrega_ou_loja
    como_entregou, rastreio = NAO_SE_APLICA, NAO_SE_APLICA
    if escolhas.tipo == VENDA:
        como_entregou, rastreio = como_entregou_e_rastreio(escolhas)
    else:
        entrega_ou_loja = NAO_SE_APLICA
    valor = -escolhas.valor if escolhas.tipo == DEVOLUCAO else escolhas.valor
    valores = (
        f"{escolhas.dia:%d/%m/%Y}",
        NAO,
        escolhas.tipo,
        escolhas.produto.strip(),
        "" if escolhas.quantidade is None else str(escolhas.quantidade),
        escolhas.pra_quem.strip(),
        formatar_reais(valor),
        frete_da_venda(escolhas),
        escolhas.como_pagou,
        bandeira,
        vezes,
        entrega_ou_loja,
        como_entregou,
        rastreio,
        escolhas.observacao.strip(),
        LINHA_DA_VENDA_NOVA,
    )
    return dict(zip(COLUNAS_DAS_VENDAS, valores, strict=True))


def sem_acento(texto: str) -> str:
    """Tira os acentos e deixa minúsculo, para a busca achar "lenco" e "lenço".

    Args:
        texto: O texto a simplificar.

    Returns:
        O texto sem acentos, em letras minúsculas.
    """
    decomposto = unicodedata.normalize("NFKD", texto)
    return "".join(
        letra for letra in decomposto if not unicodedata.combining(letra)
    ).lower()


def achar_posicoes(vendas: Sequence[Venda], palavra: str, tipo: str = "") -> list[int]:
    """Acha onde estão as vendas que têm a palavra, sem ligar para acento.

    Args:
        vendas: As vendas.
        palavra: O que ela escreveu na busca.
        tipo: Só os lançamentos deste tipo; todos, quando vazio.

    Returns:
        A posição de cada venda achada na lista; todas as do tipo, quando a
        palavra está vazia.
    """
    procurada = sem_acento(palavra.strip())
    return [
        posicao
        for posicao, venda in enumerate(vendas)
        if (not tipo or venda["Tipo"] == tipo)
        and any(procurada in sem_acento(valor) for valor in venda.values())
    ]


def corrigir_vendas(
    vendas: Sequence[Venda],
    mostradas: Sequence[str],
    corrigidas: Mapping[int, Mapping[str, object]],
    apagadas: Sequence[int],
) -> list[Venda]:
    """Aplica as correções e as vendas apagadas na tabela da tela.

    Cada linha da tabela é achada pelo número da venda, não pela posição. A
    data corrigida para uma data válida deixa de ser duvidosa.

    Args:
        vendas: Todas as vendas.
        mostradas: O número da venda de cada linha mostrada na tabela.
        corrigidas: As colunas mudadas em cada linha da tabela.
        apagadas: As linhas apagadas da tabela.

    Returns:
        Todas as vendas, com as correções e sem as apagadas.
    """
    corrigidas_por_numero = {
        mostradas[linha]: colunas for linha, colunas in corrigidas.items()
    }
    apagadas_por_numero = {mostradas[linha] for linha in apagadas}
    resultado = []
    for venda in vendas:
        if venda[NUMERO] in apagadas_por_numero:
            continue
        colunas = corrigidas_por_numero.get(venda[NUMERO], {})
        corrigida = venda | {
            coluna: texto_da_celula(valor) for coluna, valor in colunas.items()
        }
        if "Data" in colunas and ler_data(corrigida["Data"]) is not None:
            corrigida[DATA_DUVIDOSA] = NAO
        resultado.append(corrigida)
    return resultado


def datas_para_conferir(
    mostradas: Sequence[str],
    corrigidas: Mapping[int, Mapping[str, object]],
    hoje: date,
) -> list[str]:
    """Acha as datas corrigidas que não podem ser salvas.

    Args:
        mostradas: O número da venda de cada linha mostrada na tabela.
        corrigidas: As colunas mudadas em cada linha da tabela.
        hoje: O dia de hoje.

    Returns:
        O número das vendas com a data corrigida vazia, fora do formato
        DD/MM/AAAA ou depois de hoje.
    """
    return [
        mostradas[linha]
        for linha, colunas in corrigidas.items()
        if "Data" in colunas
        and ((dia := ler_data(texto_da_celula(colunas["Data"]))) is None or dia > hoje)
    ]


def salvar_correcoes(
    caminho: Path,
    mostradas: Sequence[str],
    corrigidas: Mapping[int, Mapping[str, object]],
    apagadas: Sequence[int],
) -> None:
    """Lê o arquivo na hora de salvar, aplica as correções e grava.

    Args:
        caminho: O arquivo das vendas.
        mostradas: O número da venda de cada linha mostrada na tabela.
        corrigidas: As colunas mudadas em cada linha da tabela.
        apagadas: As linhas apagadas da tabela.
    """
    vendas = corrigir_vendas(ler_vendas(caminho), mostradas, corrigidas, apagadas)
    gravar_arquivo_das_vendas(vendas, caminho)


def precos_sugeridos(vendas: Sequence[Venda]) -> dict[str, Decimal]:
    """Acha o preço de cada produto: o valor mais comum nas suas vendas.

    Args:
        vendas: As vendas.

    Returns:
        O preço de cada produto, com os produtos em ordem alfabética.
    """
    valores: defaultdict[str, list[Decimal]] = defaultdict(list)
    for venda in vendas:
        valor = ler_reais(venda["Valor"])
        if venda["Tipo"] == VENDA and venda["Produto"] and valor is not None:
            valores[venda["Produto"]].append(valor)
    return {
        produto: Counter(valores[produto]).most_common(1)[0][0]
        for produto in sorted(valores, key=sem_acento)
    }


def dia_no_brasil(agora: datetime) -> date:
    """Diz que dia é no horário de Brasília.

    Args:
        agora: Um momento, com o fuso horário.

    Returns:
        O dia desse momento no horário de Brasília.
    """
    return agora.astimezone(BRASIL).date()


def hoje() -> date:
    """Diz que dia é hoje no horário de Brasília, seja qual for o do servidor.

    Returns:
        O dia de hoje no Brasil.
    """
    return dia_no_brasil(datetime.now(UTC))


def ler_data(texto: str) -> date | None:
    """Lê uma data DD/MM/AAAA da coluna Data.

    Args:
        texto: A data como está na coluna.

    Returns:
        A data, ou None quando a coluna está vazia ou não é uma data.
    """
    try:
        return datetime.strptime(texto, "%d/%m/%Y").date()
    except ValueError:
        return None


def meses_com_vendas(vendas: Sequence[Venda]) -> list[tuple[int, int]]:
    """Lista os meses que têm venda ou devolução com data.

    Args:
        vendas: As vendas.

    Returns:
        O ano e o mês de cada um desses meses, do mais antigo para o mais novo.
    """
    datas = (
        ler_data(venda["Data"])
        for venda in vendas
        if venda["Tipo"] in (VENDA, DEVOLUCAO)
    )
    return sorted({(dia.year, dia.month) for dia in datas if dia is not None})


def total_vendido(vendas: Sequence[Venda], inicio: date, fim: date) -> Total:
    """Soma as vendas de um período e, à parte, as devoluções e os fretes.

    A compra de estoque fica fora.

    Args:
        vendas: As vendas.
        inicio: O primeiro dia do período.
        fim: O último dia do período.

    Returns:
        A soma, a quantidade, quantas têm a data duvidosa, quantas estão sem valor,
        as devoluções e os fretes.
    """
    do_periodo = [
        venda
        for venda in vendas
        if (dia := ler_data(venda["Data"])) is not None and inicio <= dia <= fim
    ]
    no_periodo = [venda for venda in do_periodo if venda["Tipo"] == VENDA]
    devolucoes = [venda for venda in do_periodo if venda["Tipo"] == DEVOLUCAO]
    valores = [ler_reais(venda["Valor"]) for venda in no_periodo]
    devolvidos = [ler_reais(venda["Valor"]) for venda in devolucoes]
    fretes = [
        frete
        for venda in no_periodo
        if (frete := ler_reais(venda.get("Frete", ""))) is not None
    ]
    return Total(
        valor=sum((valor for valor in valores if valor is not None), Decimal(0)),
        quantidade=len(no_periodo),
        com_data_duvidosa=sum(venda[DATA_DUVIDOSA] == SIM for venda in no_periodo),
        sem_valor=valores.count(None),
        devolucoes=len(devolucoes),
        devolvido=sum(
            (abs(valor) for valor in devolvidos if valor is not None), Decimal(0)
        ),
        com_frete=len(fretes),
        frete=sum(fretes, Decimal(0)),
        devolucoes_sem_valor=devolvidos.count(None),
    )


def contar_sem_data(vendas: Sequence[Venda]) -> int:
    """Conta as vendas sem data, que não entram em nenhum período.

    Args:
        vendas: As vendas.

    Returns:
        Quantas vendas estão sem data.
    """
    return sum(
        venda["Tipo"] == VENDA and ler_data(venda["Data"]) is None for venda in vendas
    )
