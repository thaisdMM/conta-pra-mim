"""A tela da Maria: registrar, procurar, ver quanto vendeu e conferir.

Rodar: uv run streamlit run src/desafio/tela.py
"""

import calendar
from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import streamlit

from desafio.entrega import ENTREGAS_COM_RASTREIO
from desafio.pagamento import (
    CARTAO_DE_CREDITO,
    CARTAO_DE_DEBITO,
    FORMAS_FORA_DO_CARTAO,
)
from desafio.planilha import DATA_DUVIDOSA, LINHA_ORIGINAL, ORIGINAL
from desafio.produtos import (
    PRODUTOS,
    Produtos,
    criar_lista_de_produtos,
    gravar_produtos,
    guardar_produto_novo,
    ler_produtos,
    nome_que_ja_existe,
    tirar_produto,
    trocar_produto,
)
from desafio.tela_para_conferir import mostrar_para_conferir
from desafio.tipo import COMPRA_DE_ESTOQUE, DEVOLUCAO, VENDA
from desafio.valor import escrever_reais_na_tela
from desafio.vendas import (
    ENTREGA,
    LOJA,
    NUMERO,
    OUTRA_ENTREGA,
    VENDAS,
    VENDAS_NOVAS,
    EscolhasDaVenda,
    Venda,
    achar_posicoes,
    contar_sem_data,
    criar_arquivo_das_vendas,
    datas_para_conferir,
    gravar_venda_nova,
    hoje,
    ler_vendas,
    meses_com_vendas,
    montar_venda_nova,
    salvar_correcoes,
    total_vendido,
)

PIX, DINHEIRO, FIADO = FORMAS_FORA_DO_CARTAO
OUTRO_PRODUTO = "✏️ Outro"
NAO_SEI_A_BANDEIRA = "Não sei"
VENDA_SALVA = "venda_salva"
REGISTROS_SALVOS = "registros_salvos"
CORRECOES_SALVAS = "correcoes_salvas"
PRODUTO_SALVO = "produto_salvo"
PRODUTO_DA_LISTA = "produto_da_lista"
NOME_NOVO = "nome_novo"
PRECO_NOVO = "preco_novo"
PRODUTO_PARA_APAGAR = "produto_para_apagar"
NOVO_PRODUTO = "➕ Novo produto"
MUDAR_PRODUTO = "✏️ Mudar ou apagar um produto"
NUMEROS_MOSTRADOS = "numeros_mostrados"
VENDA_ESCOLHIDA = "venda_escolhida"
COLUNAS_QUE_NAO_MUDAM = [NUMERO, DATA_DUVIDOSA, LINHA_ORIGINAL]
O_QUE_MOSTRAR = {
    "": "📋 Tudo",
    VENDA: "🛍️ Só as vendas",
    DEVOLUCAO: "↩️ Devoluções",
    COMPRA_DE_ESTOQUE: "📦 Compras de estoque",
}
TIPO_DO_EXCEL = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
PARTE = "parte"
REGISTRAR_DEVOLUCAO = "↩️ Registrar devolução"
REGISTRAR_COMPRA = "🧾 Registrar compra de estoque"
REGISTRAR, PROCURAR, QUANTO_VENDI, LISTA_DE_PRODUTOS, PARA_CONFERIR = (
    "🛍️ Registrar venda",
    "🔎 Procurar venda",
    "💰 Quanto vendi",
    "📦 Produtos",
    "❓ Para conferir",
)
HOJE, ONTEM, OUTRO_DIA = "Hoje", "Ontem", "📅 Outro dia"
PRIMEIRO_DIA_DO_CALENDARIO = date(2000, 1, 1)
ULTIMO_DIA_DO_CALENDARIO = date(2100, 12, 31)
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


@streamlit.cache_data
def carregar_vendas(caminho: Path, modificado: int) -> list[Venda]:
    """Lê as vendas uma vez só, até o arquivo mudar.

    Args:
        caminho: O arquivo das vendas.
        modificado: A hora da última mudança do arquivo; quando muda, lê de novo.

    Returns:
        Todas as vendas, na ordem do arquivo.
    """
    return ler_vendas(caminho)


