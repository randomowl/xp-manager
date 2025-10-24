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

## [x] 5. Implement `xp artifact` Command Group
  - [x] 5.1. Create an `artifact` command group in `xp_manager/cli.py`.
  - [x] 5.2. Implement `xp artifact ls [experiment/run]`:
    - [x] 5.2.1. List artifacts in the `artifacts/` subdirectory of a run.
    - [x] 5.2.2. Use the interactive picker if no argument is provided.
  - [x] 5.3. Implement `xp artifact cat [experiment/run] [filename]`:
    - [x] 5.3.1. Print artifact content to the console.
    - [x] 5.3.2. Use interactive pickers if arguments are missing.
    - [x] 5.3.3. Integrate with `bat` for syntax highlighting if available (`command -v bat`). Fallback to `cat`.

## [x] 6. Implement `xp del` Command
  - [x] 6.1. Create the `del` command in `xp_manager/cli.py`.
  - [x] 6.2. Use `core.services.delete_experiments` for the deletion logic.
  - [x] 6.3. Implement a confirmation prompt showing what will be deleted.
  - [x] 6.4. Use the interactive picker for multi-selection if no arguments are provided.
  - [x] 6.5. Implement `-f, --force` option to bypass confirmation.
  - [x] 6.6. Implement `-R, --perm-remove` option for permanent deletion.
  - [x] 6.7. Implement `-C, --only-checkpoints` option.
  - [x] 6.8. Implement `-A, --only-artifacts` option.

## [x] 7. Implement `xp promote` Command
  - [x] 7.1. Create the `promote` command in `xp_manager/cli.py`.
  - [x] 7.2. Implement the logic to copy experiments from `logs_path` to `promoted_logs_path`.
  - [x] 7.3. By default, ignore `checkpoints` and `artifacts` directories.
  - [x] 7.4. Use the interactive picker if no arguments are provided.
  - [x] 7.5. Implement `-f, --force` option to bypass confirmation.
  - [x] 7.6. Implement `-C, --with-checkpoints` option.
  - [x] 7.7. Implement `-A, --with-artifacts` option, respecting `.xpconfig.toml` rules.

## [x] 8. Global Features and Finalization
  - [x] 8.1. Implement the `-p, --promoted` global option to switch between `logs_path` and `promoted_logs_path`.
  - [x] 8.2. Implement the main interactive mode (when `xp` is run without subcommands).
    - [x] 8.2.1. Launch a fuzzy-finder for experiments and runs.
    - [x] 8.2.2. Implement key bindings for `ls`, `plot`, `del`, and `promote`.
  - [x] 8.3. Remove the old `xpm` entry point and any associated legacy code.
  - [x] 8.4. Review and update all documentation, including the `README.md` and any docstrings.

## [ ] 12. Implement Testing Strategy
  - [x] 12.1. Introduce `pytest` as the testing framework.
  - [x] 12.2. Create `tests/` directory.
  - [x] 12.3. Add `pytest` as a development dependency in `setup.py`.
  - [x] 12.4. Write unit tests for `xp_manager/core/services.py`:
    - [x] 12.4.1. Test `_y_or_n` function.
    - [x] 12.4.2. Test `_generate_experiment_paths` function.
    - [x] 12.4.3. Test `_trash_paths` function.
    - [x] 12.4.4. Test `delete_experiments` function.
    - [ ] 12.4.5. Test `promote_experiments` function.

## [x] 9. Configurable X-axis and Special Columns Handling for Plotting

