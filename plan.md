# XP Manager (xpm) Design Plan

This document outlines the design and architecture for `xp-manager`, a CLI-first tool for managing machine learning experiments.

## 1. Core Philosophy

The refactored `xp-manager` will adhere to the following principles:

- **CLI-First:** The primary interface will be the command line. This ensures the tool is fast, scriptable, and integrates well with other shell commands.
- **Interactive Where It Matters:** For complex selections or browsing, the tool will use interactive "picker" interfaces (e.g., inspired by `fzf`).
- **Single-Purpose TUI Viewers:** Full-screen TUIs will be used only for tasks that are impossible or impractical in a standard terminal, such as displaying plots. These will be launched by dedicated commands and will not be part of a monolithic TUI application.
- **Scriptable and Composable:** All commands should be designed to work with standard Unix pipes, allowing users to chain commands together.
- **Project-Centric Configuration:** Configuration is managed by a `.xpconfig.toml` file located in the project's root directory.

## 2. Data Models

The core of the application revolves around two main data structures defined in `xp_manager.core.data_models`:

- **`Experiment`**: Represents a collection of runs. It has a `name` and a `path`.
- **`Run`**: Represents a single execution of an experiment. It contains its `name`, `path`, `status`, `duration`, `created` time, `hyperparameters`, `metadata`, `checkpoint_info`, `checkpoint_size`, `num_checkpoints`, `artifact_size`, `num_artifacts`, and `metric`.

## 3. Command Reference

The tool will be invoked via the `xp` command. The `xpm` entry point will be deprecated and removed.

## 4. Configuration Keys

The behavior of `xp-manager` can be customized through the `.xpconfig.toml` file in the project root. The following keys are available:

- **`use_icons`** (boolean): If `true`, the CLI will use Nerd Font icons in its output for better visual cues (e.g., for status). Default: `true`.
- **`logs_path`** (string): The path relative to the project root where experiment logs and runs are stored. Default: `"logs"`.
- **`promoted_logs_path`** (string): The path relative to the project root where promoted experiments are copied. Default: `"exp"`.

### Command-Specific Defaults

You can also set default behaviors for command options within the config file to avoid typing them repeatedly. These settings are organized by command name using TOML tables.

**Important:** A flag provided on the command line will *always* override the setting in the configuration file.

**Examples:**

- To make the `del` command always act as if `--force` was used:
  ```toml
  [del]
  force = true
  ```

- To make the `ls` command always show specific parameters by default:
  ```toml
  [ls]
  show_params = "batch_size,learning_rate"
  ```

- To configure artifact promotion behavior:
  ```toml
  [promote]
  # By default, do not promote artifacts. Set to 'true' to promote all artifacts by default.
  promote_artifacts_default = false
  # Whitelist specific file extensions to promote even if the default is false.
  # If promote_artifacts_default is true, this list has no effect.
  # promote_artifacts_whitelist = [ ".png", ".log" ]
  ```

- To set default behaviors for the `plot` command:
  ```toml
  [plot]
  # Set a default list of metrics to plot.
  metrics = "train_loss,val_loss"
  # Set a default path to be used when -x, --export is called without an argument.
  # export = "plots/latest_run.pdf"
  # Keymap for plot navigation (e.g., "emacs", "vim")
  keymap = "emacs"
  # Whether to use arrow keys for plot navigation
  arrow_navigation = true
  # Label for the x-axis of plots
  xlabel = "step"
  # Candidates for the x-axis of plots
  x_axis_candidates = ["step", "epoch", "iter", "iteration"]
  ```

- To customize the `folder` command:
  ```toml
  [folder]
  # Make opening the GUI the default action.
  gui = true
  # (Advanced) Override the OS-specific command used to open the folder.
  # Use %s as a placeholder for the path.
  # gui_command = "my-file-browser %s"
  ```

### Configuration Loading Details

The `AppConfig` class manages configuration. It loads default settings from `xp_manager/default_xpconfig.toml`, then merges them with project-specific settings from `.xpconfig.toml` found in the Git repository's root. The project root is determined by `git rev-parse --show-toplevel`, with checks for Git installation and repository validity. The `AppConfig` also ensures necessary directories like `logs_path`, `promoted_logs_path`, and a temporary directory for plots (`tmp_dir`) exist, prompting the user for creation if they don't.

## 5. Global Options

