"""A tela da Maria: registrar uma venda, procurar e ver quanto vendeu.

Rodar: uv run streamlit run src/desafio/tela.py
"""

import calendar
from datetime import date, timedelta
from decimal import Decimal

import streamlit

from desafio.entrega import ENTREGAS_COM_RASTREIO
from desafio.pagamento import (
    CARTAO_DE_CREDITO,
    CARTAO_DE_DEBITO,
    FORMAS_FORA_DO_CARTAO,
)
from desafio.planilha import ORIGINAL
from desafio.valor import escrever_reais_na_tela
from desafio.vendas import (
    ENTREGA,
    LOJA,
    OUTRA_ENTREGA,
    VENDAS_NOVAS,
    EscolhasDaVenda,
    Venda,
    contar_sem_data,
    gravar_venda_nova,
    ler_vendas_novas,
    meses_com_vendas,
    montar_venda_nova,
    precos_sugeridos,
    procurar,
    total_vendido,
    vendas_antigas,
)

PIX, DINHEIRO, FIADO = FORMAS_FORA_DO_CARTAO
OUTRO_PRODUTO = "✏️ Outro"
NAO_SEI_A_BANDEIRA = "Não sei"
VENDA_SALVA = "venda_salva"
HOJE, ONTEM, OUTRO_DIA = "Hoje", "Ontem", "📅 Outro dia"
PAGAMENTOS = {
    PIX: "📱 Pix",
    DINHEIRO: "💵 Dinheiro",
    CARTAO_DE_CREDITO: "💳 Cartão de crédito",
    CARTAO_DE_DEBITO: "💳 Cartão de débito",
    FIADO: "📝 Fiado",
}
ENTREGAS = {LOJA: "🏪 Na loja", ENTREGA: "📦 Entregou"}
COMO_ENTREGOU = (*ENTREGAS_COM_RASTREIO, "Motoboy", OUTRA_ENTREGA)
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
ESTILO = """
<style>
html, body, [class*="st-"] { font-size: 21px; }
div[role="radiogroup"] label { padding: 8px 0; }
div[role="radiogroup"] label p { font-size: 22px; }
div.stButton button { font-size: 22px; min-height: 60px; }
h1 { font-size: 40px; }
</style>
"""


@streamlit.cache_data
def carregar_vendas_antigas() -> list[Venda]:
    """Organiza a planilha original uma vez só, enquanto a tela está aberta.

    Returns:
        As vendas antigas, organizadas pelas regras fixas.
    """
    return vendas_antigas(ORIGINAL)


def escolher(titulo: str, opcoes: list[str], chave: str) -> str | None:
    """Mostra as opções uma embaixo da outra, sem nenhuma escolhida.

    Args:
        titulo: O texto acima das opções.
        opcoes: As opções.
        chave: O nome do campo na tela.

    Returns:
        A opção escolhida, ou None quando ela ainda não escolheu.
    """
    return streamlit.radio(titulo, opcoes, index=None, key=chave)


def escolher_dia() -> date:
    """Mostra hoje, ontem e o calendário.

    Returns:
        O dia escolhido; hoje, se ela não mudar.
    """
    quando = streamlit.radio("Quando?", [HOJE, ONTEM, OUTRO_DIA], key="quando")
    if quando == ONTEM:
        return date.today() - timedelta(days=1)
    if quando == OUTRO_DIA:
        dia = streamlit.date_input("Escolha o dia", format="DD/MM/YYYY", key="dia")
        if isinstance(dia, date):
            return dia
    return date.today()


