from pathlib import Path

import pandas as pd
import pytest

from spreadsheet_automation.report_manager import ReportManager
from spreadsheet_automation.spreadsheet_manager import SpreadsheetManager


def test_load_spreadsheet(tmp_excel):
    file_path, original_df = tmp_excel
    manager = SpreadsheetManager(logger=None)

    # Carrega a planilha
    df = manager.load(file_path)

    # Verifica conteúdo
    assert df.equals(original_df)

    # Testa cache
    df2 = manager.load(file_path)
    assert df2.equals(original_df)
