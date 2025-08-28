import os
import shutil
import yaml
import time
import re
import subprocess
from rich import print

from xp_manager.core.exceptions import (
    ExperimentNotFoundError,
    RunNotFoundError,
    InvalidInputError,
)

def parse_version_numbers(runs_input):
    """
    For the runs, parses a string of version numbers and ranges from runs, which can include:
    - Single numbers (e.g., '5')
    - Comma-separated values (e.g., '1,2,3')
    - Ranges indicated by dashes (e.g., '0-3' expands to 0, 1, 2, 3).

    Args:
        parts (list): A list where runs contains the version numbers as a string.

    Returns:
        list: A list of integers representing the parsed version numbers.
    """
    runs = []
    # Split by comma first
    segments = runs_input.split(',')
    for segment in segments:
        # Check if there's a dash indicating a range
        if '-' in segment:
            start, end = map(int, segment.split('-'))
            runs.extend(map(str, range(start, end + 1)))  # Include end in range
        else:
            runs.append(segment.strip())  # Convert single number to int
    return runs

def du(path):
    """disk usage in human readable format (e.g. '2,1GB')"""
    return subprocess.check_output(['du','-sh', path]).split()[0].decode('utf-8')

def match_pattern(pattern, data):
    """ Finds a regex pattern in a list "data"

    [Args]
    pattern (str): pattern with a regex
    data (list): List of strings in which to search.    
    """
    pattern = pattern.replace('*', '.*').replace('?', '.')
    regex = re.compile(pattern)
    return [item for item in data if regex.fullmatch(item)]


def print_tree(data):
    """Prints a tree structure from a nested dictionary, skipping the first level."""
    for key, value in data.items():
        print(f"{key}")
        print_subtree(value)

def print_subtree(sub_data, prefix=""):
    """ A subfunction used by print_tree. 
    Contains the logic for printing trees with branches such that they connect nicely.
    """
    if isinstance(sub_data, dict):
        for idx, (key, value) in enumerate(sub_data.items()):
            is_last = idx == len(sub_data) - 1
            connector = "└── " if is_last else "├── "
            print(f"{prefix}{connector}{key}")
            child_prefix = f"{prefix}{'    ' if is_last else '│   '}"
            print_subtree(value, child_prefix)
    elif isinstance(sub_data, list):
        for idx, item in enumerate(sub_data):
            is_last = idx == len(sub_data) - 1
            connector = "└── " if is_last else "├── "
            print(f"{prefix}{connector}{item}")
            child_prefix = f"{prefix}{'    ' if is_last else '│   '}"
            print_subtree(item, child_prefix)
    else:
        connector = "└── "
        print(f"{prefix}{connector}{sub_data}")
            
def load_yaml_file(path):
    """ Load yaml file and return dictionary
    """
    with open(path, 'r') as f:
        info = yaml.safe_load(f)
        return info

def update_meta_file(meta_file_path, info):
    """ Updates meta file with new info
    """
    if os.path.exists(meta_file_path):
        with open(meta_file_path, 'w') as f:
            yaml.dump(info, f)

def file_touched_recently_p(file_path, threshold_seconds=60):
    """
    Check the status of a file, i.e., if it has modified recently.
    Assumes the file exists, so check for existence beforehand.
    
    Args:
    - file_path (str): Path to the file.
    - threshold_seconds (int): Threshold in seconds to consider as recently modified.
    
    Returns:
    - bool: 'running' if the file has been modified recently,
                   'failed' if the file exists but is not active,
    """
    modification_time = os.path.getmtime(file_path)
    current_time = time.time()
    time_difference = current_time - modification_time
    if time_difference <= threshold_seconds:
        return True
    else:
        return False

def process_meta_data(meta_file_path, metrics_file_path):
    """ Obtains the meta data for a run, as well as confirming the status
    
    Load the meta.yaml and checks the status.
    If the status is 'running', it may be failed, because there is no mechanism to change status upon failure.
    So this function confirms the actual status by checking if the metrics.csv are being updated recently.
    If not, but the status is 'running', we assume that the experiment must have failed and set
    the status to 'failed' in the meta.yaml.

    [Args]
    meta_file_path, metrics_file_path (str): paths to meta.yaml and metrics.csv

    [Returns]:
        info (dict): meta data
    """
    info = load_yaml_file(meta_file_path)
    if info["status"] == 'running':
        if file_touched_recently_p(metrics_file_path):
            status = 'running'
        else:
            status = 'failed'
            info['status'] = status
            update_meta_file(meta_file_path, info)
    else:
        status = info["status"]
    return info
                
