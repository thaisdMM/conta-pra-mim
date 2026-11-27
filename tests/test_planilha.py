from collections.abc import Mapping, Sequence
from pathlib import Path

from openpyxl import Workbook, load_workbook

from desafio.leitor_llm import LLMSemResposta
from desafio.planilha import (
    Lancamento,
    com_dia_da_semana,
    descobrir_ano,
    gravar,
    ler_lancamentos,
    montar_relatorio,
    organizar,
)
from desafio.venda import Campo

CABECALHO = ["data", "oq vendeu", "valor"]


def lancamento(linha: int, data: str, valor: str = "25") -> Lancamento:
    """Monta um lançamento com as colunas de teste."""
    return Lancamento(linha, {"data": data, "oq vendeu": "anel", "valor": valor})


def criar_original(caminho: Path, linhas: list[list[str | None]]) -> None:
    """Grava uma planilha original de teste."""
    pasta = Workbook()
    aba = pasta.active
    assert aba is not None
    aba.append(CABECALHO)
    for linha in linhas:
        aba.append(linha)
    pasta.save(caminho)


def test_ler_lancamentos_ignora_linha_vazia(tmp_path: Path) -> None:
    """A linha totalmente vazia não vira lançamento."""
    caminho = tmp_path / "original.xlsx"
    criar_original(caminho, [["04/08/2026", "anel", "25"], [None, None, None]])

    _, lancamentos, _ = ler_lancamentos(caminho)

    assert [item.linha for item in lancamentos] == [2]


def test_ler_lancamentos_guarda_o_numero_da_linha_vazia(tmp_path: Path) -> None:
    """O número da linha vazia é guardado para o relatório."""
    caminho = tmp_path / "original.xlsx"
    criar_original(caminho, [["04/08/2026", "anel", "25"], [None, None, None]])

    _, _, vazias = ler_lancamentos(caminho)

    assert vazias == [3]


def test_descobrir_ano_pela_primeira_e_ultima_data() -> None:
    """A primeira e a última data com ano de 2026 dão o ano 2026."""
    lancamentos = [lancamento(2, "04/08/2026"), lancamento(3, "4/8")]
    lancamentos.append(lancamento(4, "2026-09-05"))

    assert descobrir_ano(lancamentos) == 2026


def test_descobrir_ano_com_anos_diferentes_e_none() -> None:
    """Se a primeira e a última data têm anos diferentes, o ano fica sem saber."""
    lancamentos = [lancamento(2, "04/08/2025"), lancamento(3, "05/09/2026")]

    assert descobrir_ano(lancamentos) is None


def test_organizar_grava_data_e_valor_organizados() -> None:
    """A venda organizada traz a data e o valor no formato brasileiro."""
    resultado = organizar(CABECALHO, [lancamento(2, "2026-08-06", "R$ 35")])

    assert resultado.vendas == [["2", "06/08/2026", "anel", "35,00"]]


def test_organizar_mantem_o_texto_que_falta() -> None:
    """Uma data que falta fica como a dona escreveu."""
    resultado = organizar(CABECALHO, [lancamento(2, "ontem")])

    assert resultado.vendas[0][1] == "ontem"


def test_linha_escrita_nao_vai_para_conferir() -> None:
    """Uma linha com data e valor escritos não gera dúvida."""
    resultado = organizar(CABECALHO, [lancamento(2, "04/08/2026")])

    assert resultado.para_conferir == []


def test_data_deduzida_vai_para_conferir() -> None:
    """Uma data deduzida vira uma dúvida com o número da linha."""
    resultado = organizar(CABECALHO, [lancamento(2, "8/16/26")])

    assert [numero for numero, _ in resultado.para_conferir] == [2]


def test_linha_repetida_vai_para_conferir() -> None:
    """Uma linha igual a outra vira uma dúvida que cita a primeira."""
    resultado = organizar(
        CABECALHO, [lancamento(2, "04/08/2026"), lancamento(3, "04/08/2026")]
    )

    assert (
        resultado.para_conferir[0][0] == 3
        and "linha 2" in (resultado.para_conferir[0][1])
    )


def test_gravar_cria_as_tres_abas(tmp_path: Path) -> None:
    """A planilha organizada tem as abas do relatório, das vendas e das dúvidas."""
    caminho = tmp_path / "organizada.xlsx"

    gravar(organizar(CABECALHO, [lancamento(2, "4/8")]), caminho)

    assert load_workbook(caminho).sheetnames == [
        "Leia primeiro",
        "Vendas",
        "Para conferir",
    ]


