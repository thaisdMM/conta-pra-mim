# Mapa do conta-pra-mim

## Estado

- Feito: tarefa 1 (chamada real ao Gemini, na `main`); tarefa 3 na branch
  `feat/organizar-planilha`, com as regras antigas, esperando o code review.
- Feito: maquete da tela em Streamlit (branch `prototipo/tela-streamlit`, fora
  da `main`). Resultado: a tela de botões resolve o problema sem chat; o
  Gemini fica para depois da versão mínima.
- Regras das datas revistas: toda data é deduzida, marcada e explicada no
  relatório, sem perguntas para a Maria (`docs/regras-da-planilha.md`, seção
  2).
- Próxima: code review da branch `feat/organizar-planilha` contra
  `docs/regras-da-planilha.md`, usando a lista "Pontos para o code review";
  depois, a tarefa 3.
- Na nova conversa: ler `CLAUDE.md`, `CLAUDE.local.md`, este mapa,
  `enunciado.md` e `docs/regras-da-planilha.md`; mostrar o cartão e esperar o
  "ok".

## O problema

A Maria anota as vendas numa planilha, cada dia de um jeito, e não sabe
pesquisar nela. Ela precisa registrar uma venda e achar uma informação depois,
sozinha, sem perder o que já anotou. O exemplo do enunciado é achar "um
pagamento ou um código de rastreio" (`enunciado.md`, seção 3).

## A solução

Uma tela simples em Streamlit, que abre no computador ou no celular. Para
registrar, ela toca em botões grandes (produto, pagamento, entrega) e quase
não digita: o preço vem do produto e a data vem do dia. Para consultar, ela
procura uma palavra em todas as colunas e vê quanto vendeu num período. A
planilha antiga é organizada por regras fixas, com as dúvidas num relatório
pronto. A bagunça nasce de escrever tudo à mão, e os botões tiram essa causa.

## Decisões

| Decisão | Escolha | Alternativa recusada |
| --- | --- | --- |
| Papel do LLM | Traduz a frase da venda em campos e a pergunta em um pedido conhecido; o código executa | O LLM responde lendo a planilha (pode errar contas e inventar) |
| Planilha antiga | Só regras fixas, sem LLM, com a observação lida primeiro | Gemini deduzindo as datas que faltam (resposta mudava a cada execução) |
| Datas | Deduzir todas com regra fixa, marcar como duvidosas e explicar no relatório (`docs/regras-da-planilha.md`, seção 2) | Deixar vazias para a Maria confirmar; ler as ambíguas numa ordem fixa |
| Dúvidas para a Maria | Relatório pronto, uma frase simples por dúvida, com onde conferir; ela corrige na tabela quando quiser | Uma pergunta por dúvida (cansa uma pessoa idosa); ela conferir linha por linha |
| Onde ficam as vendas | Planilha organizada (`.xlsx`); a original nunca é alterada | Escrever na original; banco SQLite |
| Interface | Streamlit, tela de botões, testada numa maquete | Assistente de chat (ela continua digitando à mão); Django; terminal |
| Registrar venda | Botões grandes; preço pelo produto; data de hoje ou "Ontem"; "Outro" para escrever; resumo antes de salvar | O LLM traduz uma frase (vai para depois da versão mínima) |
| Consultar | Busca por palavra em todas as colunas, sem LLM; total vendido por mês ou por datas | O LLM tira a palavra da pergunta (vai para depois) |
| Gravar | Na planilha organizada, no computador da loja; no celular, pelo Wi-Fi da loja | Nuvem na versão mínima (o arquivo pode se perder; dados das clientes pedem cuidado) |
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
11. Datas pelas regras revistas: duas leituras → a de agosto ou setembro;
    março marcado como o mais fora do padrão; linha 14 → 11/08; linha 18 →
    10/08; linha 45 → 02/09; toda dedução marcada, sem perguntas.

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

### Tarefa 4: tela para registrar e consultar

- **O que fazer:** a tela da maquete, com testes. Registrar: botões de
  produto (ordem alfabética, preço sugerido, "Outro"), data (hoje, ontem,
  calendário), pagamento (bandeira e vezes só no cartão), entrega (rastreio só
  nos correios), observação, resumo antes de salvar. Consultar: busca em todas
  as colunas, tabela corrigível com data, valor em reais e pagamento em lista,
  e "Quanto vendi" por mês ou por datas.
- **Ajustes vistos no celular:** letra maior; opções uma embaixo da outra,
  para ela ver que há mais escolhas.
- **Arquivos:** a página, o módulo que lê e grava a planilha organizada e os
  testes.
- **Antes:** instalar o Streamlit no projeto (regra 11); conferir a versão
  (regra 9).
- **Pronto quando:** uma venda registrada no celular, pelo Wi-Fi, aparece na
  planilha organizada; "AA123" mostra a venda com o código AA123456789BR; o
  total de agosto bate com a soma da planilha.
- **Requisito da vaga:** dados estruturados; Python; testes.

### Ordem de corte (se ficar complexo)

1. Na tarefa 4, deixar o total por forma de pagamento para depois.
2. Na tarefa 4, deixar a correção na tabela para depois.

### Fim da versão mínima

Se estiver bom: tag `mvp` no último commit da versão mínima.

## Depois da versão mínima

1. **Onde gravar para usar fora da loja (prioridade 1):** planilha do Google
   ou banco na nuvem, e botão "Baixar minha planilha". Cuidado com os dados:
   nome e telefone de clientes, forma de pagamento e bandeira do cartão.
2. Publicar no Streamlit Community Cloud.
3. Gemini: "conte a venda" preenche os botões; perguntas como "quanto vendi
   em agosto?" viram um pedido fixo (filtrar, somar, contar, listar), validado
   pelo Pydantic, e o código executa; testar a fala (`accept_audio` da caixa
   de chat).
4. Aparência: tema, cores, uma pergunta por vez.
5. Docker e CI.
6. Talvez: site em FastAPI com deploy na nuvem.
