#!/usr/bin/env python3

# ============================== 
#  Experiment Manager: tools for managing experiments
# ============================== 
# Script written by LS, 2024.


# ---------------------- Preamble -----------------------------
import argparse
import os
import subprocess
import datetime
import sys
import shutil
import yaml
import time
import typer
from typing_extensions import Annotated, List, Optional
from rich import print
from rich.panel import Panel
import tomllib
import re

# ------------------------- Define Typer App -------------------------

app = typer.Typer(no_args_is_help=True, help="""XP Experiment Manager: Facilities to manage experiments, such as listing/ deleting experiments and their runs, monitoring metrics through plots, and much more.

""")

@app.callback()
def main(ctx: typer.Context):
    """
    This is called in the app() as a main logic.
    """
    # Add -h as a short for --help
    ctx.help_option_names = ['--help', '-h']




# ------------------------- Autocomplete -------------------------

def complete_experiments(ctx: typer.Context, incomplete: str):
    experiments = ctx.params.get("experiments") or []
    print(incomplete)
    for exp in list_all_experiments:
        if exp.startswith(incomplete) and exp not in experiments:
            yield exp                  

def complete_projects(ctx: typer.Context, incomplete: str):    
    print(incomplete)
    for proj in list_all_projects:
        if proj.startswith(incomplete):
            yield proj               

            
# ------------------------- Commands -------------------------

@app.command(name="ls")
def list_command(
        collapse: Annotated[bool, typer.Option("--collapse", "-c", help="Collapses list, showing only experiments")] = False,
        verbose: Annotated[bool, typer.Option("--verbose", "-v", help="Shows hyperparameters for each run")] = False,
        promoted: Annotated[bool, typer.Option("--promoted", "-p", help="Shows promoted experiments instead of common (unpromoted) ones")] = False,
        experiments: Annotated[Optional[List[str]], typer.Argument(help="Experiments", autocompletion=complete_experiments)] = None
):
    """ List experiments/runs

    [options]
    --collapse: Collapses list, showing only experiments
    --show-param: shows parameters of the experiment
    --promoted: shows promoted experiments instead of common (unpromoted) ones

    [arguments]
    experiments: list of experiment names to list; if not given, list all experiments.

    """
    global list_all_experiments, LOGS_DIR
    if promoted: #show promoted experiments
        list_all_experiments = sorted([exp for exp in os.listdir(RESULTS_DIR)])
        LOGS_DIR = RESULTS_DIR

    # check if the given experiments exist as experiments in the database
    if not experiments:
        # list all experiments
        experiments = list_all_experiments
        
    experiments = parse_experiments_runs(experiments, only_ckpt=False, list_all_runs_default=True, get_paths_p=False)

    print_exp_tree(experiments, collapse=collapse, verbose=verbose)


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

