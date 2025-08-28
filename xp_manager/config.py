import os
import shutil
import tomllib
import sys
import subprocess
from rich import print
from pathlib import Path

from xp_manager.core.exceptions import ConfigError

class AppConfig:
    def __init__(self):
        self.config_dir = ""
        self.use_icons_p = True
        self.logs_dir = ""
        self.exp_dir = ""
        self.tmp_dir = ""
        self.results_dir = ""
        self.list_all_experiments = []
        self.promoted_mode = False # Added this line
        self.initialize_config()

    def y_or_n(self, prompt):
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

    def find_git_base_path(self):
        try:
            # Check if Git is installed
            if subprocess.call(["git", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) != 0:
                raise ConfigError("(find_git_base_path): git is not installed.")
            
            # Attempt to find the base of the git repository
            git_base = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], stderr=subprocess.PIPE, text=True).strip()

            if git_base:
                return git_base
            else:
                raise ConfigError("(find_git_base_path): Could not determine a git base folder. Possible causes: not currently at a git folder; git is not installed; etc. Set --logs-dir to avoid this error.")            
        except subprocess.CalledProcessError as e:
            if "not a git repository" in e.stderr:
                raise ConfigError("Not a git repository. Please run `xp` from within a git repository.")
            else:
                raise ConfigError("(find_git_base_path): an unexpected error occurred.")

    def load_config(self):
        # Default values
        CONFIG_DIR_BASE = os.path.expanduser("~/.config/xp_manager")
        self.config_dir = os.path.join(CONFIG_DIR_BASE, "config.toml")
        DEFAULT_USE_ICONS_P = True

        # create config if not existing
        if not os.path.exists(self.config_dir):
            print(f"[red]No config file found at {self.config_dir}. Creating one... [/red]")
            SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
            DEFAULT_CONFIG_DIR = os.path.join(SCRIPT_DIR, "default_config.toml")
            # exist config folder if necessary
            os.makedirs(CONFIG_DIR_BASE, exist_ok=True)  
            shutil.copy(DEFAULT_CONFIG_DIR, self.config_dir)
            print(f"[green]DONE! \nEdit your config to get started, then try the command again. [/green]")
            sys.exit(2)

        # load config
        with open(self.config_dir, "rb") as f:
            config = tomllib.load(f)

        self.use_icons_p = config.get("use_icons", DEFAULT_USE_ICONS_P)

        return config

    def prompt_dir_creation_if_not_exist(self, message: str, path: Path) -> None:
        if not path.exists():
            if self.y_or_n(f"{message} {path} does not exist; create?"):
                try:
                    path.mkdir(parents=True, exist_ok=True) # Use Path.mkdir
                    print(f"Directory [magenta]{path}[/magenta] created.")
                except Exception as e:
                    raise ConfigError(f"Error creating directory [magenta]{path}[/magenta]: {e}")
            else:
                raise ConfigError("Operation cancelled.")

    def initialize_config(self):
        config = self.load_config()
        project_base_dir = self.find_git_base_path()
        self.prompt_dir_creation_if_not_exist("Project base dir", Path(project_base_dir))

        config.setdefault('logs_dir_name', 'logs')
        config.setdefault('exp_dir_name', 'exp')
        config.setdefault('tmp_dir_name', 'tmp')

        self.logs_dir = Path(project_base_dir) / config["logs_dir_name"]
        self.exp_dir = Path(project_base_dir) / config["exp_dir_name"]
        self.tmp_dir = self.exp_dir / config["tmp_dir_name"]
        self.results_dir = self.exp_dir / "results/promoted_logs"

        self.prompt_dir_creation_if_not_exist("Logs dir", self.logs_dir)
        self.prompt_dir_creation_if_not_exist("Experiments dir", self.exp_dir)
        self.prompt_dir_creation_if_not_exist("Tmp dir", self.tmp_dir)

        self.list_all_experiments = sorted([d.name for d in self.logs_dir.iterdir()
                   if d.is_dir()])
