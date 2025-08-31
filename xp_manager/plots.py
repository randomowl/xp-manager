"""A widget for plotting experiment data."""

from __future__ import annotations

import csv
from textual.reactive import var
from textual_plotext import PlotextPlot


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
        self._all_data: list[dict] = []
        self._x_axis: list[float] = []
        self._y_axis: list[float] = []
        self.watch(self.app, "theme", lambda: self.call_after_refresh(self.replot))

    def on_mount(self) -> None:
        """Plot the data using Plotext."""
        self.plt.title(self._title)
        self.plt.xlabel("Step")

    def replot(self) -> None:
        """Redraw the plot."""
        self.plt.clear_data()
        self.plt.ylabel(self._unit)
        self.plt.plot(self._x_axis, self._y_axis, marker=self.marker)
        self.refresh()

    def set_data(self, data: list[dict]) -> None:
        """Set the data for the plot.

        Args:
            data: The data for the plot.
        """
        self._all_data = data
        if self._all_data:
            # Plot the first available metric by default
            self.update(list(self._all_data[0].keys())[2])

    def update(self, metric: str) -> None:
        """Update the data for the plot.

        Args:
            metric: The name of the metric to plot.
        """
        if self._all_data:
            self._unit = metric
            self._x_axis = []
            self._y_axis = []
            for row in self._all_data:
                if row.get(metric) is not None:
                    try:
                        self._x_axis.append(float(row["step"]))
                        self._y_axis.append(float(row[metric]))
                    except (ValueError, TypeError):
                        continue # Skip rows with non-numeric data

            self.plt.title(f"{self._title}: {metric}")
            self.replot()