def parse_experiments_runs(X, only_ckpt=False, list_all_runs_default=False, get_paths_p=True):
    """ Parse experiments and runs given as arguments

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
        exps = match_pattern(exp, list_all_experiments)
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

        exp_path = os.path.join(LOGS_DIR, exp)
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
                        ckpt_path = os.path.join(LOGS_DIR, exp, run, "checkpoints")
                        if os.path.exists(ckpt_path):
                            paths.append(ckpt_path)
                    else:
                        paths.append(os.path.join(LOGS_DIR, exp, run))
            # else delete whole experiment
            else:
                if only_ckpt:
                    # check all runs of this exp and set only the checkpoints folder to be deleted, leaving the run intact
                    ckpt_paths = [os.path.join(LOGS_DIR, exp, run, "checkpoints")
                                  for run in os.listdir(os.path.join(LOGS_DIR, exp))
                                  if os.path.exists(os.path.join(LOGS_DIR, exp, run, "checkpoints"))]

                    if ckpt_paths: # if not empty
                        paths.extend(ckpt_paths)
                else:
                   paths.append(os.path.join(LOGS_DIR, exp))

    
    if get_paths_p:
        if only_ckpt and not paths: # if paths is empty
            shell_error('The experiment(s) have no checkpoints to be removed')
        return tree, paths
    else:
        return tree

    
@app.command(name="del")
def del_command(
        force: Annotated[bool, typer.Option("--force", "-f", help="Deletes without asking questions")] = False,
        perm_remove: bool = typer.Option(False, "--perm-remove", "-R", help="Permanently removing rather than trashing"),
        only_checkpoints: bool = typer.Option(False, "--only-checkpoints", "-C", help="Deletes only checkpoints, leaving experiment"),
        experiments: Annotated[Optional[List[str]], typer.Argument(help='Experiments ("all" for deleting all experiments)', autocompletion=complete_experiments)] = None
):
    """ Trash experiments/runs


    [Args]
    experiments: list of experiment/runs  to delete.

    specific runs can be deleted without deleting the experiment by using the / notation.
    for example:

    The following keeps experiment1 but deletes only run version_0.
    xp del experiment1/version_0

    The following keeps experiment1 but deletes only run version_0 and version_1.
    comma is used to separate the run names in case there are multiple runs.
    xp del experiment1/version_0,version_1
    
    """

    experiments = experiments
    if "all" in experiments:
        # list all experiments
        experiments = sorted([exp for exp in os.listdir(LOGS_DIR) if os.path.isdir(os.path.join(LOGS_DIR, exp))])
        
    
    del_tree, del_paths = parse_experiments_runs(experiments, only_ckpt=only_checkpoints)

    # check if each path exists        
    nonexisting_paths = [p for p in del_paths if not os.path.isdir(p)]
    
    if nonexisting_paths:
        shell_error(f"Some experiments/runs could not be found: {nonexisting_paths}")
    
    # show what will be deleted and ask to continue, unless --force is called
    if force:
         trash_paths(del_paths, permdel_p=perm_remove)
    else:
        if only_checkpoints:
            print('[red]CHECKPOINTS of the following experiments/runs will be deleted:[/red]')
        else:
            print('[red]The following experiments/runs will be deleted:[/red]')
        print_exp_tree(del_tree)
        if y_or_n("\nProceed?"):
             trash_paths(del_paths, permdel_p=perm_remove)
        else:
            shell_error("Operation cancelled.")


@app.command(name="clear")
def clear_command():
    """ Deletes plots from the temporary plots directory
    """
    # Get a list of all PDF files in the directory
    pdf_files = [file for file in os.listdir(TMP_DIR) if file.endswith('.pdf')]

     # Check if there are any PDF files
    if not pdf_files:
        shell_error(f"No PDF files found in the directory {TMP_DIR}.")

    print(f"PDF files to be deleted:")
    for file in pdf_files:
        print(f"  {file}")

    # Confirm
    if not y_or_n(f"\nProceed?"):
        shell_error("Operation cancelled.")

    # Delete all PDF files
    for file in pdf_files:
        os.remove(os.path.join(TMP_DIR, file))

@app.command(name="promote")
def promote_command(
        force: Annotated[bool, typer.Option("--force", "-f", help="Deletes without asking questions")] = False,
        experiments: Annotated[Optional[List[str]], typer.Argument(help='Experiments ("all" for deleting all experiments)', autocompletion=complete_experiments)] = None
):
    """ Copy experiments/runs to the results folder

   [Args]
    experiments: list of experiment/runs  to delete.
    """
    
    tree, paths = parse_experiments_runs(experiments)

    # check if each path exists        
    nonexisting_paths = [p for p in paths if not os.path.isdir(p)]
    
    if nonexisting_paths:
        shell_error(f"Some experiments/runs could not be found: {nonexisting_paths}")
    
    # show what will be promoted and ask to continue, unless --force is called
    if force:
         promote_paths(paths)
    else:
        print(f'[red]The following experiments/runs will be promoted to {RESULTS_DIR}:[/red]')
        print_exp_tree(tree)
        if y_or_n("\nProceed?"):
             promote_paths(paths)
        else:
            shell_error("Operation cancelled.")

def promote_paths(paths):
    """ Promotes experiment runs

    [Args]
    paths (list): list of paths (str)

    """
    # source = 'A/x'
    # destination = 'B/x'
    for source in paths:
        # get experiment relative path
        x = os.path.relpath(source, LOGS_DIR)
        destination = os.path.join(RESULTS_DIR, x)    
        # copy run from LOGS_DIR to RESULTS_DIR
        # ignore checkpoints
        # shutil.copytree(source, destination)
        shutil.copytree(source, destination, ignore=ignore_checkpoints)

def ignore_checkpoints(dir, contents):
    """ Helper function that skips copying checkpoints folders. Used by shutil.copytree(), in promote_paths().
    """
    return ['checkpoints'] if 'checkpoints' in contents else []

@app.command(name="proj")
def project_command(
        project: Annotated[str, typer.Argument(help='Project name', autocompletion=complete_projects)] = None
):
    """ List/Change project
    """
    # print all projects if no argument is given
    if project is None:
        print("[blue]Projects:[/blue]")
        # [print(f"   {proj}") for proj in list_all_projects]
        [print(f"  {proj} (current)") if proj == current_proj else print(f"  [magenta]{proj}[/magenta]")
         for proj in list_all_projects  ]

        return

    
    # if a project name is given, change current project to it
    if project not in list_all_projects:
        shell_error(f"Project [magenta]{project}[/magenta] cannot be found in the config file.")

    # change current project
    # save to config file
    with open(CURRENT_PROJ_DIR, 'w') as f:
        f.write(f'current_project = "{project}"\n')


        
# ------------------------- Non-interactive utilities -------------------------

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

# def process_running_p(pid):
#     """ Check if a process is running. useful to see if experiment is running.
#     """
#     return os.path.exists(f"/proc/{pid}")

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

    [Returns]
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
                
