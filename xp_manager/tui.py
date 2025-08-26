from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static
from textual.containers import Container
import io
from contextlib import redirect_stdout

class TUIApp(App):
    CSS_PATH = "main.tcss"
    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        with Container(id="app-grid"):
            with Container(id="experiments-container"):
                yield Static("Experiments", id="experiments-list")
            with Container(id="details-container"):
                yield Static("Details", id="details-view")
        yield Footer()

    def on_mount(self) -> None:
        """Called when the app is mounted."""
        # This part will be handled by cli.py, which will pass the output
        pass

def tui_main(list_output: str):
    """
    The entry point of the TUI application.
    """
    app = TUIApp()
    app.query_one("#experiments-list").update(list_output)
    app.run()