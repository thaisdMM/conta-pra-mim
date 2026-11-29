# Melhorias

O que ficou de fora da versão entregue, em ordem de prioridade. As decisões já
tomadas estão em `docs/mapa.md`.

## Próximas

1. **Corrigir só esta venda ou todas as iguais.** Ao corrigir o valor ou o
   nome de uma venda na tabela, perguntar: "corrigir só esta ou as 3 vendas de
   pulseira com R$ 12,00?". Hoje a correção vale só para a venda mudada, e as
   outras iguais podem ter o mesmo erro. Vale também para produtos parecidos
   ("argola dourada" e "brinco argola", R$ 35,00; "colar" e "colar dourado",
   R$ 89,00), que a lista de produtos não junta. Anel (R$ 25,00 e R$ 50,00),
   bolsa pequena (R$ 120,00 e R$ 80,00) e brinco pequeno (R$ 18,00 e
   R$ 30,00) podem ser dois tipos cada. Pedir para ela conferir antes.
2. **Sugerir o produto enquanto ela digita.** Em "Outro", o nome repetido só é
   achado depois de escrito. No Streamlit 1.67.0, `selectbox` com
   `accept_new_options` mostra os nomes parecidos enquanto ela digita, mas
   troca os botões da lista por uma lista que abre.
3. **Mais de um produto na mesma venda.** Hoje o Registrar escolhe um
   produto por venda. A ideia: ela marca vários, vê no fim "são 3 produtos"
   e tira o que marcou errado. Antes, decidir: uma linha por produto (com a
   mesma data, cliente e pagamento) ou uma linha com todos; como o "Quanto
   vendi" conta o número de vendas; e onde fica o preço de cada produto.
4. **As dúvidas da planilha antiga na tela.** Hoje a aba Para conferir só
   existe em `dados/planilha_organizada.xlsx`, e o arquivo baixado pela tela
   não tem essa aba. Na tela, ela vê "Data duvidosa = sim", mas não o motivo
   nem onde conferir. Fazer um protótipo antes de decidir o formato.

## Correção na tabela (Procurar venda)

5. **Produto e valor obrigatórios ao corrigir.** A data já é conferida. Falta
   não salvar Produto vazio e Valor vazio ou fora do formato (`40,5`,
   `1.200,00` e `35.00` são aceitos hoje e saem do total; `-10,00` é aceito
   numa venda). A decidir: se Como
   pagou também é obrigatório.
6. **Desfazer ou confirmar.** Uma venda apagada por engano não volta. Ideias:
   "Tem certeza?" antes de salvar, ou guardar a versão anterior do arquivo.
7. **Listas dentro da tabela** em Como pagou, Bandeira, Entrega ou loja, Como
   entregou e Tipo. No Streamlit 1.67.0, `SelectboxColumn` só aceita as opções
   da lista: usar as opções prontas mais os valores que já existem na coluna.
8. **Botão "Confirmar a data"** nas datas duvidosas: a coluna vira "não" sem
   ela reescrever a data.
9. **Botão "Corrigir"** que abre o formulário do Registrar venda já
   preenchido, mais fácil no celular do que a tabela.
10. **Correções não salvas somem ao trocar a busca.** Perguntar antes de
   trocar, ou guardar as correções pendentes.
11. **Duas telas ao mesmo tempo.** Se outro aparelho apaga uma venda enquanto
   ela corrige, a correção pode ir para a venda errada: guardar os números das
   vendas junto com a tabela, na primeira vez que ela aparece.
12. **A busca procura também nas colunas internas** (Número, Linha original,
    Data duvidosa): procurar "sim" ou "2" traz vendas sem relação.
13. **Texto que começa com "=" vira fórmula** no arquivo baixado: gravar as
    células como texto.

## Onde ficam as vendas

14. **Google Sheets, com o link da tela protegido por login.** No Streamlit
    Cloud, as vendas novas e a lista de produtos (`dados/produtos.xlsx`) ficam
    só até o app reiniciar. Só mudam
    `ler_vendas` e `gravar_arquivo_das_vendas`, em `src/desafio/vendas.py`.
    Antes: conta de serviço no Google Cloud e chave nos Secrets do Streamlit.
15. **Arquivo de demonstração separado.** `dados/vendas.xlsx` está no Git: no
    computador da loja, cada venda muda um arquivo do repositório, e um
    `git checkout -- .` apaga as vendas. Usar outro nome para o arquivo de
    demonstração e copiar na primeira abertura.
16. **Organizar a planilha antiga sem refazer tudo.** `uv run python -m
    desafio.planilha` grava `dados/planilha_organizada.xlsx` do zero a cada
    execução.

## Código

17. **Simplificar:**
    - `__init__.main` imprime "Hello from desafio!" e a descrição do
      `pyproject.toml` ainda é a do modelo de repositório.
    - `NOMES_DOS_MESES` está repetido em `tela.py` e `datas.py`.
    - `venda.Venda` (Pydantic) e `vendas.Venda` (dicionário) têm o mesmo nome.
    - `src/desafio/datas.py` é o maior módulo.
18. **`leitor_llm.py` e `venda.py`** não são usados pela tela; ficam para o
    Gemini (item 19). `leitor_llm.py` importa `httpx2`, que é só uma
    dependência indireta.

## Depois

19. **Gemini na tela:** "conte a venda" preenche os botões; perguntas como
    "quanto vendi em agosto?" viram um pedido fixo que o código executa.
20. **Aparência:** tema, cores, uma pergunta por vez.
21. **Docker**, para rodar sem instalar o uv e o Python.

## Decididas: ficam como estão

- **Venda de R$ 0,00 é aceita:** pode ser um desconto ou um brinde que ela
  quer registrar. Um valor negativo na venda nova seria pior; hoje o campo
  não deixa.