def mostrar_registro(precos: dict[str, Decimal]) -> None:
    """Mostra as escolhas da venda, o resumo e o botão de salvar.

    Args:
        precos: O preço sugerido de cada produto, em ordem alfabética.
    """
    if streamlit.session_state.get("produto"):
        streamlit.session_state.pop(VENDA_SALVA, None)
    if VENDA_SALVA in streamlit.session_state:
        streamlit.success(streamlit.session_state[VENDA_SALVA])
    streamlit.header("1. O que você vendeu?")
    escolha = escolher("Produto", [*precos, OUTRO_PRODUTO], "produto")
    produto = escolha or ""
    if escolha == OUTRO_PRODUTO:
        produto = streamlit.text_input("Escreva o que vendeu", key="outro_produto")
    preco = precos.get(produto, Decimal(0))
    valor = streamlit.number_input(
        "Valor (R$)",
        min_value=0.0,
        value=float(preco),
        step=1.0,
        format="%.2f",
        key=f"valor_{escolha}",
    )

    streamlit.header("2. Para quem?")
    pra_quem = streamlit.text_input("Nome da cliente (se souber)", key="pra_quem")

    streamlit.header("3. Quando?")
    dia = escolher_dia()

    streamlit.header("4. Como pagou?")
    como_pagou = streamlit.radio(
        "Pagamento",
        list(PAGAMENTOS),
        index=None,
        format_func=PAGAMENTOS.__getitem__,
        key="como_pagou",
    )
    bandeira: str | None = ""
    vezes = ""
    if como_pagou in (CARTAO_DE_CREDITO, CARTAO_DE_DEBITO):
        bandeira = escolher(
            "Bandeira", ["Visa", "Master", NAO_SEI_A_BANDEIRA], "bandeira"
        )
        if bandeira == NAO_SEI_A_BANDEIRA:
            bandeira = ""
    if como_pagou == CARTAO_DE_CREDITO:
        vezes = escolher("Em quantas vezes?", list("123456"), "vezes") or ""

    streamlit.header("5. Na loja ou entregou?")
    entrega_ou_loja = streamlit.radio(
        "Entrega",
        list(ENTREGAS),
        index=None,
        format_func=ENTREGAS.__getitem__,
        key="entrega_ou_loja",
    )
    como_entregou, como_foi_a_outra, rastreio = "", "", ""
    if entrega_ou_loja == ENTREGA:
        como_entregou = (
            escolher("Como entregou?", list(COMO_ENTREGOU), "como_entregou") or ""
        )
    if como_entregou == OUTRA_ENTREGA:
        como_foi_a_outra = streamlit.text_input("Como foi?", key="como_foi_a_outra")
    if como_entregou in ENTREGAS_COM_RASTREIO:
        rastreio = streamlit.text_input("Código de rastreio (se tiver)", key="rastreio")

    streamlit.header("6. Quer anotar mais alguma coisa?")
    observacao = streamlit.text_input("Observação (se quiser)", key="observacao")

    faltando = [
        nome
        for nome, campo in (
            ("o produto", produto),
            ("como pagou", como_pagou),
            ("em quantas vezes", vezes or como_pagou != CARTAO_DE_CREDITO),
            ("se foi na loja ou entregou", entrega_ou_loja),
            ("como entregou", como_entregou or entrega_ou_loja == LOJA),
        )
        if not campo
    ]
    if faltando:
        if streamlit.button(
            "✅ Salvar venda", type="primary", width="stretch", key="salvar"
        ):
            streamlit.warning("Falta escolher: " + ", ".join(faltando) + ".")
        return

    escolhas = EscolhasDaVenda(
        dia=dia,
        produto=produto,
        pra_quem=pra_quem or "",
        valor=Decimal(str(valor)),
        como_pagou=como_pagou or "",
        bandeira_do_cartao=bandeira or "",
        vezes=vezes,
        entrega_ou_loja=entrega_ou_loja or "",
        como_entregou=como_entregou,
        como_foi_a_outra=como_foi_a_outra or "",
        rastreio=rastreio or "",
        observacao=observacao or "",
    )
    nova = montar_venda_nova(escolhas)
    entrega = nova["Como entregou"] if entrega_ou_loja != LOJA else "na loja"
    cliente = nova["Pra quem"] or "cliente sem nome"
    resumo = (
        f"**{nova['Produto']}** para **{cliente}**, "
        f"**{escrever_reais_na_tela(escolhas.valor)}**, "
        f"no **{nova['Como pagou']}**, **{entrega}**, no dia **{nova['Data']}**."
    )
    streamlit.info(f"Confira: {resumo}")
    if streamlit.button(
        "✅ Salvar venda", type="primary", width="stretch", key="salvar"
    ):
        gravar_venda_nova(nova, VENDAS_NOVAS)
        for chave in list(streamlit.session_state):
            del streamlit.session_state[chave]
        streamlit.session_state[VENDA_SALVA] = f"✅ Venda salva: {resumo}"
        streamlit.rerun()