def print_exp_tree(tree, collapse=False, verbose=False):
    """ Print tree of experiments and runs

    [Args]
    tree (dict): {'name': str, 'runs': list of strings}
    verbose (bool): show run parameters
    
    """
    dict_tree = {}
    for exp in tree:
        # exp_name = colorstr(exp['name'],color='blue')
        exp_name = f"[blue]{exp['name']}[/blue]"
        if not collapse:
            run_dict_tree = {}
            for run in exp['runs']:
                run_path = os.path.join(LOGS_DIR, exp['name'], run)
                meta_file_path = os.path.join(run_path, 'meta.yaml')
                metrics_file_path = os.path.join(run_path, 'metrics.csv')
                ckpt_file_path = os.path.join(run_path, 'checkpoints')
                if os.path.exists(meta_file_path) and os.path.exists(metrics_file_path):
                    info = process_meta_data(meta_file_path, metrics_file_path)
                    details = parse_details(info['status'],
                                            info['duration'],
                                            ckpt_file_path,
                                            info['created'])
                    run_print = run + details
                else:
                    run_print = run

                # if last element, then trigger last_indent to draw tree
                last_indent = run == exp['runs'][-1]
                hparams_str = get_hyper_params(run_path, last_indent=last_indent)
                if verbose and hparams_str:
                    run_dict_tree[run_print] = hparams_str
                else:
                    run_dict_tree[run_print] = {}

            dict_tree[exp_name] = run_dict_tree
        else:
            dict_tree[exp_name] = {}

    print_tree(dict_tree)

    
def print_tree(data):
    """Prints a tree structure from a nested dictionary, skipping the first level."""
    # Start printing the first level keys directly without tree branches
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
            
def get_hyper_params(run_path,last_indent=False):
    """ Obtain hyper parameters for a run

    [Args]
    run_path (str): path for a run

    [Returns]
     output (str): hyperparameters. However returns None if hparams.yaml doesnt exist.
    
    """
    hparam_file_path = os.path.join(run_path, 'hparams.yaml')
    if os.path.exists(hparam_file_path):
        output = []
        info = load_yaml_file(hparam_file_path)
        if not last_indent:
            indent_space = '│'+' ' * 7
        else:
            indent_space = ' ' * 8
        if info:
            for key, value in info.items():
                output.append(f"{key}: {value}")
                # output.append(f"{key}: {value}")
        output = f"\n{indent_space}".join(output)
        return output
    else:
        return None

def parse_details(status, duration, ckpt_path, created):
    """ Prepare the details for print_exp_tree
    """
    return f": {parse_status_icon(status)} {duration} {parse_checkpoint_icon(ckpt_path)} {parse_created_time(created)}"

def parse_created_time(created):
    """ Shows a calendar icon and created time
    """
    if USE_ICONS_P:
        # flag icon
        calendar_icon = chr(int('f073', 16))
        return calendar_icon + " " + created
    return created

    
