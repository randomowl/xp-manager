import typer
from typing_extensions import Annotated, List, Optional
from rich import print
from rich.panel import Panel
from rich.text import Text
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
from pathlib import Path
from .picker import run_picker
from .tui import tui_main
from .plot_tui import plot_tui_main
from .plots import generate_and_save_plot
from .core.datastore import get_experiments
from .core.services import delete_experiments, promote_experiments
from .core.data_models import Experiment, Run
from .core.utils import print_tree # Keep print_tree for now, will adapt print_exp_tree to use it
from .config import AppConfig
from .core.exceptions import (
    XpManagerError,
    ExperimentNotFoundError,
    RunNotFoundError,
    InvalidInputError,
    ConfigError,
)

def y_or_n(question: str) -> bool:
    """
    asks a y or n question
    """
    while True:
        response = input(f'{question} [y/n]: ').lower()
        if response in ['y', 'yes']:
            return True
        elif response in ['n', 'no']:
            return False
        else:
            print('Invalid response. Please enter y or n.')

def app():
    config = AppConfig()
    typer_app = typer.Typer(
        no_args_is_help=True, 
        help='XP Experiment Manager: Facilities to manage experiments, such as listing/ deleting experiments and their runs, monitoring metrics through plots, and much more.\n\n',
        context_settings={"help_option_names": ["--help", "-h"]},
    )

    @typer_app.callback()
    def main(ctx: typer.Context, promoted: Annotated[bool, typer.Option("--promoted", "-p", help="Shows promoted experiments instead of common (unpromoted) ones")] = False):
        """
        This is called in the app() as a main logic.
        """
        config.promoted_mode = promoted
        ctx.obj = config



    def _complete_experiments_and_runs(ctx: typer.Context, incomplete: str):
        config = ctx.obj or AppConfig()
        experiments = get_experiments(config, list_all_runs_default=True, promoted_mode=config.promoted_mode)
        
        completions = []
        for exp in experiments:
            if exp.name.startswith(incomplete):
                completions.append(exp.name)
            for run in exp.runs:
                run_str = f"{exp.name}/{run.name}"
                if run_str.startswith(incomplete):
                    completions.append(run_str)
        return completions

    def _complete_runs_only(ctx: typer.Context, incomplete: str):
        config = ctx.obj or AppConfig()
        experiments = get_experiments(config, list_all_runs_default=True, promoted_mode=config.promoted_mode)
        
        completions = []
        for exp in experiments:
            for run in exp.runs:
                run_str = f"{exp.name}/{run.name}"
                if run_str.startswith(incomplete):
                    completions.append(run_str)
        return completions

    @typer_app.command(name="ls")
    def list_command(
            ctx: typer.Context,
            collapse: Annotated[bool, typer.Option("--collapse", "-c", help="Collapses list, showing only experiments")] = False,
            show_params: Annotated[Optional[str], typer.Option("--show-params", "-s", help="Shows hyperparameters for each run, e.g. --show-params all or --show-params lr,batch_size")] = None,
            sort_by: Annotated[Optional[str], typer.Option("--sort-by", help="Sorts runs by a metric, e.g. --sort-by val_acc")] = None,
            query: Annotated[Optional[str], typer.Option("--query", "-q", help="Filters runs based on hyperparameter expression, e.g. --query \"optimizer == 'Adam' and lr > 0.001\"")] = None,
            experiments: Annotated[Optional[List[str]], typer.Argument(help="""Experiments ("all" for deleting all experiments)""", autocompletion=_complete_experiments_and_runs)] = None
    ):
        """
        List experiments and their runs.

        Supports pattern matching for experiment names and listing specific runs using `exp_name/run_name`.
        """
        config = ctx.obj
        try:
            if show_params is None:
                command_defaults = config.get_command_defaults('ls')
                show_params = command_defaults.get('show_params')

            experiments_data = get_experiments(config, experiments, list_all_runs_default=True, promoted_mode=config.promoted_mode, sort_by=sort_by, query=query)
            print_exp_tree(config, experiments_data, collapse=collapse, show_params=show_params)
        except XpManagerError as e:
            print(Panel(str(e), title="Error", border_style="red", expand=False))
            raise typer.Exit(code=1)

    @typer_app.command(name="del")
    def del_command(
            ctx: typer.Context,
            force: Annotated[bool, typer.Option("--force", "-f", help="Deletes without asking questions")] = False,
            perm_remove: bool = typer.Option(False, "--perm-remove", "-R", help="Permanently removing rather than trashing"),
            only_checkpoints: bool = typer.Option(False, "--only-checkpoints", "-C", help="Deletes only checkpoints, leaving experiment"),
            only_artifacts: Annotated[bool, typer.Option("--only-artifacts", "-A", help="Deletes only artifacts, leaving experiment")] = False,
            experiments: Annotated[Optional[List[str]], typer.Argument(help="""Experiments ("all" for deleting all experiments)""", autocompletion=_complete_experiments_and_runs)] = None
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
                experiments = run_picker(config.list_all_experiments, "Select experiments to delete", multi=True)
            
            if experiments:
                delete_experiments(config, experiments, force, perm_remove, only_checkpoints, only_artifacts)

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
            with_checkpoints: Annotated[bool, typer.Option("--with-checkpoints", "-C", help="Overrides the default and includes the `checkpoints` directory in the promotion.")] = False,
            with_artifacts: Annotated[bool, typer.Option("--with-artifacts", "-A", help="Overrides the default and includes the `artifacts` directory in the promotion.")] = False,
            experiments: Annotated[Optional[List[str]], typer.Argument(help="""Experiments ("all" for deleting all experiments)""", autocompletion=_complete_experiments_and_runs)] = None
    ):
        """
        Copy experiments/runs to the results folder

       [Args]
        experiments: list of experiment/runs  to delete.
        """
        config = ctx.obj
        try:
            if not experiments:
                experiments = run_picker(config.list_all_experiments, "Select experiments to promote", multi=True)
            promote_experiments(config, experiments, force, with_checkpoints, with_artifacts)
        except XpManagerError as e:
            print(Panel(str(e), title="Error", border_style="red", expand=False))
            raise typer.Exit(code=1)

    @typer_app.command(name="plot")
    def plot_command(
        ctx: typer.Context,
        experiment_run: Annotated[Optional[str], typer.Argument(help="Experiment/run to plot, e.g. experiment_name/run_name", autocompletion=_complete_runs_only)] = None,
        export: Annotated[Optional[str], typer.Option("--export", "-x", help="Export plot to a file")] = None,
        metrics: Annotated[Optional[str], typer.Option("--metrics", "-m", help="Metrics to plot, comma-separated")] = None,
        debug: Annotated[bool, typer.Option("--debug", help="Exit after loading.")] = False,
        gui: Annotated[bool, typer.Option("--gui", "-g", help="Display plot using Matplotlib GUI instead of TUI.")] = False
    ):
        """
        Plot metrics for experiments/runs.

        If no metric is specified with -m/--metrics, the first available metric
        in the metrics.csv file (excluding X-axis candidates like 'epoch' or 'step')
        will be plotted by default.
        """
        config = ctx.obj
        try:
            if not experiment_run:
                experiments = get_experiments(config, list_all_runs_default=True, promoted_mode=config.promoted_mode)
                experiment_names = [exp.name for exp in experiments]
                experiment_run = run_picker(experiment_names, "Select an experiment/run to plot")

            if experiment_run:
                if isinstance(experiment_run, list):
                    experiments_data = get_experiments(config, experiment_run, list_all_runs_default=True, promoted_mode=config.promoted_mode)
                else:
                    experiments_data = get_experiments(config, [experiment_run], list_all_runs_default=True, promoted_mode=config.promoted_mode)
                
                if not metrics:
                    command_defaults = config.get_command_defaults('plot')
                    metrics = command_defaults.get('metrics')

                if gui:
                    display_matplotlib_plot(config, experiments_data, metrics, config.plot_xlabel, config.plot_x_axis_candidates)
                elif export:
                    if export == True: # Flag present but no value
                        export_path = config.get_command_defaults('plot').get('export')
                        if not export_path:
                            export_path = typer.prompt("Enter path to export plot")
                    else:
                        export_path = export
                    
                    if not export_path:
                        raise InvalidInputError("No export path provided.")
                    
                    command_str = "xp plot " + " ".join(sys.argv[2:])
                    generate_and_save_plot(
                        experiments_data, 
                        metrics, 
                        export_path, 
                        command_str, 
                        Path(config.project_base_dir),
                        config.plot_xlabel,
                        config.plot_x_axis_candidates
                    )
                    print(f"Plot exported to {export_path}")
                else:
                    plot_tui_main(experiments_data, metrics=metrics, debug=debug)

        except XpManagerError as e:
            print(Panel(str(e), title="Error", border_style="red", expand=False))
            raise typer.Exit(code=1)

    def display_matplotlib_plot(config: AppConfig, experiments: List[Experiment], metrics: Optional[str], plot_xlabel: str, plot_x_axis_candidates: List[str]):
        """
        Generates and displays a plot of metrics for given experiments using Matplotlib.
        """
        generate_and_save_plot(
            experiments, 
            metrics, 
            None, 
            "", 
            Path(config.project_base_dir), 
            plot_xlabel, 
            plot_x_axis_candidates, 
            display_only=True
        )


    @typer_app.command(name="folder")
    def folder_command(
            ctx: typer.Context,
            experiment_run: Annotated[Optional[str], typer.Argument(help="Experiment/run to open the folder, e.g. experiment_name/run_name", autocompletion=_complete_runs_only)] = None,
            gui: Annotated[bool, typer.Option("--gui", "-g", help="Opens the folder in the system\'s file explorer")] = False,
    ):
        """
        Opens the folder of an experiment/run
        """
        config = ctx.obj
        try:
            if not experiment_run:
                experiments = get_experiments(config, list_all_runs_default=True)
                experiment_names = [exp.name for exp in experiments]
                experiment_run = run_picker(experiment_names, "Select an experiment/run")

            if experiment_run:
                # For now, we only support opening the experiment folder, not a specific run
                if isinstance(experiment_run, list):
                    experiments_data = get_experiments(config, experiment_run, list_all_runs_default=True)
                else:
                    experiments_data = get_experiments(config, [experiment_run], list_all_runs_default=True)
                if experiments_data:
                    exp_path = experiments_data[0].path
                    if gui:
                        command_defaults = config.get_command_defaults('folder')
                        gui_command = command_defaults.get('gui_command')
                        if gui_command:
                            subprocess.Popen([gui_command, str(exp_path)])
                        else:
                            if sys.platform == "win32":
                                # For Windows, os.startfile is non-blocking by default
                                os.startfile(exp_path)
                            elif sys.platform == "darwin":
                                subprocess.Popen(["open", str(exp_path)])
                            else:
                                subprocess.Popen(["xdg-open", str(exp_path)])
                    else:
                        print(str(exp_path))

        except XpManagerError as e:
            print(Panel(str(e), title="Error", border_style="red", expand=False))
            raise typer.Exit(code=1)

    def print_exp_tree(config: AppConfig, experiments: List[Experiment], collapse: bool = False, show_params: Optional[str] = None):
        """ Print tree of experiments and runs

        [Args]
        experiments (List[Experiment]): List of Experiment objects
        show_params (Optional[str]): show run parameters. Can be 'all' or a comma-separated list of param names.
        
        """
        dict_tree = {}
        ls_config = config.get_command_defaults('ls')
        run_format = ls_config.get('run_format', "{status} {duration} {checkpoints}{checkpoints_count} {artifacts}{artifacts_count} {created}")

        experiment_name_widget_config = ls_config.get('experiment_name', {})
        exp_name_color = experiment_name_widget_config.get('color', 'blue')

        hyperparam_widget_config = ls_config.get('hyperparam', {})
        hyperparam_name = hyperparam_widget_config.get('name', '')
        hyperparam_color = hyperparam_widget_config.get('color', 'magenta')
        hyperparam_prefix = hyperparam_widget_config.get('prefix', '')

        status_widget_config = ls_config.get('status', {})
        status_map = status_widget_config.get('map', {})
        status_colors_config = {
            "finished": status_widget_config.get('finished_color', 'green'),
            "running": status_widget_config.get('running_color', 'yellow'),
            "failed": status_widget_config.get('failed_color', 'red'),
            "unknown": status_widget_config.get('unknown_color', 'gray'),
        }

        duration_widget_config = ls_config.get('duration', {})
        duration_prefix = duration_widget_config.get('prefix', '')
        duration_color = duration_widget_config.get('color', 'none')

        checkpoints_widget_config = ls_config.get('checkpoints', {})
        checkpoints_prefix = checkpoints_widget_config.get('prefix', ' ')
        checkpoints_color = checkpoints_widget_config.get('color', 'blue')

        artifacts_widget_config = ls_config.get('artifacts', {})
        artifacts_prefix = artifacts_widget_config.get('prefix', ' ')
        artifacts_color = artifacts_widget_config.get('color', 'cyan')

        created_widget_config = ls_config.get('created', {})
        created_prefix = created_widget_config.get('prefix', ' ')
        created_color = created_widget_config.get('color', 'none')

        metric_widget_config = ls_config.get('metric', {})
        metric_name = metric_widget_config.get('name', '')
        metric_color = metric_widget_config.get('color', 'yellow')

        for exp in experiments:
            exp_name = f"[{exp_name_color}]{exp.name}[/{exp_name_color}]"
            if not collapse:
                run_dict_tree = {}
                for run in exp.runs:
                    # Build conditional display strings
                    status = status_map.get(run.status, run.status)
                    status_color = status_colors_config.get(run.status)
                    if status_color:
                        status = f"[{status_color}]{status}[/{status_color}]"

                    duration = f"[{duration_color}]{duration_prefix}{run.duration}[/{duration_color}]" if run.duration and run.duration != "N/A" else ""

                    checkpoints = f"[{checkpoints_color}]{checkpoints_prefix}{run.checkpoint_size}[/{checkpoints_color}]" if run.checkpoint_size else ""
                    checkpoints_count = ""
                    if checkpoints_widget_config.get('show_count', False) and run.num_checkpoints is not None:
                        checkpoints_count = f"[{checkpoints_color}] ({run.num_checkpoints})[/{checkpoints_color}]"

                    artifacts = f"[{artifacts_color}]{artifacts_prefix}{run.artifact_size}[/{artifacts_color}]" if run.artifact_size else ""
                    artifacts_count = ""
                    if artifacts_widget_config.get('show_count', False) and run.num_artifacts is not None:
                        artifacts_count = f"[{artifacts_color}] ({run.num_artifacts})[/{artifacts_color}]"

                    created = f"[{created_color}]{created_prefix}{run.created}[/{created_color}]" if run.created and run.created != "N/A" else ""

                    hyperparam = ""
                    if hyperparam_name:
                        if run.hyperparameters and hyperparam_name in run.hyperparameters:
                            hyperparam = f"[{hyperparam_color}]{hyperparam_name}={run.hyperparameters[hyperparam_name]}[/{hyperparam_color}]"
                        # If hyperparam_name is set but not found in run.hyperparameters, display nothing.
                        # else: hyperparam remains an empty string

                    metric = ""
                    if run.metric is not None and metric_name:
                        metric = f"[{metric_color}]{metric_name}={run.metric:.4f}[/{metric_color}]"

                    format_context = {
                        "status": status,
                        "duration": duration,
                        "checkpoints": checkpoints,
                        "checkpoints_count": checkpoints_count,
                        "artifacts": artifacts,
                        "artifacts_count": artifacts_count,
                        "created": created,
                        "hyperparam": hyperparam,
                        "metric": metric,
                    }
                    
                    # Format the run details string and clean up extra spaces
                    formatted_details = run_format.format(**format_context)



                    run_print = run.name + ": " + formatted_details
                    
                    if show_params and run.hyperparameters:
                        output = []
                        indent_space = '│' + ' ' * 7 # Default indent
                        
                        params_to_show = []
                        if show_params == 'all':
                            params_to_show = run.hyperparameters.keys()
                        else:
                            params_to_show = [p.strip() for p in show_params.split(',')]

                        for key in params_to_show:
                            value = run.hyperparameters.get(key, "N/A")
                            output.append(f"{key}: {value}")

                        hparams_str = f"\n{indent_space}".join(output)
                        run_dict_tree[run_print] = hparams_str
                    else:
                        run_dict_tree[run_print] = {}

                dict_tree[exp_name] = run_dict_tree
            else:
                dict_tree[exp_name] = {}

        print_tree(dict_tree)

    @typer_app.command(name="manager")
    def manager_command(
        ctx: typer.Context,
        debug: Annotated[bool, typer.Option("--debug", help="Exit after loading.")] = False
    ):
        """ Launch the TUI manager."""
        config = ctx.obj
        try:
            experiments_data = get_experiments(config, list_all_runs_default=True)
            tui_main(experiments_data, debug=debug)
        except XpManagerError as e:
            print(Panel(str(e), title="Error", border_style="red", expand=False))
            raise typer.Exit(code=1)

    artifact_app = typer.Typer(name="artifact", help="Manage experiment artifacts.")

    @artifact_app.command(name="ls")
    def artifact_ls_command(
        ctx: typer.Context,
        experiment_run: Annotated[Optional[str], typer.Argument(help="Experiment/run to list artifacts from, e.g. experiment_name/run_name", autocompletion=_complete_runs_only)] = None,
    ):
        """
        List artifacts for a given run.
        """
        config = ctx.obj
        try:
            if not experiment_run:
                experiments = get_experiments(config, list_all_runs_default=True, promoted_mode=config.promoted_mode)
                # Create a list of experiment/run strings
                experiment_run_list = []
                for exp in experiments:
                    for run in exp.runs:
                        experiment_run_list.append(f"{exp.name}/{run.name}")
                experiment_run = run_picker(experiment_run_list, "Select an experiment/run to list artifacts from")

            if experiment_run:
                if isinstance(experiment_run, list):
                    experiment_run = experiment_run[0] # Ensure single selection
                
                match = re.match(r"([^/]+)/([^/]+)", experiment_run)
                if not match:
                    raise InvalidInputError(f"Invalid experiment/run format: {experiment_run}")
                
                exp_name, run_name = match.groups()
                experiments_data = get_experiments(config, [exp_name], list_all_runs_default=True, promoted_mode=config.promoted_mode)
                
                if not experiments_data:
                    raise ExperimentNotFoundError(f"Experiment '{exp_name}' not found.")
                
                run = next((r for r in experiments_data[0].runs if r.name == run_name), None)
                
                if not run:
                    raise RunNotFoundError(f"Run '{run_name}' not found in experiment '{exp_name}'.")
                
                artifacts_path = Path(run.path) / "artifacts"
                
                if not artifacts_path.is_dir():
                    print(f"No artifacts found for {experiment_run}")
                    return

                print(f"Artifacts for {experiment_run}:")
                eza_path = shutil.which("eza")
                exa_path = shutil.which("exa")

                if eza_path:
                    subprocess.run([eza_path, "-al", "--header", "--icons", "--group-directories-first", str(artifacts_path)])
                elif exa_path:
                    subprocess.run([exa_path, "-al", "--header", "--icons", "--group-directories-first", str(artifacts_path)])
                else:
                    subprocess.run(["ls", "-Al", "--group-directories-first", "--color=auto", str(artifacts_path)])

        except XpManagerError as e:
            print(Panel(str(e), title="Error", border_style="red", expand=False))
            raise typer.Exit(code=1)

    @artifact_app.command(name="cat")
    def artifact_cat_command(
        ctx: typer.Context,
        experiment_run: Annotated[Optional[str], typer.Argument(help="Experiment/run to cat artifact from, e.g. experiment_name/run_name", autocompletion=_complete_runs_only)] = None,
        filename: Annotated[Optional[str], typer.Argument(help="Filename of the artifact to cat")] = None,
    ):
        """
        Display the content of an artifact.
        """
        config = ctx.obj
        try:
            if not experiment_run:
                experiments = get_experiments(config, list_all_runs_default=True, promoted_mode=config.promoted_mode)
                experiment_run_list = []
                for exp in experiments:
                    for run in exp.runs:
                        experiment_run_list.append(f"{exp.name}/{run.name}")
                experiment_run = run_picker(experiment_run_list, "Select an experiment/run")

            if not experiment_run:
                return

            if isinstance(experiment_run, list):
                experiment_run = experiment_run[0]

            match = re.match(r"([^/]+)/([^/]+)", experiment_run)
            if not match:
                raise InvalidInputError(f"Invalid experiment/run format: {experiment_run}")

            exp_name, run_name = match.groups()
            experiments_data = get_experiments(config, [exp_name], list_all_runs_default=True, promoted_mode=config.promoted_mode)

            if not experiments_data:
                raise ExperimentNotFoundError(f"Experiment '{exp_name}' not found.")

            run = next((r for r in experiments_data[0].runs if r.name == run_name), None)

            if not run:
                raise RunNotFoundError(f"Run '{run_name}' not found in experiment '{exp_name}'.")

            artifacts_path = Path(run.path) / "artifacts"

            if not artifacts_path.is_dir():
                print(f"No artifacts found for {experiment_run}")
                return

            if not filename:
                artifacts = [f.name for f in artifacts_path.iterdir()]
                if not artifacts:
                    print(f"No artifacts found for {experiment_run}")
                    return
                filename = run_picker(artifacts, f"Select an artifact to display for {experiment_run}")

            if not filename:
                return
            
            if isinstance(filename, list):
                filename = filename[0]

            artifact_file = artifacts_path / filename

            if not artifact_file.is_file():
                raise FileNotFoundError(f"Artifact '{filename}' not found in {experiment_run}")

            if shutil.which("bat"):
                subprocess.run(["bat", str(artifact_file)])
            else:
                subprocess.run(["cat", str(artifact_file)])

        except XpManagerError as e:
            print(Panel(str(e), title="Error", border_style="red", expand=False))
            raise typer.Exit(code=1)

    typer_app.add_typer(artifact_app)
    typer_app()
