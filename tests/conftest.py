import pandas as pd
import pytest


@pytest.fixture
def sample_df():
    return pd.DataFrame(
        {
            "Category": ["A", "B", "C"],
            "Quantity": [10, 20, 30],
            "Value": [100, 200, 300],
        }
    )


@pytest.fixture
def sample_invalid_df():
    # DataFrame com colunas inesperadas e valores nulos
    return pd.DataFrame(
        {
            "WrongCol": [None, None],
            "Invalid": ["x", "y"],
        }
    )


@pytest.fixture
def tmp_excel(tmp_path, sample_df):
    file_path = tmp_path / "sample.xlsx"
    sample_df.to_excel(file_path, index=False)
    return file_path, sample_df