@streamlit.cache_data
def carregar_produtos(caminho: Path, modificado: int) -> Produtos:
    """Lê a lista de produtos uma vez só, até o arquivo mudar.

    Args:
        caminho: O arquivo dos produtos.
        modificado: A hora da última mudança do arquivo; quando muda, lê de novo.

    Returns:
        O preço de cada produto, em ordem alfabética.
    """
    return ler_produtos(caminho)


@streamlit.cache_data
def carregar_posicoes(
    caminho: Path, modificado: int, palavra: str, tipo: str
) -> list[int]:
    """Procura a palavra uma vez só para cada busca, até o arquivo mudar.

    Args:
        caminho: O arquivo das vendas.
        modificado: A hora da última mudança do arquivo; quando muda, procura de novo.
        palavra: O que ela escreveu na busca.
        tipo: Só os lançamentos deste tipo; todos, quando vazio.

    Returns:
        A posição de cada venda achada.
    """
    return achar_posicoes(carregar_vendas(caminho, modificado), palavra, tipo)


@streamlit.cache_data
def carregar_arquivo(caminho: Path, modificado: int) -> bytes:
    """Lê o arquivo para o botão de baixar uma vez só, até o arquivo mudar.

    Args:
        caminho: O arquivo das vendas.
        modificado: A hora da última mudança do arquivo; quando muda, lê de novo.

    Returns:
        O conteúdo do arquivo.
    """
    return caminho.read_bytes()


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


@dataclass(frozen=True)
class TextosDoRegistro:
    """O que muda na tela entre registrar venda, devolução e compra de estoque.

    Attributes:
        tipo: O tipo gravado na anotação.
        prefixo: O começo do nome dos campos.
        o_que: A pergunta do produto.
        escreva: O texto do campo de "Outro".
        quem: A pergunta da pessoa.
        nome: O texto do campo do nome.
        pagamento: A pergunta do pagamento.
        botao: O texto do botão de salvar.
        salvo: O começo da mensagem depois de salvar.
        de_novo: Como registrar outra.
    """

    tipo: str
    prefixo: str
    o_que: str
    escreva: str
    quem: str
    nome: str
    pagamento: str
    botao: str
    salvo: str
    de_novo: str


REGISTROS = {
    REGISTRAR: TextosDoRegistro(
        tipo=VENDA,
        prefixo="",
        o_que="O que você vendeu?",
        escreva="Escreva o que vendeu",
        quem="Para quem?",
        nome="Nome da cliente (se souber)",
        pagamento="Como pagou?",
        botao="✅ Salvar venda",
        salvo="✅ Venda salva",
        de_novo="Para registrar outra venda",
    ),
    REGISTRAR_DEVOLUCAO: TextosDoRegistro(
        tipo=DEVOLUCAO,
        prefixo="devolucao_",
        o_que="O que a pessoa devolveu?",
        escreva="Escreva o que devolveram",
        quem="Quem devolveu?",
        nome="Nome da cliente (se souber)",
        pagamento="Como você devolveu o dinheiro?",
        botao="✅ Salvar devolução",
        salvo="✅ Devolução salva",
        de_novo="Para registrar outra devolução",
    ),
    REGISTRAR_COMPRA: TextosDoRegistro(
        tipo=COMPRA_DE_ESTOQUE,
        prefixo="compra_",
        o_que="O que você comprou?",
        escreva="Escreva o que comprou",
        quem="De qual fornecedor?",
        nome="Nome do fornecedor (se souber)",
        pagamento="Como pagou?",
        botao="✅ Salvar compra",
        salvo="✅ Compra salva",
        de_novo="Para registrar outra compra",
    ),
}


