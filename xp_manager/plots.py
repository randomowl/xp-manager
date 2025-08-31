"""A widget for plotting experiment data."""

from __future__ import annotations

import csv
from textual.reactive import var
from textual_plotext import PlotextPlot
from typing import List, Dict, Tuple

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
            # Plot the first available metric by default
            first_metric = list(self._all_data[0][1][0].keys())[2]
            self.update(first_metric)

    def update(self, metric: str) -> None:
        """Update the data for the plot.

        Args:
            metric: The name of the metric to plot.
        """
        self._unit = metric
        self.plt.title(f"{self._title}: {metric}")
        self.replot()