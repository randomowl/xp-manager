import os
import shutil
import yaml
import time
import re
import subprocess
from rich import print
from pathlib import Path
from typing import List, Dict, Any, Optional

from xp_manager.core.exceptions import (
    ExperimentNotFoundError,
    RunNotFoundError,
    InvalidInputError,
)
from xp_manager.core.data_models import Experiment, Run
from xp_manager.config import AppConfig

# --- Helper functions (moved from utils.py or adapted) ---

def _parse_version_numbers(runs_input: str) -> List[str]:
    """
    For the runs, parses a string of version numbers and ranges from runs, which can include:
    - Single numbers (e.g., '5')
    - Comma-separated values (e.g., '1,2,3')
    - Ranges indicated by dashes (e.g., '0-3' expands to 0, 1, 2, 3).

    Args:
        runs_input (str): A string containing the version numbers.

    Returns:
        list: A list of strings representing the parsed version numbers.
    """
    runs = []
    segments = runs_input.split(',')
    for segment in segments:
        if '-' in segment:
            start, end = map(int, segment.split('-'))
            runs.extend(map(str, range(start, end + 1)))  # Include end in range
        else:
            runs.append(segment.strip())  # Convert single number to int
    return runs

def _du(path: Path) -> str:
    """disk usage in human readable format (e.g. '2,1GB')"""
    return subprocess.check_output(['du','-sh', str(path)]).split()[0].decode('utf-8')

def _match_pattern(pattern: str, data: List[str]) -> List[str]:
    """ Finds a regex pattern in a list "data"

    [Args]
    pattern (str): pattern with a regex
    data (list): List of strings in which to search.
    """
    pattern = pattern.replace('*', '.*').replace('?', '.')
    regex = re.compile(pattern)
    return [item for item in data if regex.fullmatch(item)]

def _load_yaml_file(path: Path) -> Dict[str, Any]:
    """ Load yaml file and return dictionary
    """
    if not path.exists():
        return {}
    with open(path, 'r') as f:
        info = yaml.safe_load(f)
        return info if info is not None else {}

def _update_meta_file(meta_file_path: Path, info: Dict[str, Any]):
    """ Updates meta file with new info
    """
    with open(meta_file_path, 'w') as f:
        yaml.dump(info, f)

def _file_touched_recently_p(file_path: Path, threshold_seconds: int = 60) -> bool:
    """
    Check the status of a file, i.e., if it has modified recently.
    Assumes the file exists, so check for existence beforehand.

    Args:
    - file_path (Path): Path to the file.
    - threshold_seconds (int): Threshold in seconds to consider as recently modified.

    Returns:
    - bool: 'running' if the file has been modified recently,
                   'failed' if the file exists but is not active,
    """
    if not file_path.exists():
        return False
    modification_time = file_path.stat().st_mtime
    current_time = time.time()
    time_difference = current_time - modification_time
    return time_difference <= threshold_seconds

def _process_meta_data(meta_file_path: Path, metrics_file_path: Path) -> Dict[str, Any]:
    """ Obtains the meta data for a run, as well as confirming the status

    Load the meta.yaml and checks the status.
    If the status is 'running', it may be failed, because there is no mechanism to change status upon failure.
    So this function confirms the actual status by checking if the metrics.csv are being updated recently.
    If not, but the status is 'running', we assume that the experiment must have failed and set
    the status to 'failed' in the meta.yaml.

    [Args]
    meta_file_path, metrics_file_path (Path): paths to meta.yaml and metrics.csv

    [Returns]:
        info (dict): meta data
    """
    info = _load_yaml_file(meta_file_path)
    if info.get("status") == 'running':
        if not metrics_file_path.exists() or not _file_touched_recently_p(metrics_file_path):
            info['status'] = 'failed'
            _update_meta_file(meta_file_path, info)
    return info

def _parse_status_icon(config: AppConfig, status: str) -> str:
    """ Replace status words by nerd icons
    """
    if config.use_icons_p:
        match status:
            case 'finished':
                check_icon = chr(int('f14a', 16))
                status = f"[green]{check_icon}[/green]"
            case 'failed':
                X_icon = chr(int('f467', 16))
                status = f"[red]{X_icon}[/red]"
            case 'running':
                clock_icon = chr(int('f0954', 16))
                status = clock_icon
            case 'unknown':
                question_icon = chr(int('f059', 16)) # Font Awesome question circle icon
                status = f"[yellow]{question_icon}[/yellow]"
            case _:
                raise InvalidInputError('parse_status_icon: invalid status value.')
    return status

def _parse_checkpoint_info(config: AppConfig, path: Path) -> str:
    """ Confirms if checkpoints exist in path, parse icon, and size

    [Args]
    path (Path): path to checkpoints folder

    [Returns]
    ckpt_status (str): if checkpoints exist, it is 'ckpt' or a nerd icon showing ckpt
        else returns empty string

    """
    if path.exists() and any(file.suffix == '.ckpt' for file in path.iterdir()):
        folder_size = _du(path)
        ckpt_icon = 'ckpt'
        if config.use_icons_p:
            ckpt_icon = chr(int('f023b', 16))

        return f"[bright_blue]{ckpt_icon} {folder_size}[/bright_blue]"
    else:
        return ""

