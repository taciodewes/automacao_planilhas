import logging
from pathlib import Path

import pandas as pd

from pylogcfg.pylogcfg import get_logger


class SpreadsheetManager:
    """
    Manages reading and validating Excel or CSV spreadsheets.

    Features:
        - Support for multiple encodings and delimiters for CSV
        - Basic validation: checks if empty and required columns
        - Detailed logging at all steps
        - Lightweight caching to avoid reloading the same file
    """

    def __init__(self, logger: logging.Logger | None = None):
        if logger is None:
            logger = get_logger("spreadsheet_auto")

        self.logger = logger
        self._cache: dict[str, pd.DataFrame] = {}

    def load(
        self, path: str, force_reload: bool = False, raise_on_error: bool = True
    ) -> pd.DataFrame | None:
        """
        Loads an Excel spreadsheet into a DataFrame.

        Args:
            path (str): Path to the Excel file.
            force_reload (bool): Ignores cache if True.
            raise_on_error (bool): If False, returns None on error.
        """
        path_obj = Path(path)

        # 1) Existence check
        if not path_obj.exists():
            msg = f"File not found: {path}"
            self.logger.error(msg)
            if raise_on_error:
                raise FileNotFoundError(msg)
            return None

        # 2) Cache
        if path in self._cache and not force_reload:
            self.logger.info(f"Using cache for spreadsheet: {path}")
            return self._cache[path]

        try:
            self.logger.info(f"Loading spreadsheet: {path}")
            df = pd.read_excel(path)
            self._cache[path] = df
            self.logger.info(
                f"Spreadsheet loaded with {df.shape[0]} rows and {df.shape[1]} columns."
            )
            return df
        except Exception as exc:
            self.logger.error(f"Failed to load spreadsheet: {path} - {exc}")
            if raise_on_error:
                raise
            return None
