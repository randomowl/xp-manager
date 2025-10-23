# Debugging Textual Applications

This document outlines key strategies for debugging Textual applications, especially when working within a CLI agent environment.

## 1. Textual Console for Live Debugging

The most effective way to debug a running Textual application is by using the `textual console` in conjunction with `textual run --dev app.py`.

**Steps:**

1.  **Open a separate terminal:** Run `textual console`. This will open a dedicated console window that captures logs and debug output from your Textual application.
2.  **Run your Textual application in development mode:** In your main terminal, execute `textual run --dev your_app_module.main`. Replace `your_app_module.main` with the actual entry point of your Textual application.
    *   The `--dev` flag enables development mode, which often includes features like live reloading and enhanced logging.

**Output:**

*   Any `print()` statements or `self.log()` calls within your Textual application will be displayed in the `textual console` window. This allows for real-time inspection of variables, execution flow, and component states without interfering with the TUI itself.

## 2. Direct `sys.__stdout__` for Quick Debugging

If you need a quick way to print debug information directly to the terminal where the Textual application was launched, you can use `sys.__stdout__`. This is useful when the `textual console` setup is not immediately feasible or for very localized debugging.

**Steps:**

1.  **Import `sys`:** Add `import sys` at the top of your Python file.
2.  **Use `print` with `sys.__stdout__`:**
    ```python
    import sys
    print("--- DEBUG: Your debug message here ---", file=sys.__stdout__)
    ```
    This will bypass Textual's internal output redirection and print directly to the standard output of the terminal.

## 3. Using the `--debug` Flag for TUI Self-Termination

When debugging TUI applications in an automated environment (like a CLI agent), it's crucial to prevent the TUI from running indefinitely, as this can block further execution.

**Strategy:**

*   If your Textual application supports a `--debug` flag (as `xp manager --debug` does), use it. This flag should be implemented to cause the TUI to self-terminate shortly after loading, allowing the debugging process to complete and return control to the calling environment.
*   **Example Implementation (in your `App` class):**
    ```python
    class MyApp(App):
        debug: var[bool] = var(False)

        def __init__(self, debug: bool = False, *args, **kwargs) -> None:
            super().__init__(*args, **kwargs)
            self.debug = debug

        def on_mount(self) -> None:
            # ... your app setup ...
            if self.debug:
                self.exit() # Self-terminate if in debug mode
    ```

## 4. Verifying Data Integrity for Plotting/Display Issues

When dealing with plotting or data display issues, always verify the data at each stage of processing.

**Steps:**

1.  **Inspect Raw Data:** If data is loaded from files (e.g., CSVs), read the raw file content to ensure it's as expected. Look for `NaN` values, incorrect delimiters, or unexpected formatting.
2.  **Check Processed Data:** Add debug prints to inspect the data *after* it has been processed (e.g., after parsing, filtering, or transformations). For example, if you're passing data to a plotting library, print the exact `x_axis` and `y_axis` lists just before the plotting function is called.
3.  **Trace Data Flow:** Follow the data's journey through different functions and components. Use debug prints to confirm that the data's structure and content remain consistent and correct at each hand-off point.

## 5. External Library Interaction Issues

If an issue persists and seems to originate from an external library (e.g., a plotting library like `plotext` used via `textual_plotext`), and direct debugging of that library is not possible:

*   **Isolate the Problem:** Try to narrow down the exact point of failure within the external library's API.
*   **Simplify Inputs:** Experiment with the simplest possible inputs to the problematic function to see if the error still occurs.
*   **Consult Documentation/Community:** Look for known issues, version incompatibilities, or specific usage patterns in the library's documentation or community forums.
*   **Workarounds:** If a direct fix isn't possible, explore workarounds. This might involve pre-processing data differently or adjusting how arguments are passed, even if it seems redundant, to satisfy the library's internal expectations.
*   **Report Bugs:** If a bug is identified in an external library, consider reporting it to the maintainers.

By following these guidelines, debugging Textual applications, especially in complex scenarios involving external libraries, becomes more systematic and efficient.