def _parse_artifacts_info(config: AppConfig, path: Path) -> str:
    """ Confirms if artifacts exist in path, parse icon, and size

    [Args]
    path (Path): path to artifacts folder

    [Returns]
    artifact_status (str): if artifacts exist, it is 'arts' or a nerd icon showing arts
        else returns empty string

    """
    if path.exists() and any(path.iterdir()):
        folder_size = _du(path)
        arts_icon = 'arts'
        if config.use_icons_p:
            arts_icon = chr(int('f013', 16))

        return f"[yellow]{arts_icon} {folder_size}[/yellow]"
    else:
        return ""


def _parse_created_time(config: AppConfig, created: str) -> str:
    """ Shows a calendar icon and created time
    """
    if config.use_icons_p:
        calendar_icon = chr(int('f073', 16))
        return calendar_icon + " " + created
    return created

def _parse_run_details_string(config: AppConfig, run_obj: Run) -> str:
    """
    Prepare the details string for a Run object.
    """
    status_icon = _parse_status_icon(config, run_obj.status)
    created_time = _parse_created_time(config, run_obj.created)
    checkpoint_info = _parse_checkpoint_info(config, run_obj.path / "checkpoints")
    artifacts_info = _parse_artifacts_info(config, run_obj.path / "artifacts")

    return f": {status_icon} {run_obj.duration} {checkpoint_info} {artifacts_info} {created_time}"

# --- Main DataStore Functions ---

def _parse_experiment_input(config: AppConfig, input_list: List[str]) -> List[Dict[str, Any]]:
    """
    Parses the raw list of experiment/run strings.

    This function takes the raw list of experiment/run strings (e.g., ["exp1/1,2", "exp2"]),
    handles the initial splitting by '/' and parsing of version numbers/ranges,
    and handles regex pattern matching for experiment names.

    Args:
        config: The application configuration object.
        input_list (list): The raw list of experiment/run strings.

    Returns:
        list: A structured list of dictionaries, e.g.,
              `[{'exp_name': 'exp_actual_name', 'runs': ['version_1', 'version_2']}, ...]`
    """
    parsed_input = []
    for item in input_list:
        parts = item.split('/', 1)
        exp_pattern = parts[0]
        runs_str = parts[1] if len(parts) > 1 else ''

        # Determine the base directory for listing experiments
        base_dir = config.results_dir if config.promoted_mode else config.logs_dir
        all_experiments_in_dir = sorted([d.name for d in base_dir.iterdir() if d.is_dir()])

        matched_exps = _match_pattern(exp_pattern, all_experiments_in_dir)
        if not matched_exps:
            raise ExperimentNotFoundError(f"No experiments found matching pattern: {exp_pattern}")

        for exp_name in matched_exps:
            runs = _parse_version_numbers(runs_str) if runs_str else []
            runs = ['version_' + r if r.isdigit() else r for r in runs]
            parsed_input.append({'exp_name': exp_name, 'runs': runs})

    return parsed_input

def _read_metrics(metrics_file_path: Path) -> Dict[str, List[float]]:
    """Reads metrics from a CSV file and returns a dictionary.
    """
    metrics = {}
    if not metrics_file_path.exists():
        return metrics

    with open(metrics_file_path, 'r') as f:
        header = f.readline().strip().split(',')
        for col in header:
            metrics[col] = []
        
        for line in f:
            values = line.strip().split(',')
            for i, value in enumerate(values):
                try:
                    metrics[header[i]].append(float(value))
                except (ValueError, IndexError):
                    pass # Ignore malformed lines
    return metrics

def _evaluate_query(query: str, hparams: Dict[str, Any]) -> bool:
    """Safely evaluates a query expression against a dictionary of hyperparameters."""
    try:
        # Create a safe namespace for eval. Only hparams keys are available.
        # The values are accessed through the hparams dictionary.
        return eval(query, {"__builtins__": {}}, hparams)
    except Exception:
        return False

