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
- Feito: code review da branch `feat/organizar-planilha` contra
  `docs/regras-da-planilha.md`. Os 11 pontos abaixo foram confirmados, e os
  achados novos estão nos pontos 12 a 16. Regras de datas fora da ordem, da
  entrega e do relatório acrescentadas (`docs/regras-da-planilha.md`, seções
  2, 5 e 11).
- Feito: tarefa 3, parte 1 (ficha por lançamento e datas):
  `src/desafio/ficha.py`, `src/desafio/datas.py` e
  `src/desafio/listar_datas.py`, revista e simplificada (funções repetidas
  juntas; "vizinha" saiu dos nomes, porque na planilha é uma cliente).
- Feito: tarefa 3, parte 2 (os outros campos): pagamento, entrega, valor e
  frete, pra quem, produto e a coluna Tipo (Venda, Compra de estoque,
  Devolução), cada um no seu módulo em `src/desafio/`; as fichas são montadas
  em `src/desafio/organizar.py`. O valor vazio passou a ser deduzido quando
  todas as outras vendas do produto têm o mesmo valor. O script que mostra as
  fichas agora é `src/desafio/listar_fichas.py`. O `VALOR` antigo de
  `src/desafio/regras.py` continua sem o sinal de menos: sai na parte 3; o
  novo, em `src/desafio/valor.py`, já aceita.
- Feito: tarefa 3, parte 3: `uv run python -m desafio.planilha` grava
  `dados/planilha_organizada.xlsx` sem o Gemini, com as abas Leia primeiro
  (total só das vendas), Vendas por data, Vendas na ordem dela (colunas da
  seção 11 das regras) e Para conferir, separada por situação
  (`src/desafio/relatorio.py`). Saíram `src/desafio/regras.py` e os
  pedaços de datas do leitor do Gemini, que voltou a ser o da `main`.
- Feito: tarefa 4 na branch `feat/tela-streamlit`: `uv run streamlit run
  src/desafio/tela.py` abre a tela com Registrar venda, Procurar venda e
  Quanto vendi (`src/desafio/vendas.py` faz as contas, com testes). As vendas
  antigas vêm da planilha original organizada; as novas ficam em
  `dados/vendas_novas.xlsx`, fora do Git. A correção na tabela ficou para
  depois (ordem de corte, item 2).
- Feito: tela publicada no Streamlit Community Cloud, só para conferir. No
  topo, três botões um embaixo do outro abrem cada parte; a lista de produtos
  junta as vendas antigas e as novas. Os dados da planilha são fictícios, do
  desafio.
- Limite conhecido: no Streamlit Cloud, as vendas novas ficam só até o app
  reiniciar (código novo, reboot ou 12 horas sem uso). No computador da loja,
  ficam salvas em `dados/vendas_novas.xlsx`. A correção de vendas pela tela
  depende de onde as vendas ficam guardadas.
- Feito: tarefa 5 na branch `feat/corrigir-vendas`: todas as vendas ficam num
  arquivo único, `dados/vendas.xlsx` (no Git, com os dados fictícios do
  desafio, para demonstração), criado na primeira abertura
  com as vendas antigas organizadas e as de `dados/vendas_novas.xlsx`. Na parte
  Procurar venda, a tabela corrige e apaga vendas (a data corrigida deixa de
  ser duvidosa), e o botão "Baixar minhas vendas" entrega o arquivo. Cada
  venda tem um número fixo, usado para achar a venda certa ao salvar; a busca
  mostra só as vendas, as devoluções ou as compras de estoque.
- Feito: code review da tela contra o enunciado. Corrigido na branch
  `fix/datas-e-caminhos`: nenhuma data depois de hoje, no horário de Brasília
  (registrar, calendário e correção na tabela); data corrigida vazia ou fora
  do formato não é salva; os dados são achados de qualquer pasta. README com
  capturas da tela; senhorinha no título.
- Feito: lista de produtos na branch `feat/lista-de-produtos`. Os produtos e
  os preços ficam em `dados/produtos.xlsx` (fora do Git), criado na primeira
  abertura com o valor mais comum de cada produto nas vendas
  (`src/desafio/produtos.py`). A parte nova "📦 Produtos" começa com duas
  escolhas: "➕ Novo produto" (nome e preço) ou "✏️ Mudar ou apagar um produto"
  (troca o nome e o preço, ou apaga o produto da lista depois de ela responder
  "Sim, apagar" numa janela que pergunta "Tem certeza?"). O preço nunca fica
  abaixo de zero. O "✏️ Outro" continua no Registrar, para quem não sabe da
  parte Produtos. A mudança vale só para as vendas novas: as vendas já
  registradas nunca mudam com a lista. Um nome que já existe, com outra
  maiúscula, acento ou espaços, não é salvo de novo: em Produtos aparece um
  aviso, e em "Outro" o Registrar usa o nome da lista. Um produto novo escrito
  em "Outro" entra na lista com o preço da venda. Em Procurar venda, um aviso
  diz que corrigir muda a venda já registrada.
