from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static, Tree
from textual.containers import Container
from textual.binding import Binding
from textual import on
from textual.events import Key
from typing import List
from .dialogs import HelpDialog
from rich.text import Text
from xp_manager.core.data_models import Experiment, Run
from xp_manager.config import AppConfig # Assuming AppConfig might be needed for icons/paths if not passed via Run/Experiment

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
    ]


    def __init__(self, experiments_data: List[Experiment], exit_after_load: bool = False, **kwargs):
        super().__init__(**kwargs)
        self.experiments_data = experiments_data
        self.exit_after_load = exit_after_load

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        with Container(id="app-grid"):
            experiments_container = Container(id="experiments-container")
            experiments_container.border_title = "Experiments"
            with experiments_container:
                yield ExperimentTree("", id="experiments-tree")
            details_container = Container(id="details-container")
            details_container.border_title = "Details"
            with details_container:
                yield Static("Select a node to see details", id="details-view")
        yield Footer()

    def on_mount(self) -> None:
        """Called when the app is mounted."""
        tree = self.query_one(ExperimentTree)
        tree.root.expand()
        tree.root.allow_expand = False
        for exp in self.experiments_data:
            exp_node = tree.root.add(exp.name, data=exp)
            for run in exp.runs:
                # Use the pre-formatted details_str for the label
                run_label = run.name + run.details_str
                run_node = exp_node.add_leaf(run_label, data=run)

        if self.exit_after_load:
            self.exit()

    @on(Tree.NodeHighlighted)
    def on_tree_node_highlighted(self, event: Tree.NodeHighlighted) -> None:
        """Called when a node in the tree is selected."""
        details_view = self.query_one("#details-view", Static)
        node = event.node

        node_data = node.data

        if isinstance(node_data, Experiment):  # Experiment node
            details_text = Text()
            details_text.append(f"Experiment: {node_data.name}\n", style="bold green")
            details_text.append(f"Path: {node_data.path}\n", style="cyan")
            details_text.append(f"Runs: {len(node_data.runs)}\n", style="cyan")
            details_view.update(details_text)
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
        else:
            details_view.update("Select an experiment or run to see details.")

    def action_toggle_collapse(self) -> None:
        """Toggle the collapse state of the currently selected node."""
        tree = self.query_one(ExperimentTree)
        node = tree.cursor_node
        if node.allow_expand:
            node.toggle()

    def action_toggle_collapse_all(self) -> None:
        """Toggle the collapse state of all nodes."""
        tree = self.query_one(ExperimentTree)
        for node in tree.root.children:
            node.toggle()

    def action_show_help(self) -> None:
        """Show the help dialog."""
        self.push_screen(HelpDialog())

    def action_quit(self) -> None:
        """Quit the application."""
        self.exit()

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