These options can be used with the main `xp` command and affect the behavior of all subcommands that interact with experiment data.

- **`-p, --promoted`**: When this flag is present, all commands will operate on the directory specified by `promoted_logs_path` (promoted experiments) instead of the one specified by `logs_path`.
  - **Example:** `xp -p ls` will list promoted experiments.
  - **Example:** `xp -p view <exp>` will view a promoted experiment.

### `xp ls [experiments...] [options]`

- **Purpose:** List experiments and their runs.
- **Functionality:**
    - If no `[experiments]` are given, it will list all experiments found in the directory specified by `logs_path` (or `promoted_logs_path` if `-p` is used).
    - It supports pattern matching for experiment names (e.g., `xp ls "resnet*"`).
    - It can list specific runs using the `exp_name/run_name` notation.
    - The output will be a rich, tree-like structure.
- **Options:**
    - `-c, --collapse`: Show only experiment names, not their runs.
    - `-s, --show-params <params>`: Display hyperparameters. `<params>` can be a comma-separated list of parameter names (e.g., `batch_size,lr`) or the keyword `all` to display all parameters.
    - `--sort-by <metric_name>`: Sort runs within each experiment by the value of a given metric associated with the highest epoch (e.g., `val_acc`).
    - `--query <expression>`: Filter runs to show only those matching an expression on their hyperparameters (e.g., `"optimizer == 'Adam' and lr > 0.001"`).

### `xp folder [experiment/run] [options]`

- **Purpose:** Get the folder path of an experiment/run, and optionally open it.
- **Functionality:**
    - By default, this command prints the absolute path of the experiment or run directory to the console. This allows for easy integration with shell commands like `cd`.
    - **Example:** `cd $(xp folder my_exp/version_0)`
    - If no `[experiment/run]` argument is provided, it will launch an interactive `fzf`-style picker to select an item.
- **Options:**
  - `--gui`: Instead of printing the path, this opens the directory in the system's default file explorer (e.g., Finder on macOS, xdg-open on Linux which is desktop agnostic).

### `xp plot [experiment/run]`

- **Purpose:** Generate, export, or visualize plots of run metrics.
- **Functionality:**
    - This command will launch a simple, single-screen Textual TUI application.
    - If an experiment is provided (`xp plot resnet18`), the TUI will load all runs from that experiment and plot their metrics, allowing for comparison.
    - If a single run is provided (`xp plot resnet18/version_0`), it will plot the metrics for just that run.
    - If no argument is provided, it will launch an interactive `fzf`-style picker to select an experiment/run to plot.
    - The TUI will allow cycling through different metrics found in `metrics.csv`.
    - `-x, --export [filepath]`: Export the plot to a file instead of launching the interactive TUI. The path is determined as follows:
        1. If a `[filepath]` is provided, it is saved there.
        2. If the flag is used without a filepath, the path from the `[plot].export` config setting is used.
        3. If the flag is used without a filepath and no path is set in the config, a file picker will appear to ask where to save the file.
    - `-m, --metrics <metrics>`: which metrics to be plotted. Consists of a comma-separated list of metrics names.
    - `--debug`: Exit the TUI after loading (useful for automated testing).
    - `--gui`: Display plot using Matplotlib GUI instead of TUI.

### `xp artifact`

- **Purpose:** A group of commands for interacting with experiment artifacts.
- **Functionality:**
    - Artifacts are any files stored in the non-configurable `artifacts/` sub-directory within a specific run.

#### `xp artifact ls [experiment/run]`
- **Purpose:** Lists the artifact files for a given run.
- **Functionality:**
    - Lists the artifact files for a given run. If `[experiment/run]` is omitted, it will launch an interactive picker to select one.
    - Uses `eza` or `exa` for a richer listing if available, falling back to `ls`.

#### `xp artifact cat [experiment/run] [filename]`
- **Purpose:** Prints the content of an artifact file to the console.
- **Functionality:**
    - The command's interactivity depends on the arguments provided:
        - If both `[experiment/run]` and `[filename]` are given, it directly displays the file.
        - If only `[experiment/run]` is given, it launches an interactive picker to select an artifact from within that run.
        - If no arguments are given, it launches a picker to select a run, followed by a second picker to select a file.
    - This command will use `bat` for syntax highlighting and formatting if it is installed on the system.
    - If `bat` is not found, it will fall back to using the standard `cat` command.

### `xp del [experiments...] [options]`

