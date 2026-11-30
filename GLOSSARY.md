# Glossário

**Venda**: um item vendido a um cliente, com valor, forma de pagamento e forma
de entrega.

**Lançamento**: uma linha que a Maria escreveu na planilha. Nem todo lançamento
é uma venda (compra de estoque, devolução, linha repetida).

**Planilha original**: o arquivo que a Maria já tem, do jeito que ela escreveu.
Nunca é alterada.

**Planilha organizada**: a planilha nova, com os lançamentos antigos
organizados. A tela guarda as anotações antigas e as novas em
`dados/vendas.xlsx`.

**Observação**: o que a Maria escreveu na coluna "obs". São palavras dela, lidas
antes de qualquer outra regra. Exemplo: "pagou no pix" com o pagamento vazio
quer dizer que o pagamento é pix, escrito por ela.

**Campo escrito**: um campo que estava claro no lançamento ou na observação e só
mudou de formato.

**Campo deduzido**: um campo preenchido a partir de uma pista, sempre com aviso
e com onde conferir. Exemplo: "hj" depois de uma venda de 10/09 virou 11/09,
sem certeza.

**Campo a confirmar**: um campo que as pistas não resolvem e que não é data. A
Maria confere quando quiser. Exemplo: a entrega vazia da linha 7. A data só
fica a confirmar quando não há nenhuma data em volta para deduzir.

**Data fora da ordem**: uma data que quebra a sequência das datas de cima e
de baixo, achada numa das três voltas: mês fora do período da planilha, mês
diferente das datas de cima e de baixo, dia fora da ordem no mesmo mês. Exemplo: 14/09 entre 18/08 e 20/08.
Fica como escrita, com aviso.

**Data duvidosa**: uma data deduzida ou fora da ordem. Fica marcada na tabela
e explicada no relatório, com onde conferir.

**Onde conferir**: o lugar em que a Maria pode achar a resposta de um campo a
confirmar ou deduzido: o extrato do Pix, a fatura ou a maquininha do cartão, a
pessoa que está devendo. Venda em dinheiro não tem onde conferir.

**Bandeira do cartão**: a marca do cartão (visa, master). Só existe em venda no
cartão; no cartão sem marca escrita, é "bandeira não informada".

**Não se aplica**: o campo não faz sentido para aquela venda, como o rastreio
numa venda na loja, pelo motoboy ou entregue de outro jeito, e o "como
entregou" numa venda na loja.

**Não informado**: o campo pode existir para aquela venda, mas não foi escrito,
como o rastreio de uma venda pelos correios sem código.

**Lista de produtos**: os produtos e o preço de cada um, que o Registrar
venda sugere. Mudar a lista vale só para as vendas novas; as vendas já
registradas não mudam.

**Frete**: o valor da entrega, separado do valor da venda.

**Devolução**: o lançamento do dinheiro devolvido a quem devolveu um item. É
gravada com valor negativo.

**Compra de estoque**: o lançamento do que a Maria comprou para vender, com o
total pago. Não é venda.

**Quantidade**: quantos itens foram comprados. Só existe na compra de estoque.

**Ficou**: em "Quanto vendi", o total vendido menos o que foi devolvido no
período.

**Para conferir**: a lista, em frases simples, dos campos deduzidos e a
confirmar, cada um com onde conferir.
