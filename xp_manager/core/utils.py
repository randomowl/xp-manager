import os
import shutil
import yaml
import time
import re
import subprocess
import sys
from rich.panel import Panel
from rich import print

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
                shell_error('parse_status_icon: invalid status value.')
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

def shell_error(error_message):
    """ Print error message and return error code
    """
    print(Panel(error_message, title="Error", border_style="red", expand=False))
    sys.exit(1)
    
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
        shell_error("'trash' command not found.\nThis package uses trash-cli (https://pypi.org/project/trash-cli/)\nto safely dispose of experiments. If you would like use this facility, install trash-cli with:\n (Debian/Ubuntu) sudo apt install trash-cli \n (Python) pip install trash-cli \n\n If you would rather permanently remove experiments, use the flag -R . See 'xp del --help' for more details.")

    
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

def parse_experiments_runs(config, X, only_ckpt=False, list_all_runs_default=False, get_paths_p=True):
    """
    Parse experiments and runs given as arguments

    [Args]
    X (list): arguments of form 'experiment/run1,run2'
    only_ckpt (bool): If true, append checkpoint to paths

    If only integers are given for run names, 'version_' is auto-appended
    """

    # search for regex patterns
    pnX = []
    for exp in X:
        # search for regex patterns if given
        # if an exact experiment name is given, then just return itself
        parts = exp.split('/', 1)  # Split by /, at most once
        exp = parts[0]
        runs = parts[1] if len(parts) > 1 else []
        
        # search only exp name, all exps that match the pattern
        exps = match_pattern(exp, config.list_all_experiments)
        # import pdb; pdb.set_trace()
        # rejoin each exp in exps to the given run string
        expruns = ['/'.join([ex,runs]) for ex in exps] if len(parts) > 1 else exps
        pnX.extend(expruns)
    X = pnX

    tree = []
    paths = []
    for exp in X:
        parts = exp.split('/', 1)  # Split by /, at most once
        exp = parts[0]
        # runs = parts[1].split(',') if len(parts) > 1 else []
        runs = parse_version_numbers(parts[1]) if len(parts) > 1 else []
        
        # if run is just a number, append 'version_' 
        runs = ['version_' + r if r.isdigit() else r for r in runs]

        exp_path = os.path.join(config.logs_dir, exp)
        # check if experiment correspond to real paths
        if not os.path.exists(exp_path):
            shell_error(f"The following experiment could not be found:[dark_orange] {exp} [/dark_orange]")
            
        if list_all_runs_default and not runs:
            runs = sorted([run for run in os.listdir(exp_path)
                       if os.path.isdir(os.path.join(exp_path, run))])
            
        # check if runs are real paths
        if runs:
            not_existing = [run for run in runs if not os.path.exists(os.path.join(exp_path, run))]
            if not_existing:
                shell_error(f"The following runs could not be found: {not_existing}")

        tree.append({'name':exp, 'runs':runs})

        if get_paths_p:
        # if runs have been given, calculate each run path
            if runs:
                for run in runs:
                    if only_ckpt:
                        ckpt_path = os.path.join(config.logs_dir, exp, run, "checkpoints")
                        if os.path.exists(ckpt_path):
                            paths.append(ckpt_path)
                    else:
                        paths.append(os.path.join(config.logs_dir, exp, run))
            # else delete whole experiment
            else:
                if only_ckpt:
                    # check all runs of this exp and set only the checkpoints folder to be deleted, leaving the run intact
                    ckpt_paths = [os.path.join(config.logs_dir, exp, run, "checkpoints")
                                  for run in os.listdir(os.path.join(config.logs_dir, exp))
                                  if os.path.exists(os.path.join(config.logs_dir, exp, run, "checkpoints"))]

                    if ckpt_paths: # if not empty
                        paths.extend(ckpt_paths)
                else:
                   paths.append(os.path.join(config.logs_dir, exp))

    
    if get_paths_p:
        if only_ckpt and not paths: # if paths is empty
            shell_error('The experiment(s) have no checkpoints to be removed')
        return tree, paths
    else:
        return tree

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
