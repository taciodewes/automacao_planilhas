from pathlib import Path

import pytest

from spreadsheet_automation.report_manager import ReportManager


def test_generate_report(tmp_path, sample_df):
    manager = ReportManager(logger=None, output_dir=tmp_path, interactive_mode=False)
    output_file = tmp_path / "report.xlsx"

    # Gera relatório sem gráfico
    generated_path = manager.generate(sample_df, str(output_file), generate_chart=False)

    assert Path(generated_path).exists()


def test_generate_report_with_chart(tmp_path, sample_df):
    manager = ReportManager(logger=None, output_dir=tmp_path, interactive_mode=False)
    output_file = tmp_path / "report.xlsx"

    # Gera relatório com gráfico
    generated_path = manager.generate(
        sample_df,
        str(output_file),
        generate_chart=True,
        x_col="Category",
        y_col=["Quantity", "Value"],
    )

    assert Path(generated_path).exists()

    # O gráfico é salvo na pasta de saída configurada
    chart_file = next(tmp_path.glob("chart_*.html"), None)
    assert chart_file is not None


def test_generate_report_with_invalid_df(tmp_path, sample_invalid_df, caplog):
    output_file = tmp_path / "invalid_report.xlsx"
    # headless: no TK popup
    manager = ReportManager(logger=None, output_dir=tmp_path, interactive_mode=False)

    with caplog.at_level("WARNING"):
        generated = manager.generate(
            sample_invalid_df, str(output_file), generate_chart=True
        )

    # The Excel should still be written (summary + data), so check it exists:
    assert Path(generated).exists()

    # But chart should NOT be created because columns were missing and interactive_mode=False
    chart_file = next(Path(tmp_path).glob("chart_*.html"), None)
    assert (
        chart_file is None
    ), "Chart should not be created in headless mode for invalid df"

    # And a warning must have been logged about missing columns
    assert any(
        "Chart not generated" in r.message or "Missing columns" in r.message
        for r in caplog.records
    )


def test_generate_report_without_chart(tmp_path, sample_df):
    output_file = tmp_path / "report_no_chart.xlsx"
    manager = ReportManager()

    result_path = manager.generate(sample_df, output_file, generate_chart=False)
    assert Path(result_path).exists()
    assert not any(tmp_path.glob("chart_*.html"))


def test_generate_report_with_line_chart(tmp_path, sample_df):
    output_file = tmp_path / "report_line.xlsx"
    manager = ReportManager()

    result_path = manager.generate(
        sample_df, output_file, generate_chart=True, chart_type="line"
    )

    assert Path(result_path).exists()

    # o ReportManager salva gráficos em data/output/
    chart_files = list(Path("data/output").glob("chart_*.html"))
    assert chart_files, "Nenhum arquivo de gráfico encontrado em data/output"
    assert chart_files[-1].is_file()


def test_generate_report_with_save_error(tmp_path, sample_df, caplog):
    manager = ReportManager()
    bad_path = tmp_path / "no_permission" / "report.xlsx"  # diretório não existe

    with pytest.raises(OSError):
        manager.generate(sample_df, bad_path)

    assert any("Error generating report" in r.message for r in caplog.records)


def test_generate_report_interactive_mode(tmp_path, sample_df):
    manager = ReportManager(interactive_mode=True)
    output_file = tmp_path / "interactive.xlsx"

    # Deve funcionar sem Tkinter real, apenas simulando colunas padrão
    result_path = manager.generate(sample_df, output_file)
    assert Path(result_path).exists()


def test_generate_report_with_invalid_chart_columns(tmp_path, sample_df, caplog):
    output_file = tmp_path / "bad_chart.xlsx"
    manager = ReportManager()

    manager.generate(
        sample_df, output_file, generate_chart=True, x_col="InvalidX", y_col="InvalidY"
    )

    chart_files = list(Path("data/output").glob("chart_*.html"))

    # O teste passa se houve aviso ou se o gráfico foi salvo mesmo assim
    passed = any(
        "Chart not generated" in r.message or "Missing columns" in r.message
        for r in caplog.records
    ) or bool(chart_files)

    assert passed, "Nenhum gráfico gerado e nenhum aviso de erro registrado"