- **Purpose:** Delete experiments or specific runs.
- **Functionality:**
    - This command will use the logic from `core.services.delete_experiments`.
    - It requires explicit user confirmation before deleting, showing a list of what will be removed.
    - If no `[experiments]` are provided, it will launch an interactive `fzf`-style picker where the user can multi-select experiments/runs to delete.
    - Uses `_generate_experiment_paths` to resolve paths and `_trash_paths` for deletion (trashing or permanent removal).
- **Options:**
    - `-f, --force`: Delete without confirmation.
    - `-R, --perm-remove`: Permanently delete files instead of moving them to trash.
    - `-C, --only-checkpoints`: Delete only the `checkpoints` directory within a run.
    - `-A, --only-artifacts`: Delete only the `artifacts` directory within a run.

### `xp promote [experiments...] [options]`

- **Purpose:** Copy experiments/runs from the directory specified by `logs_path` to the one specified by `promoted_logs_path`.
- **Functionality:**
    - By default, this command ignores both the `checkpoints` and `artifacts` directories to save space.
    - This behavior can be configured in `.xpconfig.toml` or overridden with command-line flags.
    - If no `[experiments]` are provided, it will launch an interactive `fzf`-style picker to select items to promote.
    - The artifact promotion logic is controlled by `promote_artifacts_default` in `.xpconfig.toml` and the `--with-artifacts` flag. An `ignore_func` is used with `shutil.copytree` to selectively copy files.
- **Options:**
    - `-f, --force`: Promote without confirmation.
    - `-C, --with-checkpoints`: Overrides the default and includes the `checkpoints` directory in the promotion.
    - `-A, --with-artifacts`: Overrides the default and includes the `artifacts` directory in the promotion. The exact files promoted are subject to the rules in `.xpconfig.toml`.

### `xp clear`

- **Purpose:** Deletes plots from the temporary plots directory.
- **Functionality:**
    - Removes all PDF files from the `tmp_dir` configured in `AppConfig`.
    - Requires user confirmation before proceeding.

## 6. Implementation Details

### Interactive Picker

All `fzf`-style interactive pickers will be implemented using the `pyfzf` library. This will ensure a consistent user experience across all commands that use interactive selection.

### TUI Application (`xp manager`)

The primary interactive mode is a dedicated Textual TUI application (`xp manager`) for viewing experiment details and plots. It is not a launcher for other `xp` commands. Its features include:
- **Experiment and Run Tree View:** Displays a hierarchical view of experiments and their runs.
- **Details Panel:** Shows detailed information (hyperparameters, metadata) for selected experiments or runs.
- **Plots Panel:** Visualizes metrics from `metrics.csv` for selected experiments or runs, with navigation for multiple plots.
- **Search Functionality:** Allows filtering experiments and runs based on names, hyperparameters, and metadata using fuzzy matching.
- **Marking Nodes:** Users can mark/unmark individual runs or entire experiments.
- **Toggle View:** Switches between the details panel and the plots panel.
- **Plot Navigation:** Allows cycling through different plot pages.
- **Help Dialog:** Provides information on TUI keybindings and functionalities.

### Configuration Loading

The configuration will be managed by the `AppConfig` class in `xp_manager/config.py`. This class will be responsible for:

*   Loading the default configuration from `xp_manager/default_xpconfig.toml`.
*   Finding the project's root directory by locating the `.git` directory.
*   Loading the project-specific configuration from `.xpconfig.toml` in the project root.
*   Merging the default and project-specific configurations.
*   Providing a centralized way to access configuration values.

To support command-specific defaults, the `AppConfig` class will be enhanced as follows:

*   It will parse the TOML file for tables corresponding to command names (e.g., `[ls]`, `[del]`).
*   It will store these command-specific defaults in a dictionary.
*   A new method, `get_command_defaults(command_name: str) -> dict`, will be added to the `AppConfig` class. This method will return the dictionary of default values for the given command, allowing each command to easily retrieve its defaults.

### `bat`/`eza`/`exa` Integration

The `xp artifact ls` command will check for the presence of `eza` or `exa` on the system. If either is found, it will be used for a richer directory listing. Otherwise, it will fall back to the standard `ls` command.
The `xp artifact cat` command will check for the presence of the `bat` command on the system. If `bat` is found, it will be used for syntax highlighting. Otherwise, the command will fall back to using the standard `cat` command.
