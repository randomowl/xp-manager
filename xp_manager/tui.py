from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static
from textual.containers import Container
from textual.binding import Binding
import io
from contextlib import redirect_stdout

class TUIApp(App):
    CSS_PATH = "main.tcss"
    BINDINGS = [
        Binding("q", "quit", "Quit"),
    ]


    def __init__(self, list_output: str, exit_after_load: bool = False, **kwargs):
        super().__init__(**kwargs)
        self.list_output = list_output
        self.exit_after_load = exit_after_load

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        with Container(id="app-grid"):
            experiments_container = Container(id="experiments-container")
            experiments_container.border_title = "Experiments"
            with experiments_container:
                yield Static("Experiments", id="experiments-list")
            details_container = Container(id="details-container")
            details_container.border_title = "Details"
            with details_container:
                yield Static("Details", id="details-view")
        yield Footer()

    def on_mount(self) -> None:
        """Called when the app is mounted."""
        self.query_one("#experiments-list").update(self.list_output)
        if self.exit_after_load:
            self.exit()

    def action_quit(self) -> None:
        """Quit the application."""
        self.exit()

def tui_main(list_output: str, debug: bool = False):
    """
    The entry point of the TUI application.
    """
    app = TUIApp(list_output=list_output, exit_after_load=debug)
    app.run()