def escolher_dia(prefixo: str) -> date:
    """Mostra hoje, ontem e o calendário, que aceita dias depois de hoje.

    Args:
        prefixo: O começo do nome dos campos.

    Returns:
        O dia escolhido; hoje, se ela não mudar.
    """
    quando = streamlit.radio(
        "Quando?", [HOJE, ONTEM, OUTRO_DIA], key=f"{prefixo}quando"
    )
    if quando == ONTEM:
        return hoje() - timedelta(days=1)
    if quando == OUTRO_DIA:
        dia = streamlit.date_input(
            "Escolha o dia",
            value=hoje(),
            min_value=PRIMEIRO_DIA_DO_CALENDARIO,
            max_value=ULTIMO_DIA_DO_CALENDARIO,
            format="DD/MM/YYYY",
            key=f"{prefixo}dia",
        )
        if isinstance(dia, date):
            return dia
    return hoje()


def tocou_em_salvar(textos: TextosDoRegistro) -> bool:
    """Mostra o botão de salvar.

    Args:
        textos: Os textos da tela aberta.

    Returns:
        True quando ela acabou de tocar no botão.
    """
    return streamlit.button(
        textos.botao, type="primary", width="stretch", key=f"{textos.prefixo}salvar"
    )


def escolher_valor(
    textos: TextosDoRegistro, escolha: str | None, preco: Decimal
) -> Decimal:
    """Mostra o campo do valor, já com o preço do produto; na compra, em zero.

    Args:
        textos: Os textos da tela aberta.
        escolha: O produto marcado na lista.
        preco: O preço do produto na lista.

    Returns:
        O valor escrito.
    """
    compra = textos.tipo == COMPRA_DE_ESTOQUE
    valor = streamlit.number_input(
        "Total pago (R$)" if compra else "Valor (R$)",
        min_value=0.0,
        value=0.0 if compra else float(preco),
        step=1.0,
        format="%.2f",
        key=f"{textos.prefixo}valor_{escolha}",
    )
    return Decimal(str(valor or 0))


def mostrar_entrega(prefixo: str) -> tuple[str, str, str, str, Decimal]:
    """Mostra se foi na loja ou entregou e, quando entregou, os campos da entrega.

    Args:
        prefixo: O começo do nome dos campos.

    Returns:
        Loja ou Entrega, como entregou, como foi a outra, o rastreio e o frete.
    """
    streamlit.header("5. Na loja ou entregou?")
    entrega_ou_loja = streamlit.radio(
        "Entrega",
        list(ENTREGAS),
        index=None,
        format_func=ENTREGAS.__getitem__,
        key=f"{prefixo}entrega_ou_loja",
    )
    como_entregou, como_foi_a_outra, rastreio, frete = "", "", "", 0.0
    if entrega_ou_loja == ENTREGA:
        como_entregou = (
            escolher("Como entregou?", list(COMO_ENTREGOU), f"{prefixo}como_entregou")
            or ""
        )
    if como_entregou == OUTRA_ENTREGA:
        como_foi_a_outra = streamlit.text_input(
            "Como foi?",
            placeholder="Ex.: buscou em casa",
            key=f"{prefixo}como_foi_a_outra",
        )
    if como_entregou in ENTREGAS_COM_RASTREIO:
        rastreio = streamlit.text_input(
            "Código de rastreio (se tiver)",
            placeholder="Ex.: AA123456789BR",
            key=f"{prefixo}rastreio",
        )
    if entrega_ou_loja == ENTREGA:
        frete = streamlit.number_input(
            "Frete (R$), se teve",
            min_value=0.0,
            value=0.0,
            step=1.0,
            format="%.2f",
            key=f"{prefixo}frete",
        )
    return (
        entrega_ou_loja or "",
        como_entregou,
        como_foi_a_outra or "",
        rastreio or "",
        Decimal(str(frete or 0)),
    )


