from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, SelectionList, Button
from textual.containers import Container, VerticalScroll
from textual.reactive import var
from textual.screen import Screen
from textual.binding import Binding
from textual.message import Message
from rich.panel import Panel
import pandas as pd
import os
from typing import List, Dict, Tuple

from .plots import ExperimentPlot
from .core.data_models import Experiment, Run

class PlotScreen(Screen):
    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("m", "next_metric", "Next Metric"),
        Binding("p", "prev_metric", "Previous Metric"),
    ]

    experiments_data: var[List[Experiment]] = var([])
    metrics_data: var[Dict[str, List[Tuple[str, List[Dict]]]]] = var({})
    current_metric_index: var[int] = var(0)

    def __init__(
        self,
        experiments_data: List[Experiment],
        metrics: str | None = None,
        plot_widget: ExperimentPlot | None = None,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(name=name, id=id, classes=classes)
        self.experiments_data = experiments_data
        self.selected_metrics = [m.strip() for m in metrics.split(',')] if metrics else []
        self._plot_widget = plot_widget

    def compose(self) -> ComposeResult:
        yield Header()
        yield self._plot_widget
        yield Footer()

    def on_mount(self) -> None:
        self.load_metrics()

    def watch_metrics_data(self, old_data, new_data) -> None:
        self.update_plot()

    def watch_current_metric_index(self, old_index, new_index) -> None:
        self.update_plot()

    def load_metrics(self) -> None:
        all_metrics = set()
        for experiment in self.experiments_data:
            for run in experiment.runs:
                metrics_file = os.path.join(run.path, "metrics.csv")
                if os.path.exists(metrics_file):
                    df = pd.read_csv(metrics_file)
                    for col in df.columns:
                        if col != "step":
                            all_metrics.add(col)

        if not self.selected_metrics and all_metrics:
            self.selected_metrics = sorted(list(all_metrics))
        elif self.selected_metrics:
            # Filter all_metrics to only include selected_metrics that actually exist
            self.selected_metrics = [m for m in self.selected_metrics if m in all_metrics]

        if not self.selected_metrics:
            self.app.bell()
            self.app.notify("No metrics found to plot.", title="Warning")
            return

        for metric_name in self.selected_metrics:
            metric_data_for_plot = []
            for experiment in self.experiments_data:
                for run in experiment.runs:
                    metrics_file = os.path.join(run.path, "metrics.csv")
                    if os.path.exists(metrics_file):
                        df = pd.read_csv(metrics_file)
                        if metric_name in df.columns:
                            # Convert DataFrame rows to list of dictionaries for ExperimentPlot
                            run_data = df[["step", metric_name]].rename(columns={metric_name: metric_name}).to_dict(orient="records")
                            metric_data_for_plot.append((f"{experiment.name}/{run.name}", run_data))
            self.metrics_data[metric_name] = metric_data_for_plot

    def update_plot(self) -> None:
        if not self.selected_metrics:
            return

        current_metric_name = self.selected_metrics[self.current_metric_index]
        self._plot_widget.set_data(self.metrics_data.get(current_metric_name, []))
        self._plot_widget.title = current_metric_name

    def action_next_metric(self) -> None:
        if self.selected_metrics:
            self.current_metric_index = (self.current_metric_index + 1) % len(self.selected_metrics)
            self.update_plot()

    def action_prev_metric(self) -> None:
        if self.selected_metrics:
            self.current_metric_index = (self.current_metric_index - 1 + len(self.selected_metrics)) % len(self.selected_metrics)
            self.update_plot()

    def action_quit(self) -> None:
        self.app.exit()

class PlotTUI(App):
    BINDINGS = [("q", "quit", "Quit")]

    debug: var[bool] = var(False)

    def __init__(
        self,
        experiments_data: List[Experiment],
        metrics: str | None = None,
        debug: bool = False,
        *args, **kwargs
    ) -> None:
        super().__init__(*args, **kwargs)
        self.experiments_data = experiments_data
        self.metrics = metrics
        self.debug = debug

    def on_mount(self) -> None:
        plot_widget = ExperimentPlot(title="Metrics Plot")
        self.push_screen(PlotScreen(self.experiments_data, self.metrics, plot_widget=plot_widget))
        if self.debug:
            self.exit()

def plot_tui_main(experiments_data: List[Experiment], metrics: str | None = None, debug: bool = False):
    app = PlotTUI(experiments_data, metrics, debug)
    app.run()