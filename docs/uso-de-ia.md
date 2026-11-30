# Uso de IA no desafio

Este registro conta como as decisões do projeto foram tomadas e onde a IA
entrou. O enunciado pede para explicar, "se usou inteligência artificial, onde
concordou ou discordou dela" (`enunciado.md`, seção 6).

## As ferramentas

- **Claude Code**: escreve o código, os testes e a documentação. Fez comigo
  rodadas de perguntas (com a skill `grill-with-docs` no começo) e
  conferiu os fatos na planilha e no enunciado.
- **Gemini**: dentro do projeto, organiza um lançamento da planilha a partir
  de texto livre. Fora do projeto, usei para pesquisar soluções simples em
  Python que trabalham com planilhas do Excel.

O Claude propõe e escreve; as decisões são minhas. As seções abaixo dizem, em
cada fase, quem levantou cada ideia.

## Como o projeto mudou

### 1. O primeiro plano

Fizemos rodadas de perguntas com a skill `grill-with-docs`. Delas saiu o
primeiro mapa: um assistente de chat em que a Maria escreve a venda do jeito
dela e o LLM traduz. Aceitei umas sugestões e recusei outras (tabela
"Sugestões da IA", abaixo).

### 2. A revisão do plano

O código entregava uma planilha organizada que não era real: datas ambíguas
lidas por palpite e respostas do Gemini que mudavam a cada execução. Parei o
código e questionei o plano: se a conversa não tinha ficado viciada, se os
dados estavam sendo olhados e se o que estávamos entregando ajudava a Maria.