def resumir(escolhas: EscolhasDaVenda, nova: Venda) -> str:
    """Escreve a frase para ela conferir antes e depois de salvar.

    Args:
        escolhas: O que ela escolheu na tela.
        nova: A anotação montada.

    Returns:
        A frase com o produto, a pessoa, o valor com o cifrão protegido, o
        pagamento e o dia.
    """
    valor = escrever_reais_na_tela(escolhas.valor).replace("$", "\\$")
    produto, como_pagou, dia = nova["Produto"], nova["Como pagou"], nova["Data"]
    if escolhas.tipo == DEVOLUCAO:
        cliente = nova["Pra quem"] or "cliente sem nome"
        return (
            f"devolução de **{produto}**, de **{cliente}**, **{valor}** devolvidos "
            f"no **{como_pagou}**, no dia **{dia}**."
        )
    if escolhas.tipo == COMPRA_DE_ESTOQUE:
        quantos = f" (quantidade: {nova['Quantidade']})" if nova["Quantidade"] else ""
        fornecedor = nova["Pra quem"] or "sem nome"
        return (
            f"compra de **{produto}**{quantos}, fornecedor **{fornecedor}**, "
            f"total **{valor}**, no **{como_pagou}**, no dia **{dia}**."
        )
    cliente = nova["Pra quem"] or "cliente sem nome"
    entrega = nova["Como entregou"] if escolhas.entrega_ou_loja != LOJA else "na loja"
    frete = ""
    if nova["Frete"] and escolhas.frete is not None:
        escrito = escrever_reais_na_tela(escolhas.frete).replace("$", "\\$")
        frete = f", frete **{escrito}**"
    return (
        f"**{produto}** para **{cliente}**, **{valor}**{frete}, "
        f"no **{como_pagou}**, **{entrega}**, no dia **{dia}**."
    )