This task focuses on making the X-axis of plots configurable and properly handling special data columns that are not considered plottable metrics.

  - [x] 9.1. **Phase 1: Configuration (`xp_manager/config.py` and `xp_manager/default_xpconfig.toml`)**
    - [x] 9.1.1. **`xp_manager/default_xpconfig.toml`:**
      - [x] 9.1.1.1. Add `xlabel = "step"` (or a suitable default) to the `[plot]` section.
      - [x] 9.1.1.2. Add `x_axis_candidates = ["step", "epoch", "iter", "iteration"]` to the `[plot]` section.
      - [x] 9.1.1.3. Add comments explaining these new options.
    - [x] 9.1.2. **`xp_manager/config.py`:**
      - [x] 9.1.2.1. Add new properties to the `AppConfig` class:
        - `plot_xlabel: str` (default to "step" if not found).
        - `plot_x_axis_candidates: List[str]` (default to `["step", "epoch", "iter", "iteration"]` if not found).
      - [x] 9.1.2.2. Ensure these properties are case-insensitive when checking against actual column names.

  - [x] 9.2. **Phase 2: Data Loading and Processing (`xp_manager/plot_tui.py`)**
    - [x] 9.2.1. **`PlotScreen.gather_metrics` method:**
      - [x] 9.2.1.1. Retrieve `plot_xlabel` and `plot_x_axis_candidates` from `AppConfig`.
      - [x] 9.2.1.2. **Determine the actual X-axis for each run's `metrics.csv`:**
        - Initialize `chosen_x_axis_label = None`.
        - Check if `plot_xlabel` (from config) exists in the current `metrics.csv` (case-insensitive). If yes, set `chosen_x_axis_label = plot_xlabel`.
        - Else, iterate through `plot_x_axis_candidates` (from config) in order. For the first candidate found in `metrics.csv` (case-insensitive), set `chosen_x_axis_label = candidate`.
        - If no suitable X-axis column is found, use a simple numerical index (0, 1, 2...) as a fallback.
      - [x] 9.2.1.3. **Filter Y-axis metrics:**
        - When building `all_metrics` (the set of potential Y-axis metrics), exclude any column that is present in `plot_x_axis_candidates` (case-insensitive).
      - [x] 9.2.1.4. **Data Extraction:**
        - When extracting `run_data` from the DataFrame, ensure it always includes the `chosen_x_axis_label` and the `current Y-axis metric`.
        - The `run_data` dictionaries should use the `chosen_x_axis_label` as the key for X-values.
        - Pass the `chosen_x_axis_label` along with the `metric_data_for_plot` to the `MetricsLoaded` message.
    - [x] 9.2.2. **`MetricsLoaded` dataclass:**
      - [x] 9.2.2.1. Add a new field `x_axis_label: str` to store the chosen X-axis label.
    - [x] 9.2.3. **`PlotScreen.on_metrics_loaded` method:**
      - [x] 9.2.3.1. Receive `x_axis_label` from the `event`.
      - [x] 9.2.3.2. Store `self._x_axis_label = event.x_axis_label`.
    - [x] 9.2.4. **`PlotScreen.update_plot` method:**
      - [x] 9.2.4.1. Pass `self._x_axis_label` to the `ExperimentPlot.update` method.

  - [x] 9.3. **Phase 3: `ExperimentPlot` Widget Adaptation (`xp_manager/plots.py`)**
    - [x] 9.3.1. **`ExperimentPlot.__init__`:**
      - [x] 9.3.1.1. Add a parameter `x_label: str` to store the chosen X-axis label.
      - [x] 9.3.1.2. Store `self._x_label = x_label`.
    - [x] 9.3.2. **`ExperimentPlot.on_mount` method:**
      - [x] 9.3.2.1. Update `self.plt.xlabel(self._x_label)`.
    - [x] 9.3.3. **`ExperimentPlot.update` method:**
      - [x] 9.3.3.1. This method currently takes `metric_name`. It also needs to receive `x_label: str`.
      - [x] 9.3.3.2. Store `self._x_label = x_label`.
    - [x] 9.3.4. **`ExperimentPlot.replot` method:**
      - [x] 9.3.4.1. The line `x_axis.append(float(row["step"]))` needs to be updated to use the dynamically chosen X-axis label: `x_axis.append(float(row[self._x_label]))`.
      
## [ ] 10. Enhance `xp plot` with GUI mode and configuration