def test_data_deduzida_pela_regra_ganha_asterisco() -> None:
    """Uma data deduzida pelas regras aparece com asterisco na aba Vendas."""
    resultado = organizar(CABECALHO, [lancamento(2, "8/16/26")])

    assert resultado.vendas[0][1] == "16/08/2026*"


class DeduzirFalso:
    """Gemini falso para datas: guarda as vizinhas e devolve um campo fixo."""

    def __init__(self, resposta: Campo | Exception) -> None:
        self.resposta = resposta
        self.chamadas: list[tuple[Mapping[str, str], Sequence[Mapping[str, str]]]] = []

    def __call__(
        self, lancamento: Mapping[str, str], vizinhas: Sequence[Mapping[str, str]]
    ) -> Campo:
        self.chamadas.append((lancamento, vizinhas))
        if isinstance(self.resposta, Exception):
            raise self.resposta
        return self.resposta


def deduzida(valor: str) -> Campo:
    """Monta a data que o Gemini falso deduz."""
    return Campo(valor=valor, origem="deduzido", motivo="Pelas vizinhas.")


def test_gemini_so_recebe_a_data_que_falta() -> None:
    """Só a linha com data que as regras não entendem vai ao Gemini."""
    deduzir = DeduzirFalso(deduzida("10/09/2026"))

    organizar(CABECALHO, [lancamento(2, "10/09/2026"), lancamento(3, "ontem")], deduzir)

    assert [chamada[0]["data"] for chamada in deduzir.chamadas] == ["ontem"]


def test_gemini_recebe_as_vizinhas_com_o_dia_da_semana() -> None:
    """As vizinhas vão ao Gemini já organizadas e com o dia da semana."""
    deduzir = DeduzirFalso(deduzida("10/09/2026"))

    organizar(CABECALHO, [lancamento(2, "2026-09-10"), lancamento(3, "ontem")], deduzir)

    assert deduzir.chamadas[0][1][0]["dia da semana"] == "quinta"


def test_data_deduzida_pelo_gemini_ganha_asterisco() -> None:
    """A data deduzida pelo Gemini entra na aba Vendas com asterisco."""
    resultado = organizar(
        CABECALHO, [lancamento(2, "ontem")], DeduzirFalso(deduzida("10/09/2026"))
    )

    assert resultado.vendas[0][1] == "10/09/2026*"


def test_data_deduzida_pelo_gemini_vai_para_conferir() -> None:
    """A data deduzida pelo Gemini vira uma dúvida que diz quem deduziu."""
    resultado = organizar(
        CABECALHO, [lancamento(2, "ontem")], DeduzirFalso(deduzida("10/09/2026"))
    )

    assert "deduzida pelo Gemini" in resultado.para_conferir[0][1]


def test_gemini_com_falta_mantem_o_texto_da_dona() -> None:
    """Se o Gemini não sabe a data, fica o que a dona escreveu."""
    falta = Campo(valor=None, origem="falta", motivo="Mais de uma data possível.")

    resultado = organizar(CABECALHO, [lancamento(2, "segunda")], DeduzirFalso(falta))

    assert resultado.vendas[0][1] == "segunda"


def test_erro_do_gemini_nao_para_as_outras_linhas() -> None:
    """Um erro do Gemini numa linha deixa a dúvida e as outras linhas seguem."""
    resultado = organizar(
        CABECALHO,
        [lancamento(2, "ontem"), lancamento(3, "04/08/2026")],
        DeduzirFalso(LLMSemResposta()),
    )

    assert [linha[1] for linha in resultado.vendas] == ["ontem", "04/08/2026"]


def test_com_dia_da_semana_ignora_data_que_falta() -> None:
    """Uma linha sem data válida segue sem o dia da semana."""
    assert "dia da semana" not in com_dia_da_semana({"data": "hj"})


def test_relatorio_lista_as_linhas_com_formato_corrigido() -> None:
    """O relatório diz quais linhas tiveram só o formato do valor corrigido."""
    resultado = organizar(CABECALHO, [lancamento(2, "04/08/2026", "R$ 35")])

    assert any(
        frase.startswith("- Valores") and frase.endswith("linhas 2")
        for frase in montar_relatorio(resultado)
    )


def test_relatorio_lista_as_linhas_vazias() -> None:
    """O relatório diz quais linhas vazias ficaram de fora."""
    resultado = organizar(CABECALHO, [lancamento(2, "04/08/2026")])
    resultado.linhas_vazias = [41]

    assert "Linhas vazias, deixadas de fora: 41." in montar_relatorio(resultado)
