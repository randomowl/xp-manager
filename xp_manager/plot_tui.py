from textual.app import App, ComposeResult
from textual.widgets import Header, Footer
from textual.reactive import var
from textual.screen import Screen
from textual.binding import Binding
from textual.message import Message
from textual import on, work
from dataclasses import dataclass
import pandas as pd
import os
from typing import List, Dict, Tuple
from itertools import cycle

from .plots import ExperimentPlot
from .core.data_models import Experiment, Run
from .config import AppConfig


@dataclass
class MetricsLoaded(Message):
    """Message posted once the metrics data has been gathered."""

    metrics_data: Dict[str, List[Tuple[str, List[Dict]]]]
    selected_metrics: List[str]

def _get_plot_screen_bindings() -> list[Binding]:
    config = AppConfig()
    keymap = config.plot_keymap
    arrow_navigation = config.plot_arrow_navigation

    bindings = [
        Binding("q", "quit", "Quit"),
    ]

    if arrow_navigation:
        bindings.append(Binding("right", "next_metric", "Next Metric"))
        bindings.append(Binding("left", "prev_metric", "Previous Metric"))

    if keymap == "emacs":
        bindings.append(Binding("n", "next_metric", "Next Metric"))
        bindings.append(Binding("p", "prev_metric", "Previous Metric"))
    elif keymap == "vim":
        bindings.append(Binding("l", "next_metric", "Next Metric"))
        bindings.append(Binding("h", "prev_metric", "Previous Metric"))
    
    return bindings


class PlotScreen(Screen):
    BINDINGS = _get_plot_screen_bindings()

    current_metric_index: var[int] = var(0)
    _metrics_data: Dict[str, List[Tuple[str, List[Dict]]]] = {}
    _selected_metrics: List[str] = []
    _plot_widget: ExperimentPlot | None = None

    def __init__(
        self,
        experiments_data: List[Experiment],
        metrics: str | None = None,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(name=name, id=id, classes=classes)
        self.experiments_data = experiments_data
        self._initial_metrics_filter = [
            m.strip() for m in metrics.split(",")
        ] if metrics else []
        self._metric_cycler = cycle([])

    def compose(self) -> ComposeResult:
        yield Header()
        plot_widget = ExperimentPlot(title="Metrics Plot", id="metrics_plot")
        self._plot_widget = plot_widget
        yield plot_widget
        yield Footer()

    def on_mount(self) -> None:
        self.gather_metrics()

    @work(thread=True, exclusive=True)
    def gather_metrics(self) -> None:
        all_metrics = set()
        metrics_data: Dict[str, List[Tuple[str, List[Dict]]]] = {}

        for experiment in self.experiments_data:
            for run in experiment.runs:
                metrics_file = os.path.join(run.path, "metrics.csv")
                if os.path.exists(metrics_file):
                    df = pd.read_csv(metrics_file)
                    for col in df.columns:
                        if col != "step":
                            all_metrics.add(col)

        selected_metrics = []
        if not self._initial_metrics_filter and all_metrics:
            selected_metrics = sorted(list(all_metrics))
        elif self._initial_metrics_filter:
            selected_metrics = [
                m for m in self._initial_metrics_filter if m in all_metrics
            ]

        if not selected_metrics:
            self.app.bell()
            self.app.notify("No metrics found to plot.", title="Warning")
            self.post_message(MetricsLoaded({}, []))
            return

        for metric_name in selected_metrics:
            metric_data_for_plot = []
            for experiment in self.experiments_data:
                for run in experiment.runs:
                    metrics_file = os.path.join(run.path, "metrics.csv")
                    if os.path.exists(metrics_file):
                        df = pd.read_csv(metrics_file)
                        if metric_name in df.columns:
                            run_data = (
                                df[["step", metric_name]]
                                .rename(columns={metric_name: metric_name})
                                .to_dict(orient="records")
                            )
                            metric_data_for_plot.append(
                                (f"{experiment.name}/{run.name}", run_data)
                            )
            metrics_data[metric_name] = metric_data_for_plot

        self.post_message(MetricsLoaded(metrics_data, selected_metrics))

    @on(MetricsLoaded)
    def on_metrics_loaded(self, event: MetricsLoaded) -> None:
        self._metrics_data = event.metrics_data
        self._selected_metrics = event.selected_metrics
        if self._selected_metrics:
            self._metric_cycler = cycle(self._selected_metrics)
            self.current_metric_index = 0
            self.update_plot()

    def update_plot(self) -> None:
        if not self._selected_metrics:
            return

        if self._plot_widget is None:
            return

        current_metric_name = self._selected_metrics[self.current_metric_index]
        self._plot_widget.update(self._metrics_data.get(current_metric_name, []), current_metric_name)

    def watch_current_metric_index(self, old_index: int, new_index: int) -> None:
        self.update_plot()

    def action_next_metric(self) -> None:
        if self._selected_metrics:
            self.current_metric_index = (
                self.current_metric_index + 1
            ) % len(self._selected_metrics)

    def action_prev_metric(self) -> None:
        if self._selected_metrics:
            self.current_metric_index = (
                self.current_metric_index - 1 + len(self._selected_metrics)
            ) % len(self._selected_metrics)

    def action_quit(self) -> None:
        self.app.exit()


class PlotTUI(App):
    BINDINGS = [("q", "quit", "Quit")]
    TITLE = "XP Manager Plot"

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
        self.push_screen(PlotScreen(self.experiments_data, self.metrics))
        if self.debug:
            self.exit()

def plot_tui_main(experiments_data: List[Experiment], metrics: str | None = None, debug: bool = False):
    app = PlotTUI(experiments_data, metrics, debug)
    app.run()