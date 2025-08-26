import os
import shutil
import tomllib
import sys
import subprocess
from rich import print
from rich.panel import Panel

# Global configs (temporary, will be refactored in Task 2)
CONFIG_DIR = ""
USE_ICONS_P = True
LOGS_DIR = ""
EXP_DIR = ""
TMP_DIR = ""
RESULTS_DIR = ""
list_all_experiments = []

def shell_error(error_message):
    """ Print error message and return error code
    """
    print(Panel(error_message, title="Error", border_style="red", expand=False))
    sys.exit(1)

def y_or_n(prompt):
    """ Simple y or n question predicate. only return True if y or yes is input.

    [Args]
    Prompt (str): Question posed before (y/N)
    
    """
    while True:
        answer = input(prompt + " (y/N): ").strip().lower()
        if answer in ('y', 'yes'):
            return True
        else:
            return False

# Function to find the base directory of the git repository in the current directory tree
def find_git_base_path():
    try:
        # Check if Git is installed
        if subprocess.call(["git", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) != 0:
            shell_error("(find_git_base_path): git is not installed.")
        
        # Attempt to find the base of the git repository
        git_base = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], stderr=subprocess.PIPE, text=True).strip()

        if git_base:
            return git_base
        else:
            shell_error("(find_git_base_path): Could not determine a git base folder. Possible causes: not currently at a git folder; git is not installed; etc. Set --logs-dir to avoid this error.")            
    except subprocess.CalledProcessError as e:
        if "not a git repository" in e.stderr:
            shell_error("Not a git repository. Please run `xp` from within a git repository.")
        else:
            shell_error("(find_git_base_path): an unexpected error occurred.")

# Load configuration from the config file
def load_config():
    # Default values
    CONFIG_DIR_BASE = os.path.expanduser("~/.config/xp_manager")
    global CONFIG_DIR; CONFIG_DIR = os.path.join(CONFIG_DIR_BASE, "config.toml")
    DEFAULT_USE_ICONS_P = True

    # create config if not existing
    if not os.path.exists(CONFIG_DIR):
        print(f"[red]No config file found at {CONFIG_DIR}. Creating one... [/red]")
        SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
        DEFAULT_CONFIG_DIR = os.path.join(SCRIPT_DIR, "default_config.toml")
        # exist config folder if necessary
        os.makedirs(CONFIG_DIR_BASE, exist_ok=True)  
        shutil.copy(DEFAULT_CONFIG_DIR, CONFIG_DIR)
        print(f"[green]DONE! \nEdit your config to get started, then try the command again. [/green]")
        sys.exit(2)

    # load config
    with open(CONFIG_DIR, "rb") as f:
        config = tomllib.load(f)

    # Global configs
    global USE_ICONS_P; USE_ICONS_P = config.get("use_icons", DEFAULT_USE_ICONS_P)

    return config

def prompt_dir_creation_if_not_exist(message: str, path: str) -> None:
    """
    Prompts the user to create a directory if it does not already exist.

    Args:
        message (str): A message to display to the user, like the name of the dir.
        path (str): The path of the directory to check and possibly create.

    Returns:
        None

    Side Effects:
        - Creates the directory specified by `path` if it does not exist and the user agrees.
        - Prints a message indicating whether the directory was created or if there was an error.
        - Calls `shell_error` if directory creation fails or if the operation is canceled.

    Notes:
        - The function uses `os.path.exists` to check for the directory's existence.
        - It relies on `y_or_n` to prompt the user and `shell_error` to handle errors or cancellations.
    """
    if not os.path.exists(path):
        if y_or_n(f"{message} {path} does not exist; create?"):
            try:
                os.makedirs(path)
                print(f"Directory [magenta]{path}[/magenta] created.")
            except Exception as e:
                shell_error(f"Error creating directory [magenta]{path}[/magenta]: {e}")
        else:
            shell_error("Operation cancelled.")

def initialize_config():
    global CONFIG_DIR, USE_ICONS_P, LOGS_DIR, EXP_DIR, TMP_DIR, RESULTS_DIR, list_all_experiments

    # Initial configuration load and directory setup
    config = load_config()
    project_base_dir = find_git_base_path()
    prompt_dir_creation_if_not_exist("Project base dir", project_base_dir)

    config.setdefault('logs_dir_name', 'logs')
    config.setdefault('exp_dir_name', 'exp')
    config.setdefault('tmp_dir_name', 'tmp')

    LOGS_DIR = os.path.join(project_base_dir, config["logs_dir_name"])
    EXP_DIR = os.path.join(project_base_dir, config["exp_dir_name"])
    TMP_DIR = os.path.join(EXP_DIR, config["tmp_dir_name"])
    RESULTS_DIR = os.path.join(EXP_DIR, "results/promoted_logs")

    prompt_dir_creation_if_not_exist("Logs dir", LOGS_DIR)
    prompt_dir_creation_if_not_exist("Experiments dir", EXP_DIR)
    prompt_dir_creation_if_not_exist("Tmp dir", TMP_DIR)

    list_all_experiments = sorted([exp for exp in os.listdir(LOGS_DIR)
               if os.path.isdir(os.path.join(LOGS_DIR, exp))])