from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static, Tree
from textual.containers import Container
from textual.binding import Binding
import io
from contextlib import redirect_stdout

class TUIApp(App):
    CSS_PATH = "main.tcss"
    BINDINGS = [
        Binding("q", "quit", "Quit"),
    ]


    def __init__(self, experiments_data: list, exit_after_load: bool = False, **kwargs):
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
                yield Tree("", id="experiments-tree")
            details_container = Container(id="details-container")
            details_container.border_title = "Details"
            with details_container:
                yield Static("Details", id="details-view")
        yield Footer()

    def on_mount(self) -> None:
        """Called when the app is mounted."""
        tree = self.query_one(Tree)
        tree.root.expand()
        tree.root.allow_expand = False
        for exp in self.experiments_data:
            exp_node = tree.root.add(exp['name'])
            for run in exp['runs']:
                exp_node.add_leaf(run)

        if self.exit_after_load:
            self.exit()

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