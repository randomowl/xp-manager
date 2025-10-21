## [x] 1. Core Refactoring and Setup
  - [x] 1.1. Update `AppConfig` in `xp_manager/config.py`:
    - [x] 1.1.1. Load defaults from `xp_manager/default_xpconfig.toml`.
    - [x] 1.1.2. Find project root by locating `.git`.
    - [x] 1.1.3. Load and merge `.xpconfig.toml` from the project root.
    - [x] 1.1.4. Implement `get_command_defaults(command_name: str) -> dict` to retrieve command-specific configurations.
  - [x] 1.2. Refactor main entry point in `xp_manager/cli.py`:
    - [x] 1.2.1. Deprecate the `xpm` entry point and favor `xp`.
    - [x] 1.2.2. Structure the CLI using a library like `click` or `typer` for command groups and subcommands.
  - [x] 1.3. Implement a reusable interactive picker module:
    - [x] 1.3.1. Create a new module `xp_manager/picker.py`.
    - [x] 1.3.2. Use the `pyfzf` library to create a generic function that takes a list of items and returns the selected one(s).
    - [x] 1.3.3. This function will be used by `xp folder`, `xp plot`, `xp del`, and `xp promote`.

## [x] 2. Implement `xp ls` Command
  - [x] 2.1. Create the `ls` command in `xp_manager/cli.py`.
  - [x] 2.2. Implement basic listing of all experiments in a tree-like structure.
  - [x] 2.3. Add support for pattern matching on experiment names.
  - [x] 2.4. Add support for listing specific runs using `exp_name/run_name` notation.
  - [x] 2.5. Implement `-c, --collapse` option.
  - [x] 2.6. Implement `-s, --show-params <params>` option (comma-separated or `all`).
  - [x] 2.7. Implement `--sort-by <metric_name>` option.
  - [x] 2.8. Implement `--query <expression>` option for filtering based on hyperparameters.

## [x] 3. Implement `xp folder` Command
  - [x] 3.1. Create the `folder` command in `xp_manager/cli.py`.
  - [x] 3.2. Implement the default behavior of printing the absolute path.
  - [x] 3.3. If no argument is provided, use the interactive picker from `xp_manager/picker.py` to select an experiment/run.
  - [x] 3.4. Implement the `--gui` option to open the folder in the system's file explorer.
    - [x] 3.4.1. Use `xdg-open` on Linux, `open` on macOS, and `start` on Windows.
    - [x] 3.4.2. Allow overriding the command with `[folder].gui_command` in `.xpconfig.toml`.

## [x] 4. Implement `xp plot` Command
  - [x] 4.1. Create the `plot` command in `xp_manager/cli.py`.
  - [x] 4.2. If no argument is provided, use the interactive picker.
  - [x] 4.3. Create a simple Textual TUI in a new module `xp_manager/plot_tui.py`.
    - [x] 4.3.1. The TUI should load metrics from `metrics.csv`.
    - [x] 4.3.2. It should display a plot for the selected experiment(s)/run(s).
    - [x] 4.3.3. Allow cycling through different metrics.
  - [x] 4.4. Implement `-x, --export [filepath]` option:
    - [x] 4.4.1. If a filepath is provided, save the plot there.
    - [x] 4.4.2. If no filepath is provided, use the path from `[plot].export` in the config.
    - [x] 4.4.3. If no path is in the config, prompt the user for a path.
  - [x] 4.5. Implement `-m, --metrics <metrics>` option to specify which metrics to plot.

## [ ] 5. Implement `xp artifact` Command Group
  - [ ] 5.1. Create an `artifact` command group in `xp_manager/cli.py`.
  - [ ] 5.2. Implement `xp artifact ls [experiment/run]`:
    - [ ] 5.2.1. List artifacts in the `artifacts/` subdirectory of a run.
    - [ ] 5.2.2. Use the interactive picker if no argument is provided.
  - [ ] 5.3. Implement `xp artifact cat [experiment/run] [filename]`:
    - [ ] 5.3.1. Print artifact content to the console.
    - [ ] 5.3.2. Use interactive pickers if arguments are missing.
    - [ ] 5.3.3. Integrate with `bat` for syntax highlighting if available (`command -v bat`). Fallback to `cat`.

## [ ] 6. Implement `xp del` Command
  - [ ] 6.1. Create the `del` command in `xp_manager/cli.py`.
  - [ ] 6.2. Use `core.services.delete_experiments` for the deletion logic.
  - [ ] 6.3. Implement a confirmation prompt showing what will be deleted.
  - [ ] 6.4. Use the interactive picker for multi-selection if no arguments are provided.
  - [ ] 6.5. Implement `-f, --force` option to bypass confirmation.
  - [ ] 6.6. Implement `-R, --perm-remove` option for permanent deletion.
  - [ ] 6.7. Implement `-C, --only-checkpoints` option.
  - [ ] 6.8. Implement `-A, --only-artifacts` option.

## [ ] 7. Implement `xp promote` Command
  - [ ] 7.1. Create the `promote` command in `xp_manager/cli.py`.
  - [ ] 7.2. Implement the logic to copy experiments from `logs_path` to `promoted_logs_path`.
  - [ ] 7.3. By default, ignore `checkpoints` and `artifacts` directories.
  - [ ] 7.4. Use the interactive picker if no arguments are provided.
  - [ ] 7.5. Implement `-f, --force` option to bypass confirmation.
  - [ ] 7.6. Implement `-C, --with-checkpoints` option.
  - [ ] 7.7. Implement `-A, --with-artifacts` option, respecting `.xpconfig.toml` rules.

## [ ] 8. Global Features and Finalization
  - [ ] 8.1. Implement the `-p, --promoted` global option to switch between `logs_path` and `promoted_logs_path`.
  - [ ] 8.2. Implement the main interactive mode (when `xp` is run without subcommands).
    - [ ] 8.2.1. Launch a fuzzy-finder for experiments and runs.
    - [ ] 8.2.2. Implement key bindings for `ls`, `plot`, `del`, and `promote`.
  - [ ] 8.3. Remove the old `xpm` entry point and any associated legacy code.
  - [ ] 8.4. Review and update all documentation, including the `README.md` and any docstrings.