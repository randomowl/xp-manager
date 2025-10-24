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

## Documentation

For comprehensive guides on configuration, command usage, TUI features, and more, please refer to our official documentation:

[**View Full Documentation**](docs/index.md)

## Configuration

`xp-manager` is configured via a `.xpconfig.toml` file in your project's root directory. This file allows you to customize paths, default command behaviors, and display settings.

For a detailed guide on all configuration options, please see the [Configuration Guide](docs/configuration.md).

## Global Options

Global options apply to all `xp` commands. The most common is:

- `-p, --promoted`: Operate on experiments in the `promoted_logs_path` (results directory) instead of the default `logs_path`.

For a complete list of global options and their usage, refer to the [CLI Commands Reference](docs/cli_commands.md).

## Interactive Mode

Running `xp` without any subcommands launches an interactive fuzzy-finder for selecting experiments and runs.