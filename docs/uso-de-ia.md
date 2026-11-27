# Uso de IA no desafio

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
| Usar o resumo `enunciado.md` como fonte do desafio | Recusada | O resumo omitia frases do PDF, como o objetivo; virou uma cópia fiel do PDF |
| Streamlit no lugar de Django para a página | Aceita | O assistente precisa de uma caixa de chat, que o Streamlit já traz pronta; no Django, o chat seria feito à mão |
| Só a busca por palavra na versão mínima | Aceita com ressalva | Resolve o exemplo do enunciado, mas não o problema inteiro; a consulta completa é a prioridade 1 depois da versão mínima |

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