def parse_status_icon(status):
    """ Replace status words by nerd icons 
    """

    if USE_ICONS_P:
        match status:
            case 'finished':
                # check_icon = chr(int('f00c', 16))
                check_icon = chr(int('f14a', 16))
                status = f"[green]{check_icon}[/green]"
            case 'failed':
                # circled x
                X_icon = chr(int('f467', 16))
                status = f"[red]{X_icon}[/red]"
            case 'running':
                # clock_icon = chr(int('f43a', 16))
                clock_icon = chr(int('f0954', 16))
                # status = colorstr(clock_icon,color='bright_blue')
                status = clock_icon
            case _:
                shell_error('parse_status_icon: invalid status value.')
    return status

def parse_checkpoint_icon(path):
    """ Confirms if checkpoints exist in path, parse icon, and size

    [Args]
    path (str): path to checkpoints folder
    
    [Returns]
    ckpt_status (str): if checkpoints exist, it is 'ckpt' or a nerd icon showing ckpt
        else returns empty string
    
    """
    if os.path.exists(path) and any(file.endswith('.ckpt') for file in os.listdir(path)):
        # calculate size of checkpoints
        folder_size = du(path)
        # by default use non-icon characters
        ckpt_icon = 'ckpt'
        if USE_ICONS_P:
            # flag icon
            ckpt_icon = chr(int('f023b', 16))

        # return colorstr(ckpt_icon + " " + folder_size,color='bright_blue')
        return f"[bright_blue]{ckpt_icon} {folder_size}[/bright_blue]"
    else:
        return ""

def du(path):
    """disk usage in human readable format (e.g. '2,1GB')"""
    return subprocess.check_output(['du','-sh', path]).split()[0].decode('utf-8')

def match_pattern(pattern, data):
    """ Finds a regex pattern in a list "data"

    [Args]
    pattern (str): pattern with a regex
    data (list): List of strings in which to search.    
    """
    # Use wildcard as in shell (or fnmatch)
    pattern = pattern.replace('*', '.*').replace('?', '.')
    regex = re.compile(pattern)
    return [item for item in data if regex.fullmatch(item)]


def shell_error(error_message):
    """ Print error message and return error code
    """
    # print(colorstr(f"<red>Error:</red> {error_message}"), file=sys.stderr)  # Print error message to stderr
    print(Panel(error_message, title="Error", border_style="red", expand=False))
    sys.exit(1)
    
def trash_paths(paths, permdel_p=False):
    """ Sends files to Trash using trash-cli if possible

    [Args]
    paths (list): list of paths (str)
    permdel_p (bool): if True, permanently deletes paths, rather than trashing them.

    """
    # Check if the command exists using shutil.which()
    if permdel_p:
        [shutil.rmtree(path) for path in paths]
    elif shutil.which('trash'):
        # in a shell env, call trash for all paths
        arguments = ' '.join(paths)
        os.system('trash ' + arguments)
    else:
        shell_error("'trash' command not found.\nThis package uses trash-cli (https://pypi.org/project/trash-cli/)\nto safely dispose of experiments. If you would like use this facility, install trash-cli with:\n (Debian/Ubuntu) sudo apt install trash-cli \n (Python) pip install trash-cli \n\n If you would rather permanently remove experiments, use the flag -R . See 'xp del --help' for more details.")

    
def read_numbers_input(n):
   """ Reads and parses numbers input by the user.

   [Args]
     n: maximum number.
   
   [Input]
     The user can select from 0 to n. Any other number is out of range.
     '*' can be also be selected, meaning all number from 0 to n.
   
   """
   try:
        user_input = input("Choose one or more entries from the list above (write their indices separated by space, or write '*' for all):")
        if user_input.strip() == "*":
            return list(range(n+1))
        else:
            numbers = list(map(int, user_input.split()))
            for num in numbers:
                if not 0 <= num <= n:
                    shell_error("Choose integers from 0 to {}.".format(n))
            return numbers
   except ValueError as e:
        shell_error("Invalid input. {}".format(e))


