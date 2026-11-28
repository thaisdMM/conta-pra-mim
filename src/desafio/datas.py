"""Regras fixas que organizam a data de cada lançamento, sem o LLM."""

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from desafio.ficha import Aviso, DataOrganizada, Volta

ANO_DA_PLANILHA = 2026
MESES_DA_PLANILHA = (8, 9)
DATA_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
DATA_COM_ANO = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4}|\d{2})")
DATA_SEM_ANO = re.compile(r"(\d{1,2})/(\d{1,2})")
DATA_POR_EXTENSO = re.compile(r"(\d{1,2}) de (\w+)")
NOMES_DOS_MESES = (
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
)
MESES_POR_EXTENSO = {
    nome: numero for numero, nome in enumerate(NOMES_DOS_MESES, start=1)
} | {"marco": 3}
PALAVRAS_DE_HOJE = ("hj", "hoje")
PALAVRAS_DE_ONTEM = ("ontem",)
DIAS_DA_SEMANA = {
    "segunda": 0,
    "terça": 1,
    "terca": 1,
    "quarta": 2,
    "quinta": 3,
    "sexta": 4,
    "sábado": 5,
    "sabado": 5,
    "domingo": 6,
}
NOMES_DOS_DIAS = (
    "segunda-feira",
    "terça-feira",
    "quarta-feira",
    "quinta-feira",
    "sexta-feira",
    "sábado",
    "domingo",
)


@dataclass(frozen=True)
class DataLida:
    """Uma data que a regra conseguiu ler do texto.

    Attributes:
        data: A data lida.
        aviso: De onde veio a data.
    """

    data: date
    aviso: Aviso


def formatar(data: date) -> str:
    """Escreve a data em DD/MM/AAAA.

    Args:
        data: A data.

    Returns:
        A data em texto, como 06/08/2026.
    """
    return data.strftime("%d/%m/%Y")


def leituras_possiveis(primeiro: int, segundo: int, ano: int) -> list[date]:
    """Lista as datas que existem lendo como dia/mês e como mês/dia.

    Args:
        primeiro: O primeiro número escrito.
        segundo: O segundo número escrito.
        ano: O ano.

    Returns:
        A leitura dia/mês primeiro e depois a mês/dia, sem repetir e só as
        datas que existem.
    """
    leituras: list[date] = []
    for dia, mes in ((primeiro, segundo), (segundo, primeiro)):
        try:
            leitura = date(ano, mes, dia)
        except ValueError:
            continue
        if leitura not in leituras:
            leituras.append(leitura)
    return leituras


def escolher_leitura(leituras: Sequence[date]) -> date:
    """Escolhe a leitura que cai nos meses da planilha.

    Args:
        leituras: As leituras possíveis, com a dia/mês primeiro.

    Returns:
        A única leitura nos meses da planilha; sem uma só, a leitura dia/mês.
    """
    no_periodo = [leitura for leitura in leituras if leitura.month in MESES_DA_PLANILHA]
    if len(no_periodo) == 1:
        return no_periodo[0]
    return leituras[0]


def motivo_das_leituras(texto: str, leituras: Sequence[date], escolhida: date) -> str:
    """Explica a escolha entre duas leituras da mesma data.

    Args:
        texto: A data como ela escreveu.
        leituras: As leituras possíveis.
        escolhida: A leitura escolhida.

    Returns:
        A frase com as duas leituras e a escolhida.
    """
    outras = " ou ".join(formatar(leitura) for leitura in leituras)
    meses = meses_da_planilha_em_texto()
    if escolhida.month in MESES_DA_PLANILHA:
        return (
            f"A data {texto} pode ser {outras}. Ficou {formatar(escolhida)}, "
            f"a que cai em {meses}, os meses da planilha."
        )
    return (
        f"A data {texto} pode ser {outras}. Nenhuma cai em {meses}, "
        f"os meses da planilha; ficou {formatar(escolhida)}, lida como dia/mês."
    )


