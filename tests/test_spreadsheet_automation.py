from pathlib import Path

import pandas as pd

from spreadsheet_automation.spreadsheet_automation import SpreadsheetAutomation


def test_spreadsheet_automation_run(monkeypatch, tmp_path, sample_df):
    """Testa o fluxo completo do método run() com mocks de dependências."""
    generated_files = {}

    # Mock do SpreadsheetManager.load
    def mock_load(self, input_file):
        assert input_file.endswith("example.xlsx")
        return sample_df

    # Mock do ReportManager.generate
    def mock_generate(self, df, output_file, *args, **kwargs):
        assert isinstance(df, pd.DataFrame)
        assert "Quantity" in df.columns
        path = Path(tmp_path) / "report_mock.xlsx"
        path.write_text("fake excel content")
        generated_files["output"] = path
        return str(path)

    # Substitui classes por mocks
    monkeypatch.setattr(
        "spreadsheet_automation.spreadsheet_automation.SpreadsheetManager.load",
        mock_load,
    )
    monkeypatch.setattr(
        "spreadsheet_automation.spreadsheet_automation.ReportManager.generate",
        mock_generate,
    )

    # Instancia e executa
    automation = SpreadsheetAutomation()
    automation.run()

    # Verifica se o arquivo foi "gerado"
    assert "output" in generated_files
    assert generated_files["output"].exists()
    assert generated_files["output"].read_text() == "fake excel content"
