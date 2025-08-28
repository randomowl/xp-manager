from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static, Tree
from textual.containers import Container
from textual.binding import Binding
from textual import on
from textual.events import Key
import io
from contextlib import redirect_stdout
import os
import yaml
from .dialogs import HelpDialog
from rich.text import Text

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


    def __init__(self, experiments_data: list, exit_after_load: bool = False, **kwargs):
        super().__init__(**kwargs)
        self.experiments_data = experiments_data
        self.exit_after_load = exit_after_load
        self.logs_dir = "logs"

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
            exp_node = tree.root.add(exp['name'])
            for run in exp['runs']:
                exp_node.add_leaf(run)

        if self.exit_after_load:
            self.exit()

    @on(Tree.NodeHighlighted)
    def on_tree_node_highlighted(self, event: Tree.NodeHighlighted) -> None:
        """Called when a node in the tree is selected."""
        details_view = self.query_one("#details-view", Static)
        node = event.node

        if node.parent is None:
            details_view.update("Select an experiment or run to see details.")
            return

        if node.allow_expand:  # Experiment node
            versions = [child.label.plain for child in node.children]
            details_view.update("\n".join(versions))
        else:  # Version node
            exp_name = node.parent.label.plain
            run_name_parts = node.label.plain.split(':')
            run_name = run_name_parts[0].strip()
            
            hparams_path = os.path.join(self.logs_dir, exp_name, run_name, "hparams.yaml")
            meta_path = os.path.join(self.logs_dir, exp_name, run_name, "meta.yaml")
            
            details_text = Text()
            
            if os.path.exists(hparams_path):
                with open(hparams_path, "r") as f:
                    try:
                        hparams_content = yaml.safe_load(f)
                        details_text.append("Hyperparameters\n", style="bold magenta")
                        for key, value in hparams_content.items():
                            details_text.append(f"  {key}: ", style="bold cyan")
                            details_text.append(f"{value}\n", style="white")
                    except yaml.YAMLError as e:
                        details_text.append(f"Error parsing hparams.yaml: {e}\n", style="bold red")
            else:
                details_text.append("hparams.yaml not found.\n", style="bold red")

            details_text.append("\n")

            if os.path.exists(meta_path):
                with open(meta_path, "r") as f:
                    try:
                        meta_content = yaml.safe_load(f)
                        details_text.append("Metadata\n", style="bold magenta")
                        for key, value in meta_content.items():
                            details_text.append(f"  {key}: ", style="bold cyan")
                            details_text.append(f"{value}\n", style="white")
                    except yaml.YAMLError as e:
                        details_text.append(f"Error parsing meta.yaml: {e}\n", style="bold red")
            else:
                details_text.append("meta.yaml not found.\n", style="bold red")

            details_view.update(details_text)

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

def tui_main(experiments_data: list, debug: bool = False):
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