- Feito: as dúvidas da planilha antiga na tela, na branch
  `feat/duvidas-na-tela`, do jeito "Por assunto" escolhido no protótipo
  (branch `prototipo/duvidas-na-tela`). O botão novo "❓ Para conferir"
  (`src/desafio/tela_para_conferir.py`) mostra uma introdução e três grupos:
  Confira primeiro, Confira quando puder e Só aviso. Cada dúvida aparece num
  cartão com o número da venda e o botão "Ver esta venda na tabela", que abre
  Procurar venda só com aquela venda. A dúvida de uma venda apagada não
  aparece. As frases novas valem também para a aba Para conferir.
- Feito: na branch `fix/data-futura-e-pergunta-das-datas`, uma data futura não
  é mais salva como hoje, e a explicação das datas para conferir ficou mais
  clara (tela e Excel).
- Feito: na branch `feat/devolucao-compra-e-frete`, os botões "Registrar
  devolução" e "Registrar compra de estoque" (com quantidade e total pago), o
  frete na venda entregue e, em "Quanto vendi", as devoluções descontadas no
  "Ficou" e o frete mostrado sem somar. A compra de estoque fica fora do
  "Quanto vendi". Coluna nova: Quantidade.
- Feito: code review da branch. Corrigido: depois de salvar, a tela volta
  vazia (antes as opções ficavam marcadas, mas esquecidas); a devolução exige
  valor, e a devolução sem valor é avisada em "Quanto vendi"; trocar de produto
  zera a quantidade; o resumo diz "devolução de".
- Feito: na branch `fix/calendario-trava-datas-futuras`, o calendário de
  "Outro dia" voltou a travar os dias futuros e começa vazio: uma data digitada
  que não vale não é mais salva como hoje.
- Próxima: nenhuma tarefa aprovada. A lista completa está em
  `docs/melhorias.md`.
- A Maria confere: "argola dourada" e "brinco argola" (R$ 35,00), "colar" e
  "colar dourado" (R$ 89,00) são o mesmo produto? Anel, bolsa pequena e brinco
  pequeno têm dois valores: são dois tipos?
- Na nova conversa: ler `CLAUDE.md`, `CLAUDE.local.md`, este mapa,
  `enunciado.md` e `docs/regras-da-planilha.md`; mostrar o cartão e esperar o
  "ok".

## Limitações para revisar

- A devolução não fica ligada à venda original e é descontada no mês em que
  aconteceu.
- A devolução guarda como o dinheiro voltou, não como a pessoa tinha pago.
- Produto novo escrito numa devolução ou compra não entra na lista de produtos.
- A compra de estoque tem só o total pago, sem valor por unidade, e não aparece
  em "Quanto vendi".
- A compra antiga fica sem quantidade: o "20" continua escrito no produto.
- O frete é só mostrado: não se registra quem pagou, e ele não é somado nem
  descontado.
- A linha 19 tem frete e continua "a confirmar" na entrega.
- No calendário, se ela escolhe um dia que vale e depois digita um que não
  vale, o programa continua com o primeiro: o campo fica vermelho, e o
  "Confira:" mostra o dia que será salvo.
- A explicação das datas para conferir é um texto fixo: não muda se essas
  vendas forem corrigidas ou apagadas.
- A devolução com data duvidosa não entra no aviso de datas duvidosas.
- O saldo negativo aparece como "R$ -25,00".
- No código, os nomes com "venda" também servem à devolução e à compra.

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
| Onde ficam as vendas | Um arquivo único, `dados/vendas.xlsx`, com as antigas organizadas, as novas e as correções; a original nunca é alterada | Escrever na original; a original com um arquivo de correções por cima; banco SQLite (no Streamlit Cloud, o arquivo some do mesmo jeito) |
| Interface | Streamlit, tela de botões, testada numa maquete | Assistente de chat (ela continua digitando à mão); Django; terminal |
| Registrar venda | Botões grandes; preço pelo produto; data de hoje ou "Ontem"; "Outro" para escrever; resumo antes de salvar | O LLM traduz uma frase (vai para depois da versão mínima) |
| Consultar | Busca por palavra em todas as colunas, sem LLM; total vendido por mês ou por datas | O LLM tira a palavra da pergunta (vai para depois) |
| Gravar | As vendas novas em `dados/vendas_novas.xlsx`, no computador da loja; no celular, pelo Wi-Fi da loja. Organizar de novo a planilha antiga não apaga as vendas novas | Nuvem na versão mínima (o arquivo pode se perder; dados das clientes pedem cuidado) |
| Docker, CI, uma PR por tarefa | Depois da versão mínima | Dentro da versão mínima (atrasou o que a Maria usa) |
| Frete | Valor do produto e frete em campos separados, com aviso | Um valor total com o frete na observação |
| Datas fora da ordem | Três voltas por gravidade; as linhas achadas deixam de contar como vizinhas; todas avisadas | Avisar só a linha que destoa das duas vizinhas (alarme falso na linha 26; o trecho das linhas 7 a 10 sem aviso) |
| Entrega | Duas colunas: "Entrega ou loja" e "Como entregou" (Correios, Sedex, Motoboy, Outra) | Uma coluna com Loja e os jeitos de entregar juntos |
| Relatório | Aba "Para conferir" na planilha organizada, por gravidade, com "O que eu só separei" no fim | Documento à parte (dois arquivos para ela guardar) |
| Estrutura do código da tarefa 3 | Uma ficha por lançamento, com cada campo e o seu aviso; uma função por regra | Remendar as listas paralelas do código antigo |
| Lançamentos que não são venda | Coluna "Tipo" na mesma tabela (Venda, Compra de estoque, Devolução) | Aba própria; duas tabelas na mesma aba |
| Valor vazio | O valor das outras vendas do produto, deduzido, quando todas têm o mesmo valor; com valores diferentes, a confirmar | Deixar vazio e só sugerir o valor no relatório |
| Devolução | Botão próprio, com os passos da venda sem a entrega; gravada negativa e descontada no mês em que aconteceu | Ligar à venda original (pede um passo a mais) |
| Compra de estoque | Botão próprio, com quantidade e total pago; fora do "Quanto vendi" | Quantidade escrita na observação; preço por unidade |
| Frete na tela | Campo só na venda entregue; mostrado em "Quanto vendi" sem somar | Somar no total vendido; não mostrar |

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

