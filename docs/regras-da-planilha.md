# Regras da planilha

O caminho de tradução da planilha original para a planilha organizada. Cada
regra tem um exemplo da planilha original (pela linha) e, quando a Maria
precisa conferir, a mensagem que ela recebe. Os termos estão no `GLOSSARY.md`.

A planilha antiga é organizada só com estas regras, sem LLM: a mesma planilha
sai igual em toda execução.

## 1. Observação primeiro

A observação é lida antes de qualquer outra regra. O que ela diz vale como
campo escrito.

- Linha 36: pagamento vazio, observação "pagou no pix" → pagamento **pix**,
  escrito.

## 2. Datas

| Caso | Regra | Exemplo |
| --- | --- | --- |
| Uma leitura só | Campo escrito, só muda o formato | Linha 5 `2026-08-06` → 06/08/2026 |
| Sem ano | Deduzido como 2026 (todas as datas com ano são de 2026), com aviso | Linha 12 `28/08` → 28/08/2026 |
| Ambígua (dia/mês ou mês/dia) | Deduzida pela leitura que cai no mês das vizinhas, a confirmar | Linha 51 `9/5/26`, abaixo de `2026-09-05` → 05/09/2026 |
| Fora do mês | A confirmar, com a data das vizinhas | Linha 25 `14/09/2026` entre 18/08 e 20/08 |
| `ontem` e `hj` | Deduzidas pela venda vizinha, com aviso de que não é certeza | Linha 8 `ontem` → 10/09/2026; linha 9 `hj` → 11/09/2026 |
| Vazia, dia da semana | Não deduzida: a confirmar | Linha 14 vazia; linha 18 `segunda` |

**Fora do mês**: o mês da data não é o da venda de cima nem o da venda de baixo
(a mais próxima que tem data). A virada de mês normal, como 31/08 seguida de
02/09, não entra.

Mensagem de exemplo, linha 14:

> Esta venda está sem data: bolsa pequena para Helena, R$ 120,00, no Pix. Ela
> está entre uma venda de 11/08 e uma de 12/08. Você pode conferir a data no
> extrato do Pix.

## 3. Onde conferir

Toda data ou campo a confirmar diz onde a Maria pode achar a resposta, pela
forma de pagamento:

| Pagamento | Onde conferir |
| --- | --- |
| Pix | Extrato do Pix da conta |
| Crédito, débito, maquininha | Fatura do cartão ou a maquininha |
| Fiado, "depois paga" | A pessoa que está devendo |
| Dinheiro | Não tem onde conferir; a mensagem diz isso |

## 4. Pagamento, bandeira do cartão e vezes

- Maquininha com mais de 1 vez → **crédito**. Linha 20 `maquinha`, visa, 3
  vezes → crédito.
- Maquininha com 1 vez → a confirmar: crédito ou débito (as taxas são
  diferentes).
- Débito → 1 vez.
- A coluna se chama **Bandeira do cartão**:
  - venda no cartão com bandeira escrita → a bandeira (`visa`, `master`);
  - venda no cartão sem bandeira → "bandeira não informada";
  - venda fora do cartão → "não foi no cartão".
- Vezes fora do cartão → "não foi no cartão".

## 5. Entrega e rastreio

- `loja`, `presencial`, `ela veio buscar` → `loja`.
- `correios`, `motoboy`, `sedex` → `entrega (correios)`, `entrega (motoboy)`,
  `entrega (sedex)`.
- Rastreio na loja e no motoboy → "não se aplica". O motoboy leva a venda para
  fora da loja, mas não tem código de rastreio.
- Rastreio vazio em correios ou sedex → "não informado": o código pode existir
  e não ter sido anotado.
- Entrega vazia (11 linhas, como a linha 7) → a confirmar: as fontes não dizem
  se a venda foi na loja ou entregue. O rastreio dessas linhas fica a confirmar
  junto.
- Linha 73: entrega ` 2` (kit presente para Rita, crédito visa 2 vezes) → a
  confirmar. O que o 2 quer dizer, a planilha não diz.

## 6. Lançamentos que não são venda

- Linha 33, compra de estoque, e linha 52, devolução: ficam na planilha, numa
  lista própria, fora do total de vendas.
- Linhas 16 e 17, iguais em tudo: a Maria confirma se é uma venda ou duas.

## 7. Valor e frete

- Valor com frete escrito junto → valor da venda e frete em campos separados.
  Linha 19 `35+12 frete` → valor R$ 35,00, frete R$ 12,00. Para a Maria: "R$
  35,00 da venda, mais R$ 12,00 de frete, total R$ 47,00".
- Valor vazio → não deduzido. Quando todas as outras vendas do mesmo produto
  têm o mesmo valor, a mensagem sugere esse valor, e a Maria confirma.
  Linha 55, presilha para Camila, em dinheiro: as outras 4 presilhas custam R$
  15,00.

> Esta venda está sem valor: presilha para Camila, em dinheiro. As suas outras
> presilhas custam R$ 15,00. Podemos colocar R$ 15,00?

## 8. Pra quem

- Linha 27: em "pra quem" está `AA998877665BR`, com cara de código de
  rastreio, e a observação diz "era a Juliana" → cliente **Juliana** e
  rastreio **AA998877665BR**, deduzidos pela observação, a confirmar.
- Linha 11: em "pra quem" está um telefone, `31988887777`, com a observação
  "nao anotei o nome" → fica o telefone como jeito de achar a cliente, e o
  nome a confirmar.

## 9. Produto

- Erro de digitação de uma ou duas letras é corrigido, como formato do campo
  escrito: `brinc argola` → `brinco argola`; acentos que faltam, como `lenco` →
  `lenço`, `cordao` → `cordão`, `brinco perola` → `brinco pérola`.
- Na planilha antiga, a correção é uma lista fixa de grafias. Nas vendas novas,
  o LLM corrige ao traduzir a frase da Maria.

## 10. Diferenças para a Maria conferir

O que não é erro, mas diverge, também vai para o relatório, para ela conferir:

- Preços diferentes do mesmo produto. Exemplo: anel custa R$ 25,00 em cinco
  vendas e R$ 50,00 na linha 12. Pode ser outro modelo; ela confere se
  escreveu certo.