def meses_da_planilha_em_texto() -> str:
    """Escreve os meses da planilha por extenso, para as frases.

    Returns:
        Os nomes dos meses de MESES_DA_PLANILHA, como "agosto ou setembro".
    """
    nomes = [NOMES_DOS_MESES[mes - 1] for mes in MESES_DA_PLANILHA]
    if len(nomes) == 1:
        return nomes[0]
    return f"{', '.join(nomes[:-1])} ou {nomes[-1]}"


def ler_data_iso(texto: str) -> DataLida | None:
    """Lê uma data escrita como AAAA-MM-DD.

    Args:
        texto: A data como ela escreveu, sem espaços nas pontas.

    Returns:
        A data escrita, ou None se o texto não está nesse formato.
    """
    achado = DATA_ISO.fullmatch(texto)
    if achado is None:
        return None
    try:
        data = date(int(achado[1]), int(achado[2]), int(achado[3]))
    except ValueError:
        return None
    motivo = f"A data estava escrita como {texto}; só mudou o formato."
    return DataLida(data, Aviso(tipo="escrito", motivo=motivo))


def ler_data_com_ano(texto: str) -> DataLida | None:
    """Lê uma data com ano, como 17/08/2026 ou 8/16/26.

    Args:
        texto: A data como ela escreveu, sem espaços nas pontas.

    Returns:
        A data, escrita quando só há uma leitura e deduzida quando há duas; ou
        None se o texto não está nesse formato.
    """
    achado = DATA_COM_ANO.fullmatch(texto)
    if achado is None:
        return None
    ano = int(achado[3])
    if ano < 100:
        ano += 2000
    leituras = leituras_possiveis(int(achado[1]), int(achado[2]), ano)
    if not leituras:
        return None
    escolhida = escolher_leitura(leituras)
    if len(leituras) == 1:
        motivo = f"A data estava escrita como {texto}; só mudou o formato."
        return DataLida(escolhida, Aviso(tipo="escrito", motivo=motivo))
    motivo = motivo_das_leituras(texto, leituras, escolhida)
    return DataLida(escolhida, Aviso(tipo="deduzido", motivo=motivo))


def motivo_do_ano(texto: str) -> str:
    """Explica o ano posto numa data escrita sem ano.

    Args:
        texto: A data como ela escreveu.

    Returns:
        A frase com o ano posto.
    """
    return (
        f"A data {texto} estava sem ano; ficou {ANO_DA_PLANILHA}, o ano das "
        "datas escritas com ano."
    )


def ler_data_sem_ano(texto: str) -> DataLida | None:
    """Lê uma data sem ano, como 28/08 ou 4/8.

    Args:
        texto: A data como ela escreveu, sem espaços nas pontas.

    Returns:
        A data deduzida com o ano da planilha, ou None se o texto não está
        nesse formato.
    """
    achado = DATA_SEM_ANO.fullmatch(texto)
    if achado is None:
        return None
    leituras = leituras_possiveis(int(achado[1]), int(achado[2]), ANO_DA_PLANILHA)
    if not leituras:
        return None
    escolhida = escolher_leitura(leituras)
    motivo = motivo_do_ano(texto)
    if len(leituras) > 1:
        motivo = f"{motivo} {motivo_das_leituras(texto, leituras, escolhida)}"
    return DataLida(escolhida, Aviso(tipo="deduzido", motivo=motivo))


def ler_data_por_extenso(texto: str) -> DataLida | None:
    """Lê uma data com o mês por extenso, como "12 de marco".

    Args:
        texto: A data como ela escreveu, sem espaços nas pontas.

    Returns:
        A data deduzida com o ano da planilha, ou None se o texto não está
        nesse formato.
    """
    achado = DATA_POR_EXTENSO.fullmatch(texto.lower())
    if achado is None or achado[2] not in MESES_POR_EXTENSO:
        return None
    try:
        data = date(ANO_DA_PLANILHA, MESES_POR_EXTENSO[achado[2]], int(achado[1]))
    except ValueError:
        return None
    return DataLida(data, Aviso(tipo="deduzido", motivo=motivo_do_ano(texto)))


