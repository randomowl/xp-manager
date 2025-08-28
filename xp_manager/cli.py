import typer
from typing_extensions import Annotated, List, Optional
from rich import print
from rich.panel import Panel
import os
import shutil
import yaml
import time
import re
import io
from contextlib import redirect_stdout
import sys
import subprocess
import tomllib
from .tui import tui_main
from .core.utils import (
    parse_version_numbers,
    du,
    match_pattern,
    print_tree,
    print_subtree,
    load_yaml_file,
    update_meta_file,
    file_touched_recently_p,
    process_meta_data,
    parse_details,
    parse_created_time,
    parse_status_icon,
    parse_checkpoint_icon,
    trash_paths,
    y_or_n,
    parse_experiments_runs
)
from .config import AppConfig
from .core.exceptions import (
    XpManagerError,
    ExperimentNotFoundError,
    RunNotFoundError,
    InvalidInputError,
    ConfigError,
)

def app(config: AppConfig):
    typer_app = typer.Typer(no_args_is_help=True, help='XP Experiment Manager: Facilities to manage experiments, such as listing/ deleting experiments and their runs, monitoring metrics through plots, and much more.\n\n')

    @typer_app.callback()
    def main(ctx: typer.Context):
        """
        This is called in the app() as a main logic.
        """
        ctx.help_option_names = ['--help', '-h']
        ctx.obj = config

    def complete_experiments(ctx: typer.Context, incomplete: str):
        experiments = ctx.params.get("experiments") or []
        print(incomplete)
        for exp in config.list_all_experiments:
            if exp.startswith(incomplete) and exp not in experiments:
                yield exp                  

    @typer_app.command(name="ls")
    def list_command(
            ctx: typer.Context,
            collapse: Annotated[bool, typer.Option("--collapse", "-c", help="Collapses list, showing only experiments")] = False,
            verbose: Annotated[bool, typer.Option("--verbose", "-v", help="Shows hyperparameters for each run")] = False,
            promoted: Annotated[bool, typer.Option("--promoted", "-p", help="Shows promoted experiments instead of common (unpromoted) ones")] = False,
            experiments: Annotated[Optional[List[str]], typer.Argument(help="""Experiments ("all" for deleting all experiments)""", autocompletion=complete_experiments)] = None
    ):
        """
        List experiments/runs

        [options]
        --collapse: Collapses list, showing only experiments
        --show-param: shows parameters of the experiment
        --promoted: shows promoted experiments instead of common (unpromoted) ones

        [arguments]
        experiments: list of experiment names to list; if not given, list all experiments.

        """
        config = ctx.obj
        try:
            if promoted: #show promoted experiments
                config.list_all_experiments = sorted([exp for exp in os.listdir(config.results_dir)])
                config.logs_dir = config.results_dir

            # check if the given experiments exist as experiments in the database
            if not experiments:
                # list all experiments
                experiments = config.list_all_experiments
                
            experiments = parse_experiments_runs(config, experiments, only_ckpt=False, list_all_runs_default=True, get_paths_p=False)

            print_exp_tree(config, experiments, collapse=collapse, verbose=verbose)
        except XpManagerError as e:
            print(Panel(str(e), title="Error", border_style="red", expand=False))
            raise typer.Exit(code=1)

    @typer_app.command(name="del")
    def del_command(
            ctx: typer.Context,
            force: Annotated[bool, typer.Option("--force", "-f", help="Deletes without asking questions")] = False,
            perm_remove: bool = typer.Option(False, "--perm-remove", "-R", help="Permanently removing rather than trashing"),
            only_checkpoints: bool = typer.Option(False, "--only-checkpoints", "-C", help="Deletes only checkpoints, leaving experiment"),
            experiments: Annotated[Optional[List[str]], typer.Argument(help="""Experiments ("all" for deleting all experiments)""", autocompletion=complete_experiments)] = None
    ):
        """
        Trash experiments/runs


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
        config = ctx.obj
        try:
            if not experiments:
                raise InvalidInputError("No experiments provided. Please provide at least one experiment or use 'all'.")
            if "all" in experiments:
                # list all experiments
                experiments = sorted([exp for exp in os.listdir(config.logs_dir) if os.path.isdir(os.path.join(config.logs_dir, exp))])
                
            
            del_tree, del_paths = parse_experiments_runs(config, experiments, only_ckpt=only_checkpoints)

            # show what will be deleted and ask to continue, unless --force is called
            if force:
                 trash_paths(del_paths, permdel_p=perm_remove)
            else:
                if only_checkpoints:
                    print('[red]CHECKPOINTS of the following experiments/runs will be deleted:[/red]')
                else:
                    print('[red]The following experiments/runs will be deleted:[/red]')
                print_exp_tree(config, del_tree)
                if y_or_n("Proceed?"):
                     trash_paths(del_paths, permdel_p=perm_remove)
                else:
                    raise InvalidInputError("Operation cancelled.")
        except XpManagerError as e:
            print(Panel(str(e), title="Error", border_style="red", expand=False))
            raise typer.Exit(code=1)

    @typer_app.command(name="clear")
    def clear_command(ctx: typer.Context):
        """ Deletes plots from the temporary plots directory
        """
        config = ctx.obj
        try:
            # Get a list of all PDF files in the directory
            pdf_files = [file for file in os.listdir(config.tmp_dir) if file.endswith('.pdf')]

             # Check if there are any PDF files
            if not pdf_files:
                raise FileNotFoundError(f"No PDF files found in the directory {config.tmp_dir}.")

            print(f"PDF files to be deleted:")
            for file in pdf_files:
                print(f"  {file}")

            # Confirm
            if not y_or_n(f"Proceed?"):
                raise InvalidInputError("Operation cancelled.")

            # Delete all PDF files
            for file in pdf_files:
                os.remove(os.path.join(config.tmp_dir, file))
        except (XpManagerError, FileNotFoundError) as e:
            print(Panel(str(e), title="Error", border_style="red", expand=False))
            raise typer.Exit(code=1)

    @typer_app.command(name="promote")
    def promote_command(
            ctx: typer.Context,
            force: Annotated[bool, typer.Option("--force", "-f", help="Deletes without asking questions")] = False,
            experiments: Annotated[Optional[List[str]], typer.Argument(help="""Experiments ("all" for deleting all experiments)""", autocompletion=complete_experiments)] = None
    ):
        """
        Copy experiments/runs to the results folder

       [Args]
        experiments: list of experiment/runs  to delete.
        """
        config = ctx.obj
        try:
            if not experiments:
                raise InvalidInputError("No experiments provided. Please provide at least one experiment or use 'all'.")
            tree, paths = parse_experiments_runs(config, experiments)

            # show what will be promoted and ask to continue, unless --force is called
            if force:
                 promote_paths(config, paths)
            else:
                print(f'[red]The following experiments/runs will be promoted to {config.results_dir}:[/red]')
                print_exp_tree(config, tree)
                if y_or_n("Proceed?"):
                     promote_paths(config, paths)
                else:
                    raise InvalidInputError("Operation cancelled.")
        except XpManagerError as e:
            print(Panel(str(e), title="Error", border_style="red", expand=False))
            raise typer.Exit(code=1)

    def print_exp_tree(config, tree, collapse=False, verbose=False):
        """ Print tree of experiments and runs

        [Args]
        tree (dict): {'name': str, 'runs': list of strings}
        verbose (bool): show run parameters
        
        """
        dict_tree = {}
        for exp in tree:
            exp_name = f"[blue]{exp['name']}[/blue]"
            if not collapse:
                run_dict_tree = {}
                for run in exp['runs']:
                    run_path = os.path.join(config.logs_dir, exp['name'], run)
                    meta_file_path = os.path.join(run_path, 'meta.yaml')
                    metrics_file_path = os.path.join(run_path, 'metrics.csv')
                    ckpt_file_path = os.path.join(run_path, 'checkpoints')
                    if os.path.exists(meta_file_path) and os.path.exists(metrics_file_path):
                        info = process_meta_data(meta_file_path, metrics_file_path)
                        details = parse_details(config, info['status'],
                                                info['duration'],
                                                ckpt_file_path,
                                                info['created'])
                        run_print = run + details
                    else:
                        run_print = run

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
                indent_space = '│' + ' ' * 7
            else:
                indent_space = ' ' * 8
            if info:
                for key, value in info.items():
                    output.append(f"{key}: {value}")
            output = f"\n{indent_space}".join(output)
            return output
        else:
            return None

    @typer_app.command(name="manager")
    def manager_command(
        ctx: typer.Context,
        debug: Annotated[bool, typer.Option("--debug", help="Exit after loading.")] = False
    ):
        """ Launch the TUI manager."""
        config = ctx.obj
        try:
            experiments = config.list_all_experiments
            experiments_data = parse_experiments_runs(config, experiments, only_ckpt=False, list_all_runs_default=True, get_paths_p=False)
            tui_main(experiments_data, debug=debug)
        except XpManagerError as e:
            print(Panel(str(e), title="Error", border_style="red", expand=False))
            raise typer.Exit(code=1)

    typer_app()
