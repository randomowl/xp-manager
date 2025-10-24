# CLI Commands Reference

This document provides a detailed reference for all command-line interface (CLI) commands available in `xp-manager`.

## Global Options

These options can be used with any `xp` command.

*   `-p, --promoted`: Operates on experiments located in the `promoted_logs_path` (defined in `.xpconfig.toml`, default `exp/`) instead of the default `logs_path` (default `logs/`).

## Commands

### `xp ls [EXPERIMENTS...] [OPTIONS]`

List experiments and their runs. Supports pattern matching for experiment names and listing specific runs using `exp_name/run_name`.

*   **Arguments**:
    *   `[EXPERIMENTS...]`: Optional. One or more experiment names or `exp_name/run_name` patterns to list. Use `"all"` to list all experiments. If omitted, all experiments are listed.

*   **Options**:
    *   `-c, --collapse`: Collapses the list, showing only experiment names without their runs.
    *   `-s, --show-params <params>`: Shows hyperparameters for each run. Can be `all` to show all hyperparameters, or a comma-separated list of specific parameter names (e.g., `lr,batch_size`).
    *   `--sort-by <metric>`: Sorts runs by a specified metric (e.g., `val_acc`).
    *   `-q, --query <expression>`: Filters runs based on a Python-like hyperparameter expression (e.g., `"optimizer == 'Adam' and lr > 0.001"`).

*   **Examples**:
    ```bash
    xp ls                                  # List all experiments and their runs
    xp ls my_experiment                    # List runs for 'my_experiment'
    xp ls my_experiment/version_0          # List only 'version_0' of 'my_experiment'
    xp ls my_experiment -c                 # List 'my_experiment' collapsed
    xp ls my_experiment -s all             # List 'my_experiment' showing all hyperparameters
    xp ls my_experiment -s lr,batch_size   # List 'my_experiment' showing specific hyperparameters
    xp ls --sort-by val_loss               # List all experiments, sorting runs by 'val_loss'
    xp ls -q "lr < 0.01"                   # List runs where learning rate is less than 0.01
    ```

### `xp del [EXPERIMENTS...] [OPTIONS]`

Trash experiments or specific runs.

*   **Arguments**:
    *   `[EXPERIMENTS...]`: Optional. One or more experiment names or `exp_name/run_name` patterns to delete. Use `"all"` for all experiments. If omitted, an interactive picker will be launched.

*   **Options**:
    *   `-f, --force`: Deletes without asking for confirmation.
    *   `-R, --perm-remove`: Permanently removes files instead of moving them to trash.
    *   `-C, --only-checkpoints`: Deletes only the `checkpoints` directory within the specified runs/experiments.
    *   `-A, --only-artifacts`: Deletes only the `artifacts` directory within the specified runs/experiments.

*   **Examples**:
    ```bash
    xp del my_experiment                   # Delete 'my_experiment' (prompts for confirmation)
    xp del my_experiment/version_0         # Delete 'version_0' of 'my_experiment'
    xp del my_experiment/version_0,version_1 # Delete multiple runs from 'my_experiment'
    xp del all -f                          # Force delete all experiments
    xp del my_experiment -C                # Delete only checkpoints of 'my_experiment'
    xp del my_experiment -A -R             # Permanently delete only artifacts of 'my_experiment'
    ```

### `xp clear`

Deletes plots from the temporary plots directory.

*   **Examples**:
    ```bash
    xp clear                               # Deletes all PDF plots from the temporary directory
    ```

### `xp promote [EXPERIMENTS...] [OPTIONS]`

Copy experiments or runs to the results folder (`promoted_logs_path`).

*   **Arguments**:
    *   `[EXPERIMENTS...]`: Optional. One or more experiment names or `exp_name/run_name` patterns to promote. If omitted, an interactive picker will be launched.

*   **Options**:
    *   `-f, --force`: Promotes without asking for confirmation.
    *   `-C, --with-checkpoints`: Overrides the default and includes the `checkpoints` directory in the promotion.
    *   `-A, --with-artifacts`: Overrides the default and includes the `artifacts` directory in the promotion.

*   **Examples**:
    ```bash
    xp promote my_experiment               # Promote 'my_experiment'
    xp promote my_experiment/version_0     # Promote 'version_0' of 'my_experiment'
    xp promote my_experiment -C            # Promote 'my_experiment' including checkpoints
    ```

### `xp plot [EXPERIMENT_RUN] [OPTIONS]`

Plot metrics for experiments or runs.

*   **Arguments**:
    *   `[EXPERIMENT_RUN]`: Optional. The experiment/run to plot, e.g., `experiment_name/run_name`. If omitted, an interactive picker will be launched.

*   **Options**:
    *   `-x, --export [filepath]`: Export the plot to a file. If `filepath` is omitted, a default path from configuration is used or prompted. Supports `.pdf` and `.py` (generates a Python script to recreate the plot).
    *   `-m, --metrics <metrics>`: Metrics to plot, specified as a comma-separated list (e.g., `train_loss,val_loss`). If not specified, the first available metric will be plotted by default.
    *   `--debug`: Exits the plot TUI after loading (useful for testing).
    *   `-g, --gui`: Display the plot using a Matplotlib GUI window instead of the TUI.

*   **Examples**:
    ```bash
    xp plot my_experiment/version_0        # Plot metrics for a specific run in TUI
    xp plot my_experiment/version_0 -m val_acc,train_loss # Plot specific metrics
    xp plot my_experiment/version_0 -x my_plot.pdf # Export plot to PDF
    xp plot my_experiment/version_0 -x my_plot.py  # Export plot as Python script
    xp plot my_experiment/version_0 -g     # Display plot in Matplotlib GUI
    ```

### `xp folder [EXPERIMENT_RUN] [OPTIONS]`

Opens the folder of an experiment or run.

*   **Arguments**:
    *   `[EXPERIMENT_RUN]`: Optional. The experiment/run to open the folder for, e.g., `experiment_name/run_name`. If omitted, an interactive picker will be launched.

*   **Options**:
    *   `-g, --gui`: Opens the folder in the system's default file explorer. If a `gui_command` is configured, it will be used.

*   **Examples**:
    ```bash
    xp folder my_experiment/version_0      # Print the path to the run folder
    xp folder my_experiment/version_0 -g   # Open the run folder in GUI file explorer
    ```

### `xp artifact ls [EXPERIMENT_RUN]`

List artifacts for a given run.

*   **Arguments**:
    *   `[EXPERIMENT_RUN]`: Optional. The experiment/run to list artifacts from, e.g., `experiment_name/run_name`. If omitted, an interactive picker will be launched.

*   **Examples**:
    ```bash
    xp artifact ls my_experiment/version_0 # List artifacts for a specific run
    ```

### `xp artifact cat [EXPERIMENT_RUN] [FILENAME]`

Display the content of an artifact.

*   **Arguments**:
    *   `[EXPERIMENT_RUN]`: Optional. The experiment/run to cat artifact from, e.g., `experiment_name/run_name`. If omitted, an interactive picker will be launched.
    *   `[FILENAME]`: Optional. The filename of the artifact to display. If omitted, an interactive picker will be launched to select an artifact.

*   **Examples**:
    ```bash
    xp artifact cat my_experiment/version_0 my_artifact.txt # Display content of 'my_artifact.txt'
    ```
