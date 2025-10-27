# XP Experiment Manager (xpm)

`xp-manager` is a CLI-first tool for managing machine learning experiments. It provides facilities to list, delete, and promote experiments and their runs, monitor metrics through plots, and much more.

## Core Philosophy

- **CLI-First:** The primary interface is the command line, ensuring the tool is fast, scriptable, and integrates well with other shell commands.
- **Interactive Where It Matters:** For complex selections or browsing, the tool uses interactive fuzzy-finder interfaces.
- **Single-Purpose TUI Viewers:** Full-screen TUIs are used only for tasks that are impractical in a standard terminal, such as displaying plots.
- **Scriptable and Composable:** All commands are designed to work with standard Unix pipes.
- **Project-Centric Configuration:** Configuration is managed by a `.xpconfig.toml` file located in the project's root directory.

## Installation

This guide will walk you through the steps to install `xp-manager` on your system.

### Prerequisites

*   Python 3.8 or higher
*   `git` command-line tool

### Steps

1.  **Clone the repository**:

    Open your terminal and clone the `xp-manager` repository from GitHub:

    ```bash
    git clone https://github.com/your-username/xp-manager.git
    cd xp-manager
    ```

2.  **Install the package**:

    You have two primary options for installing `xp-manager`:

    #### Option 1: Using `uv` (Recommended)

    If you have `uv` installed, you can install `xp-manager` in editable mode:

    ```bash
    uv tool install .
    ```

    #### Option 2: Using `pip` (Standard)

    Alternatively, you can install `xp-manager` directly from the Git repository using `pip`:

    ```bash
    pip install -e .
    ```

3.  **(Optional) Install shell completion**:

    To enable tab completion for `xp-manager` commands in your shell, run the following command:

    ```bash
    xp --install-completion
    ```

    Follow the on-screen instructions for your specific shell (e.g., Bash, Zsh, Fish).


## Documentation

For comprehensive guides on configuration, command usage, TUI features, and more, please refer to our official documentation:

[**View Full Documentation**](docs/index.md)

## Configuration

`xp-manager` is configured via a `.xpconfig.toml` file in your project's root directory. This file allows you to customize paths, default command behaviors, and display settings.

For a detailed guide on all configuration options, please see the [Configuration Guide](docs/configuration.md).

## Global Options

Global options apply to all `xp` commands. The application-specific global option is:

- `-p, --promoted`: Operate on experiments in the `promoted_logs_path` (results directory) instead of the default `logs_path`.

For a complete list of global options (including standard Typer options) and their usage, refer to the [CLI Commands Reference](docs/cli_commands.md).
