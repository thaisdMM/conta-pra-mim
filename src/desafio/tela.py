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
    VENDAS,
    VENDAS_NOVAS,
    EscolhasDaVenda,
    Venda,
    abrir_vendas,
    achar_posicoes,
    contar_sem_data,
    corrigir_vendas,
    gravar_venda_nova,
    gravar_vendas,
    meses_com_vendas,
    montar_venda_nova,
    precos_sugeridos,
    total_vendido,
)

PIX, DINHEIRO, FIADO = FORMAS_FORA_DO_CARTAO
OUTRO_PRODUTO = "✏️ Outro"
NAO_SEI_A_BANDEIRA = "Não sei"
VENDA_SALVA = "venda_salva"
CORRECOES_SALVAS = "correcoes_salvas"
COLUNAS_QUE_NAO_MUDAM = ["Data duvidosa", "Linha original"]
TIPO_DO_EXCEL = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
PARTE = "parte"
REGISTRAR, PROCURAR, QUANTO_VENDI = (
    "🛍️ Registrar venda",
    "🔎 Procurar venda",
    "💰 Quanto vendi",
)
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
IR_PARA_O_TOPO = """
<script>
setTimeout(() => {
  window.scrollTo({top: 0});
  document
    .querySelectorAll('[data-testid="stMain"], [data-testid="stAppViewContainer"]')
    .forEach((parte) => parte.scrollTo({top: 0}));
}, 300);
</script>
"""
ESTILO = """
<style>
html, body, [class*="st-"] { font-size: 21px; }
div[role="radiogroup"] label { padding: 8px 0; }
div[role="radiogroup"] label p { font-size: 22px; }
div.stButton button { font-size: 22px; min-height: 60px; }
h1 { font-size: 40px; }
h1#vendas-da-maria { font-size: 54px; }
</style>
"""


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
    if venda_salva := streamlit.session_state.pop(VENDA_SALVA, None):
        streamlit.success(venda_salva)
        streamlit.html(IR_PARA_O_TOPO, unsafe_allow_javascript=True)
    streamlit.header("1. O que você vendeu?")
    escolha = escolher("Produto", [*precos, OUTRO_PRODUTO], "produto")
    produto = escolha or ""
    if escolha == OUTRO_PRODUTO:
        produto = streamlit.text_input(
            "Escreva o que vendeu", placeholder="Ex.: brinco", key="outro_produto"
        )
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
    pra_quem = streamlit.text_input(
        "Nome da cliente (se souber)", placeholder="Ex.: Ana", key="pra_quem"
    )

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
        como_foi_a_outra = streamlit.text_input(
            "Como foi?", placeholder="Ex.: buscou em casa", key="como_foi_a_outra"
        )
    if como_entregou in ENTREGAS_COM_RASTREIO:
        rastreio = streamlit.text_input(
            "Código de rastreio (se tiver)",
            placeholder="Ex.: AA123456789BR",
            key="rastreio",
        )

    streamlit.header("6. Quer anotar mais alguma coisa?")
    observacao = streamlit.text_input(
        "Observação (se quiser)", placeholder="Escreva aqui", key="observacao"
    )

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
        gravar_venda_nova(nova, VENDAS)
        for chave in list(streamlit.session_state):
            del streamlit.session_state[chave]
        streamlit.session_state[VENDA_SALVA] = (
            f"✅ Venda salva: {resumo}\n\n"
            "Para registrar outra venda, é só escolher o produto abaixo."
        )
        streamlit.rerun()