def mostrar_registro(precos: Produtos, parte: str) -> None:
    """Mostra as escolhas, o resumo e o botão de salvar a venda, devolução ou compra.

    Um nome escrito em "Outro" que já está na lista, com outra maiúscula ou
    outro acento, vira o nome da lista. Só a venda põe produto novo na lista.
    Depois de salvar, os campos ganham nomes novos e a tela volta vazia.

    Args:
        precos: O preço de cada produto da lista, em ordem alfabética.
        parte: A parte aberta, uma das três de registrar.
    """
    rodada = streamlit.session_state.get(REGISTROS_SALVOS, 0)
    prefixo = REGISTROS[parte].prefixo + (f"{rodada}_" if rodada else "")
    textos = replace(REGISTROS[parte], prefixo=prefixo)
    venda = textos.tipo == VENDA
    compra = textos.tipo == COMPRA_DE_ESTOQUE
    if venda_salva := streamlit.session_state.pop(VENDA_SALVA, None):
        streamlit.success(venda_salva)
        streamlit.html(IR_PARA_O_TOPO, unsafe_allow_javascript=True)
    streamlit.header(f"1. {textos.o_que}")
    escolha = escolher("Produto", [*precos, OUTRO_PRODUTO], f"{prefixo}produto")
    produto = escolha or ""
    if escolha == OUTRO_PRODUTO:
        produto = streamlit.text_input(
            textos.escreva, placeholder="Ex.: brinco", key=f"{prefixo}outro_produto"
        )
        if (existente := nome_que_ja_existe(precos, produto)) is not None:
            streamlit.info(
                f"Esse produto já existe: **{existente}**. Vou usar esse nome."
            )
            produto = existente
    quantidade = 0
    if compra:
        quantidade = streamlit.number_input(
            "Quantos? (se souber)",
            min_value=0,
            value=0,
            step=1,
            key=f"{prefixo}quantidade_{escolha}",
        )
    valor = escolher_valor(textos, escolha, precos.get(produto, Decimal(0)))

    streamlit.header(f"2. {textos.quem}")
    pra_quem = streamlit.text_input(
        textos.nome,
        placeholder="Ex.: Ana",
        key=f"{prefixo}pra_quem",
    )

    streamlit.header("3. Quando?")
    dia = escolher_dia(prefixo)
    if dia > hoje():
        streamlit.warning(f"**{dia:%d/%m/%Y}** é depois de hoje. Confira o dia.")

    streamlit.header(f"4. {textos.pagamento}")
    como_pagou = streamlit.radio(
        "Pagamento",
        list(PAGAMENTOS),
        index=None,
        format_func=PAGAMENTOS.__getitem__,
        key=f"{prefixo}como_pagou",
    )
    bandeira: str | None = ""
    vezes = ""
    if como_pagou in (CARTAO_DE_CREDITO, CARTAO_DE_DEBITO):
        bandeira = escolher(
            "Bandeira",
            ["Visa", "Master", NAO_SEI_A_BANDEIRA],
            f"{prefixo}bandeira",
        )
        if bandeira == NAO_SEI_A_BANDEIRA:
            bandeira = ""
    if como_pagou == CARTAO_DE_CREDITO:
        vezes = escolher("Em quantas vezes?", list("123456"), f"{prefixo}vezes") or ""

    entrega_ou_loja, como_entregou, como_foi_a_outra, rastreio = LOJA, "", "", ""
    frete = None
    if venda:
        entrega_ou_loja, como_entregou, como_foi_a_outra, rastreio, frete = (
            mostrar_entrega(prefixo)
        )

    streamlit.header(f"{6 if venda else 5}. Quer anotar mais alguma coisa?")
    observacao = streamlit.text_input(
        "Observação (se quiser)",
        placeholder="Escreva aqui",
        key=f"{prefixo}observacao",
    )

    faltando = [
        nome
        for nome, campo in (
            ("o produto", produto),
            ("o total pago" if compra else "o valor", valor or venda),
            ("como pagou", como_pagou),
            ("em quantas vezes", vezes or como_pagou != CARTAO_DE_CREDITO),
            ("se foi na loja ou entregou", entrega_ou_loja),
            ("como entregou", como_entregou or entrega_ou_loja != ENTREGA),
        )
        if not campo
    ]
    if faltando:
        if tocou_em_salvar(textos):
            streamlit.warning("Falta escolher: " + ", ".join(faltando) + ".")
        return
    if dia > hoje():
        if tocou_em_salvar(textos):
            streamlit.warning("Nada foi salvo. Confira o dia.")
        return

    escolhas = EscolhasDaVenda(
        dia=dia,
        produto=produto,
        pra_quem=pra_quem or "",
        valor=valor,
        como_pagou=como_pagou or "",
        bandeira_do_cartao=bandeira or "",
        vezes=vezes,
        entrega_ou_loja=entrega_ou_loja,
        como_entregou=como_entregou,
        como_foi_a_outra=como_foi_a_outra,
        rastreio=rastreio,
        observacao=observacao or "",
        tipo=textos.tipo,
        frete=frete,
        quantidade=int(quantidade) if quantidade else None,
    )
    nova = montar_venda_nova(escolhas)
    resumo = resumir(escolhas, nova)
    streamlit.info(f"Confira: {resumo}")
    if tocou_em_salvar(textos):
        gravar_venda_nova(nova, VENDAS)
        if venda:
            guardar_produto_novo(PRODUTOS, nova["Produto"], escolhas.valor)
        for chave in list(streamlit.session_state):
            del streamlit.session_state[chave]
        streamlit.session_state[REGISTROS_SALVOS] = rodada + 1
        streamlit.session_state[PARTE] = parte
        streamlit.session_state[VENDA_SALVA] = (
            f"{textos.salvo}: {resumo}\n\n"
            f"{textos.de_novo}, é só escolher o produto abaixo."
        )
        streamlit.rerun()


def ver_venda(numero: str) -> None:
    """Abre Procurar venda só com a venda do cartão de Para conferir.

    Args:
        numero: O número da venda na tabela.
    """
    streamlit.session_state[PARTE] = PROCURAR
    streamlit.session_state[VENDA_ESCOLHIDA] = numero


def procurar_outras_vendas() -> None:
    """Volta Procurar venda para a busca normal, com todas as vendas."""
    streamlit.session_state.pop(VENDA_ESCOLHIDA, None)