def ler_data(texto: str) -> DataLida | None:
    """Lê a data escrita, em qualquer um dos formatos conhecidos.

    Args:
        texto: A data como ela escreveu.

    Returns:
        A data lida, ou None quando o texto não traz uma data, como "ontem".
    """
    limpo = texto.strip()
    for ler in (ler_data_iso, ler_data_com_ano, ler_data_sem_ano, ler_data_por_extenso):
        if (lida := ler(limpo)) is not None:
            return lida
    return None


def achar_mes_fora_do_periodo(datas: Mapping[int, date]) -> list[int]:
    """Acha as datas fora dos meses da planilha (primeira volta).

    Args:
        datas: As datas lidas, pelo número da linha.

    Returns:
        As linhas com o mês fora dos meses da planilha.
    """
    return sorted(
        linha for linha, data in datas.items() if data.month not in MESES_DA_PLANILHA
    )


def trechos_do_mesmo_mes(datas: Mapping[int, date]) -> list[list[int]]:
    """Junta as linhas seguidas que têm o mesmo mês.

    Args:
        datas: As datas, pelo número da linha.

    Returns:
        Os trechos, na ordem da planilha, cada um com as suas linhas.
    """
    trechos: list[list[int]] = []
    for linha in sorted(datas):
        if trechos and datas[trechos[-1][-1]].month == datas[linha].month:
            trechos[-1].append(linha)
        else:
            trechos.append([linha])
    return trechos


def achar_mes_diferente_das_vizinhas(datas: Mapping[int, date]) -> list[int]:
    """Acha os trechos de um mês entre vizinhas do outro mês (segunda volta).

    Tira primeiro o trecho mais curto (no empate, o de cima) e olha de novo,
    até não sobrar nenhum.

    Args:
        datas: As datas que sobraram da primeira volta, pelo número da linha.

    Returns:
        As linhas achadas.
    """
    restantes = dict(datas)
    achadas: list[int] = []
    while True:
        trechos = trechos_do_mesmo_mes(restantes)
        candidatos = [
            trechos[posicao]
            for posicao in range(1, len(trechos) - 1)
            if restantes[trechos[posicao - 1][0]].month
            == restantes[trechos[posicao + 1][0]].month
        ]
        if not candidatos:
            return sorted(achadas)
        trecho = min(candidatos, key=len)
        achadas.extend(trecho)
        for linha in trecho:
            del restantes[linha]


def achar_dia_fora_da_ordem(datas: Mapping[int, date]) -> list[int]:
    """Acha as datas que não ficam entre a de cima e a de baixo (terceira volta).

    Só olha a data quando a de cima é menor ou igual à de baixo. Tira as
    achadas e olha de novo, até não sobrar nenhuma.

    Args:
        datas: As datas que sobraram da segunda volta, pelo número da linha.

    Returns:
        As linhas achadas.
    """
    restantes = dict(datas)
    achadas: list[int] = []
    while True:
        linhas = sorted(restantes)
        rodada = [
            linhas[posicao]
            for posicao in range(1, len(linhas) - 1)
            if restantes[linhas[posicao - 1]] <= restantes[linhas[posicao + 1]]
            and not (
                restantes[linhas[posicao - 1]]
                <= restantes[linhas[posicao]]
                <= restantes[linhas[posicao + 1]]
            )
        ]
        if not rodada:
            return sorted(achadas)
        achadas.extend(rodada)
        for linha in rodada:
            del restantes[linha]


def achar_fora_da_ordem(datas: Mapping[int, date]) -> dict[int, Volta]:
    """Passa as três voltas, da mais grave para a menos grave.

    As linhas achadas numa volta não contam como vizinhas nas voltas seguintes.

    Args:
        datas: As datas lidas, pelo número da linha.

    Returns:
        A volta de cada linha achada, pelo número da linha.
    """
    voltas: dict[int, Volta] = {}
    restantes = dict(datas)
    for volta, achar in (
        (Volta.MES_FORA_DO_PERIODO, achar_mes_fora_do_periodo),
        (Volta.MES_DIFERENTE_DAS_VIZINHAS, achar_mes_diferente_das_vizinhas),
        (Volta.DIA_FORA_DA_ORDEM, achar_dia_fora_da_ordem),
    ):
        for linha in achar(restantes):
            voltas[linha] = volta
            del restantes[linha]
    return voltas


