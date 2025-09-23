

from textual.containers import Container
from textual.reactive import reactive
from textual import on
from textual.events import Key
import math
from .plots import ExperimentPlot
from typing import List, Tuple, Dict
from .widgets import ExperimentTree

class ExperimentsContainer(Container):
    def on_mount(self) -> None:
        self.border_title = "Experiments"
        tree = ExperimentTree("", id="experiments-tree")
        self.mount(tree)

class PlotsContainer(Container):
    """A container for plots with pagination."""

    current_page = reactive(0)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._plots: List[ExperimentPlot] = []
        self._all_runs_data: List[Tuple[str, List[Dict]]] = []

    def set_data(self, all_runs_data: List[Tuple[str, List[Dict]]], metrics: List[str]):
        """Set the data for the plots."""
        self._all_runs_data = all_runs_data
        self._plots = []
        for metric in metrics:
            plot = ExperimentPlot(metric)
            plot.styles.height = "50%"
            self._plots.append(plot)
        
        if self._plots:
            self.current_page = 0
        else:
            self.remove_children()
            self.border_title = "Plots"

    def render_page(self):
        """Render the current page of plots."""
        if not self.is_mounted:
            return

        self.remove_children()
        
        if not self._plots:
            return

        start_index = self.current_page * 2
        end_index = start_index + 2
        
        page_plots = self._plots[start_index:end_index]

        for plot in page_plots:
            plot.set_data(self._all_runs_data)
            plot.update() # Update with the metric name
            self.mount(plot)
            
        self.border_title = f"Plots (P {self.current_page + 1}/{self.num_pages})"

    @property
    def num_pages(self) -> int:
        """The total number of pages."""
        return math.ceil(len(self._plots) / 2)

    def previous_page(self):
        """Go to the previous page."""
        if self.current_page > 0:
            self.current_page -= 1
            self.render_page()

    def next_page(self):
        """Go to the next page."""
        if self.current_page < self.num_pages - 1:
            self.current_page += 1
            self.render_page()

