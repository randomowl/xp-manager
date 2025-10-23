import os
import shutil
import tomllib
import subprocess
from rich import print
from pathlib import Path

from xp_manager.core.exceptions import ConfigError

import os
import shutil
import tomllib
import subprocess
from rich import print
from pathlib import Path
import collections.abc

from xp_manager.core.exceptions import ConfigError

def _deep_merge_dicts(d, u):
    """Recursively merge dictionaries."""
    for k, v in u.items():
        if isinstance(v, collections.abc.Mapping):
            d[k] = _deep_merge_dicts(d.get(k, {}), v)
        else:
            d[k] = v
    return d

class AppConfig:
    def __init__(self):
        self.config = None
        self.project_base_dir = None
        self.logs_dir = ""
        self.results_dir = ""
        self.list_all_experiments = []
        self.promoted_mode = False
        self.load_configs()
        self.initialize_config()

    def load_configs(self):
        # Load default config from package
        script_dir = Path(__file__).parent
        default_config_path = script_dir / "default_xpconfig.toml"
        with open(default_config_path, "rb") as f:
            config = tomllib.load(f)

        # Find project root and project-specific config
        self.project_base_dir = self.find_git_base_path()
        project_config_path = Path(self.project_base_dir) / ".xpconfig.toml"

        # Create project config if it doesn't exist
        if not project_config_path.exists():
            print(f"[yellow]No config file found at {project_config_path}. Creating one... [/yellow]")
            shutil.copy(default_config_path, project_config_path)
            print(f"[green]DONE! You can edit it to configure your project. [/green]")

        # Merge project config
        with open(project_config_path, "rb") as f:
            project_config = tomllib.load(f)
            config = _deep_merge_dicts(config, project_config)

        self.config = config

    def get_command_defaults(self, command_name: str) -> dict:
        return self.config.get(command_name, {})

    @property
    def plot_keymap(self) -> str:
        return self.config.get("plot", {}).get("keymap", "emacs")

    @property
    def plot_arrow_navigation(self) -> bool:
        return self.config.get("plot", {}).get("arrow_navigation", True)

    @property
    def plot_xlabel(self) -> str:
        return self.config.get("plot", {}).get("xlabel", "step")

    @property
    def plot_x_axis_candidates(self) -> list[str]:
        return self.config.get("plot", {}).get("x_axis_candidates", ["step", "epoch", "iter", "iteration"])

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
        self.prompt_dir_creation_if_not_exist("Project base dir", Path(self.project_base_dir))

        self.logs_dir = Path(self.project_base_dir) / self.config.get("logs_path", "logs")
        self.results_dir = Path(self.project_base_dir) / self.config.get("promoted_logs_path", "exp")

        # Tmp dir for plots, should probably be configurable too
        self.tmp_dir = self.results_dir / "tmp"

        self.prompt_dir_creation_if_not_exist("Logs dir", self.logs_dir)
        self.prompt_dir_creation_if_not_exist("Promoted logs dir", self.results_dir)
        self.prompt_dir_creation_if_not_exist("Tmp dir for plots", self.tmp_dir)

        self.list_all_experiments = sorted([d.name for d in self.logs_dir.iterdir()
                   if d.is_dir()])