def data_acima(linha: int, datas: Mapping[int, date]) -> tuple[int, date] | None:
    """Acha a data mais perto acima da linha.

    Args:
        linha: O número da linha.
        datas: As datas que podem ser usadas, pelo número da linha.

    Returns:
        O número da linha e a data, ou None se não há data acima.
    """
    acima = [numero for numero in datas if numero < linha]
    if not acima:
        return None
    return max(acima), datas[max(acima)]


def data_abaixo(linha: int, datas: Mapping[int, date]) -> tuple[int, date] | None:
    """Acha a data mais perto abaixo da linha.

    Args:
        linha: O número da linha.
        datas: As datas que podem ser usadas, pelo número da linha.

    Returns:
        O número da linha e a data, ou None se não há data abaixo.
    """
    abaixo = [numero for numero in datas if numero > linha]
    if not abaixo:
        return None
    return min(abaixo), datas[min(abaixo)]


def sem_vizinhas(texto: str) -> DataOrganizada:
    """Monta a data de uma linha sem nenhuma data em volta.

    Args:
        texto: O que ela escreveu na data.

    Returns:
        A data vazia, a confirmar.
    """
    motivo = f'Não há datas em volta para deduzir a data "{texto.strip()}".'
    return DataOrganizada(valor="", aviso=Aviso(tipo="a confirmar", motivo=motivo))


def deduzir_hoje(
    linha: int,
    texto: str,
    todas: Mapping[int, date],
    voltas: Mapping[int, Volta],
) -> DataOrganizada:
    """Deduz "hj" pela data logo abaixo.

    Args:
        linha: O número da linha.
        texto: O que ela escreveu na data.
        todas: Todas as datas, até as fora da ordem, pelo número da linha.
        voltas: A volta de cada linha fora da ordem.

    Returns:
        A data de baixo, com a volta dela.
    """
    abaixo = data_abaixo(linha, todas)
    if abaixo is None:
        return sem_vizinhas(texto)
    numero, data = abaixo
    motivo = (
        f'Ela escreveu "{texto.strip()}". Ficou {formatar(data)}, a data da '
        f"anotação logo abaixo (linha {numero})."
    )
    return DataOrganizada(
        valor=formatar(data),
        aviso=Aviso(tipo="deduzido", motivo=motivo),
        volta=voltas.get(numero),
    )


def deduzir_ontem(
    linha: int,
    texto: str,
    todas: Mapping[int, date],
    voltas: Mapping[int, Volta],
) -> DataOrganizada:
    """Deduz "ontem" como o dia antes da data logo abaixo.

    Args:
        linha: O número da linha.
        texto: O que ela escreveu na data.
        todas: Todas as datas, até as fora da ordem e o "hj" já deduzido.
        voltas: A volta de cada linha fora da ordem.

    Returns:
        O dia antes da data de baixo, com a volta dela.
    """
    abaixo = data_abaixo(linha, todas)
    if abaixo is None:
        return sem_vizinhas(texto)
    numero, data = abaixo
    dia_antes = data - timedelta(days=1)
    motivo = (
        f'Ela escreveu "{texto.strip()}". Ficou {formatar(dia_antes)}, o dia '
        f"antes da anotação logo abaixo ({formatar(data)}, linha {numero})."
    )
    return DataOrganizada(
        valor=formatar(dia_antes),
        aviso=Aviso(tipo="deduzido", motivo=motivo),
        volta=voltas.get(numero),
    )


