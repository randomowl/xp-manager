# Installation Guide

This guide will walk you through the steps to install `xp-manager` on your system.

## Prerequisites

*   Python 3.8 or higher
*   `git` command-line tool

## Steps

1.  **Clone the repository**:

    Open your terminal and clone the `xp-manager` repository from GitHub:

    ```bash
    git clone https://github.com/your-username/xp-manager.git
    cd xp-manager
    ```

2.  **Install the package**:

    Navigate into the cloned directory and install the package using `pip`. It is recommended to use a virtual environment.

    ```bash
    pip install .
    ```

3.  **(Optional) Install shell completion**:

    To enable tab completion for `xp-manager` commands in your shell, run the following command:

    ```bash
    xp --install-completion
    ```

    Follow the on-screen instructions for your specific shell (e.g., Bash, Zsh, Fish).