def _resolve_experiment_tree_and_populate_runs(
    config: AppConfig,
    parsed_input: List[Dict[str, Any]],
    list_all_runs_default: bool = False,
    sort_by: Optional[str] = None,
    query: Optional[str] = None
) -> List[Experiment]:
    """
    Resolves the experiment tree by validating paths and populating runs,
    and populates the Run objects with detailed data.

    Args:
        config: The application configuration object.
        parsed_input (list): The structured output from `_parse_experiment_input`.
        list_all_runs_default (bool): Whether to list all runs if none are specified.
        sort_by (Optional[str]): The metric to sort runs by.
        query (Optional[str]): The expression to filter runs by.

    Returns:
        list: A list of populated `Experiment` objects.
    """
    resolved_experiments: List[Experiment] = []
    for item in parsed_input:
        exp_name = item['exp_name']
        requested_runs = item['runs']

        # Determine the base directory for experiments
        base_dir = config.results_dir if config.promoted_mode else config.logs_dir
        exp_path = base_dir / exp_name

        if not exp_path.exists():
            raise ExperimentNotFoundError(f"The following experiment could not be found: [dark_orange]{exp_name}[/dark_orange]")

        actual_runs_in_dir = sorted([d.name for d in exp_path.iterdir() if d.is_dir()])

        runs_to_process = []
        if list_all_runs_default and not requested_runs:
            runs_to_process = actual_runs_in_dir
        elif requested_runs:
            for run_name in requested_runs:
                if run_name not in actual_runs_in_dir:
                    raise RunNotFoundError(f"Run '[dark_orange]{run_name}[/dark_orange]' not found in experiment '[dark_orange]{exp_name}[/dark_orange]'")
                runs_to_process.append(run_name)
        else:
            # If no runs requested and not list_all_runs_default, then no runs to process for this experiment
            pass

        populated_runs: List[Run] = []
        for run_name in runs_to_process:
            run_path = exp_path / run_name
            meta_file_path = run_path / 'meta.yaml'
            metrics_file_path = run_path / 'metrics.csv'
            hparams_file_path = run_path / 'hparams.yaml'

            meta_data = _process_meta_data(meta_file_path, metrics_file_path)
            hparams_data = _load_yaml_file(hparams_file_path)

            if query and not _evaluate_query(query, hparams_data):
                continue

            # Calculate details_str before creating the Run object
            # Temporarily create a Run object to pass to _parse_run_details_string
            # This is a bit of a hack, but necessary because _parse_run_details_string expects a Run object
            # A better long-term solution would be to refactor _parse_run_details_string
            # to accept individual components instead of a Run object.
            temp_run_for_details = Run(
                name=run_name,
                path=run_path,
                status=meta_data.get('status', 'unknown'),
                duration=meta_data.get('duration', 'N/A'),
                created=meta_data.get('created', 'N/A'),
                checkpoint_info="", # This will be re-calculated inside _parse_run_details_string
                hyperparameters=hparams_data,
                metadata=meta_data,
                details_str="" # Placeholder, will be overwritten
            )
            calculated_details_str = _parse_run_details_string(config, temp_run_for_details)

            run_obj = Run(
                name=run_name,
                path=run_path,
                status=meta_data.get('status', 'unknown'),
                duration=meta_data.get('duration', 'N/A'),
                created=meta_data.get('created', 'N/A'),
                checkpoint_info="", # This is now handled by calculated_details_str
                hyperparameters=hparams_data,
                metadata=meta_data,
                details_str=calculated_details_str # Pass the calculated string directly
            )

            if sort_by:
                metrics = _read_metrics(metrics_file_path)
                if sort_by in metrics and metrics[sort_by]:
                    # Use object.__setattr__ because the dataclass is frozen
                    object.__setattr__(run_obj, 'sort_metric', metrics[sort_by][-1])
                else:
                    object.__setattr__(run_obj, 'sort_metric', -1e9) # Assign a very low value for sorting

            populated_runs.append(run_obj)

        if sort_by:
            populated_runs.sort(key=lambda r: r.sort_metric, reverse=True)

        if populated_runs:
            resolved_experiments.append(Experiment(name=exp_name, path=exp_path, runs=populated_runs))

    return resolved_experiments

def get_experiments(
    config: AppConfig,
    experiment_input: Optional[List[str]] = None,
    list_all_runs_default: bool = False,
    promoted_mode: bool = False,
    sort_by: Optional[str] = None,
    query: Optional[str] = None
) -> List[Experiment]:
    """
    Main function to get a list of Experiment objects, optionally filtered by input.

    Args:
        config: The application configuration object.
        experiment_input (Optional[List[str]]): List of experiment/run strings (e.g., ["exp1/1,2", "exp2"]).
                                                If None, all experiments are considered.
        list_all_runs_default (bool): If True, and no runs are specified in `experiment_input` for an experiment,
                                      all runs for that experiment will be included.
        promoted_mode (bool): If True, search in the results directory instead of logs directory.

    Returns:
        List[Experiment]: A list of populated Experiment objects.
    """
    # Temporarily set promoted_mode on config for internal helper functions
    original_promoted_mode = config.promoted_mode
    config.promoted_mode = promoted_mode

    try:
        if experiment_input is None:
            # If no specific input, get all experiments from the relevant directory
            base_dir = config.results_dir if config.promoted_mode else config.logs_dir
            all_experiments_names = sorted([d.name for d in base_dir.iterdir() if d.is_dir()])
            parsed_input = [{'exp_name': name, 'runs': []} for name in all_experiments_names]
        else:
            parsed_input = _parse_experiment_input(config, experiment_input)

        experiments = _resolve_experiment_tree_and_populate_runs(config, parsed_input, list_all_runs_default, sort_by=sort_by, query=query)
        return experiments
    finally:
        # Restore original promoted_mode
        config.promoted_mode = original_promoted_mode
