# Mapa do conta-pra-mim

## Estado

- Plano revisado: o primeiro mapa foi comparado com o PDF e com a planilha
  original, e as regras foram reescritas em `docs/regras-da-planilha.md`.
- Feito: tarefa 1 (chamada real ao Gemini, na `main`); tarefa 3 na branch
  `feat/organizar-planilha`, com as regras antigas, esperando o code review.
- Próxima: protótipo da tela, comparando uma tela simples com formulário e uma
  com atalho de chat, antes de fechar as tarefas 4 e 5. Depois, code review da
  branch `feat/organizar-planilha` contra `docs/regras-da-planilha.md`, usando
  a lista "Pontos para o code review".
- Na nova conversa: ler `CLAUDE.md`, `CLAUDE.local.md`, este mapa,
  `enunciado.md` e `docs/regras-da-planilha.md`; mostrar o cartão e esperar o
  "ok".

## O problema

A Maria anota as vendas numa planilha, cada dia de um jeito, e não sabe
pesquisar nela. Ela precisa registrar uma venda e achar uma informação depois,
sozinha, sem perder o que já anotou. O exemplo do enunciado é achar "um
pagamento ou um código de rastreio" (`enunciado.md`, seção 3).

## A solução

Um assistente: ela escreve do jeito dela, o assistente traduz para uma linha
válida da planilha organizada e responde o que ela quer saber. O LLM só
traduz; quem lê a planilha e calcula é o código.

## Decisões

| Decisão | Escolha | Alternativa recusada |
| --- | --- | --- |
| Papel do LLM | Traduz a frase da venda em campos e a pergunta em um pedido conhecido; o código executa | O LLM responde lendo a planilha (pode errar contas e inventar) |
| Planilha antiga | Só regras fixas, sem LLM, com a observação lida primeiro | Gemini deduzindo as datas que faltam (resposta mudava a cada execução) |
| Datas | Deduzir só com pista e com aviso; fora do mês, vazia ou dia da semana: a Maria confere | Ler as ambíguas numa ordem fixa; preencher pelas vizinhas |
| Dúvidas para a Maria | Aba "Para conferir", uma frase simples por dúvida, com onde conferir | Ela conferir linha por linha |
| Onde ficam as vendas | Planilha organizada (`.xlsx`); a original nunca é alterada | Escrever na original; banco SQLite |
| Interface | Streamlit, com a caixa de chat pronta | Django (o chat seria feito à mão); terminal (ela não usaria sozinha) |
| Registrar venda | O assistente mostra o que entendeu, pergunta o que falta uma vez, e ela salva | Conversa livre até completar; gravar direto |
| Consultar | Na versão mínima, busca: o LLM tira a palavra da pergunta e o código procura em todas as colunas | Só uma caixa de palavra, sem LLM |
| Docker, CI, uma PR por tarefa | Depois da versão mínima | Dentro da versão mínima (atrasou o que a Maria usa) |
| Frete | Valor do produto e frete em campos separados, com aviso | Um valor total com o frete na observação |

## Pontos para o code review

Diferenças já vistas entre o código da branch `feat/organizar-planilha` e as
regras novas (detalhes em `docs/regras-da-planilha.md`):

1. `src/desafio/leitor_llm.py` pede ao Gemini as datas que faltam; pelas regras
   novas, a planilha antiga não usa LLM.
2. `src/desafio/regras.py`, `normalizar_data`: DD/MM/AAAA ambíguas tratadas
   como escritas, sem aviso; X/Y/AA ambíguas lidas como mês/dia; X/Y sem ano
   lidas como dia/mês. Duas ordens opostas na mesma tabela.
3. Ano 2026 posto sem dizer que havia escolha de dia e mês.
4. Falta a regra "fora do mês" e a coluna "onde conferir".
5. A observação não é lida antes das regras (linha 36, "pagou no pix").
6. Aba "Leia primeiro" diz "Vendas: 71", contando a compra de estoque (linha
   33) e a devolução (linha 52).
7. Linha 73: ` 2` virou `2` sem registro.
8. Bandeira, vezes e rastreio ainda sem "não foi no cartão", "bandeira não
   informada", "não se aplica" e "não informado".
9. Lacunas que "Para conferir" não aponta: entrega vazia em 11 linhas,
   `maquinha` (linha 20), o rastreio em "pra quem" (linha 27), o valor vazio
   (linha 55) e os preços diferentes do mesmo produto.
10. Faltam o frete separado (linha 19) e a correção das grafias do produto.

## Tarefas da versão mínima

Cada tarefa: cartão, aprovação, código, execução real, revisão, commit.

### Tarefa 3: corrigir a planilha organizada

- **O que fazer:** aplicar o resultado do code review e as regras de
  `docs/regras-da-planilha.md`; gerar a planilha organizada de novo.
- **Arquivos:** `src/desafio/regras.py`, `src/desafio/planilha.py`,
  `src/desafio/leitor_llm.py` e os testes.
- **Pronto quando:** a execução real gera a planilha a partir do arquivo real,
  sem chamar o Gemini, e cada exemplo de `docs/regras-da-planilha.md` sai como
  a regra diz.
- **Requisito da vaga:** dados estruturados e não estruturados; testes.

### Tarefa 4: assistente para registrar uma venda

- **O que fazer:** página em Streamlit com a caixa de chat. Ela escreve a
  venda, o Gemini traduz para os campos, o assistente mostra o que entendeu e
  pergunta o que falta uma vez; "Salvar" grava na planilha organizada.
- **Arquivos:** a página, o módulo do assistente e os testes.
- **Antes:** conferir a versão do Streamlit (regra 9) e pedir para instalar
  (regra 11).
- **Pronto quando:** "vendi um brinco para a vizinha, 5 reais, no pix" aparece
  na planilha organizada.
- **Requisito da vaga:** IA generativa (assistente); integração com APIs.

### Tarefa 5: assistente para buscar uma venda

- **O que fazer:** na mesma página, o Gemini tira da pergunta a palavra a
  procurar, o código procura em todas as colunas e o assistente responde com
  as vendas em frases simples.
- **Arquivos:** o módulo da busca, a página e os testes.
- **Pronto quando:** "cadê o rastreio do colar dourado da Ana?" mostra a venda
  com o código AA123456789BR.
- **Requisito da vaga:** dados não estruturados; Python.

### Ordem de corte (se ficar complexo)

1. Na tarefa 4, gravar o que entendeu sem a pergunta do que falta.
2. Na tarefa 5, buscar pela palavra digitada, sem o Gemini.

### Fim da versão mínima

Se estiver bom: tag `mvp` no último commit da versão mínima.

## Depois da versão mínima

1. **Consulta completa (prioridade 1):** a Maria pergunta qualquer coisa da
   tabela ("o João pagou como?", "quanto vendi em agosto?", "quem está me
   devendo?"). O Gemini traduz a pergunta num pedido fixo (filtrar, somar,
   contar, listar), validado pelo Pydantic, e o código executa.
2. Docker, CI e uma PR por tarefa.
3. Conferência guiada: ao abrir, o assistente pergunta à Maria, uma por uma,
   cada dúvida da planilha antiga. Ela confirma, corrige ou escolhe "conferir
   depois" (por exemplo, quando precisa olhar o extrato do Pix), e o que ela
   responde atualiza a planilha organizada.
4. App na internet com link fixo, para ela não depender de instalação.
