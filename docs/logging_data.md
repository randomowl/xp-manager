# Logging Experiment Data

This guide explains how to integrate `xp-manager`'s logging capabilities into your experiment scripts using the `ExperimentManager` class (located in `xp_manager/logger.py`). This class helps manage experiment metadata and provides basic plotting functionality during or after your runs.

## `ExperimentManager` Overview

The `ExperimentManager` class is designed to:

*   Initialize and update a `meta.yaml` file for each experiment run, tracking its creation time, status (running, finished, failed), and duration.
*   Facilitate the generation of plots from `metrics.csv` files.

## How to Use `ExperimentManager`

To effectively use `ExperimentManager`, you typically follow these steps within your experiment script:

1.  **Import `ExperimentManager`**:
    ```python
    from xp_manager.logger import ExperimentManager
    ```

2.  **Initialize `ExperimentManager`**:
    Instantiate the class at the beginning of your experiment run. You need to provide the `log_dir` for the current run.

    ```python
    # Assuming 'run_log_dir' is the path to the directory for the current experiment run
    # e.g., 'logs/my_experiment/version_0'
    experiment_logger = ExperimentManager(log_dir=run_log_dir, dev_mode=False)
    ```

    *   `log_dir` (str): The absolute path to the directory where the current run's metadata and metrics are stored.
    *   `dev_mode` (bool, optional): If `True`, the `ExperimentManager` will skip all operations (e.g., not create `meta.yaml`). This is useful for development or when you don't want to log. Defaults to `False`.

    Upon initialization (if `dev_mode` is `False`):
    *   A `meta.yaml` file will be created in `log_dir` with `created` timestamp and `status: running`.

3.  **Log Metrics (External)**:
    The `ExperimentManager` *reads* metrics from a `metrics.csv` file and hyperparameters from `hparams.yaml`. It does **not** write these files itself. Your experiment framework (e.g., PyTorch Lightning's `CSVLogger`, ML frameworks) should be configured to output `metrics.csv` and `hparams.yaml` to the `log_dir` provided to `ExperimentManager`.

    Ensure your `metrics.csv` contains columns like `epoch`, `step`, and your desired metrics (e.g., `train_loss`, `val_acc`).

4.  **Update Status on Completion/Failure**:
    Call `update_meta_file_finished()` when your experiment successfully completes or fails. This will update the `meta.yaml` file.

    ```python
    try:
        # Your experiment training/evaluation code here
        ...

    finally:
        # Ensure meta.yaml is updated even if an error occurs
        experiment_logger.update_meta_file_finished()
    ```

    This method will:
    *   Set `status: finished` in `meta.yaml`.
    *   Record `finished_time`.
    *   Calculate and record the `duration` of the run.

5.  **Generate Plots (Optional)**:
    The `plot()` method can be called to generate basic plots of metrics (e.g., loss and accuracy) from the `metrics.csv` file. These plots are saved as images.

    ```python
    # After your experiment, or periodically during long runs
    experiment_logger.plot()
    ```

    *Note: The `plot()` method relies on external helper functions (`load_metrics_lightning`, `plot_at_runtime`, `savefig`) which are expected to be available in your experiment's environment.* 

## Example Integration

Here's a simplified example of how you might integrate `ExperimentManager` into a Python script:

```python
import os
import time
import pandas as pd
from xp_manager.logger import ExperimentManager

def run_experiment(exp_name, run_name, hparams):
    # Define the log directory for this run
    log_base_dir = "./logs"
    run_log_dir = os.path.join(log_base_dir, exp_name, run_name)
    os.makedirs(run_log_dir, exist_ok=True)

    # Initialize ExperimentManager
    experiment_logger = ExperimentManager(log_dir=run_log_dir)

    # Simulate writing hyperparameters (your framework would do this)
    with open(os.path.join(run_log_dir, "hparams.yaml"), "w") as f:
        import yaml
        yaml.dump(hparams, f)

    # Simulate experiment training and metric logging
    metrics_data = []
    for epoch in range(5):
        train_loss = 1.0 - (epoch * 0.1)
        val_acc = 0.7 + (epoch * 0.05)
        metrics_data.append({"epoch": epoch, "train_loss": train_loss, "val_acc": val_acc})
        time.sleep(1) # Simulate work

    # Save metrics to CSV (your framework would do this)
    df_metrics = pd.DataFrame(metrics_data)
    df_metrics.to_csv(os.path.join(run_log_dir, "metrics.csv"), index=False)

    print(f"Experiment {exp_name}/{run_name} finished.")

    # Generate plots (optional)
    # experiment_logger.plot() # Uncomment if you have the necessary plotting dependencies

    # Update meta file to mark as finished
    experiment_logger.update_meta_file_finished()

if __name__ == "__main__":
    experiment_hyperparams = {"lr": 0.001, "batch_size": 32, "optimizer": "Adam"}
    run_experiment("my_first_experiment", "version_0", experiment_hyperparams)
    run_experiment("my_first_experiment", "version_1", {"lr": 0.0005, "batch_size": 64, "optimizer": "SGD"})
```
