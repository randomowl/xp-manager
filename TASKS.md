## [x] 1. Refactor and Modularize `xp_manager/main.py`
This task involves breaking down the monolithic `xp_manager/main.py` file into smaller, more manageable, and logically separated modules to improve maintainability, readability, and testability.

  - [x] 1.1. **Create `xp_manager/cli.py`**:
    - Move all Typer command definitions (`@app.command`, `@app.callback`) from `main.py` to this new file.
    - Ensure `typer.Typer()` app initialization is handled here.
    - Update `main.py` to import and run the Typer app from `cli.py`.

  - [ ] 1.2. **Create `xp_manager/core/` directory**:
    - Establish a new directory `xp_manager/core/` to house the core business logic of the application.

  - [x] 1.3. **Create `xp_manager/core/utils.py`**:
    - Move general utility functions that are not directly tied to CLI commands or TUI components into this file.
    - Examples include `y_or_n`, `du`, `match_pattern`, `parse_version_numbers`, `print_tree`, `print_subtree`, `load_yaml_file`, `update_meta_file`, `file_touched_recently_p`, `process_meta_data`, `parse_details`, `parse_created_time`, `parse_status_icon`, `parse_checkpoint_icon`.

  - [x] 1.4. **Create `xp_manager/config.py`**:
    - Move all configuration loading and management logic to this file.
    - This includes `load_config`, `prompt_dir_creation_if_not_exist`, `find_git_base_path`, and the initialization of global configuration variables (which will be refactored in Task 2).
    - This file should be responsible for providing a centralized configuration object.

  - [x] 1.5. **Create `xp_manager/tui.py`**:
    - Move all Textual TUI-related code (`TUIApp` class, `tui_main` function, `CSS_PATH`) to this file.
    - Ensure `main.py` or `cli.py` can import and launch the TUI from here.

  - [x] 1.6. **Update `xp_manager/main.py`**:
    - Refactor `main.py` to primarily serve as the entry point, importing and orchestrating the new modules.
    - It should be significantly smaller and cleaner after the refactoring.

## [x] 2. Implement Centralized State and Configuration Management
This task focuses on replacing scattered global variables with a centralized configuration or context object, improving predictability and testability.

  - [x] 2.1. **Define a `Config` or `Context` class**:
    - Create a class (e.g., `AppConfig` or `AppContext`) in `xp_manager/config.py` to encapsulate all application-wide settings, paths, and potentially cached data (like `list_all_experiments`).
    - Attributes should include `logs_dir`, `exp_dir`, `tmp_dir`, `results_dir`, `use_icons`, etc.

  - [x] 2.2. **Initialize the `Config` object at application startup**:
    - In the main entry point (likely `xp_manager/main.py` or `xp_manager/cli.py`), create a single instance of the `Config` class after loading the TOML configuration.

  - [x] 2.3. **Refactor functions to accept the `Config` object**:
    - Modify all functions that currently rely on global variables (`LOGS_DIR`, `USE_ICONS_P`, `list_all_experiments`, etc.) to accept the `Config` object as an explicit argument.
    - Access configuration values and paths through this object (e.g., `config.logs_dir` instead of `LOGS_DIR`).

  - [x] 2.4. **Remove global variable declarations**:
    - Eliminate all `global` statements and direct global variable assignments from the codebase once they are replaced by the `Config` object.

## [x] 3. Refactor Error Handling to Use Custom Exceptions
This task aims to replace the rigid `shell_error` function with a more robust and testable exception-based error handling mechanism.

  - [x] 3.1. **Define custom exception classes**:
    - Create specific exception classes for different error scenarios (e.g., in `xp_manager/core/exceptions.py` if a new file is created for them, or `xp_manager/core/utils.py`).
    - Examples: `ExperimentNotFoundError`, `RunNotFoundError`, `InvalidInputError`, `ConfigError`.

  - [x] 3.2. **Modify functions to raise custom exceptions**:
    - Update functions that currently call `shell_error` (e.g., `parse_experiments_runs`, `find_git_base_path`, `clear_command`, `prompt_dir_creation_if_not_exist`) to `raise` the appropriate custom exception instead.
    - Ensure meaningful error messages are passed to the exceptions.

  - [x] 3.3. **Implement `try...except` blocks in command functions**:
    - In `xp_manager/cli.py`, wrap the logic within each Typer command function (`list_command`, `del_command`, `promote_command`, `clear_command`) with `try...except` blocks.
    - Catch the custom exceptions and use `rich.panel.Panel` to display user-friendly error messages, similar to the current `shell_error` output, but without exiting immediately from within the utility functions.

  - [x] 3.4. **Remove or deprecate the `shell_error` function**:
    - Once all calls to `shell_error` have been replaced by exception raising and handling, remove the `shell_error` function or mark it for deprecation.

