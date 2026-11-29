# Melhorias

O que ficou de fora da versão entregue, em ordem de prioridade. As decisões já
tomadas estão em `docs/mapa.md`.

## Próximas

1. **Juntar ou renomear produtos pela tela.** A lista de produtos é montada a
   partir das vendas, então apagar um produto da lista é trocar o nome dele
   nas vendas. Ela escolhe o produto ("colar dourado") e o nome que fica
   ("colar"), e todas as vendas passam a usar esse nome. Vale também para a
   mesma grafia com maiúscula ou acento diferente ("BONÉ", "Boné", "bone").
   Produtos parecidos para a Maria conferir: "argola dourada" e "brinco
   argola" (R$ 35,00), "colar" e "colar dourado" (R$ 89,00). Anel (R$ 25,00 e
   R$ 50,00), bolsa pequena (R$ 120,00 e R$ 80,00) e brinco pequeno
   (R$ 18,00 e R$ 30,00) podem ser dois tipos cada.
2. **As dúvidas da planilha antiga na tela.** Hoje a aba Para conferir só
   existe em `dados/planilha_organizada.xlsx`, e o arquivo baixado pela tela
   não tem essa aba. Na tela, ela vê "Data duvidosa = sim", mas não o motivo
   nem onde conferir. Fazer um protótipo antes de decidir o formato.

## Correção na tabela (Procurar venda)

3. **Produto e valor obrigatórios ao corrigir.** A data já é conferida. Falta
   não salvar Produto vazio e Valor vazio ou fora do formato (`40,5`,
   `1.200,00` e `35.00` são aceitos hoje e saem do total). A decidir: se Como
   pagou também é obrigatório.
4. **Desfazer ou confirmar.** Uma venda apagada por engano não volta. Ideias:
   "Tem certeza?" antes de salvar, ou guardar a versão anterior do arquivo.
5. **Listas dentro da tabela** em Como pagou, Bandeira, Entrega ou loja, Como
   entregou e Tipo. No Streamlit 1.67.0, `SelectboxColumn` só aceita as opções
   da lista: usar as opções prontas mais os valores que já existem na coluna.
6. **Botão "Confirmar a data"** nas datas duvidosas: a coluna vira "não" sem
   ela reescrever a data.
7. **Botão "Corrigir"** que abre o formulário do Registrar venda já
   preenchido, mais fácil no celular do que a tabela.
8. **Correções não salvas somem ao trocar a busca.** Perguntar antes de
   trocar, ou guardar as correções pendentes.
9. **Duas telas ao mesmo tempo.** Se outro aparelho apaga uma venda enquanto
   ela corrige, a correção pode ir para a venda errada: guardar os números das
   vendas junto com a tabela, na primeira vez que ela aparece.
10. **A busca procura também nas colunas internas** (Número, Linha original,
    Data duvidosa): procurar "sim" ou "2" traz vendas sem relação.
11. **Texto que começa com "=" vira fórmula** no arquivo baixado: gravar as
    células como texto.

## Onde ficam as vendas

12. **Google Sheets, com o link da tela protegido por login.** No Streamlit
    Cloud, as vendas novas ficam só até o app reiniciar. Só mudam
    `ler_vendas` e `gravar_arquivo_das_vendas`, em `src/desafio/vendas.py`.
    Antes: conta de serviço no Google Cloud e chave nos Secrets do Streamlit.
13. **Arquivo de demonstração separado.** `dados/vendas.xlsx` está no Git: no
    computador da loja, cada venda muda um arquivo do repositório, e um
    `git checkout -- .` apaga as vendas. Usar outro nome para o arquivo de
    demonstração e copiar na primeira abertura.
14. **Organizar a planilha antiga sem refazer tudo.** `uv run python -m
    desafio.planilha` grava `dados/planilha_organizada.xlsx` do zero a cada
    execução.

## Código

15. **Simplificar:**
    - `__init__.main` imprime "Hello from desafio!" e a descrição do
      `pyproject.toml` ainda é a do modelo de repositório.
    - `NOMES_DOS_MESES` está repetido em `tela.py` e `datas.py`.
    - `venda.Venda` (Pydantic) e `vendas.Venda` (dicionário) têm o mesmo nome.
    - `src/desafio/datas.py` é o maior módulo.
16. **`leitor_llm.py` e `venda.py`** não são usados pela tela; ficam para o
    Gemini (item 17). `leitor_llm.py` importa `httpx2`, que é só uma
    dependência indireta.

## Depois

17. **Gemini na tela:** "conte a venda" preenche os botões; perguntas como
    "quanto vendi em agosto?" viram um pedido fixo que o código executa.
18. **Aparência:** tema, cores, uma pergunta por vez.
19. **Docker**, para rodar sem instalar o uv e o Python.

## Decididas: ficam como estão

- **Venda de R$ 0,00 é aceita:** pode ser um desconto ou um brinde que ela
  quer registrar. Um valor negativo na venda nova seria pior; hoje o campo
  não deixa.
