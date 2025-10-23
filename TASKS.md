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
      
## [ ] 10. Implement `-g --gui` flag for `xp plot` and configurable `plot.mode`

This task focuses on enhancing the `xp plot` command by introducing a `--gui` flag and a configurable `plot.mode` to control how plots are rendered (Textual TUI, Matplotlib GUI, or automatic detection).

  - [ ] 10.1. **Integrate Headless Detection Utility** (`xp_manager/core/utils.py`)
    - [ ] 10.1.1. Create a new file `xp_manager/core/utils.py` if it doesn't exist, or append to it.
    - [ ] 10.1.2. Add the `configure_matplotlib_for_environment` helper function to this file.

    ```python
    # xp_manager/core/utils.py (or append to existing)
    import os
    import sys
    import shutil
    import matplotlib

    def configure_matplotlib_for_environment(gui_backend="Qt5Agg"):
        """
        Helper function to detect if the system is headless (no GUI) and configure Matplotlib.

        Purpose:
        - On headless servers (no X11 or Wayland), GUI backends will fail.
        - This function checks for:
            1. DISPLAY (X11) or WAYLAND_DISPLAY (Wayland) environment variables.
            2. Presence of X11/Wayland binaries (Xorg, Xwayland).
            3. Optional: whether stdout is attached to a terminal.
        - If headless, it switches Matplotlib to a non-interactive backend ("Agg").
        - Otherwise, it uses a GUI backend specified by the user.
        """
        # 1. Check for environment variables indicating a display server
        display_env = os.environ.get("DISPLAY")
        wayland_env = os.environ.get("WAYLAND_DISPLAY")
        no_display = display_env is None and wayland_env is None

        # 2. Check for presence of X11 or Wayland binaries
        no_server = shutil.which("Xorg") is None and shutil.which("Xwayland") is None

        # 3. Optional: check if stdout is attached to a terminal (often false in headless containers)
        not_tty = not sys.stdout.isatty()

        # 4. Determine headless status based on all signals
        headless = no_display and no_server and not_tty

        # 5. Configure Matplotlib backend according to environment
        if headless:
            matplotlib.use("Agg")  # Non-interactive backend for headless rendering
        else:
            matplotlib.use(gui_backend)  # Interactive GUI backend

        return headless
    ```

  - [ ] 10.2. **Configuration Updates** (`xp_manager/default_xpconfig.toml` and `xp_manager/config.py`)
    - [ ] 10.2.1. **`xp_manager/default_xpconfig.toml`**: Add `mode = "auto"` to the `[plot]` section.

    ```toml
    # xp_manager/default_xpconfig.toml
    [plot]
    # ... existing plot configurations ...
    # Plotting mode: "tui" (Textual TUI), "gui" (Matplotlib GUI), or "auto" (detects GUI).
    mode = "auto"
    ```

    - [ ] 10.2.2. **`xp_manager/config.py`**: Add a `plot_mode` property to the `AppConfig` class.

    ```python
    # xp_manager/config.py
    class AppConfig:
        # ... existing properties ...
        @property
        def plot_mode(self) -> str:
            return self.config.get("plot", {}).get("mode", "auto")
    ```

  - [ ] 10.3. **Modify `xp_manager/cli.py` for Plotting Logic**
    - [ ] 10.3.1. Import `configure_matplotlib_for_environment` from `xp_manager/core/utils.py`.
    - [ ] 10.3.2. Add a `-g, --gui` option to the `plot_command`.
    - [ ] 10.3.3. Implement the logic within `plot_command` to decide the plotting method:
        - If `--gui` flag is present, force GUI mode.
        - Else, use `config.plot_mode`.
        - If `plot_mode` is "auto", call `configure_matplotlib_for_environment` to detect headless status.
        - Based on the decision, either call `plot_tui_main` or `display_matplotlib_plot` (a new function to be created).
    - [ ] 10.3.4. Create a new function `display_matplotlib_plot` that calls `generate_and_save_plot` but instead of saving, it calls `plt.show()`.

    ```python
    # xp_manager/cli.py (modifications)
    # ... existing imports ...
    from .core.utils import configure_matplotlib_for_environment # New import
    # ...

    @typer_app.command(name="plot")
    def plot_command(
        ctx: typer.Context,
        experiment_run: Annotated[Optional[str], typer.Argument(help="Experiment/run to plot, e.g. experiment_name/run_name", autocompletion=_complete_runs_only)] = None,
        export: Annotated[Optional[str], typer.Option("--export", "-x", help="Export plot to a file")] = None,
        metrics: Annotated[Optional[str], typer.Option("--metrics", "-m", help="Metrics to plot, comma-separated")] = None,
        debug: Annotated[bool, typer.Option("--debug", help="Exit after loading.")] = False,
        gui: Annotated[bool, typer.Option("--gui", "-g", help="Display plot using Matplotlib GUI instead of TUI.")] = False # New option
    ):
        """
        Plot metrics for experiments/runs.
        """
        config = ctx.obj
        try:
            if not experiment_run:
                experiments = get_experiments(config, list_all_runs_default=True, promoted_mode=config.promoted_mode)
                experiment_names = [exp.name for exp in experiments]
                experiment_run = run_picker(experiment_names, "Select an experiment/run to plot")

            if experiment_run:
                if isinstance(experiment_run, list):
                    experiments_data = get_experiments(config, experiment_run, list_all_runs_default=True, promoted_mode=config.promoted_mode)
                else:
                    experiments_data = get_experiments(config, [experiment_run], list_all_runs_default=True, promoted_mode=config.promoted_mode)
                
                if not metrics:
                    command_defaults = config.get_command_defaults('plot')
                    metrics = command_defaults.get('metrics')

                plot_mode = config.plot_mode
                if gui: # --gui flag overrides config
                    plot_mode = "gui"

                if export:
                    # ... existing export logic ...
                    # Ensure generate_and_save_plot uses dynamic x-axis here
                    command_str = "xp plot " + " ".join(sys.argv[2:])
                    generate_and_save_plot(experiments_data, metrics, export_path, command_str, Path(config.project_base_dir), config.plot_xlabel, config.plot_x_axis_candidates)
                    print(f"Plot exported to {{export_path}}")
                elif plot_mode == "tui":
                    plot_tui_main(experiments_data, metrics=metrics, debug=debug)
                elif plot_mode == "gui":
                    headless = configure_matplotlib_for_environment()
                    if headless:
                        print(Panel("Cannot display Matplotlib GUI: System is headless. Falling back to TUI.", title="Warning", border_style="yellow", expand=False))
                        plot_tui_main(experiments_data, metrics=metrics, debug=debug)
                    else:
                        display_matplotlib_plot(experiments_data, metrics, config.plot_xlabel, config.plot_x_axis_candidates)
                elif plot_mode == "auto":
                    headless = configure_matplotlib_for_environment()
                    if headless:
                        print(Panel("System detected as headless. Using TUI for plotting.", title="Info", border_style="blue", expand=False))
                        plot_tui_main(experiments_data, metrics=metrics, debug=debug)
                    else:
                        print(Panel("GUI detected. Using Matplotlib GUI for plotting.", title="Info", border_style="blue", expand=False))
                        display_matplotlib_plot(experiments_data, metrics, config.plot_xlabel, config.plot_x_axis_candidates)
                else:
                    print(Panel(f"Invalid plot.mode '{{plot_mode}}' in config. Falling back to TUI.", title="Error", border_style="red", expand=False))
                    plot_tui_main(experiments_data, metrics=metrics, debug=debug)

        except XpManagerError as e:
            print(Panel(str(e), title="Error", border_style="red", expand=False))
            raise typer.Exit(code=1)

    def display_matplotlib_plot(experiments: List[Experiment], metrics: Optional[str], plot_xlabel: str, plot_x_axis_candidates: List[str]):
        """
        Generates and displays a plot of metrics for given experiments using Matplotlib.
        """
        # This will call generate_and_save_plot internally, but we need to modify generate_and_save_plot
        # to accept a 'display_only' flag or similar, or refactor it.
        # For now, we'll call a modified version or a new function that handles display.
        # Let's assume generate_and_save_plot is refactored to handle display.
        generate_and_save_plot(experiments, metrics, None, "", Path(config.project_base_dir), plot_xlabel, plot_x_axis_candidates, display_only=True)
    ```

  - [ ] 10.4. **Modify `xp_manager/plots.py` for Dynamic X-axis in Matplotlib Export/Display**
    - [ ] 10.4.1. Update the `generate_and_save_plot` function to accept `plot_xlabel` and `plot_x_axis_candidates` as arguments.
    - [ ] 10.4.2. Implement logic within `generate_and_save_plot` to dynamically determine the X-axis for each run's `metrics.csv` using `plot_xlabel` and `plot_x_axis_candidates`, similar to `PlotScreen.gather_metrics`.
    - [ ] 10.4.3. Add a `display_only: bool = False` argument to `generate_and_save_plot`. If `True`, call `plt.show()` instead of `plt.savefig()`.

    ```python
    # xp_manager/plots.py (modifications)
    # ... existing imports ...
    import pandas as pd
    import os
    import matplotlib.pyplot as plt # Ensure this is imported

    def generate_and_save_plot(
        experiments_data: List,
        metrics: str | None,
        export_path: str | None, # Can be None if display_only is True
        command_str: str,
        project_root: Path,
        plot_xlabel_config: str, # New argument
        plot_x_axis_candidates: List[str], # New argument
        display_only: bool = False # New argument
    ):
        """
        Generates a plot of metrics for given experiments and saves it to a file or displays it.
        """
        # ... existing file_extension logic ...

        # Convert candidates to lowercase for case-insensitive comparison
        plot_x_axis_candidates_lower = [c.lower() for c in plot_x_axis_candidates]
        plot_xlabel_config_lower = plot_xlabel_config.lower()

        plt.figure(figsize=(10, 6))
        
        metrics_to_plot = []
        if metrics:
            metrics_to_plot = [m.strip() for m in metrics.split(',')]
        
        plotted_data = False

        for experiment in experiments_data:
            for run in experiment.runs:
                metrics_file = os.path.join(run.path, "metrics.csv")
                if os.path.exists(metrics_file):
                    df = pd.read_csv(metrics_file)
                    df.columns = df.columns.str.lower() # Convert all columns to lowercase

                    # Determine chosen_x_axis_label for this run
                    chosen_x_axis_label = ""
                    if plot_xlabel_config_lower in df.columns:
                        chosen_x_axis_label = plot_xlabel_config_lower
                    else:
                        for candidate in plot_x_axis_candidates_lower:
                            if candidate in df.columns:
                                chosen_x_axis_label = candidate
                                break
                    
                    if not chosen_x_axis_label:
                        # Fallback to numerical index if no suitable x-axis found
                        df["index"] = df.index
                        chosen_x_axis_label = "index"
                    
                    if chosen_x_axis_label not in df.columns:
                        continue # Skip if chosen x-axis column is not found

                    current_run_metrics = metrics_to_plot
                    if not current_run_metrics:
                        # Infer metrics from the CSV if not provided, excluding x-axis candidates
                        current_run_metrics = [col for col in df.columns if col not in plot_x_axis_candidates_lower and col != chosen_x_axis_label]

                    for metric in current_run_metrics:
                        if metric in df.columns:
                            plt.plot(df[chosen_x_axis_label], df[metric], label=f"{{experiment.name}}/{{run.name}} - {{metric}}")
                            plotted_data = True

        if plotted_data:
            plt.xlabel(plot_xlabel_config.capitalize()) # Use the configured xlabel
            plt.ylabel("Metric Value")
            plt.title("Experiment Metrics")
            plt.legend()
            plt.grid(True)
            if display_only:
                plt.show()
            elif export_path:
                plt.savefig(export_path)
            plt.close()
        else:
            plt.close()
            raise ValueError("No data found to plot for the given experiments and metrics.")
    ```