def mostrar_busca(modificado: int) -> None:
    """Mostra a busca, a tabela para corrigir e apagar, e o botão de baixar.

    Quando ela vem de "Ver esta venda na tabela", a tabela mostra só essa
    venda, sem a busca.

    Args:
        modificado: A hora da última mudança do arquivo das vendas.
    """
    if streamlit.session_state.pop(CORRECOES_SALVAS, False):
        streamlit.success("✅ Correções salvas.")
    vendas = carregar_vendas(VENDAS, modificado)
    if escolhida := streamlit.session_state.get(VENDA_ESCOLHIDA):
        streamlit.info(f"Mostrando só a venda nº {escolhida}.")
        streamlit.button(
            "🔎 Procurar outras vendas",
            width="stretch",
            on_click=procurar_outras_vendas,
            key="procurar_outras",
        )
        posicoes = [
            posicao
            for posicao, venda in enumerate(vendas)
            if venda[NUMERO] == escolhida
        ]
        tabela = f"tabela_venda_{escolhida}"
    else:
        tipo = streamlit.radio(
            "O que mostrar",
            list(O_QUE_MOSTRAR),
            format_func=O_QUE_MOSTRAR.__getitem__,
            key="o_que_mostrar",
        )
        palavra = streamlit.text_input(
            "Escreva um nome, um produto ou um código",
            type="search",
            placeholder="Procurar",
            key="procura",
        )
        posicoes = carregar_posicoes(VENDAS, modificado, palavra or "", tipo or "")
        if palavra or tipo:
            streamlit.write(f"Achei **{len(posicoes)}** anotação(ões).")
        tabela = f"tabela_{tipo}_{palavra}"
    streamlit.warning(
        "Atenção: corrigir aqui muda a venda já registrada. "
        "A planilha original da Maria não muda."
    )
    streamlit.caption(
        "Para corrigir, toque na célula e escreva. Para apagar, marque a linha "
        "e toque na lixeira. Depois, toque em Salvar correções, antes de "
        "procurar outra coisa."
    )
    mostradas = [vendas[posicao] for posicao in posicoes]
    numeros = [venda[NUMERO] for venda in mostradas]
    numeros_antes = streamlit.session_state.get(NUMEROS_MOSTRADOS, numeros)
    streamlit.session_state[NUMEROS_MOSTRADOS] = numeros
    streamlit.data_editor(
        mostradas,
        hide_index=True,
        num_rows="delete",
        disabled=COLUNAS_QUE_NAO_MUDAM,
        key=tabela,
    )
    if streamlit.button("💾 Salvar correções", width="stretch", key="salvar_correcoes"):
        mudancas = streamlit.session_state[tabela]
        para_conferir = datas_para_conferir(
            numeros_antes, mudancas["edited_rows"], hoje()
        )
        if para_conferir:
            streamlit.warning(
                "Nada foi salvo. Confira a data da venda nº "
                + ", ".join(para_conferir)
                + ": escreva no formato 31/08/2026, sem passar de hoje."
            )
        else:
            salvar_correcoes(
                VENDAS,
                numeros_antes,
                mudancas["edited_rows"],
                mudancas["deleted_rows"],
            )
            del streamlit.session_state[tabela]
            streamlit.session_state[CORRECOES_SALVAS] = True
            streamlit.rerun()
    streamlit.download_button(
        "⬇️ Baixar minhas vendas",
        data=carregar_arquivo(VENDAS, modificado),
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
            value=(hoje().replace(day=1), hoje()),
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
    if total.devolucoes:
        devolvido = escrever_reais_na_tela(total.devolvido)
        streamlit.markdown(f"↩️ **Devoluções ({total.devolucoes}):** − {devolvido}")
        streamlit.markdown("**Ficou, tirando as devoluções:**")
        streamlit.metric(
            "Ficou",
            escrever_reais_na_tela(total.ficou),
            label_visibility="collapsed",
        )
    if total.devolucoes_sem_valor:
        streamlit.warning(
            f"{total.devolucoes_sem_valor} devolução(ões) sem valor não foram "
            "descontadas."
        )
    if total.com_frete:
        frete = escrever_reais_na_tela(total.frete)
        streamlit.markdown(f"📦 **Frete ({total.com_frete}):** {frete}")
    streamlit.caption("O total vendido é sem o frete e sem a compra de estoque.")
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


def salvar_lista_de_produtos(produtos: Produtos, mensagem: str) -> None:
    """Grava a lista de produtos e abre a parte de novo, vazia, com a mensagem.

    Args:
        produtos: A lista mudada.
        mensagem: O que mostrar depois de salvar.
    """
    gravar_produtos(produtos, PRODUTOS)
    for chave in (PRODUTO_DA_LISTA, NOME_NOVO, PRECO_NOVO, PRODUTO_PARA_APAGAR):
        streamlit.session_state.pop(chave, None)
    streamlit.session_state[PRODUTO_SALVO] = mensagem
    streamlit.rerun()


def aviso_do_nome(outros: Produtos, nome: str) -> str | None:
    """Confere se o nome pode ser salvo na lista.

    Args:
        outros: Os produtos da lista, sem o que está sendo mudado.
        nome: O nome que ela escreveu.

    Returns:
        O aviso quando o nome está vazio ou já existe; None quando pode salvar.
    """
    if not nome.strip():
        return "Escreva o nome do produto."
    if (existente := nome_que_ja_existe(outros, nome)) is not None:
        return f"Esse produto já existe: **{existente}**. Escolha outro nome."
    return None


def campo_do_preco(valor: Decimal, chave: str) -> Decimal:
    """Mostra o campo do preço, que não aceita valor abaixo de zero.

    Args:
        valor: O preço que aparece no campo.
        chave: O nome do campo na tela.

    Returns:
        O preço escrito.
    """
    preco = streamlit.number_input(
        "Preço (R$)",
        min_value=0.0,
        value=float(valor),
        step=1.0,
        format="%.2f",
        key=chave,
    )
    return Decimal(str(preco))


def mostrar_produto_novo(produtos: Produtos) -> None:
    """Mostra o nome e o preço de um produto novo e o botão de salvar.

    Args:
        produtos: O preço de cada produto, em ordem alfabética.
    """
    nome = streamlit.text_input(
        "Nome", placeholder="Ex.: pulseira de prata", key=NOME_NOVO
    )
    preco = campo_do_preco(Decimal(0), PRECO_NOVO)
    if streamlit.button(
        "💾 Salvar produto novo",
        type="primary",
        width="stretch",
        key="salvar_produto_novo",
    ):
        if aviso := aviso_do_nome(produtos, nome):
            streamlit.warning(aviso)
        else:
            salvar_lista_de_produtos(
                produtos | {nome.strip(): preco},
                f"✅ Produto novo: **{nome.strip()}**, "
                f"**{escrever_reais_na_tela(preco)}**.",
            )


def esquecer_produto_para_apagar() -> None:
    """Esquece o produto da pergunta de apagar, para a janela fechar."""
    streamlit.session_state.pop(PRODUTO_PARA_APAGAR, None)


@streamlit.dialog("Apagar produto", on_dismiss=esquecer_produto_para_apagar)
def confirmar_apagar(produtos: Produtos, escolhido: str) -> None:
    """Abre a janela que pergunta se ela tem certeza antes de apagar o produto.

    Args:
        produtos: O preço de cada produto, em ordem alfabética.
        escolhido: O produto que ela quer apagar.
    """
    streamlit.write(
        f"Tem certeza que quer apagar **{escolhido}**? "
        "As vendas já registradas não mudam."
    )
    if streamlit.button(
        "🗑️ Sim, apagar", type="primary", width="stretch", key="sim_apagar"
    ):
        salvar_lista_de_produtos(
            tirar_produto(produtos, escolhido),
            f"✅ **{escolhido}** foi apagado da lista. "
            "As vendas já registradas continuam com esse nome.",
        )
    if streamlit.button("Não", width="stretch", key="nao_apagar"):
        esquecer_produto_para_apagar()
        streamlit.rerun()


def mostrar_produto_da_lista(produtos: Produtos) -> None:
    """Mostra a lista para trocar o nome e o preço de um produto ou apagá-lo.

    Args:
        produtos: O preço de cada produto, em ordem alfabética.
    """
    escolhido = escolher("Produto", list(produtos), PRODUTO_DA_LISTA)
    if escolhido is None:
        return
    nome = streamlit.text_input("Nome", value=escolhido, key=f"nome_{escolhido}")
    preco = campo_do_preco(produtos[escolhido], f"preco_{escolhido}")
    if streamlit.button(
        "💾 Salvar produto", type="primary", width="stretch", key="salvar_produto"
    ):
        if nome.strip() == escolhido and preco == produtos[escolhido]:
            streamlit.info("Nada mudou: o nome e o preço são os mesmos.")
        elif aviso := aviso_do_nome(tirar_produto(produtos, escolhido), nome):
            streamlit.warning(aviso)
        else:
            salvar_lista_de_produtos(
                trocar_produto(produtos, escolhido, nome, preco),
                f"✅ Produto salvo: **{nome.strip()}**, "
                f"**{escrever_reais_na_tela(preco)}**.",
            )
    if streamlit.button("🗑️ Apagar produto", width="stretch", key="apagar_produto"):
        streamlit.session_state[PRODUTO_PARA_APAGAR] = escolhido
    if streamlit.session_state.get(PRODUTO_PARA_APAGAR) == escolhido:
        confirmar_apagar(produtos, escolhido)


def mostrar_produtos(produtos: Produtos) -> None:
    """Mostra a escolha entre um produto novo e mudar ou apagar um da lista.

    Mudar a lista não mexe nas vendas já registradas.

    Args:
        produtos: O preço de cada produto, em ordem alfabética.
    """
    if produto_salvo := streamlit.session_state.pop(PRODUTO_SALVO, None):
        streamlit.success(produto_salvo)
    streamlit.info(
        "Mudar aqui vale só para as vendas novas. "
        "As vendas já registradas ficam como estão."
    )
    o_que_fazer = escolher(
        "O que você quer fazer?", [NOVO_PRODUTO, MUDAR_PRODUTO], "o_que_fazer"
    )
    if o_que_fazer == NOVO_PRODUTO:
        mostrar_produto_novo(produtos)
    elif o_que_fazer == MUDAR_PRODUTO:
        mostrar_produto_da_lista(produtos)


def abrir(parte: str) -> None:
    """Guarda a parte que ela tocou, para a tela mostrar só essa parte.

    Procurar venda, aberta pelo botão, mostra a busca normal.

    Args:
        parte: O texto do botão tocado.
    """
    streamlit.session_state[PARTE] = parte
    procurar_outras_vendas()


def escolher_parte() -> str:
    """Mostra os sete botões, um embaixo do outro, com o aberto em destaque.

    Returns:
        A parte aberta; Registrar venda, quando ela ainda não tocou em nenhum.
    """
    aberta = str(streamlit.session_state.get(PARTE, REGISTRAR))
    for parte in (*REGISTROS, PROCURAR, QUANTO_VENDI, LISTA_DE_PRODUTOS, PARA_CONFERIR):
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
    """Monta a tela: os sete botões e, embaixo, só a parte aberta."""
    streamlit.set_page_config(page_title="Vendas da Maria", page_icon="👵")
    streamlit.markdown(ESTILO, unsafe_allow_html=True)
    streamlit.title(
        "👵 Vendas da Maria", anchor="vendas-da-maria", text_alignment="center"
    )
    criar_arquivo_das_vendas(VENDAS, ORIGINAL, VENDAS_NOVAS)
    criar_lista_de_produtos(PRODUTOS, VENDAS)
    modificado = VENDAS.stat().st_mtime_ns
    produtos_modificados = PRODUTOS.stat().st_mtime_ns
    parte = escolher_parte()
    streamlit.divider()
    streamlit.title(parte)
    if parte in REGISTROS:
        mostrar_registro(carregar_produtos(PRODUTOS, produtos_modificados), parte)
    elif parte == PROCURAR:
        mostrar_busca(modificado)
    elif parte == QUANTO_VENDI:
        mostrar_totais(carregar_vendas(VENDAS, modificado))
    elif parte == PARA_CONFERIR:
        mostrar_para_conferir(carregar_vendas(VENDAS, modificado), ver_venda)
    else:
        mostrar_produtos(carregar_produtos(PRODUTOS, produtos_modificados))


main()
