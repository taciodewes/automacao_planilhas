"""Spreadsheet Automation"""

from pylogcfg.pylogcfg import get_logger

from .report_manager import ReportManager
from .spreadsheet_manager import SpreadsheetManager


class SpreadsheetAutomation:
    """Initializes logging, spreadsheets, and reports."""

    def __init__(self):
        self.logger = get_logger("spreadsheet_auto")

    def run(self) -> None:
        """Initialization"""
        self.logger.info("Starting automation...")
        input_file = "data/input/example.xlsx"
        output_file = "data/output/report.xlsx"
        spreadsheets = SpreadsheetManager(self.logger)
        df = spreadsheets.load(input_file)

        reports = ReportManager(self.logger)
        reports.generate(df, output_file)
        self.logger.info("Execution completed successfully!")
