<h1 align="center">👵🛍️ conta-pra-mim</h1>

<p align="center">
  <b>As vendas da Maria, sem planilha bagunçada.</b><br>
  Uma tela de botões grandes para registrar e consultar as vendas de uma loja
  de acessórios, feita para quem não usa tecnologia no dia a dia.
</p>

<p align="center">
  <a href="https://conta-pra-mim-ijqeb2wu3pbmpkdzd4ebir.streamlit.app/"><img src="https://static.streamlit.io/badges/streamlit_badge_black_white.svg" alt="Abrir no Streamlit"></a>
  <a href="https://github.com/thaisdMM/conta-pra-mim/actions/workflows/ci.yml"><img src="https://github.com/thaisdMM/conta-pra-mim/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white" alt="Python 3.14">
</p>

---

## 🧶 O problema

A Maria anota cada venda numa planilha do Excel, do jeito que lembra. Com o
tempo, a planilha vira uma bagunça: datas fora de ordem, campos vazios, o
mesmo produto escrito de vários jeitos. E ela não consegue achar um pagamento
ou um código de rastreio no meio de tudo. O pedido completo está em
[`enunciado.md`](enunciado.md).

## 💡 A solução

| | |
|---|---|
| 🛍️ **Registrar venda** | Ela toca em botões e quase não digita: o preço vem do produto e a data vem do dia. Um resumo aparece antes de salvar. |
| 🔎 **Procurar venda** | Uma palavra (nome, produto, código) acha a venda em todas as colunas. Na tabela, ela corrige ou apaga. |
| 💰 **Quanto vendi** | O total e o número de vendas de um mês ou entre duas datas. |
| 📦 **Produtos** | Ela cadastra, muda ou apaga um produto e o preço; as vendas já registradas não mudam. |
| ❓ **Para conferir** | As dúvidas da planilha antiga, da mais importante para a menos importante, cada uma com o número da venda e um botão para vê-la na tabela. |
| 📄 **A planilha antiga** | As vendas que já estavam na planilha entram na tela organizadas, e as dúvidas viram um relatório. |

## 📱 Como ficou

<table>
  <tr>
    <th>🛍️ Registrar venda</th>
    <th>🔎 Procurar venda</th>
    <th>💰 Quanto vendi</th>
  </tr>
  <tr>
    <td><img src="docs/imagens/registrar.png" width="250" alt="Tela de registrar venda, com a lista de produtos"></td>
    <td><img src="docs/imagens/procurar.png" width="250" alt="Busca pelo código AA123 achando uma venda"></td>
    <td><img src="docs/imagens/quanto_vendi.png" width="250" alt="Total vendido em agosto de 2026: R$ 1.273,00 em 30 vendas"></td>
  </tr>
  <tr>
    <th>📦 Produtos</th>
    <th>❓ Para conferir</th>
    <th></th>
  </tr>
  <tr>
    <td><img src="docs/imagens/produtos.png" width="250" alt="Lista de produtos com o anel escolhido para mudar o nome, o preço ou apagar"></td>
    <td><img src="docs/imagens/para_conferir.png" width="250" alt="Dúvidas da planilha antiga em três grupos, com os cartões das datas fora de agosto e setembro"></td>
    <td></td>
  </tr>
</table>

## 🗺️ Como funciona

```mermaid
flowchart LR
    original["📄 Planilha original<br>(nunca é alterada)"]
    organizada["📊 Planilha organizada<br>+ aba Para conferir"]
    vendas[("🗂️ dados/vendas.xlsx<br>todas as vendas")]
    tela["📱 Tela da Maria"]

    original -- "regras fixas, sem IA" --> organizada
    original -- "na primeira abertura" --> vendas
    tela -- "registrar, corrigir, apagar" --> vendas
    vendas -- "procurar, somar, baixar" --> tela
```

- **Regras fixas, sem IA:** cada coluna é organizada por uma regra escrita em
  [`docs/regras-da-planilha.md`](docs/regras-da-planilha.md). Uma data ou um
  valor deduzido fica marcado, e a aba Para conferir diz onde conferir.
- **Um arquivo só:** as vendas antigas, as novas e as correções ficam em
  `dados/vendas.xlsx`. O botão "Baixar minhas vendas" entrega esse arquivo.
- **Datas sem erro novo:** a tela não aceita data depois de hoje, no horário
  de Brasília.

## 🚀 Abrir a tela

**Online:** [abrir a tela no Streamlit Cloud](https://conta-pra-mim-ijqeb2wu3pbmpkdzd4ebir.streamlit.app/)

**No computador**, com o [uv](https://docs.astral.sh/uv/) instalado:

```bash
uv sync
uv run streamlit run src/desafio/tela.py
```

**No celular**, no mesmo Wi-Fi do computador: abrir o endereço que aparece em
"Network URL" ao rodar o comando acima.

**Organizar de novo a planilha antiga:**

```bash
uv run python -m desafio.planilha
```

Esse comando grava `dados/planilha_organizada.xlsx`, com as abas Leia
primeiro, Vendas por data, Vendas na ordem dela e Para conferir.

## ⚠️ Limites conhecidos

- No Streamlit Cloud, as vendas novas ficam só até o app reiniciar. O arquivo
  do repositório é de demonstração, com os dados fictícios do desafio.
- As dúvidas da planilha antiga não somem da tela depois de corrigidas, e o
  arquivo baixado pela tela não tem a aba Para conferir.
- Uma venda com valor R$ 0,00 é aceita.
- O Gemini (`src/desafio/leitor_llm.py`) ainda não é usado pela tela: é o
  próximo passo, para ela contar a venda ou perguntar quanto vendeu.

## 📚 Documentação

| Arquivo | O que tem |
|---|---|
| [`docs/mapa.md`](docs/mapa.md) | O problema, as decisões e as tarefas |
| [`docs/melhorias.md`](docs/melhorias.md) | O que ficou para depois, em ordem de prioridade |
| [`docs/regras-da-planilha.md`](docs/regras-da-planilha.md) | Como cada coluna da planilha é organizada |
| [`docs/uso-de-ia.md`](docs/uso-de-ia.md) | Onde a IA foi usada, aceita ou recusada |
| [`GLOSSARY.md`](GLOSSARY.md) | Os termos do domínio |

## 🛠️ Desenvolvimento

Python, Streamlit, openpyxl, pytest, Ruff e mypy. As checagens do CI:

```bash
uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest
```