def parse_details(config, status, duration, ckpt_path, created):
    """ Prepare the details for print_exp_tree
    """
    return f": {parse_status_icon(config, status)} {duration} {parse_checkpoint_icon(config, ckpt_path)} {parse_created_time(config, created)}"

def parse_created_time(config, created):
    """ Shows a calendar icon and created time
    """
    if config.use_icons_p:
        calendar_icon = chr(int('f073', 16))
        return calendar_icon + " " + created
    return created

    
def parse_status_icon(config, status):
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
            case _:
                raise InvalidInputError('parse_status_icon: invalid status value.')
    return status

def parse_checkpoint_icon(config, path):
    """ Confirms if checkpoints exist in path, parse icon, and size

    [Args]
    path (str): path to checkpoints folder
    
    [Returns]
    ckpt_status (str): if checkpoints exist, it is 'ckpt' or a nerd icon showing ckpt
        else returns empty string
    
    """
    if os.path.exists(path) and any(file.endswith('.ckpt') for file in os.listdir(path)):
        folder_size = du(path)
        ckpt_icon = 'ckpt'
        if config.use_icons_p:
            ckpt_icon = chr(int('f023b', 16))

        return f"[bright_blue]{ckpt_icon} {folder_size}[/bright_blue]"
    else:
        return ""

def trash_paths(paths, permdel_p=False):
    """ Sends files to Trash using trash-cli if possible

    [Args]
    paths (list): list of paths (str)
    permdel_p (bool): if True, permanently deletes paths, rather than trashing them.

    """
    if permdel_p:
        [shutil.rmtree(path) for path in paths]
    elif shutil.which('trash'):
        arguments = ' '.join(paths)
        os.system('trash ' + arguments)
    else:
        raise FileNotFoundError("'trash' command not found.\nThis package uses trash-cli (https://pypi.org/project/trash-cli/)\nto safely dispose of experiments. If you would like use this facility, install trash-cli with:\n (Debian/Ubuntu) sudo apt install trash-cli \n (Python) pip install trash-cli \n\n If you would rather permanently remove experiments, use the flag -R . See 'xp del --help' for more details.")

    
def y_or_n(prompt):
    """ Simple y or n question predicate. only return True if y or yes is input.

    [Args]
    Prompt (str): Question posed before (y/N)
    
    """
    while True:
        answer = input(prompt + " (y/N): ").strip().lower()
        if answer in ('y', 'yes'):
            return True
        else:
            return False

def generate_experiment_paths(config, resolved_tree, only_ckpt=False):
    """
    Generates absolute file paths for experiments and runs.

    This function takes the `tree` structure from `resolve_experiment_tree`
    and generates the absolute file paths for deletion or promotion based on the `only_ckpt` flag.

    Args:
        config: The application configuration object.
        resolved_tree (list): The `tree` structure from `resolve_experiment_tree`.
        only_ckpt (bool): If true, append checkpoint to paths.

    Returns:
        list: The list of generated paths.
    """
    paths = []
    for item in resolved_tree:
        exp_name = item['name']
        runs = item['runs']

        if runs:
            for run in runs:
                if only_ckpt:
                    ckpt_path = os.path.join(config.logs_dir, exp_name, run, "checkpoints")
                    if os.path.exists(ckpt_path):
                        paths.append(ckpt_path)
                else:
                    paths.append(os.path.join(config.logs_dir, exp_name, run))
        else:
            if only_ckpt:
                ckpt_paths = [os.path.join(config.logs_dir, exp_name, run, "checkpoints")
                              for run in os.listdir(os.path.join(config.logs_dir, exp_name))
                              if os.path.exists(os.path.join(config.logs_dir, exp_name, run, "checkpoints"))]
                if ckpt_paths:
                    paths.extend(ckpt_paths)
            else:
                paths.append(os.path.join(config.logs_dir, exp_name))

    if only_ckpt and not paths:
        raise FileNotFoundError('The experiment(s) have no checkpoints to be removed')

    return paths