# Function to find the base directory of the git repository in the current directory tree
def find_git_base_path():
    try:
        # Check if Git is installed
        if subprocess.call(["git", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) != 0:
            shell_error("(find_git_base_path): git is not installed.")
        
        # Attempt to find the base of the git repository
        git_base = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], stderr=subprocess.DEVNULL, text=True).strip()

        if git_base:
            return git_base
        else:
            shell_error("(find_git_base_path): Could not determine a git base folder. Possible causes: not currently at a git folder; git is not installed; etc. Set --logs-dir to avoid this error.")            
    except subprocess.CalledProcessError:
        shell_error("(find_git_base_path): an unexpected error occurred.")

# def parse_directories():
#     """ Calculate directories for logs and tmp plots
#     """
#     global LOGS_DIR, PLOTS_DIR, RESULTS_DIR
    
#     # Check if the shell variable exists
#     if 'XP_LOGS_DIR' in os.environ:
#         # Import XP_LOGS_DIR 
#         LOGS_DIR = os.path.expanduser(os.environ['XP_LOGS_DIR'])
#     # If logs_dir and XP_LOGS_DIR are not set, try to calculate it using git project base folder.
#     else:    
#         # try to get git base dir 
#         GIT_BASE_PATH = find_git_base_path()

#         LOGS_DIR = os.path.join(GIT_BASE_PATH, "logs")

#     # Check if directory exists, and prompt for creation
#     if not os.path.isdir(LOGS_DIR):
#         if y_or_n(f"Logs dir {LOGS_DIR} not found. Create it?"):
#             os.makedirs(LOGS_DIR)
#         else:
#             shell_error("Operation cancelled.")

#     # Check if the shell variable exists
#     if 'XP_EXP_DIR' in os.environ:
#         # Import XP_EXP_DIR 
#         EXP_DIR = os.path.expanduser(os.environ['XP_EXP_DIR'])
#     # If plots_dir and XP_EXP_DIR are not set, try to calculate it using git project base folder.
#     else:    
#         # try to get git base dir
#         GIT_BASE_PATH = find_git_base_path()
#         EXP_DIR = os.path.join(GIT_BASE_PATH, "exp")
    
#     PLOTS_DIR = os.path.join(EXP_DIR, "tmp")
#     RESULTS_DIR = os.path.join(EXP_DIR, "results")

#     # Check if directory exists, and prompt for creation
#     if not os.path.isdir(PLOTS_DIR):
#         if y_or_n(f"Plots dir {PLOTS_DIR} not found. Create it?"):
#             os.makedirs(PLOTS_DIR)
#         else:
#             shell_error("Operation cancelled.")

#     if not os.path.isdir(RESULTS_DIR):
#         if y_or_n(f"Results dir {RESULTS_DIR} not found. Create it?"):
#             os.makedirs(RESULTS_DIR)
#         else:
#             shell_error("Operation cancelled.")
        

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

# # ---------------------- Functions for Loading config file -----------------------------

def reset_current_proj(config):
    """ Wizard to help set the current project
    """
    print(f"[green]Current project is not set correctly;")
    global list_all_projects; list_all_projects = [k for k, v in config.items() if isinstance(v, dict)]
    if not list_all_projects:
        shell_error(f"No projects configured in the config file [green]{CONFIG_DIR}[/green]. Configure projects as sections, for example: [magenta]\\[my_project][/magenta]")
    
    print("Configured projects are:")
    [print(f"  {p}") for p in list_all_projects]
    current_proj = input("\nPlease enter a project name: ")
    project_command(current_proj)
    return current_proj

