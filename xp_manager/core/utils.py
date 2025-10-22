import os
import rich.console

console = rich.console.Console()

def print_tree(data):
    """Prints a tree structure from a nested dictionary, skipping the first level."""
    for key, value in data.items():
        console.print(f"{key}", highlight=False)
        print_subtree(value)

def print_subtree(sub_data, prefix=""):
    """ A subfunction used by print_tree. 
    Contains the logic for printing trees with branches such that they connect nicely.
    """
    if isinstance(sub_data, dict):
        for idx, (key, value) in enumerate(sub_data.items()):
            is_last = idx == len(sub_data) - 1
            connector = "└── " if is_last else "├── "
            console.print(f"{prefix}{connector}{key}", highlight=False)
            child_prefix = f"{prefix}{'    ' if is_last else '│   '}"
            print_subtree(value, child_prefix)
    elif isinstance(sub_data, list):
        for idx, item in enumerate(sub_data):
            is_last = idx == len(sub_data) - 1
            connector = "└── " if is_last else "├── "
            console.print(f"{prefix}{connector}{item}", highlight=False)
            child_prefix = f"{prefix}{'    ' if is_last else '│   '}"
            print_subtree(item, child_prefix)
    else:
        connector = "└── "
        console.print(f"{prefix}{connector}{sub_data}", highlight=False)