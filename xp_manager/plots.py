"""A widget for plotting experiment data."""

from __future__ import annotations

import csv
from textual.reactive import var
from textual_plotext import PlotextPlot
from typing import List, Dict, Tuple
import matplotlib.pyplot as plt
import pandas as pd
import os

class ExperimentPlot(PlotextPlot):
    """A widget for plotting experiment data."""

    marker: var[str] = var("braille")
    """The type of marker to use for the plot."""

    def __init__(
        self,
        title: str,
        *,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
        disabled: bool = False,
    ) -> None:
        """Initialise the experiment plot widget.

        Args:
            title: The title of the plot.
            name: The name of the widget.
            id: The ID of the widget in the DOM.
            classes: The CSS classes of the widget.
            disabled: Whether the widget is disabled or not.
        """
        super().__init__(name=name, id=id, classes=classes, disabled=disabled)
        self._title = title
        self._unit = ""
        self._all_data: List[Tuple[str, List[Dict]]] = []
        self.watch(self.app, "theme", lambda: self.call_after_refresh(self.replot))

    def on_mount(self) -> None:
        """Plot the data using Plotext."""
        self.plt.title(self._title)
        self.plt.xlabel("Step")

    def replot(self) -> None:
        """Redraw the plot."""
        self.plt.clear_data()
        self.plt.ylabel(self._unit)
        for label, data in self._all_data:
            x_axis = []
            y_axis = []
            for row in data:
                if row.get(self._unit) is not None:
                    try:
                        x_axis.append(float(row["step"]))
                        y_axis.append(float(row[self._unit]))
                    except (ValueError, TypeError):
                        continue # Skip rows with non-numeric data
            self.plt.plot(x_axis, y_axis, label=label, marker=self.marker)
        self.refresh()

    def set_data(self, data: List[Tuple[str, List[Dict]]]) -> None:
        """Set the data for the plot.

        Args:
            data: A list of tuples, where each tuple is (label, data).
        """
        self._all_data = data
        if self._all_data:
            self.update()

    def update(self) -> None:
        """Update the data for the plot."""
        self._unit = self._title
        self.plt.title(self._title)
        self.replot()

def generate_and_save_plot(experiments_data: List, metrics: str | None, export_path: str):
    """
    Generates a plot of metrics for given experiments and saves it to a file.
    """
    plt.figure(figsize=(10, 6))
    
    metrics_to_plot = []
    if metrics:
        metrics_to_plot = [m.strip() for m in metrics.split(',')]
    
    plotted_data = False

    for experiment in experiments_data:
        for run in experiment.runs:
            metrics_file = os.path.join(run.path, "metrics.csv")
            if os.path.exists(metrics_file):
                df = pd.read_csv(metrics_file)
                
                if "step" not in df.columns:
                    continue

                current_run_metrics = metrics_to_plot
                if not current_run_metrics:
                    # Infer metrics from the CSV if not provided
                    current_run_metrics = [col for col in df.columns if col != "step"]

                for metric in current_run_metrics:
                    if metric in df.columns:
                        plt.plot(df["step"], df[metric], label=f"{experiment.name}/{run.name} - {metric}")
                        plotted_data = True

    if plotted_data:
        plt.xlabel("Step")
        plt.ylabel("Metric Value")
        plt.title("Experiment Metrics")
        plt.legend()
        plt.grid(True)
        plt.savefig(export_path)
        plt.close()
    else:
        plt.close()
        raise ValueError("No data found to plot for the given experiments and metrics.")