This task focuses on enhancing the `xp plot` command by introducing a `--gui` flag and a configurable `plot.mode`.

  - [x] 10.1. **Implement basic `--gui` flag**
    - [x] 10.1.1. In `xp_manager/cli.py`, add a `--gui` / `-g` option to the `plot` command.
    - [x] 10.1.2. In `xp_manager/cli.py`, create a `display_matplotlib_plot` function that calls `generate_and_save_plot` with a display flag.
    - [x] 10.1.3. In `xp_manager/plots.py`, modify `generate_and_save_plot` to accept a `display_only: bool` argument and call `plt.show()` if it's `True`.
    - [x] 10.1.4. In `xp_manager/plots.py`, update `generate_and_save_plot` to handle dynamic X-axis selection based on config (`plot_xlabel` and `plot_x_axis_candidates`), which is a prerequisite for correct plotting.

  - [ ] 10.2. **Add Headless Environment Detection**
    - [ ] 10.2.1. Create `xp_manager/core/utils.py` with `configure_matplotlib_for_environment` to detect headless environments.
    - [ ] 10.2.2. In `xp_manager/cli.py`, use this function to check the environment when `--gui` is used and fall back to TUI with a warning if headless.

  - [ ] 10.3. **Implement Configurable Plot Mode**
    - [ ] 10.3.1. In `xp_manager/default_xpconfig.toml`, add `mode = "auto"` to the `[plot]` section.
    - [ ] 10.3.2. In `xp_manager/config.py`, add a `plot_mode` property to `AppConfig`.
    - [ ] 10.3.3. In `xp_manager/cli.py`, update the `plot` command to use `plot_mode` from the config ("tui", "gui", "auto") as the default behavior, while allowing `--gui` to override it.

## [ ] 11. Implement image plotting engine
  - [ ] 11.1. **Configuration:**
    - [ ] 11.1.1. In `xp_manager/default_xpconfig.toml`, add the `engine` option to the `[plot]` section with a default value of `"image"`. I will add a comment explaining all available options (`"text"`, `"gui"`, `"image"`).
    - [ ] 11.1.2. In `xp_manager/config.py`, add a `plot_engine` property to the `AppConfig` class to read the `plot.engine` value.
  - [ ] 11.2. **Image Plotting Logic:**
    - [ ] 11.2.1. Create a new file `xp_manager/image_plot.py`.
    - [ ] 11.2.2. In `xp_manager/plots.py`, I will refactor the `generate_and_save_plot` function. It will be modified to save the plot to a temporary file and return the path to that file when no specific export path is given. This reuses the existing plotting logic.
    - [ ] 11.2.3. In `xp_manager/image_plot.py`, I will create a function `display_plot_as_image` that will call the refactored `generate_and_save_plot` to get the path to the temporary plot image.
    - [ ] 11.2.4. In `display_plot_as_image`, I will implement terminal capability detection (iTerm2, SIXEL). **If neither protocol is supported, the function will raise an error.**
    - [ ] 11.2.5. I will ensure the temporary file is deleted after the image is displayed or if an error is raised.
  - [ ] 11.3. **Integration:**
    - [ ] 11.3.1. In `xp_manager/cli.py`, I will modify the `plot_command` to use the `plot_engine` from the configuration.
    - [ ] 11.3.2. When `engine` is `'image'`, it will call `display_plot_as_image`.
    - [ ] 11.3.3. The existing logic for `engine = 'text'` and the `--gui` flag will be preserved.
  - [ ] 11.4. **Testing:**
    - [ ] 11.4.1. After implementing the changes, I will test the new "image" engine by running `xp plot <some_experiment/run>`.
    - [ ] 11.4.2. I will then change the `plot.engine` in `.xpconfig.toml` to "text" and run the plot command again to ensure the text-based TUI still works correctly.
    - [ ] 11.4.3. Finally, I will test the "gui" engine by running `xp plot --gui <some_experiment/run>` to ensure it is unaffected.