def mostrar_busca(vendas: list[Venda]) -> None:
    """Mostra a busca, a tabela para corrigir e apagar, e o botão de baixar.

    Args:
        vendas: Todas as vendas, do arquivo único.
    """
    if streamlit.session_state.pop(CORRECOES_SALVAS, False):
        streamlit.success("✅ Correções salvas.")
    palavra = streamlit.text_input(
        "Escreva um nome, um produto ou um código",
        type="search",
        placeholder="Procurar",
        key="procura",
    )
    posicoes = achar_posicoes(vendas, palavra or "")
    if palavra:
        streamlit.write(f"Achei **{len(posicoes)}** anotação(ões).")
    streamlit.caption(
        "Para corrigir, toque na célula e escreva. Para apagar, marque a linha "
        "e toque na lixeira. Depois, toque em Salvar correções."
    )
    tabela = f"tabela_{palavra}"
    streamlit.data_editor(
        [vendas[posicao] for posicao in posicoes],
        hide_index=True,
        num_rows="delete",
        disabled=COLUNAS_QUE_NAO_MUDAM,
        key=tabela,
    )
    if streamlit.button("💾 Salvar correções", width="stretch", key="salvar_correcoes"):
        mudancas = streamlit.session_state[tabela]
        gravar_vendas(
            corrigir_vendas(
                vendas, posicoes, mudancas["edited_rows"], mudancas["deleted_rows"]
            ),
            VENDAS,
        )
        del streamlit.session_state[tabela]
        streamlit.session_state[CORRECOES_SALVAS] = True
        streamlit.rerun()
    streamlit.download_button(
        "⬇️ Baixar minhas vendas",
        data=VENDAS.read_bytes(),
        file_name="minhas_vendas.xlsx",
        mime=TIPO_DO_EXCEL,
        width="stretch",
        key="baixar",
    )


def mostrar_totais(vendas: list[Venda]) -> None:
    """Mostra quanto ela vendeu num mês ou entre duas datas.

    Args:
        vendas: As vendas antigas e as novas.
    """
    meses = {
        f"{NOMES_DOS_MESES[mes - 1].capitalize()} {ano}": (ano, mes)
        for ano, mes in meses_com_vendas(vendas)
    }
    streamlit.info("Toque num mês ou escolha as datas.")
    escolha = escolher("Período", [*meses, "📅 Escolher as datas"], "periodo")
    if escolha is None:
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
    streamlit.markdown(f"**Total vendido:**  \n{nome}")
    streamlit.metric(
        "Total vendido",
        escrever_reais_na_tela(total.valor),
        label_visibility="collapsed",
    )
    streamlit.metric("Número de vendas", total.quantidade)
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


def abrir(parte: str) -> None:
    """Guarda a parte que ela tocou, para a tela mostrar só essa parte.

    Args:
        parte: Registrar venda, Procurar venda ou Quanto vendi.
    """
    streamlit.session_state[PARTE] = parte


def escolher_parte() -> str:
    """Mostra os três botões, um embaixo do outro, com o aberto em destaque.

    Returns:
        A parte aberta; Registrar venda, quando ela ainda não tocou em nenhum.
    """
    aberta = str(streamlit.session_state.get(PARTE, REGISTRAR))
    for parte in (REGISTRAR, PROCURAR, QUANTO_VENDI):
        streamlit.button(
            parte,
            type="primary" if parte == aberta else "secondary",
            width="stretch",
            on_click=abrir,
            args=(parte,),
            key=f"abrir_{parte}",
        )
    return aberta


def main() -> None:
    """Monta a tela: os três botões e, embaixo, só a parte aberta."""
    streamlit.set_page_config(page_title="Vendas da Maria", page_icon="🛍️")
    streamlit.markdown(ESTILO, unsafe_allow_html=True)
    streamlit.title(
        "Vendas da Maria", anchor="vendas-da-maria", text_alignment="center"
    )
    vendas = abrir_vendas(VENDAS, ORIGINAL, VENDAS_NOVAS)
    parte = escolher_parte()
    streamlit.divider()
    streamlit.title(parte)
    if parte == REGISTRAR:
        mostrar_registro(precos_sugeridos(vendas))
    elif parte == PROCURAR:
        mostrar_busca(vendas)
    else:
        mostrar_totais(vendas)


main()