def deduzir_data_vazia(
    linha: int, texto: str, validas: Mapping[int, date]
) -> DataOrganizada:
    """Deduz a data de uma linha sem data pelas vizinhas.

    No mesmo mês, fica a mais antiga das duas; na virada do mês, a de baixo.

    Args:
        linha: O número da linha.
        texto: O que ela escreveu na data.
        validas: As datas que não estão fora da ordem, pelo número da linha.

    Returns:
        A data deduzida.
    """
    acima = data_acima(linha, validas)
    abaixo = data_abaixo(linha, validas)
    inicio = (
        "Estava sem data."
        if not texto.strip()
        else f'Não deu para ler a data "{texto.strip()}".'
    )
    vizinha = acima if acima is not None else abaixo
    if vizinha is None:
        return sem_vizinhas(texto)
    if acima is None or abaixo is None:
        numero, data = vizinha
        motivo = f"{inicio} Ficou {formatar(data)}, a data mais perto (linha {numero})."
    elif acima[1].month == abaixo[1].month:
        data = min(acima[1], abaixo[1])
        motivo = (
            f"{inicio} Ficou {formatar(data)}, a mais antiga das anotações de cima "
            f"({formatar(acima[1])}, linha {acima[0]}) e de baixo "
            f"({formatar(abaixo[1])}, linha {abaixo[0]}): às vezes a anotação "
            "é do dia anterior."
        )
    else:
        data = abaixo[1]
        motivo = (
            f"{inicio} Está na virada do mês, entre {formatar(acima[1])} (linha "
            f"{acima[0]}) e {formatar(abaixo[1])} (linha {abaixo[0]}). Ficou "
            f"{formatar(data)}: o mês de cima já tinha acabado, e é a data da "
            "anotação logo abaixo."
        )
    return DataOrganizada(
        valor=formatar(data), aviso=Aviso(tipo="deduzido", motivo=motivo)
    )


def dia_da_semana_ate(data: date, dia_da_semana: int) -> date:
    """Acha o dia da semana pedido na data ou antes dela.

    Args:
        data: A data de partida.
        dia_da_semana: O dia da semana, de 0 (segunda) a 6 (domingo).

    Returns:
        A data desse dia da semana.
    """
    return data - timedelta(days=(data.weekday() - dia_da_semana) % 7)


def dia_da_semana_mais_perto(data: date, dia_da_semana: int) -> date:
    """Acha o dia da semana pedido mais perto da data; no empate, o depois.

    Args:
        data: A data de partida.
        dia_da_semana: O dia da semana, de 0 (segunda) a 6 (domingo).

    Returns:
        A data desse dia da semana.
    """
    antes = dia_da_semana_ate(data, dia_da_semana)
    depois = data + timedelta(days=(dia_da_semana - data.weekday()) % 7)
    return antes if data - antes < depois - data else depois


def deduzir_dia_da_semana(
    linha: int,
    texto: str,
    validas: Mapping[int, date],
    todas: Mapping[int, date],
) -> DataOrganizada:
    """Deduz um dia da semana, como "segunda", pelas vizinhas.

    Fica o dia da semana antes da vizinha mais antiga. Entram como outras
    possíveis: o mesmo dia da semana seguinte e, para cada data fora da ordem
    entre as vizinhas, o dia da semana mais perto dela.

    Args:
        linha: O número da linha.
        texto: O que ela escreveu na data.
        validas: As datas que não estão fora da ordem, pelo número da linha.
        todas: Todas as datas, até as fora da ordem, pelo número da linha.

    Returns:
        A data deduzida, com as outras possíveis.
    """
    dia_da_semana = DIAS_DA_SEMANA[texto.strip().lower()]
    nome = NOMES_DOS_DIAS[dia_da_semana]
    acima = data_acima(linha, validas)
    abaixo = data_abaixo(linha, validas)
    vizinhas = [vizinha for vizinha in (acima, abaixo) if vizinha is not None]
    if not vizinhas:
        return sem_vizinhas(texto)
    mais_antiga = min(data for _, data in vizinhas)
    escolhida = dia_da_semana_ate(mais_antiga, dia_da_semana)
    seguinte = escolhida + timedelta(days=7)
    primeira = acima[0] if acima else linha
    ultima = abaixo[0] if abaixo else linha
    perto_das_fora: dict[date, date] = {}
    for numero in sorted(todas):
        if primeira < numero < ultima and numero not in validas:
            possivel = dia_da_semana_mais_perto(todas[numero], dia_da_semana)
            if possivel not in (escolhida, seguinte, *perto_das_fora):
                perto_das_fora[possivel] = todas[numero]
    outras = sorted({seguinte, *perto_das_fora})
    vizinhas_em_texto = " e ".join(
        f"{formatar(data)}, linha {numero}" for numero, data in vizinhas
    )
    motivo = (
        f'Ela escreveu "{texto.strip()}". Ficou {formatar(escolhida)}, a '
        f"{nome} antes das anotações de cima e de baixo ({vizinhas_em_texto}): "
        f"às vezes a anotação é do dia anterior. Também pode ser {formatar(seguinte)}, "
        f"a {nome} seguinte."
    )
    for possivel, data_fora in perto_das_fora.items():
        motivo += (
            f" Ou {formatar(possivel)}, a {nome} mais perto de "
            f"{formatar(data_fora)}, uma anotação fora da ordem logo acima ou logo abaixo."
        )
    return DataOrganizada(
        valor=formatar(escolhida),
        aviso=Aviso(tipo="deduzido", motivo=motivo),
        outras_possiveis=tuple(formatar(data) for data in outras),
    )