Pedi a contagem da planilha original e propus as regras de negócio de
pagamento, cartão, entrega e rastreio. Recusei deduzir datas sem pista. As
regras foram reescritas em `docs/regras-da-planilha.md` (resumo em "Revisão
do plano", no fim deste arquivo).

### 3. A tela: uma solução mais simples

O plano ainda era o assistente de chat. Questionei se ele resolvia o problema
da Maria: ela anota mal porque digita tudo à mão, e no chat ela continua
digitando. O enunciado pede algo "o mais rápido e prático possível para ela"
e que ela consiga "usar sozinha". O Claude tinha concordado com o chat e não
tinha proposto um caminho mais simples.

Antes de levar a pergunta ao Claude, pesquisei com o Gemini soluções simples
em Python que usam planilhas do Excel, para uma pessoa idosa. O Gemini
sugeriu Streamlit, NiceGUI e Gradio, com o Streamlit como o caminho mais
rápido, e lembrou que, para esse público, valem poucos botões, letras grandes
e um fluxo guiado. Levei a pergunta ao Claude, que listou opções (Streamlit,
Tkinter, listas de escolha no próprio Excel) e também recomendou o Streamlit,
com uma tela de botões. Escolhi essa tela, pedi uma maquete e a
testei no celular.

Na maquete, pedi:

- o total vendido num período;
- um jeito de escrever um produto que não está nos botões;
- um campo de observação;
- letra maior, produtos em ordem alfabética e opções uma embaixo da outra,
  para ela ver que há mais escolhas.

O assistente de IA ficou como melhoria, depois da versão mínima.

### 4. As datas: deduzir e avisar, sem perguntar

Minha ideia inicial era perguntar à Maria cada data duvidosa. Revi: uma
pergunta para cada dúvida cansa uma pessoa idosa, e ela deixaria de usar a
ferramenta. Decidi deduzir as datas com regras fixas, marcar cada uma como
duvidosa e entregar o relatório pronto, com onde conferir (extrato do Pix,
maquininha). Ela corrige quando quiser.

As regras são minhas; o Claude conferiu cada uma na planilha.

| Minha regra | O que a conferência mostrou |
| --- | --- |
| Data com duas leituras: vale a que cai em agosto ou setembro, os meses da planilha | Em todas essas datas, só uma leitura cai no mês 8 ou 9; nenhuma empata |
| As datas de março (`12/3`, `12 de marco`) vão no relatório como as mais fora do padrão | As duas são em dinheiro: não há extrato onde conferir |
| Linha 14, sem data, entre 11/08 e 12/08: 11/08 | O Claude corrigiu a citação: o enunciado diz que ela "**às vezes** esquece e o lançamento é do dia anterior", não "geralmente" |
| Linha 18, `segunda`: a segunda anterior às vendas vizinhas de agosto, 10/08 | Li a venda de baixo como 15/09; o Claude mostrou que era 15/08. Ele sugeriu 07/09; recusei, porque as vizinhas são de agosto |
| Linha 45, sem data: setembro, porque agosto já tinha acabado | Para o dia, aceitei a sugestão do Claude: 02/09, a data da venda logo abaixo |

Num caso real, essas datas seriam conferidas numa conversa com a Maria. Aqui,
sem essa conversa, deduzi com regra fixa e deixei tudo marcado e explicado,
para não pôr um dado errado sem aviso nas contas do mês dela.

### 5. O code review com as regras novas

O code review comparou o código da planilha com as regras novas: o código
seguia as regras antigas, e quase todos os exemplos saíam errados. Na revisão,
defini a regra das datas fora da ordem. A Maria anota todo dia, uma linha
abaixo da outra, então toda data que quebra a sequência vai para o relatório,
da mais grave para a menos grave, mesmo quando o erro pode estar só no mês.

### 6. A tarefa 3: a regra que já estava pronta

No começo da tarefa 3, o Claude voltou a perguntar sobre regras que eu já
tinha definido e que um rascunho já tinha conferido na planilha: a lista das
outras segundas possíveis da linha 18 e o empate na segunda volta. Depois,
propôs trocar a minha regra das vizinhas por uma janela de 10 linhas acima e
abaixo. Tive de explicar de novo como a regra funciona: as três voltas vão
tirando as linhas fora do lugar, e a data sai das vizinhas que sobram. Pedi
que ele relesse o enunciado, que traz as duas pistas da regra: ela anota "uma
linha abaixo da outra", e "às vezes esquece e o lançamento é do dia anterior".
Recusei a janela, e a regra ficou como estava.

Para mostrar a inferência, propus contar as datas escritas em dois blocos. Das
linhas 2 a 43, 28 são de agosto, 7 de setembro (6, contando uma vez as linhas
repetidas) e 2 de março; das linhas 44 a 73, as 29 são de setembro. Uma data
sem número no meio do bloco de agosto, como a `segunda`, é de agosto. A conta
ficou em `docs/regras-da-planilha.md`, seção 2.

Também corrigi a minha lista de outras segundas: eu tinha posto 07/09 e 14/09
porque li a venda seguinte como 15/09. Ficaram 17/08, a segunda seguinte, e
07/09, a segunda mais perto da venda de 05/09 logo acima.

## Sugestões da IA

| Sugestão da IA | Decisão | Motivo |
| --- | --- | --- |
| Medir a duração da chamada em `verificar_llm.py` com `time.perf_counter()` em vez de `time.time()` | Aceita | `perf_counter` não é afetado por ajustes no relógio do computador e é mais preciso |
| Manter os nomes curtos `m` e `n` em `verificar_llm.py` | Recusada | Não quero abreviações no código; viraram `modelo_disponivel` e `nome` |
| Deixar o Docker como melhoria, fora do MVP | Recusada | Docker e CI se criam no início do projeto; escrever o Dockerfile é rápido |
| Tirar o filtro de `docs/` do CI para a PR só de documentação não travar | Recusada | Segui o padrão do meu outro projeto: o CI pula documentação e a dona do repositório faz o merge |
| Commit direto na `main`, sem PR, para ganhar tempo | Recusada | Com mais prazo, uma PR por tarefa com CI obrigatório mostra o trabalho profissional |
| Usar FastAPI para a página e o serviço | Recusada | Escolhi Django, que domino mais: no MVP, preciso revisar e explicar cada linha |
| Abrir uma PR para o commit só de documentação do mapa | Recusada | Documentação vai direto na `main`, como no meu outro projeto; a PR travou no merge |
| Deixar o LLM marcar como "escrito" o cartão e as parcelas tirados de "credito 3x visa" | Recusada | Saíram de outra coluna, então são "deduzido"; a regra dizia "claro no lançamento" e se cruzava com a de "deduzido"; reescrevi com a coluna de cada campo e um exemplo, e o Gemini acertou |
| Frete "0,00" deduzido numa venda na loja | Recusada | Um zero inventado esconde um frete esquecido; o frete só entra quando está escrito, e o Pydantic recusa frete deduzido |
| Deixar o nome do modelo escrito no código, como padrão | Recusada | Configuração vem do `.env`; o programa avisa quando falta |
| Ler as datas X/Y/AA ambíguas, como `8/6/26`, sempre como mês/dia | Recusada | A planilha usa as duas ordens: a linha 21 (`8/16/26`) só pode ser mês/dia e a 22 (`17/08/2026`) só pode ser dia/mês |
| O Gemini deduzir as datas que as regras não entendem | Recusada | A resposta mudava a cada execução; a planilha antiga passou a usar só regras fixas |
| Preencher a data vazia com a data das vendas vizinhas | Recusada | As linhas não estão sempre em ordem de data; a Maria confere, com a indicação de onde conferir |
| Deduzir `ontem`, `hj` e `segunda` pelas vendas vizinhas | Aceita em parte | `ontem` e `hj` são deduzidas com aviso; `segunda` não, porque a venda de baixo é de agosto e a de cima, de setembro |
| Escrever "não tem cartão" na bandeira das vendas em pix ou dinheiro | Recusada | A pessoa não pagou no cartão, o que é diferente de não ter cartão; ficou "não foi no cartão" |
| Contar "13 voltas no tempo" nas datas | Recusada | O número saiu das datas já transformadas pelo código; na planilha original, com as datas de leitura única, a volta é uma só |
| Usar o resumo `enunciado.md` como fonte do desafio | Recusada | Percebi que o resumo omitia frases do PDF, como o objetivo, e pedi a cópia fiel do PDF |
| Streamlit no lugar de Django para a página | Aceita | O assistente precisa de uma caixa de chat, que o Streamlit já traz pronta; no Django, o chat seria feito à mão |
| Só a busca por palavra na versão mínima | Aceita com ressalva | Resolve o exemplo do enunciado, mas não o problema inteiro; a consulta completa é a prioridade 1 depois da versão mínima |
| A `segunda` da linha 18 como 07/09 | Recusada | As vendas vizinhas são de agosto: ficou 10/08, marcada como duvidosa |
| Pôr na maquete a caixa de chat com o Gemini, para comparar as telas | Adiada | O Gemini é a fase seguinte; primeiro a tela simples precisa resolver sozinha |
| Aviso de que, publicada no Streamlit Community Cloud, a tela pode perder o arquivo gravado | Aceita | Na versão mínima, ela usa no computador ou no celular pelo Wi-Fi da loja, e o arquivo fica gravado; onde gravar na nuvem é o primeiro passo depois, com cuidado com os dados das clientes |
| Tirar as linhas já achadas antes de olhar as vizinhas de novo, para a linha 26 não virar alarme falso | Aceita | Juntei com a minha ideia de olhar primeiro os casos mais graves: três voltas, da mais grave para a menos grave |
| Não avisar as datas fora da ordem dentro do mesmo mês, para não encher o relatório | Recusada | Ela anota todo dia, uma linha abaixo da outra; um dia fora da ordem pode ser um mês escrito errado, e toda linha duvidosa vai para o relatório |
| Nomes das voltas presos aos meses, como "Mês fora de agosto e setembro" | Aceita em parte | No projeto, "Mês fora do período da planilha", que vale para outros dados; para a Maria, "Datas fora de agosto e setembro" |
| Entrega numa coluna só, com Loja, Correios, Sedex, Motoboy e Outra | Recusada | Duas colunas, "Entrega ou loja" e "Como entregou", como ela já anota |
| Rastreio "não informado" quando a entrega for Outra | Recusada | Só Correios e Sedex costumam ter código; Motoboy e Outra ficam "não se aplica" |
| Separar `credito 3x visa` sem marca na tabela e contar no relatório | Aceita | Ela escreveu os três dados, só que juntos; a marca de dúvida confundiria a Maria |
| Anotar o limite da regra de ordem junto da regra, e não num ADR | Aceita | É uma regra de negócio, não de arquitetura; quem mudar a regra lê o limite no mesmo lugar |
| Não mexer agora no leitor do Gemini da tarefa 1 e revisá-lo antes da fase do Gemini | Aceita | O Gemini vai ler uma frase da Maria, não uma linha da planilha; o pedido será refeito |
| Achar o mês da `segunda` e desempatar a segunda volta por uma janela de 10 linhas acima e abaixo | Recusada | A minha regra das três voltas e das vizinhas já estava definida e conferida; o Claude insistiu em algo pronto, e tive de explicar de novo com o enunciado |
| Desempatar a segunda volta tirando primeiro o trecho de cima | Aceita | É o que o rascunho conferido já fazia, e o resultado nesta planilha é o certo |
| Uma ficha por lançamento, com cada campo pelo nome e o seu aviso, em arquivos novos (`ficha.py`, `datas.py`) | Aceita | O código antigo ligava listas paralelas pela posição; o antigo só sai na parte 3 |
| Trocar "venda" por "lançamento" nas frases das datas, como pede o glossário | Recusada em parte | "Lançamento" é difícil para a Maria, e "vizinha" confunde com a cliente "a vizinha"; ficou "anotação", com "de cima" e "de baixo". O glossário estava atrasado e foi corrigido, em vez de o código seguir um termo antigo |
| Na revisão que pedi de `datas.py`, juntar as funções repetidas e tirar sobras | Aceita | Menos complexidade desnecessária, mesma saída real |
| Juntar os quatro leitores de data num só | Recusada | Prefiro funções pouco acopladas, que fazem uma coisa só e são mais fáceis de corrigir |
| Tirar "vizinha" também do texto da volta | Aceita | Na planilha, "vizinha" é uma cliente |
| Lançamentos que não são venda numa coluna "Tipo", na mesma tabela | Aceita | Pensei em duas tabelas na mesma aba, mas cada venda nova teria de entrar entre elas; com a coluna, a tela soma só as vendas e a busca acha a devolução |
| Regra anterior: valor vazio fica vazio, só com a sugestão do valor das outras vendas do produto | Mudada por mim | Ideia minha: quando todas as outras vendas do produto têm o mesmo valor, o valor é deduzido e marcado, como as datas; com valores diferentes, fica a confirmar |
| Frase da aba Para conferir feita da venda resumida, do motivo já guardado na ficha e de onde conferir, sem reescrever os motivos | Aceita | Evita mexer de novo nas regras das partes 1 e 2 |
| Uma frase por dúvida, com a explicação inteira em cada linha | Recusada | Ficou difícil de ler: a explicação se repetia em quase todas as linhas. Pedi as dúvidas separadas por situação, como listas, e o ano de 2026 numa lista só, porque é a dedução mais provável de estar certa |
| Cada situação com título, uma frase de explicação e uma tabela (Linha original, Venda, O que ficou, Onde conferir) | Aceita | Só o número da linha seria ruim de ler; com a venda resumida, ela acha a anotação sem abrir a outra aba |
| Vendas só na ordem da planilha original | Recusada | Ideia minha: duas abas, uma por data, mais fácil de ler, e outra na ordem dela, para ela ver onde errou |
| Mesmo aviso em três colunas (entrega vazia) como um item só | Aceita | A mesma dúvida não precisa aparecer três vezes |
| Vendas novas num arquivo próprio (`dados/vendas_novas.xlsx`), e não na planilha organizada | Aceita | Organizar de novo a planilha antiga apagaria as vendas novas |
| Deixar a correção na tabela para depois | Aceita | Já estava na ordem de corte do mapa; quero publicar a tela logo para conferir online |
| Preço sugerido pelo valor mais comum de cada produto na planilha, e não por uma lista escrita no código | Aceita | O preço vem dos dados dela e não precisa ser mantido à mão |
| Mostrar o que falta só quando ela toca em salvar, e deixar fixa a mensagem de venda salva | Aceita | No Streamlit Cloud, vi que o aviso do que falta aparecia logo depois de salvar, e a Maria acharia que a venda não foi salva |
| Um arquivo único com todas as vendas, em vez da planilha original com um arquivo de correções por cima | Aceita | Menos código; corrigir, apagar e baixar usam o mesmo arquivo |
| Guardar as vendas no Google Sheets já nesta versão | Adiada | Não cabia no tempo com segurança; fica como próximo passo, com o link da tela protegido por login |
| Corrigir na própria tabela da busca, em vez de um botão "Corrigir" que abre o formulário | Aceita | É a versão mais básica; o formulário fica para depois, se a tabela for difícil no celular |
| Na revisão do código, datas depois de hoje e o dia de hoje pelo relógio do servidor (no Streamlit Cloud, talvez o horário de Londres) | Aceita | Datas erradas eram o maior problema da planilha da Maria; a tela não pode criar o mesmo erro |
| Lista de produtos própria, em vez do preço tirado das vendas, para editar o nome e o preço sem mudar as vendas já registradas | Aceita | Ela pediu que as vendas passadas nunca mudem: um preço novo vale só para as vendas novas, como numa loja |
| Na lista de produtos, trocar o nome também nas vendas antigas | Recusada | O que foi vendido fica como foi; um erro pontual se corrige na tabela da busca, com aviso |
| Sugerir o produto enquanto ela digita (`selectbox` com `accept_new_options`) | Adiada | Trocaria os botões da lista; o aviso de nome repetido resolve agora |
| Mostrar as dúvidas por assunto, em três grupos (Confira primeiro, Confira quando puder, Só aviso), escolhido num protótipo com três jeitos | Aceita | É o jeito que separa o que muda o total do que é só aviso, sem esconder nenhuma dúvida |
| Não mostrar a dúvida de uma venda apagada da tabela | Aceita | Sem a venda, não há o que conferir nem o que abrir na tabela |
| Descontar a devolução no mês em que a pessoa devolveu, sem ligar à venda original | Aceita | É quando o dinheiro sai; a ligação pedia um passo a mais. Ficou como limitação |
| Compra de estoque sem campo de quantidade, com a quantidade na observação | Recusada | A quantidade ajuda: entrou um campo, com o total pago e sem valor por unidade |
| Não mostrar o frete em "Quanto vendi" | Recusada | Ela precisa ver o frete e a devolução do mês, sem somar no total vendido |
| Começar quantidade, total pago e frete em zero, depois de a prova no navegador mostrar os botões − e + desligados nos campos vazios | Aguardando revisão | Zero quer dizer "não informado", e ela pode só tocar no + |
| Corrigir depois do code review: tela que mantinha as opções marcadas depois de salvar, devolução sem valor, quantidade que passava de um produto para outro e testes com mais de um comportamento | Aceita | A primeira podia gravar o dia errado na segunda venda seguida |
| Atualizar o README só nas funções e capturas, deixando o diagrama "Como funciona" como estava | Recusada | O diagrama era anterior às mudanças: faltavam a lista de produtos, a leitura da planilha original pelo "Para conferir" e a devolução e a compra |
| Liberar os dias futuros no calendário, com aviso e sem salvar, para o programa receber a data digitada | Recusada | O calendário tem de travar o futuro, senão ela erra. O erro era a data digitada virar hoje: a trava voltou, e o calendário começa vazio |

## Revisão do plano

O primeiro mapa definiu as regras de tratamento antes de a planilha ser contada
e deu a elas liberdade para deduzir: ler datas ambíguas numa ordem fixa, pôr o
ano sem aviso, preencher datas vazias pelas vizinhas. O Gemini apenas repetiu
essa liberdade, com respostas que mudavam a cada execução. Na revisão, o código
e o plano foram comparados com o PDF e com a planilha original, fato por fato,
e as regras foram reescritas em `docs/regras-da-planilha.md`: só se deduz com
uma pista, sempre com aviso e com onde conferir; as observações da Maria são
lidas antes de qualquer regra; e o assistente passou a responder consultas, o
ponto central do enunciado.