## [x] 4. Decompose and Simplify `parse_experiments_runs`
This task focuses on breaking down the complex `parse_experiments_runs` function into smaller, single-responsibility functions to improve clarity, maintainability, and testability.

  - [x] 4.1. **Create `parse_experiment_input(input_list: List[str]) -> List[Dict[str, Any]]`**:
    - This function will take the raw list of experiment/run strings (e.g., `["exp1/1,2", "exp2"]`).
    - It will handle the initial splitting by `/` and parsing of version numbers/ranges (using `parse_version_numbers`).
    - It will also handle the regex pattern matching for experiment names (using `match_pattern`).
    - It should return a structured list of dictionaries, e.g., `[{'exp_name': 'exp_actual_name', 'runs': ['version_1', 'version_2']}, ...]`.

  - [x] 4.2. **Create `resolve_experiment_tree(parsed_input: List[Dict[str, Any]], list_all_runs_default: bool) -> List[Dict[str, Any]]`**:
    - This function will take the structured output from `parse_experiment_input`.
    - It will validate if the experiment and run paths actually exist on the filesystem.
    - It will handle the `list_all_runs_default` logic to populate runs if not specified.
    - It should return the `tree` structure as currently returned by `parse_experiments_runs`.
    - This function should raise appropriate custom exceptions (e.g., `ExperimentNotFoundError`, `RunNotFoundError`) if paths do not exist.

  - [x] 4.3. **Create `generate_experiment_paths(resolved_tree: List[Dict[str, Any]], only_ckpt: bool) -> List[str]`**:
    - This function will take the `tree` structure from `resolve_experiment_tree`.
    - It will generate the absolute file paths for deletion or promotion based on the `only_ckpt` flag.
    - It should return the `paths` list as currently returned by `parse_experiments_runs`.
    - This function should raise an exception if `only_ckpt` is true but no checkpoints are found.

  - [x] 4.4. **Update `ls`, `del`, `promote` commands**:
    - Modify `list_command`, `del_command`, and `promote_command` to use these new, smaller functions in sequence instead of directly calling the monolithic `parse_experiments_runs`.
    - This will make the command logic clearer and easier to follow.

## [x] 5. Implement TUI debug mode
  - [x] 5.1. Add `--debug` flag to `manager` command to exit after loading.

## [x] 6. Refactor TUI to use a Tree widget
  - [x] 6.1. Modify `cli.py` to pass structured experiment data to the TUI.
  - [x] 6.2. Modify `tui.py` to use a `Tree` widget to display experiments and runs.

## [x] 7. Implement pagination for the plots container
  - [x] 7.1 **`xp_manager/containers.py` - `PlotsContainer` Modifications:**
    - [x] 7.1.1 **State Management:** Add a `current_page = reactive(0)` to the `PlotsContainer` to track the active page. Add `_plots: List[ExperimentPlot] = []` to hold all plot widgets.
    - [x] 7.1.2 **Data Loading:** Create a new method, `set_data(self, all_runs_data, metrics)`. This method will be responsible for creating all the `ExperimentPlot` instances and storing them in `self._plots`.
    - [x] 7.1.3 **Pagination Logic:**
        - Implement `render_page(self)` to clear the container and then mount only the two plots for the `current_page`.
        - Implement `next_page(self)` and `previous_page(self)` methods to increment or decrement `current_page` and then call `render_page()`. Add boundary checks to prevent going out of bounds.
        - Add a property `@property def num_pages(self)` to calculate the total number of pages.
    - [x] 7.1.4 **UI Feedback:** The `border_title` will be updated within `render_page` to display `f"Plots (P {self.current_page + 1}/{self.num_pages})"`.

  - [x] 7.2 **`xp_manager/tui.py` - `TUIApp` Modifications:**
    - [x] 7.2.1 **Key Bindings:** Add `Binding("left", "previous_page", "Prev Page", show=False)` and `Binding("right", "next_page", "Next Page", show=False)` to the `BINDINGS` list in the `TUIApp` class.
    - [x] 7.2.2 **Action Implementation:** Add `action_previous_page(self)` and `action_next_page(self)` methods to the `TUIApp` class to act as global handlers.
    - [x] 7.2.3 **Integration:** In the `on_tree_node_highlighted` method, instead of creating and mounting plots directly, gather all metrics and run data, then call `self.query_one(PlotsContainer).set_data(all_runs_data, all_metrics)` and `self.query_one(PlotsContainer).render_page()` to display the initial page.

  - [x] 7.3 **`xp_manager/plots.py` - `ExperimentPlot` Adjustments:**
    - [x] 7.3.1 **Data Handling:** Ensure the `set_data` method in `ExperimentPlot` correctly handles being called multiple times by the `PlotsContainer`'s `render_page` method for each plot on the current page.

## [x] 8. Implement Project-Specific Configuration System
This task will migrate the current global configuration system to a project-specific one, using a `.xpconfig.toml` file in the project root.

  - [x] 8.1. **Rename `default_config.toml`**:
    - Rename `xp_manager/default_config.toml` to `xp_manager/default_xpconfig.toml`.

  - [x] 8.2. **Overhaul `xp_manager/config.py`**:
    - Remove the logic for the global `~/.config/xp_manager/config.toml`.
    - **New `load_config` Method**:
        - Load defaults from `xp_manager/default_xpconfig.toml`.
        - Find project root using `find_git_base_path()`.
        - Look for `.xpconfig.toml` in the project root.
        - If found, merge its settings over the defaults.
        - Return the final merged configuration.
    - **Update `initialize_config` Method**:
        - Use the new `load_config` to get the merged configuration.
        - Use the merged config to define paths (`self.logs_dir`, etc.).
    - **Remove Obsolete Code**: Delete the old code that copies the config file to the user's home directory.

  - [x] 8.3. **Update `TASKS.md`**:
    - Mark this task as complete once all sub-tasks are done.

## [x] 9. Create `.xpconfig.toml` if it does not exist
This task is to automatically create the `.xpconfig.toml` file in the project root if it doesn't exist, by copying the default configuration file.

  - [x] 9.1. **Modify `xp_manager/config.py`**:
    - In the `load_config` method, check if `.xpconfig.toml` exists in the project root.
    - If it does not exist, copy `xp_manager/default_xpconfig.toml` to the project root as `.xpconfig.toml`.
  - [x] 9.2. **Update `TASKS.md`**:
    - Mark this task as complete once all sub-tasks are done.