def deduzir_hoje_e_ontem(
    textos: Mapping[int, str],
    todas: Mapping[int, date],
    voltas: Mapping[int, Volta],
) -> dict[int, DataOrganizada]:
    """Deduz "hj" e "ontem", de baixo para cima.

    Cada data deduzida passa a valer como a data logo abaixo da linha de cima.

    Args:
        textos: O que ela escreveu na data, pelo número da linha.
        todas: Todas as datas lidas, até as fora da ordem.
        voltas: A volta de cada linha fora da ordem.

    Returns:
        A data deduzida de cada linha com "hj" ou "ontem".
    """
    datas = dict(todas)
    voltas_com_deduzidas = dict(voltas)
    deduzidas: dict[int, DataOrganizada] = {}
    for linha in sorted(textos, reverse=True):
        palavra = textos[linha].strip().lower()
        if palavra in PALAVRAS_DE_HOJE:
            deduzida = deduzir_hoje(linha, textos[linha], datas, voltas_com_deduzidas)
        elif palavra in PALAVRAS_DE_ONTEM:
            deduzida = deduzir_ontem(linha, textos[linha], datas, voltas_com_deduzidas)
        else:
            continue
        deduzidas[linha] = deduzida
        if deduzida.valor:
            datas[linha] = datetime.strptime(deduzida.valor, "%d/%m/%Y").date()
        if deduzida.volta is not None:
            voltas_com_deduzidas[linha] = deduzida.volta
    return deduzidas


def organizar_data_lida(lida: DataLida, volta: Volta | None) -> DataOrganizada:
    """Monta a data organizada de uma data que a regra leu.

    Args:
        lida: A data lida.
        volta: A volta em que a data foi achada fora da ordem, se foi.

    Returns:
        A data organizada, como lida.
    """
    return DataOrganizada(valor=formatar(lida.data), aviso=lida.aviso, volta=volta)


def organizar_datas(textos: Mapping[int, str]) -> dict[int, DataOrganizada]:
    """Organiza a data de cada lançamento pelas regras da planilha.

    Primeiro lê as datas escritas; depois passa as três voltas; por fim deduz
    "hj" e "ontem" (de baixo para cima, com as datas fora da ordem), os dias
    da semana e as datas vazias (sem as datas fora da ordem).

    Args:
        textos: O que ela escreveu na data, pelo número da linha.

    Returns:
        A data organizada de cada linha, pelo número da linha.
    """
    lidas = {
        linha: lida
        for linha, texto in textos.items()
        if (lida := ler_data(texto)) is not None
    }
    todas = {linha: lida.data for linha, lida in lidas.items()}
    voltas = achar_fora_da_ordem(todas)
    validas = {linha: data for linha, data in todas.items() if linha not in voltas}
    organizadas = {
        linha: organizar_data_lida(lida, voltas.get(linha))
        for linha, lida in lidas.items()
    }
    organizadas.update(deduzir_hoje_e_ontem(textos, todas, voltas))
    for linha in sorted(textos):
        if linha in organizadas:
            continue
        palavra = textos[linha].strip().lower()
        if palavra in DIAS_DA_SEMANA:
            organizadas[linha] = deduzir_dia_da_semana(
                linha, textos[linha], validas, todas
            )
        else:
            organizadas[linha] = deduzir_data_vazia(linha, textos[linha], validas)
    return dict(sorted(organizadas.items()))
