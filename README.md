# XP Experiment Manager (xpm)

`xp-manager` is a CLI-first tool for managing machine learning experiments. It provides facilities to list, delete, and promote experiments and their runs, monitor metrics through plots, and much more.

## Core Philosophy

- **CLI-First:** The primary interface is the command line, ensuring the tool is fast, scriptable, and integrates well with other shell commands.
- **Interactive Where It Matters:** For complex selections or browsing, the tool uses interactive fuzzy-finder interfaces.
- **Single-Purpose TUI Viewers:** Full-screen TUIs are used only for tasks that are impractical in a standard terminal, such as displaying plots.
- **Scriptable and Composable:** All commands are designed to work with standard Unix pipes.
- **Project-Centric Configuration:** Configuration is managed by a `.xpconfig.toml` file located in the project's root directory.

## Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/your-username/xp-manager.git
    cd xp-manager
    ```

2.  Install the package:
    ```bash
    pip install .
    ```

3.  (Optional) Install shell completion:
    ```bash
    xp --install-completion
    ```

## Configuration

Configuration is managed by a `.xpconfig.toml` file in your project's root directory. Here are the available keys:

- `use_icons` (boolean): If `true`, the CLI will use Nerd Font icons. Default: `true`.
- `logs_path` (string): The path where experiment logs are stored. Default: `"logs"`.
- `promoted_logs_path` (string): The path where promoted experiments are copied. Default: `"exp"`.

You can also set command-specific defaults:

```toml
# Always force deletion for the `del` command
[del]
force = true

# Default parameters to show for the `ls` command
[ls]
show_params = "batch_size,learning_rate"

# Default metrics to plot for the `plot` command
[plot]
metrics = "train_loss,val_loss"
```

## Global Options

- `-p, --promoted`: Operate on the `promoted_logs_path` instead of `logs_path`.

## Interactive Mode

Running `xp` without any subcommands launches the main interactive mode, which provides a fuzzy-finder for all experiments and runs.

### Key Bindings

- `ctrl-l`: List details of the selected item (`xp ls`).
- `ctrl-g`: Plot metrics for the selected item (`xp plot`).
- `ctrl-d`: Delete the selected item (`xp del`).
- `ctrl-p`: Promote the selected item (`xp promote`).

## Command Reference

### `xp ls [experiments...] [options]`

List experiments and their runs.

- `-c, --collapse`: Show only experiment names.
- `-s, --show-params <params>`: Display specified hyperparameters.
- `--sort-by <metric>`: Sort runs by a metric.
- `--query <expression>`: Filter runs based on a hyperparameter expression.

### `xp folder [experiment/run] [options]`

Get the folder path of an experiment/run.

- `--gui`: Open the directory in the system's file explorer.

### `xp plot [experiment/run] [options]`

Generate, export, or visualize plots of run metrics.

- `-g, --gui`: Display the plot in a Matplotlib GUI window instead of the terminal TUI.
- `-x, --export [filepath]`: Export the plot to a file.
- `-m, --metrics <metrics>`: Comma-separated list of metrics to plot. If not specified, the first available metric will be plotted by default.

### `xp artifact`

Manage experiment artifacts.

- `xp artifact ls [experiment/run]`: List artifacts for a run.
- `xp artifact cat [experiment/run] [filename]`: Display the content of an artifact.

### `xp del [experiments...] [options]`

Delete experiments or specific runs.

- `-f, --force`: Delete without confirmation.
- `-R, --perm-remove`: Permanently delete files.
- `-C, --only-checkpoints`: Delete only the `checkpoints` directory.
- `-A, --only-artifacts`: Delete only the `artifacts` directory.

### `xp promote [experiments...] [options]`

Promote experiments/runs to the `promoted_logs_path`.

- `-f, --force`: Promote without confirmation.
- `-C, --with-checkpoints`: Include the `checkpoints` directory.
- `-A, --with-artifacts`: Include the `artifacts` directory.