# Load configuration from the config file
def load_config():
    # Default values
    CONFIG_DIR_BASE = os.path.expanduser("~/.config/xp_manager")
    global CONFIG_DIR; CONFIG_DIR = os.path.join(CONFIG_DIR_BASE, "config.toml")
    global CURRENT_PROJ_DIR; CURRENT_PROJ_DIR = os.path.join(CONFIG_DIR_BASE, "current_project.toml")
    DEFAULT_USE_ICONS_P = True

    # create config if not existing
    if not os.path.exists(CONFIG_DIR):
        print(f"[red]No config file found at {CONFIG_DIR}. Creating one... [/red]")
        SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
        DEFAULT_CONFIG_DIR = os.path.join(SCRIPT_DIR, "default_config.toml")
        # exist config folder if necessary
        os.makedirs(CONFIG_DIR_BASE, exist_ok=True)  
        shutil.copy(DEFAULT_CONFIG_DIR, CONFIG_DIR)
        print(f"[green]DONE! \nEdit your config to get started, then try the command again. [/green]")
        sys.exit(2)

    if not os.path.exists(CURRENT_PROJ_DIR):
        with open(CURRENT_PROJ_DIR, 'w') as file:
            pass  # Creates the file if it doesn't exist
        
    # load config
    with open(CONFIG_DIR, "rb") as f:
        config = tomllib.load(f)

    # load current project file
    with open(CURRENT_PROJ_DIR, "rb") as f:
        current_proj = tomllib.load(f)

    if not current_proj:  # if current proj file is empty
        current_proj = reset_current_proj(config)

    if isinstance(current_proj, dict):
        current_proj = current_proj['current_project'] 

    if current_proj not in config: # if current_proj is not a configured project name
        current_proj = reset_current_proj(config)
        
    # Global configs
    global USE_ICONS_P; USE_ICONS_P = config.get("use_icons", DEFAULT_USE_ICONS_P)

    return config, current_proj

def prompt_dir_creation_if_not_exist(message: str, path: str) -> None:
    """
    Prompts the user to create a directory if it does not already exist.

    Args:
        message (str): A message to display to the user, like the name of the dir.
        path (str): The path of the directory to check and possibly create.

    Returns:
        None

    Side Effects:
        - Creates the directory specified by `path` if it does not exist and the user agrees.
        - Prints a message indicating whether the directory was created or if there was an error.
        - Calls `shell_error` if directory creation fails or if the operation is canceled.

    Notes:
        - The function uses `os.path.exists` to check for the directory's existence.
        - It relies on `y_or_n` to prompt the user and `shell_error` to handle errors or cancellations.
    """
    if not os.path.exists(path):
        if y_or_n(f"{message} {path} does not exist; create?"):
            try:
                os.makedirs(path)
                print(f"Directory [magenta]{path}[/magenta] created.")
            except Exception as e:
                shell_error(f"Error creating directory [magenta]{path}[/magenta]: {e}")
        else:
            shell_error("Operation cancelled.")

                
        
# # ---------------------- Main -----------------------------

# Load config
config, current_proj = load_config()

# Load variables for the current project
project_config = config.get(current_proj)

# check project base directory
if 'project_base_dir' not in project_config:
    shell_error(f"Project directory [green]project_base_dir[/green] not found in the project [magenta]{current_proj}[/magenta] configuration")

# make sure path is full
project_config["project_base_dir"] = os.path.expanduser(project_config["project_base_dir"])

# make sure project base dir exists
prompt_dir_creation_if_not_exist("Project base dir", project_config["project_base_dir"])

# load various dir names
project_config.setdefault('logs_dir_name', 'logs')
project_config.setdefault('exp_dir_name', 'exp')
project_config.setdefault('tmp_dir_name', 'tmp')

LOGS_DIR = os.path.join(project_config["project_base_dir"], project_config["logs_dir_name"])
EXP_DIR = os.path.join(project_config["project_base_dir"], project_config["exp_dir_name"])
TMP_DIR = os.path.join(EXP_DIR, project_config["tmp_dir_name"])
RESULTS_DIR = os.path.join(EXP_DIR, "results/promoted_logs")

# make sure project base dir exists
prompt_dir_creation_if_not_exist("Logs dir", LOGS_DIR)
prompt_dir_creation_if_not_exist("Experiments dir", EXP_DIR)
prompt_dir_creation_if_not_exist("Tmp dir", TMP_DIR)

# Print the results (DEBUG)
# print(f"USE_ICONS_P: {USE_ICONS_P}")
# print(f"LOGS_DIR: {LOGS_DIR}")
# print(f"EXP_DIR: {EXP_DIR}")
# print(f"TMP_DIR: {TMP_DIR}")

# --- Autocomplete ---
# list all experiments
list_all_experiments = sorted([exp for exp in os.listdir(LOGS_DIR)
           if os.path.isdir(os.path.join(LOGS_DIR, exp))])

# list the name of all dicts in config
list_all_projects = [k for k, v in config.items() if isinstance(v, dict)]

if __name__ == "__main__":
    app()                  