def mostrar_busca(vendas: list[Venda]) -> None:
    """Mostra a caixa de busca e a tabela das vendas achadas.

    Args:
        vendas: As vendas antigas e as novas.
    """
    streamlit.header("Procurar uma venda")
    palavra = streamlit.text_input(
        "Escreva um nome, um produto ou um código", type="search", key="procura"
    )
    achadas = procurar(vendas, palavra or "")
    if palavra:
        streamlit.write(f"Achei **{len(achadas)}** anotação(ões).")
    streamlit.dataframe(achadas, hide_index=True)


def mostrar_totais(vendas: list[Venda]) -> None:
    """Mostra quanto ela vendeu num mês ou entre duas datas.

    Args:
        vendas: As vendas antigas e as novas.
    """
    streamlit.header("Quanto eu vendi?")
    meses = {
        f"{NOMES_DOS_MESES[mes - 1].capitalize()} {ano}": (ano, mes)
        for ano, mes in meses_com_vendas(vendas)
    }
    escolha = escolher("Período", [*meses, "📅 Escolher as datas"], "periodo")
    if escolha is None:
        streamlit.info("Toque num mês ou escolha as datas.")
        return
    if escolha in meses:
        ano, mes = meses[escolha]
        inicio = date(ano, mes, 1)
        fim = date(ano, mes, calendar.monthrange(ano, mes)[1])
        nome = escolha
    else:
        intervalo = streamlit.date_input(
            "Do dia ... ao dia ...",
            value=(date.today().replace(day=1), date.today()),
            format="DD/MM/YYYY",
            key="intervalo",
        )
        if not isinstance(intervalo, tuple) or len(intervalo) != 2:
            streamlit.info("Escolha o primeiro e o último dia.")
            return
        inicio, fim = intervalo
        nome = f"de {inicio:%d/%m/%Y} a {fim:%d/%m/%Y}"

    total = total_vendido(vendas, inicio, fim)
    coluna_do_total, coluna_da_quantidade = streamlit.columns(2)
    coluna_do_total.metric(
        f"Total vendido em {nome}", escrever_reais_na_tela(total.valor)
    )
    coluna_da_quantidade.metric("Número de vendas", total.quantidade)
    streamlit.caption("Sem o frete, a compra de estoque e a devolução.")
    if total.com_data_duvidosa:
        streamlit.warning(
            f"{total.com_data_duvidosa} dessas vendas têm a data duvidosa."
        )
    if total.sem_valor:
        streamlit.warning(
            f"{total.sem_valor} venda(s) sem valor ficaram fora do total."
        )
    if quantas_sem_data := contar_sem_data(vendas):
        streamlit.warning(
            f"{quantas_sem_data} venda(s) sem data não entram em nenhum período."
        )


def main() -> None:
    """Monta a tela com as três abas."""
    streamlit.set_page_config(page_title="Vendas da Maria", page_icon="🛍️")
    streamlit.markdown(ESTILO, unsafe_allow_html=True)
    streamlit.title("Vendas da Maria")
    antigas = carregar_vendas_antigas()
    vendas = antigas + ler_vendas_novas(VENDAS_NOVAS)
    registrar, procurar_venda, quanto_vendi = streamlit.tabs(
        ["🛍️ Registrar venda", "🔎 Procurar venda", "💰 Quanto vendi"]
    )
    with registrar:
        mostrar_registro(precos_sugeridos(antigas))
    with procurar_venda:
        mostrar_busca(vendas)
    with quanto_vendi:
        mostrar_totais(vendas)


main()
