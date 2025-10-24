# Configuration Guide

`xp-manager` is highly configurable through a `.xpconfig.toml` file located in your project's root directory. If this file doesn't exist, `xp-manager` will create a default one for you.

## Configuration Sections

The `.xpconfig.toml` file is structured into global settings and command-specific defaults.

### Global Settings

These settings apply across the entire `xp-manager` application.

*   `logs_path` (string, default: `"logs"`):
    The relative path from your project's root directory where experiment logs (unpromoted experiments) are stored.

*   `promoted_logs_path` (string, default: `"exp"`):
    The relative path from your project's root directory where promoted experiments (results) are copied.

### Command-Specific Defaults

You can define default options for specific `xp-manager` commands. These are defined under sections named after the command (e.g., `[ls]`, `[plot]`).

#### `[ls]` Command Configuration

*   `run_format` (string, default: `"{status} {duration} {checkpoints}{checkpoints_count} {artifacts}{artifacts_count} {created}"`):
    Defines the format string for displaying run details in the `xp ls` command. Available placeholders include `{status}`, `{duration}`, `{checkpoints}`, `{checkpoints_count}`, `{artifacts}`, `{artifacts_count}`, `{created}`, `{hyperparam}`, and `{metric}`.

*   `[ls.hyperparam]`:
    *   `name` (string, default: `"lr"`):
        The name of a hyperparameter to display directly in the run format line.
    *   `color` (string, default: `"magenta"`):
        The color for the displayed hyperparameter.

*   `[ls.experiment_name]`:
    *   `color` (string, default: `"blue"`):
        The color for experiment names.

*   `[ls.metric]`:
    *   `name` (string, default: `"val_acc"`):
        The name of the metric to display in the run format line.
    *   `mode` (string, default: `"best"`):
        Determines how the metric value is chosen if multiple exist. Options: `"best"` (currently uses max) or `"last"`.
    *   `color` (string, default: `"yellow"`):
        The color for the displayed metric.

#### `[del]` Command Configuration

Currently, no specific configurable defaults beyond command-line flags.

#### `[promote]` Command Configuration

*   `promote_artifacts_default` (boolean, default: `false`):
    If `true`, artifacts will be included by default when promoting experiments, unless explicitly overridden by the `--with-artifacts` flag.

#### `[plot]` Command Configuration

*   `xlabel` (string, default: `"epoch"`):
    The default label for the X-axis in plots. Must be one of the `x_axis_candidates`.

*   `x_axis_candidates` (list of strings, default: `["step", "epoch", "iter", "iteration"]`):
    A list of column names considered as potential X-axis sources. These are checked case-insensitively and will not be plotted as Y-axis metrics.

*   `keymap` (string, default: `"emacs"`):
    Keymap for navigation in the plot TUI. Options: `"emacs"` (n/p for next/previous) or `"vim"` (h/l for next/previous).

*   `arrow_navigation` (boolean, default: `true`):
    If `true`, arrow keys (left/right) will also navigate next/previous metric in the plot TUI.

*   `metrics` (string, optional):
    A comma-separated string of default metrics to plot (e.g., `"train_loss,val_loss"`).

*   `export` (string, optional):
    A default file path to export plots to when the `--export` flag is used without a value.

#### `[folder]` Command Configuration

*   `gui` (boolean, default: `false`):
    If `true`, the `xp folder` command will open the directory in the system's file explorer by default.

*   `gui_command` (string, optional):
    A custom command to use for opening directories in a GUI file explorer (e.g., `"nautilus %s"`, `"explorer %s"`). The `%s` will be replaced by the directory path.

## Example `.xpconfig.toml`

```toml
logs_path = "my_experiments"
promoted_logs_path = "results"

[ls]
run_format = "{status} {hyperparam} {metric} {duration}"

[ls.hyperparam]
name = "batch_size"
color = "green"

[plot]
xlabel = "step"
metrics = "loss,accuracy"
keymap = "vim"

[folder]
gui = true
gui_command = "xdg-open %s"
```