Achados novos do code review:

12. `src/desafio/regras.py`, `VALOR`: não aceita o sinal de menos, e a linha
    52 (`-40`) vira "Quanto foi?".
13. As mensagens "Qual é o dia?" e "Quanto foi?" (`regras.py`) perguntam à
    Maria; pelas regras novas, o relatório explica e não pergunta.
14. Linha 21, `credito 3x visa` em "como pagou": separar em crédito, Visa e 3
    vezes, sem marca na tabela, e registrar em "O que eu só separei".
15. Datas fora da ordem em três voltas, entrega em duas colunas e a aba "Para
    conferir" com os nomes novos (`docs/regras-da-planilha.md`, seções 2, 5 e
    11).
16. No código, "venda" onde o glossário diz "lançamento" e "falta" onde diz "a
    confirmar".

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
  calendário), pagamento (bandeira e vezes só no cartão), Loja ou Entrega (na
  entrega, Correios, Sedex, Motoboy ou Outra, com campo para escrever; rastreio
  só em Correios e Sedex), observação, resumo antes de salvar. Os nomes das
  colunas e dos valores são os de `docs/regras-da-planilha.md`, seção 11. Consultar: busca em todas
  as colunas, tabela corrigível com data, valor em reais e pagamento em lista,
  e "Quanto vendi" por mês ou por datas.
- **Ajustes vistos no celular:** letra maior; opções uma embaixo da outra,
  para ela ver que há mais escolhas.
- **Arquivos:** a página, o módulo que lê e grava a planilha organizada e os
  testes.
- **Antes:** instalar o Streamlit no projeto (regra 11); conferir a versão
  (regra 9).
- **Pronto quando:** uma venda registrada no celular, pelo Wi-Fi, aparece em
  `dados/vendas_novas.xlsx` e na tela; "AA123" mostra a venda com o código AA123456789BR; o
  total de agosto bate com a soma da planilha.
- **Requisito da vaga:** dados estruturados; Python; testes.

### Ordem de corte (se ficar complexo)

1. Na tarefa 4, deixar o total por forma de pagamento para depois.
2. Na tarefa 4, deixar a correção na tabela para depois.

### Fim da versão mínima

Se estiver bom: tag `mvp` no último commit da versão mínima.

## Depois da versão mínima

1. **Onde gravar para usar fora da loja (prioridade 1):** planilha do Google
   ou banco de dados na nuvem (por exemplo, Neon), com o link da tela protegido
   por login (`docs/melhorias.md`, item 18). Cuidado com os dados:
   nome e telefone de clientes, forma de pagamento e bandeira do cartão.
2. Publicar no Streamlit Community Cloud.
3. Gemini: "conte a venda" preenche os botões; perguntas como "quanto vendi
   em agosto?" viram um pedido fixo (filtrar, somar, contar, listar), validado
   pelo Pydantic, e o código executa; testar a fala (`accept_audio` da caixa
   de chat). Antes, revisar `src/desafio/leitor_llm.py` e
   `src/desafio/venda.py` (tarefa 1): foram feitos para organizar uma linha da
   planilha antiga, com as regras antigas (origem "falta", entrega numa coluna
   só, datas pelas vizinhas, `credito 3x visa` como deduzido). Ficam o limite
   de tempo, os erros, a validação com Pydantic e a temperatura 0.
4. Aparência: tema, cores, uma pergunta por vez.
5. Docker e CI.
6. Talvez: site em FastAPI com deploy na nuvem.
