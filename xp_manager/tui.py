import csv
from pathlib import Path
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static, Tree, Input, Label
from textual.containers import Container
from textual.binding import Binding
from textual import on
from textual.events import Key
from textual.reactive import reactive
from typing import List, Union
from .dialogs import HelpDialog
from rich.text import Text
from xp_manager.core.data_models import Experiment, Run
from xp_manager.config import AppConfig # Assuming AppConfig might be needed for icons/paths if not passed via Run/Experiment
from rapidfuzz import fuzz
from .plots import ExperimentPlot
from .containers import PlotsContainer

class ExperimentTree(Tree):
    def on_key(self, event: Key) -> None:
        if event.key == "tab":
            self.app.action_toggle_collapse()
            event.prevent_default()
        elif event.key == "shift+tab":
            self.app.action_toggle_collapse_all()
            event.prevent_default()

class TUIApp(App):
    CSS_PATH = "main.tcss"
    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("?", "show_help", "Help"),
        Binding("/", "search", "Search"),
        Binding("r", "reset_tree", "Reset"),
        Binding("m", "mark_node", "Mark"),
        Binding("t", "toggle_plots", "Toggle View"),
        Binding("left", "previous_page", "Prev Page", show=False),
        Binding("right", "next_page", "Next Page", show=False),
    ]

    _search_active = reactive(False)

    def __init__(self, experiments_data: List[Experiment], exit_after_load: bool = False, **kwargs):
        super().__init__(**kwargs)
        self.experiments_data = experiments_data
        self._original_experiments_data = experiments_data # Store original data
        self.exit_after_load = exit_after_load
        self._marked_nodes: set[Union[Experiment, Run]] = set() # Store marked Experiment/Run objects

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        with Container(id="app-grid"):
            experiments_container = Container(id="experiments-container")
            experiments_container.border_title = "Experiments"
            with experiments_container:
                yield ExperimentTree("", id="experiments-tree")
            self.details_container = Container(id="details-container")
            self.details_container.border_title = "Details"
            with self.details_container:
                yield Static("Select a node to see details", id="details-view")
            self.plots_container = PlotsContainer(id="plots-container", classes="hidden")
            self.plots_container.border_title = "Plots"
            with self.plots_container:
                pass
        yield Footer(show_command_palette=False)
        search_bar_container = Container(
            Label("Search:"),
            Input(placeholder="Enter search term...", id="search-input"),
            id="search-bar",
            classes="search-bar-container"
        )
        yield search_bar_container

    def on_mount(self) -> None:
        """Called when the app is mounted."""
        self._update_tree(self.experiments_data) # Initial tree population
        if self.exit_after_load:
            self.exit()
        self.query_one("#search-bar").display = "none" # Hide search bar initially

    def _update_tree(self, data: List[Experiment]) -> None:
        """Updates the ExperimentTree with the given data."""
        tree = self.query_one(ExperimentTree)
        tree.clear()
        tree.root.expand()
        tree.root.allow_expand = False
        for exp in data:
            exp_node = tree.root.add(exp.name, data=exp)
            if exp in self._marked_nodes:
                exp_node.label = Text(exp_node.label.plain, style="bold #A7F28D on #1E1E1E")
            for run in exp.runs:
                run_label = run.name + run.details_str
                run_node = exp_node.add_leaf(run_label, data=run)
                if run in self._marked_nodes:
                    run_node.label = Text(run_node.label.plain, style="bold #A7F28D on #1E1E1E")

    @on(Tree.NodeHighlighted)
    def on_tree_node_highlighted(self, event: Tree.NodeHighlighted) -> None:
        """Called when a node in the tree is selected."""
        details_view = self.query_one("#details-view", Static)
        plots_container = self.query_one(PlotsContainer)
        node = event.node

        node_data = node.data

        if isinstance(node_data, Experiment):  # Experiment node
            details_text = Text()
            details_text.append(f"Experiment: {node_data.name}\n", style="bold green")
            details_text.append(f"Path: {node_data.path}\n", style="cyan")
            details_text.append(f"Runs: {len(node_data.runs)}\n", style="cyan")
            details_view.update(details_text)

            all_runs_data = []
            all_metrics = set()
            for run in node_data.runs:
                metrics_file = Path(run.path) / "metrics.csv"
                if metrics_file.exists():
                    with open(metrics_file, "r") as f:
                        reader = csv.DictReader(f)
                        data = [{k: (v if v != "" else None) for k, v in row.items()} for row in reader]
                        if data:
                            all_runs_data.append((run.name, data))
                            all_metrics.update(list(data[0].keys())[2:])
            
            plots_container.set_data(all_runs_data, sorted(list(all_metrics)))
            plots_container.render_page()

        elif isinstance(node_data, Run):  # Run node
            details_text = Text()

            details_text.append("Hyperparameters\n", style="bold magenta")
            if node_data.hyperparameters:
                for key, value in node_data.hyperparameters.items():
                    details_text.append(f"  {key}: ", style="bold cyan")
                    details_text.append(f"{value}\n", style="white")
            else:
                details_text.append("  No hyperparameters found.\n", style="red")

            details_text.append("\n")

            details_text.append("Metadata\n", style="bold magenta")
            if node_data.metadata:
                for key, value in node_data.metadata.items():
                    details_text.append(f"  {key}: ", style="bold cyan")
                    details_text.append(f"{value}\n", style="white")
            else:
                details_text.append("  No metadata found.\n", style="red")

            details_view.update(details_text)

            # Load and plot metrics
            metrics_file = Path(node_data.path) / "metrics.csv"
            if metrics_file.exists():
                with open(metrics_file, "r") as f:
                    reader = csv.DictReader(f)
                    # Convert empty strings to None
                    data = [{k: (v if v != "" else None) for k, v in row.items()} for row in reader]
                
                if data:
                    metrics = list(data[0].keys())[2:] # Exclude epoch and step
                    plots_container.set_data([(node_data.name, data)], metrics)
                    plots_container.render_page()
                else:
                    plots_container.set_data([], [])
                    plots_container.render_page()
            else:
                plots_container.set_data([], [])
                plots_container.render_page()
        else:
            details_view.update("Select an experiment or run to see details.")
            plots_container.set_data([], [])
            plots_container.render_page()

    def _set_node_marked_style(self, node, is_marked: bool) -> None:
        """Applies or removes the marked style from a tree node."""
        if is_marked:
            node.label = Text(node.label.plain, style="bold #A7F28D on #1E1E1E")
        else:
            node.label = Text(node.label.plain, style="")

    def action_toggle_collapse(self) -> None:
        """Toggle the collapse state of the currently selected node."""
        tree = self.query_one(ExperimentTree)
        node = tree.cursor_node
        if node.allow_expand:
            node.toggle()

    def action_toggle_collapse_all(self) -> None:
        """Expands all nodes if most are collapsed, or collapses all nodes if most are expanded."""
        tree = self.query_one(ExperimentTree)
        top_level_nodes = tree.root.children
        
        if not top_level_nodes:
            return # No nodes to toggle

        expanded_count = sum(1 for node in top_level_nodes if node.is_expanded)
        total_nodes = len(top_level_nodes)

        if expanded_count > total_nodes / 2: # If most are expanded, collapse all
            for node in top_level_nodes:
                if node.is_expanded:
                    node.toggle()
        else: # If most are collapsed (or equal), expand all
            for node in top_level_nodes:
                if not node.is_expanded:
                    node.toggle()

    def action_show_help(self) -> None:
        """Show the help dialog."""
        self.push_screen(HelpDialog())

    def action_quit(self) -> None:
        """Quit the application."""
        self.exit()

    def watch__search_active(self, search_active: bool) -> None:
        """Watches the _search_active reactive variable and updates the search bar's display and focus."""
        search_bar = self.query_one("#search-bar")
        footer = self.query_one(Footer)
        search_bar.display = "block" if search_active else "none"
        footer.display = "block" if not search_active else "none"
        if search_active:
            self.query_one("#search-input", Input).focus()
        else:
            self.query_one(ExperimentTree).focus()

    def action_search(self) -> None:
        """Toggles the visibility of the search bar."""
        self._search_active = not self._search_active
        if not self._search_active:
            self.filter_tree_data("")

    def on_input_changed(self, event: Input.Changed) -> None:
        """Handles changes in the search input field."""
        if event.input.id == "search-input":
            self.filter_tree_data(event.value)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handles submission of the search input field."""
        if event.input.id == "search-input":
            self._search_active = False

    def on_key(self, event: Key) -> None:
        """Handles key press events."""
        if event.key == "escape" and self._search_active:
            self.query_one("#search-input", Input).value = ""
            self.filter_tree_data("")
            self._search_active = False
            event.prevent_default()

    def filter_tree_data(self, query: str) -> None:
        """Filters the tree data based on a search query."""
        if not query:
            self._update_tree(self._original_experiments_data)
            return

        filtered_experiments = []
        for exp in self._original_experiments_data:
            filtered_runs = []
            # Check experiment name
            if fuzz.partial_ratio(query.lower(), exp.name.lower()) > 70:
                filtered_experiments.append(exp)
                continue # If experiment name matches, include all its runs

            # Check runs within the experiment
            for run in exp.runs:
                # Check run name
                if fuzz.partial_ratio(query.lower(), run.name.lower()) > 70:
                    filtered_runs.append(run)
                    continue
                # Check hyperparameters
                if run.hyperparameters:
                    for key, value in run.hyperparameters.items():
                        if fuzz.partial_ratio(query.lower(), str(key).lower()) > 70 or \
                           fuzz.partial_ratio(query.lower(), str(value).lower()) > 70:
                            filtered_runs.append(run)
                            break
                # Check metadata
                if run.metadata:
                    for key, value in run.metadata.items():
                        if fuzz.partial_ratio(query.lower(), str(key).lower()) > 70 or \
                           fuzz.partial_ratio(query.lower(), str(value).lower()) > 70:
                            filtered_runs.append(run)
                            break
            if filtered_runs:
                # Create a new Experiment object with only the filtered runs
                # This is important to avoid modifying the original data
                new_exp = Experiment(name=exp.name, path=exp.path, runs=filtered_runs)
                filtered_experiments.append(new_exp)
        self._update_tree(filtered_experiments)

    def action_reset_tree(self) -> None:
        """Resets the tree to its original state, clearing any marks and filters."""
        self._marked_nodes.clear()
        self._update_tree(self._original_experiments_data)

    def action_mark_node(self) -> None:
        """Marks or unmarks the currently selected node in the tree, handling experiment-run relationships."""
        tree = self.query_one(ExperimentTree)
        node = tree.cursor_node
        if not node or not node.data:
            return

        node_data = node.data

        if isinstance(node_data, Experiment):
            # Marking/unmarking an Experiment node
            is_marked = node_data in self._marked_nodes
            if is_marked:
                # Unmark Experiment and all its Runs
                self._marked_nodes.remove(node_data)
                self._set_node_marked_style(node, False)
                for run in node_data.runs:
                    if run in self._marked_nodes:
                        self._marked_nodes.remove(run)
                        # Find the run's TreeNode and unmark it visually
                        for child_node in node.children:
                            if child_node.data == run:
                                self._set_node_marked_style(child_node, False)
                                break
            else:
                # Mark Experiment and all its Runs
                self._marked_nodes.add(node_data)
                self._set_node_marked_style(node, True)
                for run in node_data.runs:
                    if run not in self._marked_nodes:
                        self._marked_nodes.add(run)
                        # Find the run's TreeNode and mark it visually
                        for child_node in node.children:
                            if child_node.data == run:
                                self._set_node_marked_style(child_node, True)
                                break
        elif isinstance(node_data, Run):
            # Marking/unmarking a Run node
            is_marked = node_data in self._marked_nodes
            if is_marked:
                # Unmark Run
                self._marked_nodes.remove(node_data)
                self._set_node_marked_style(node, False)
                # Check if parent Experiment should be unmarked
                parent_exp_node = node.parent
                if parent_exp_node and isinstance(parent_exp_node.data, Experiment):
                    parent_exp_data = parent_exp_node.data
                    if parent_exp_data in self._marked_nodes:
                        # Check if all runs of this experiment are now unmarked
                        all_runs_unmarked = True
                        for run in parent_exp_data.runs:
                            if run in self._marked_nodes:
                                all_runs_unmarked = False
                                break
                        if all_runs_unmarked:
                            self._marked_nodes.remove(parent_exp_data)
                            self._set_node_marked_style(parent_exp_node, False)
            else:
                # Mark Run
                self._marked_nodes.add(node_data)
                self._set_node_marked_style(node, True)
                # Ensure parent Experiment is marked if any run is marked
                parent_exp_node = node.parent
                if parent_exp_node and isinstance(parent_exp_node.data, Experiment):
                    parent_exp_data = parent_exp_node.data
                    if parent_exp_data not in self._marked_nodes:
                        self._marked_nodes.add(parent_exp_data)
                        self._set_node_marked_style(parent_exp_node, True)
        
        # Optionally move to the next node after marking
        tree.action_cursor_down()

    def action_toggle_plots(self) -> None:
        """Toggle the visibility of the details and plots containers."""
        if self.details_container.styles.display == "block":
            self.details_container.styles.display = "none"
            self.plots_container.styles.display = "block"
        else:
            self.details_container.styles.display = "block"
            self.plots_container.styles.display = "none"

    def action_previous_page(self) -> None:
        """Go to the previous plot page."""
        self.query_one(PlotsContainer).previous_page()

    def action_next_page(self) -> None:
        """Go to the next plot page."""
        self.query_one(PlotsContainer).next_page()


def tui_main(experiments_data: List[Experiment], debug: bool = False):
    """
    The entry point of the TUI application.
    """
    app = TUIApp(experiments_data=experiments_data, exit_after_load=debug)
    app.run()

if __name__ == "__main__":
    # This is for testing the TUI app directly
    example_data = [
        {'name': 'st_sgd_cifar10_resnet18', 'runs': ['version_0', 'version_1', 'version_2', 'version_3']},
        {'name': 'st_sgd_cifar100_resnet18_pretrn', 'runs': ['version_0', 'version_1']}
    ]
    tui_main(example_data, debug=False)

