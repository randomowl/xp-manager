from textual.app import ComposeResult
from textual.screen import ModalScreen
from textual.widgets import Static
from textual.containers import Container
from rich.text import Text

class HelpDialog(ModalScreen):
    """A modal screen to display help information."""

    DEFAULT_CSS = """
    HelpDialog {
        align: center middle;
    }

    #help-dialog {
        padding: 1 2;
        width: 80%;
        height: 80%;
        border: solid round $accent;
        background: $surface;
        overflow: auto;
    }

    .help-entry {
        margin-bottom: 1;
    }
    """

    def compose(self) -> ComposeResult:
        """
        Composes the UI elements of the help dialog.
        """
        with Container(id="help-dialog"):
            yield Static(self._get_help_text())

    def _get_help_text(self) -> Text:
        """
        Generates the formatted help text.
        """
        text = Text()
        text.append("Key Bindings\n\n", style="bold")
        
        key_bindings = {
            "q": ("Quit", "Quit the application."),
            "?": ("Help", "Show this help dialog."),
            "tab": ("Toggle Collapse", "Toggle the collapse state of the experiment at point."),
            "shift+tab": ("Toggle Collapse All", "Toggle the collapse state of all experiments."),
        }

        for key, (action, description) in key_bindings.items():
            text.append(key, style="yellow")
            text.append(f" {action} ", style="blue")
            text.append(description + "\n")
            
        return text

    def on_key(self, event: "events.Key") -> None:
        """
        Handles key press events for the help dialog.
        """
        self.dismiss()
