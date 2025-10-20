
from pyfzf.pyfzf import FzfPrompt
from typing import List, Union

def run_picker(items: List[str], prompt: str, multi: bool = False) -> Union[List[str], str]:
    """ 
    Runs an interactive picker using fzf.

    [Args]
        items (List[str]): A list of items to choose from.
        prompt (str): The prompt to display.
        multi (bool): If True, allows multiple selections.

    [Returns]
        Union[List[str], str]: The selected item(s).
    """
    fzf = FzfPrompt()
    
    fzf_options = f'--prompt="{prompt}"'
    if multi:
        fzf_options += ' --multi'

    selection = fzf.prompt(items, fzf_options)

    if not selection:
        return [] if multi else ""
        
    return selection
