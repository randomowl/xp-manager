# Project Architecture Overview

This document outlines the architectural structure of the XP Manager project, focusing on the separation of concerns and the roles of key components, particularly after recent refactoring efforts.

## Core Principles

The project adheres to a layered architecture, promoting separation of concerns, reusability, and testability. The primary goal is to decouple the user interfaces (CLI and TUI) from the core business logic and data access layers.

## Directory Structure (Relevant Parts)

```
xp_manager/
├── cli.py              # Command Line Interface (CLI) entry points
├── tui.py              # Terminal User Interface (TUI) application
├── config.py           # Application-wide configuration and settings
├── main.py             # Main entry point for the application (orchestrates CLI/TUI)
└── core/
    ├── exceptions.py   # Custom exceptions for the application
    ├── utils.py        # General utility functions (e.g., tree printing)
    ├── data_models.py  # Data structures (dataclasses) for core entities
    ├── datastore.py    # Data access layer for experiments and runs
    └── services.py     # Business logic and application services
```

## Component Breakdown

### 1. User Interface Layer

*   **`cli.py` (Command Line Interface):**
    *   Handles command-line argument parsing using `typer`.
    *   Acts as a thin wrapper, orchestrating calls to the `services.py` and `datastore.py` modules based on user commands (`ls`, `del`, `promote`, `manager`).
    *   Responsible for formatting and displaying output to the console.
    *   **Frontend Aspect:** This is the primary "frontend" for command-line users.

*   **`tui.py` (Terminal User Interface):**
    *   Implements the interactive TUI using the `textual` framework.
    *   Receives pre-processed data (lists of `Experiment` objects) from `cli.py` (via the `manager` command).
    *   Responsible for rendering the interactive tree view and displaying details of selected experiments/runs.
    *   **Frontend Aspect:** This is the primary "frontend" for interactive terminal users.

### 2. Core Application Layer (Backend)

This layer encapsulates the core business logic and data management, independent of any specific user interface.

*   **`core/data_models.py`:**
    *   Defines `dataclasses` (`Experiment`, `Run`) that represent the structured data entities within the application.
    *   These models provide a clear, type-safe contract for data passed between different layers.

*   **`core/datastore.py`:**
    *   **Role:** Acts as the primary data access layer. Its responsibility is to interact with the filesystem (e.g., `logs/` directory) to read raw experiment data (YAML files, CSVs) and transform it into structured `Experiment` and `Run` objects.
    *   **Key Function:** `get_experiments()` is the main entry point for retrieving experiment data, handling filtering, parsing, and populating the data models.
    *   **Backend Aspect:** This is a crucial part of the "backend" as it manages data retrieval.

*   **`core/services.py`:**
    *   **Role:** Contains the core business logic and application-level operations that manipulate experiment data.
    *   **Key Functions:**
        *   `delete_experiments()`: Handles the logic for trashing or permanently removing experiments/runs.
        *   `promote_experiments()`: Manages copying experiments/runs to a "promoted" results directory.
    *   **Dependency:** Relies on `trash-cli` for safe trashing operations. This dependency is now explicitly managed in `setup.py`.
    *   **Backend Aspect:** This module represents the "backend" business logic that performs actions on the data.

*   **`core/utils.py`:**
    *   Contains general-purpose helper functions that don't fit into specific data access or service categories (e.g., `print_tree` for generic tree rendering).

### 3. Configuration

*   **`config.py`:**
    *   Manages application-wide settings, such as directory paths (`logs_dir`, `results_dir`), icon preferences, and project base directory detection.
    *   Ensures consistent configuration across all parts of the application.
    *   Now uses `pathlib.Path` objects for robust path handling.

## Interaction Flow Example (`xp ls`)

1.  User runs `xp ls`.
2.  `cli.py`'s `list_command` is invoked.
3.  `list_command` calls `datastore.get_experiments()` to retrieve a list of `Experiment` objects.
4.  `datastore.get_experiments()` scans the filesystem, reads `meta.yaml`, `hparams.yaml`, etc., and populates `Experiment` and `Run` dataclasses.
5.  `datastore.get_experiments()` returns the list of `Experiment` objects to `cli.py`.
6.  `cli.py` then passes this list to `print_exp_tree()` (a helper within `cli.py` that uses `core/utils.py`'s `print_tree`) to render the output to the console.

## Conclusion

This architecture provides a clear separation between the user-facing interfaces and the underlying logic, making the application more modular, maintainable, and scalable. New features can be added to the `services` or `datastore` layers without impacting the UI, and new UIs could potentially be built on top of the existing core.
