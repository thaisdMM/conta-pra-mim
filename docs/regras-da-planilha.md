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

Toda data deduzida fica marcada como duvidosa e vai para o relatório pronto,
com o motivo e onde conferir. A Maria não recebe uma pergunta para cada
dúvida: ela corrige na tabela quando quiser. Uma pergunta para cada dúvida
cansaria uma pessoa idosa, e ela deixaria de usar a ferramenta.

| Caso | Regra | Exemplo |
| --- | --- | --- |
| Uma leitura só | Campo escrito, só muda o formato | Linha 5 `2026-08-06` → 06/08/2026 |
| Sem ano | Deduzido como 2026 (todas as datas com ano são de 2026), marcada | Linha 12 `28/08` → 28/08/2026 |
| Duas leituras (dia/mês ou mês/dia) | Vale a leitura que cai em agosto ou setembro, os meses da planilha; marcada. Em todas essas datas, só uma leitura cai no mês 8 ou 9 | Linha 51 `9/5/26` → 05/09/2026; linha 6 `8/6/26` → 06/08/2026 |
| Março | Lida como dia/mês e marcada como a data mais fora do padrão. As duas são em dinheiro: não há registro onde conferir, só a memória da Maria | Linha 23 `12/3` e linha 31 `12 de marco` → 12/03/2026 |
| Fora da ordem | Fica como escrita, marcada, numa das três voltas (abaixo) | Linha 25 `14/09/2026` entre 18/08 e 20/08 |
| `ontem` e `hj` | Deduzidas pela venda logo abaixo, marcadas | Linha 8 `ontem` → 10/09/2026; linha 9 `hj` → 11/09/2026 |
| Vazia no mesmo mês | A data mais antiga das duas em volta (a de cima e a de baixo), marcada, mesmo quando os dias não são seguidos. O enunciado diz que ela "às vezes esquece e o lançamento é do dia anterior" (seção 1) | Linha 14, entre 11/08 e 12/08 → 11/08/2026 |
| Vazia na virada do mês | O mês que começa depois das datas de cima; o dia da venda logo abaixo; marcada | Linha 45: acima 29/08, 30/08, 31/08 (a linha 44, 12/09, é dia fora da ordem e não conta); abaixo 02/09, 03/09 → 02/09/2026 |
| Dia da semana | A segunda-feira anterior às vendas de cima e de baixo, marcada, com as outras segundas possíveis no relatório | Linha 18 `segunda`: em volta, 11/08 (terça), 12/08 (quarta), 15/08 → 10/08/2026; também possíveis 17/08 (a segunda seguinte) e 07/09 (a segunda mais perto de 05/09, as linhas 16 e 17, fora da ordem logo acima) |

**De onde vem o mês das datas sem número.** O enunciado traz duas pistas
(seção 1): ela anota "todo dia", "uma linha abaixo da outra", e "às vezes
esquece e o lançamento é do dia anterior". Então as datas deveriam crescer de
cima para baixo, e uma linha pode ser de um dia antes. A contagem das datas
escritas mostra dois blocos:

| Linhas | Agosto | Setembro | Março |
| --- | --- | --- | --- |
| 2 a 43 | 28 | 7 (6, contando uma vez as linhas 16 e 17, repetidas) | 2 |
| 44 a 73 | 0 | 29 | 0 |

Uma data sem número no meio de um bloco fica com o mês do bloco: a `segunda`
da linha 18 é de agosto. A dúvida de setembro vai para o relatório, porque há
uma venda de 05/09 logo acima. As exceções são `ontem` e `hj` (linhas 8 e 9):
elas estão dentro do trecho de setembro das linhas 7 a 10 e saem da venda logo
abaixo; o trecho inteiro vai para o relatório.

**Fora da ordem.** O enunciado diz que "Todo dia ela abre uma planilha do Excel
e anota, uma linha abaixo da outra". Uma data que quebra a sequência das
datas de cima e de baixo pode estar errada, até no mês, e vai para o relatório. As datas são
olhadas em três voltas, da mais grave para a menos grave. As linhas achadas
numa volta deixam de contar como datas em volta nas voltas seguintes e nas
regras que usam as datas de cima e de baixo, como a da linha 18:

1. **Mês fora do período da planilha**: fora de agosto e setembro. Linhas 23
   e 31.
2. **Mês diferente das datas de cima e de baixo**: um trecho de datas de um
   mês entre datas do outro mês. Linhas 7 a 10, 16 e 17, 25, 27 e 33. As linhas 8 e 9,
   deduzidas pelo trecho 7 a 10, vão junto.
3. **Dia fora da ordem no mesmo mês**: uma data que não fica entre a de cima e
   a de baixo. Linhas 12, 44, 48, 52, 66 e 70.

Toda data dessas fica como escrita, marcada como duvidosa. A virada de mês
normal, como 31/08 seguida de 02/09, não entra.