def resolve_experiment_tree(config, parsed_input, list_all_runs_default=False):
    """
    Resolves the experiment tree by validating paths and populating runs.

    This function takes the structured output from `parse_experiment_input`,
    validates if the experiment and run paths actually exist on the filesystem,
    and handles the `list_all_runs_default` logic to populate runs if not specified.

    Args:
        config: The application configuration object.
        parsed_input (list): The structured output from `parse_experiment_input`.
        list_all_runs_default (bool): Whether to list all runs if none are specified.

    Returns:
        list: The resolved `tree` structure.
    """
    resolved_tree = []
    for item in parsed_input:
        exp_name = item['exp_name']
        runs = item['runs']
        exp_path = os.path.join(config.logs_dir, exp_name)

        if not os.path.exists(exp_path):
            raise ExperimentNotFoundError(f"The following experiment could not be found: [dark_orange]{exp_name}[/dark_orange]")

        if list_all_runs_default and not runs:
            runs = sorted([run for run in os.listdir(exp_path) if os.path.isdir(os.path.join(exp_path, run))])

        if runs:
            not_existing = [run for run in runs if not os.path.exists(os.path.join(exp_path, run))]
            if not_existing:
                raise RunNotFoundError(f"The following runs could not be found: {not_existing}")

            # --- NEW CODE START ---
            detailed_runs = []
            for run in runs:
                run_path = os.path.join(config.logs_dir, exp_name, run)
                meta_file_path = os.path.join(run_path, 'meta.yaml')
                metrics_file_path = os.path.join(run_path, 'metrics.csv')
                ckpt_file_path = os.path.join(run_path, 'checkpoints')
                
                run_print = run # Default to just the run name
                if os.path.exists(meta_file_path) and os.path.exists(metrics_file_path):
                    info = process_meta_data(meta_file_path, metrics_file_path)
                    details = parse_details(config, info['status'],
                                            info['duration'],
                                            ckpt_file_path,
                                            info['created'])
                    run_print = run + details
                detailed_runs.append(run_print)
            runs = detailed_runs # Replace run names with detailed strings
            # --- NEW CODE END ---

        resolved_tree.append({'name': exp_name, 'runs': runs})

    return resolved_tree

def parse_experiment_input(config, input_list):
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

        matched_exps = match_pattern(exp_pattern, config.list_all_experiments)
        if not matched_exps:
            raise ExperimentNotFoundError(f"No experiments found matching pattern: {exp_pattern}")

        for exp_name in matched_exps:
            runs = parse_version_numbers(runs_str) if runs_str else []
            runs = ['version_' + r if r.isdigit() else r for r in runs]
            parsed_input.append({'exp_name': exp_name, 'runs': runs})
            
    return parsed_input


def parse_experiments_runs(config, X, only_ckpt=False, list_all_runs_default=False, get_paths_p=True):
    """
    Parse experiments and runs given as arguments, orchestrating the new modular functions.

    [Args]
    X (list): arguments of form 'experiment/run1,run2'
    only_ckpt (bool): If true, append checkpoint to paths
    list_all_runs_default (bool): If true, list all runs if not specified
    get_paths_p (bool): If true, return paths, otherwise just the tree

    [Returns]
    (tree, paths) or tree
    """
    parsed_input = parse_experiment_input(config, X)
    resolved_tree = resolve_experiment_tree(config, parsed_input, list_all_runs_default)

    if get_paths_p:
        paths = generate_experiment_paths(config, resolved_tree, only_ckpt)
        return resolved_tree, paths
    else:
        return resolved_tree

def promote_paths(config, paths):
    """ Promotes experiment runs

    [Args]
    paths (list): list of paths (str)

    """
    for source in paths:
        x = os.path.relpath(source, config.logs_dir)
        destination = os.path.join(config.results_dir, x)    
        shutil.copytree(source, destination, ignore=ignore_checkpoints)

def ignore_checkpoints(dir, contents):
    """ Helper function that skips copying checkpoints folders. Used by shutil.copytree(), in promote_paths().
    """
    return ['checkpoints'] if 'checkpoints' in contents else []
