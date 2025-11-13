from __future__ import annotations

import logging
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, ttk

import pandas as pd
import plotly.graph_objects as go

from pylogcfg.pylogcfg import get_logger


class ReportManager:
    """
    Manages report generation: Excel summary and interactive charts.
    """

    def __init__(
        self,
        logger: logging.Logger | None = None,
        output_dir: str = "data/output",
        interactive_mode: bool = True,
    ) -> None:
        if logger is None:
            self.logger = get_logger("spreadsheet_auto")
        else:
            self.logger = logger

        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.interactive_mode = interactive_mode

    # ------------------------------------------------------------
    # GUI para escolher colunas (só chamada se interactive_mode=True)
    # ------------------------------------------------------------
    def _prompt_user_columns_tk(self, columns: list[str]) -> tuple[str, list[str]]:
        """
        Opens a Tkinter window to select X and Y columns.
        Prevents selecting the same column as both X and Y.
        """
        root = tk.Tk()
        root.title("Select Columns")
        root.geometry("300x400")

        selected_x = tk.StringVar(value=columns[0])
        selected_y = []

        # X column
        tk.Label(root, text="Select X column:").pack(pady=(10, 0))
        x_combo = ttk.Combobox(
            root, textvariable=selected_x, values=columns, state="readonly"
        )
        x_combo.pack(pady=(0, 10))

        # Y columns
        tk.Label(root, text="Select Y columns:").pack()
        y_listbox = tk.Listbox(root, selectmode=tk.MULTIPLE)
        y_listbox.pack(expand=True, fill=tk.BOTH, padx=10, pady=(0, 10))

        def update_y_list():
            """Update Y list to exclude X"""
            x_val = selected_x.get()
            y_listbox.delete(0, tk.END)
            for col in columns:
                if col != x_val:
                    y_listbox.insert(tk.END, col)

        update_y_list()  # initialize
        x_combo.bind("<<ComboboxSelected>>", lambda e: update_y_list())

        def on_submit():
            selected_indices = y_listbox.curselection()
            if not selected_indices:
                messagebox.showwarning("Warning", "Select at least one Y column.")
                return
            selected_y.clear()
            selected_y.extend([y_listbox.get(i) for i in selected_indices])
            root.destroy()

        submit_btn = tk.Button(root, text="Generate Report", command=on_submit)
        submit_btn.pack(pady=(0, 10))

        root.mainloop()
        return selected_x.get(), selected_y

    # ------------------------------------------------------------
    # Geração do relatório e gráfico
    # ------------------------------------------------------------
    def generate(
        self,
        df: pd.DataFrame,
        output_path: str,
        generate_chart: bool = True,
        x_col: str = "Category",
        y_col: str | list[str] = "Quantity",
        chart_type: str = "bar",
    ) -> str:
        """Generates an Excel report with summary and data."""
        output_path = Path(output_path)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path_ts = output_path.with_name(
            f"{output_path.stem}_{timestamp}{output_path.suffix}"
        )
        self.logger.info("Generating report...")

        try:
            summary = df.describe(include="all")

            # Try Excel export
            try:
                with pd.ExcelWriter(output_path_ts, engine="xlsxwriter") as writer:
                    summary.to_excel(writer, sheet_name="Summary")
                    df.to_excel(writer, sheet_name="Data", index=False)
            except ModuleNotFoundError as e:
                self.logger.warning(f"Failed with XlsxWriter: {e}. Using openpyxl...")
                with pd.ExcelWriter(output_path_ts, engine="openpyxl") as writer:
                    summary.to_excel(writer, sheet_name="Summary")
                    df.to_excel(writer, sheet_name="Data", index=False)

            self.logger.info(f"Report saved at {output_path_ts}")

            # Chart generation
            if generate_chart:
                all_columns = list(df.columns)
                valid_x = x_col in df.columns
                valid_y = (
                    y_col in df.columns
                    if isinstance(y_col, str)
                    else all(col in df.columns for col in y_col)
                )

                # If the column does not exist
                if (not valid_x or not valid_y) and self.interactive_mode:
                    self.logger.info("Opening column selector window...")
                    x_col, y_col = self._prompt_user_columns_tk(all_columns)

                # Normalize Y
                if isinstance(y_col, str):
                    y_cols = [y_col] if y_col in df.columns else []
                else:
                    y_cols = [col for col in y_col if col in df.columns]

                if x_col in df.columns and y_cols:
                    self._generate_chart(df, x_col, y_cols, chart_type, timestamp)
                else:
                    self.logger.warning(
                        f"Chart not generated. Missing columns: x={x_col}, y={y_cols}"
                    )

            return output_path_ts

        except Exception as exc:
            self.logger.error(f"Error generating report: {exc}")
            raise

    # ------------------------------------------------------------
    def _generate_chart(
        self,
        df: pd.DataFrame,
        x_col: str,
        y_cols: list[str],
        chart_type: str,
        timestamp: str,
    ) -> None:
        """Generates an interactive chart using Plotly."""
        try:
            chart_path = self.output_dir / f"chart_{timestamp}.html"
            fig = go.Figure()

            for y in y_cols:
                if chart_type == "bar":
                    fig.add_trace(go.Bar(x=df[x_col], y=df[y], name=y))
                elif chart_type == "line":
                    fig.add_trace(
                        go.Scatter(x=df[x_col], y=df[y], mode="lines+markers", name=y)
                    )
                elif chart_type == "scatter":
                    fig.add_trace(
                        go.Scatter(x=df[x_col], y=df[y], mode="markers", name=y)
                    )
                else:
                    self.logger.warning(
                        f"Unsupported chart type '{chart_type}', using 'bar'."
                    )
                    fig.add_trace(go.Bar(x=df[x_col], y=df[y], name=y))

            fig.update_layout(
                title=f"{', '.join(y_cols)} by {x_col}",
                xaxis_title=x_col,
                yaxis_title=", ".join(y_cols),
                template="plotly_white",
            )
            fig.write_html(chart_path)
            self.logger.info(f"Chart saved at {chart_path}")

        except Exception as exc:
            self.logger.error(f"Error generating chart: {exc}")
            raise