**Limites desta regra.** A regra só percebe uma data que quebra a sequência das
datas de cima e de baixo. Um trecho longo com o mesmo mês errado em todas as linhas passa sem
aviso; só a Maria, o extrato do Pix ou a maquininha confirmam. As voltas foram
conferidas nesta planilha: com outros dados, a lista de linhas muda, e a regra
precisa ser conferida de novo.

Mensagem de exemplo, linha 14:

> Esta venda estava sem data: bolsa pequena para Helena, R$ 120,00, no Pix.
> Coloquei 11/08, porque ela está entre uma venda de 11/08 e uma de 12/08.
> Você pode conferir a data no extrato do Pix.

## 3. Onde conferir

Toda data deduzida e todo campo a confirmar diz onde a Maria pode achar a resposta, pela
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

Duas colunas: **Entrega ou loja** (Loja ou Entrega) e **Como entregou**
(Correios, Sedex, Motoboy ou Outra; em Outra, ela pode escrever como foi).

- `loja`, `presencial`, `ela veio buscar` → Loja; "Como entregou" fica "não se
  aplica".
- `correios`, `sedex`, `motoboy` → Entrega; "Como entregou" fica Correios,
  Sedex ou Motoboy.
- Rastreio na loja, no motoboy e em Outra → "não se aplica". O motoboy leva a
  venda para fora da loja, mas não tem código de rastreio.
- Rastreio vazio em Correios ou Sedex → "não informado", por padrão: o código
  pode existir e não ter sido anotado.
- Entrega vazia (11 linhas, como a linha 7) → a confirmar nas duas colunas: as
  fontes não dizem se a venda foi na loja ou entregue. O rastreio dessas linhas
  fica a confirmar junto.
- Linha 73: entrega ` 2` (kit presente para Rita, crédito visa 2 vezes) → a
  confirmar. O que o 2 quer dizer, a planilha não diz.

## 6. Lançamentos que não são venda

- Linha 33, compra de estoque, e linha 52, devolução: ficam na tabela com a
  coluna Tipo (Compra de estoque, Devolução), fora do total de vendas. As
  outras linhas são Venda.
- Linhas 16 e 17, iguais em tudo: a Maria confirma se é uma venda ou duas.

## 7. Valor e frete

- Valor com frete escrito junto → valor da venda e frete em campos separados.
  Linha 19 `35+12 frete` → valor R$ 35,00, frete R$ 12,00. Para a Maria: "R$
  35,00 da venda, mais R$ 12,00 de frete, total R$ 47,00".
- Valor vazio, com todas as outras vendas do mesmo produto no mesmo valor →
  esse valor, deduzido e explicado no relatório. Linha 55, presilha para
  Camila, em dinheiro: as outras 4 presilhas custam R$ 15,00 → R$ 15,00.
- Valor vazio, com valores diferentes nas outras vendas do mesmo produto →
  não deduzido, a confirmar; a mensagem lista os valores.

> Esta venda estava sem valor: presilha para Camila, em dinheiro. Coloquei
> R$ 15,00, o valor de todas as suas outras presilhas. Venda em dinheiro não
> tem onde conferir.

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

## 11. O relatório

Uma aba "Para conferir" na planilha organizada, com tudo o que foi deduzido ou
está a confirmar, separado por situação, da mais grave para a menos grave:
"Datas fora de agosto e setembro", "Datas com o mês diferente das de cima e de
baixo", "Datas com o dia fora da ordem", "Datas deduzidas pelas anotações de
cima e de baixo", "Anotações repetidas", "Valores para conferir", "Pra quem",
"Entrega e rastreio", "Pagamento", "Ano deduzido: 2026", "Dia e mês que podiam
ser trocados" e, no fim, "O que eu só separei". Cada situação tem o título, uma
frase que a explica uma vez só e uma tabela com Linha original · Venda · O que
ficou · Onde conferir. Uma data pode estar em mais de uma situação: a linha 27
está no mês diferente, e o ano dela está na lista do ano. Em "O que eu só
separei" entra o que ela escreveu junto e o código separou, como `credito 3x
visa` (linha 21) → crédito, Visa, 3 vezes. Na tabela, esses campos ficam sem
marca.

As vendas ficam em duas abas com as mesmas colunas: "Vendas por data" (pela
data e, no mesmo dia, pela linha original) e "Vendas na ordem dela" (na ordem
da planilha original), para ela conferir onde escreveu.

Colunas: Data · Data duvidosa · Tipo · Produto · Quantidade · Pra quem · Valor · Frete ·
Como pagou · Bandeira do cartão · Vezes · Entrega ou loja · Como entregou ·
Rastreio · Observação · Linha original. Os valores são os da tela: Venda,
Compra de estoque ou Devolução; a Quantidade só existe nas compras novas; Pix, Dinheiro, Cartão de crédito, Cartão de
débito, Fiado; Loja ou Entrega; Correios, Sedex, Motoboy, Outra.
