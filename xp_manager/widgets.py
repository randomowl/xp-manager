from textual.widgets import Tree
from textual.events import Key

class ExperimentTree(Tree):
    def on_key(self, event: Key) -> None:
        if event.key == "tab":
            self.app.action_toggle_collapse()
            event.prevent_default()
        elif event.key == "shift+tab":
            self.app.action_toggle_collapse_all()
            event.prevent_default()