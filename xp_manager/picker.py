
from pyfzf.pyfzf import FzfPrompt
from typing import List, Union

def run_picker(items: List[str], prompt: str, multi: bool = False, bindings: List[str] = None) -> Union[List[str], str]:
    """ 
    Runs an interactive picker using fzf.

    [Args]
        items (List[str]): A list of items to choose from.
        prompt (str): The prompt to display.
        multi (bool): If True, allows multiple selections.
        bindings (List[str]): A list of key bindings for fzf.

    [Returns]
        Union[List[str], str]: The selected item(s).
    """
    fzf = FzfPrompt()
    
    fzf_options = f'--prompt="{prompt}"'
    if multi:
        fzf_options += ' --multi'
    
    if bindings:
        for binding in bindings:
            fzf_options += f' --bind="{binding}"'

    selection = fzf.prompt(items, fzf_options)

    if not selection:
        return [] if multi else ""
        
    return selection
