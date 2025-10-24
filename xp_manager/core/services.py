import os
import shutil
import subprocess
from pathlib import Path
from typing import List, Any
from rich import print

from xp_manager.core.exceptions import (
    XpManagerError,
    InvalidInputError,
    ExperimentNotFoundError
)
from xp_manager.core.data_models import Experiment, Run
from xp_manager.config import AppConfig
from xp_manager.core.datastore import get_experiments # To resolve paths


def _generate_experiment_paths(
    config: AppConfig,
    experiments: List[Experiment],
    only_ckpt: bool = False,
    only_artifacts: bool = False
) -> List[Path]:
    """
    Generates absolute file paths for experiments and runs based on Experiment objects.

    Args:
        config: The application configuration object.
        experiments (List[Experiment]): List of Experiment objects.
        only_ckpt (bool): If true, append checkpoint to paths.
        only_artifacts (bool): If true, append artifacts to paths.

    Returns:
        list: The list of generated paths.
    """
    if only_ckpt and only_artifacts:
        raise InvalidInputError("Cannot specify both --only-checkpoints and --only-artifacts.")

    paths: List[Path] = []
    for exp in experiments:
        if exp.runs:
            for run in exp.runs:
                if only_ckpt:
                    ckpt_path = run.path / "checkpoints"
                    if ckpt_path.exists():
                        paths.append(ckpt_path)
                elif only_artifacts:
                    artifacts_path = run.path / "artifacts"
                    if artifacts_path.exists():
                        paths.append(artifacts_path)
                else:
                    paths.append(run.path)
        else:
            # If no specific runs are selected for an experiment, consider the whole experiment
            if only_ckpt:
                # Find all checkpoint paths within this experiment
                for run_dir in exp.path.iterdir():
                    if run_dir.is_dir():
                        ckpt_path = run_dir / "checkpoints"
                        if ckpt_path.exists():
                            paths.append(ckpt_path)
            elif only_artifacts:
                # Find all artifact paths within this experiment
                for run_dir in exp.path.iterdir():
                    if run_dir.is_dir():
                        artifacts_path = run_dir / "artifacts"
                        if artifacts_path.exists():
                            paths.append(artifacts_path)
            else:
                paths.append(exp.path)

    if only_ckpt and not paths:
        raise ExperimentNotFoundError('The experiment(s) have no checkpoints to be removed')
    if only_artifacts and not paths:
        raise ExperimentNotFoundError('The experiment(s) have no artifacts to be removed')

    return paths

def _y_or_n(prompt: str) -> bool:
    """ Simple y or n question predicate. only return True if y or yes is input.

    [Args]
    Prompt (str): Question posed before (y/N)

    """
    while True:
        answer = input(prompt + " (y/N): ").strip().lower()
        if answer in ('y', 'yes'):
            return True
        elif answer in ('n', 'no'):
            return False
        # else, loop again for invalid input

def _trash_paths(paths: List[Path], permdel_p: bool = False):
    """ Sends files to Trash using trash-cli if possible

    [Args]
    paths (list): list of paths (Path objects)
    permdel_p (bool): if True, permanently deletes paths, rather than trashing them.

    """
    if permdel_p:
        for path in paths:
            if path.is_dir():
                shutil.rmtree(path)
            else:
                os.remove(path)
    elif shutil.which('trash'):
        arguments = ' '.join([str(p) for p in paths])
        os.system('trash ' + arguments)
    

def delete_experiments(
    config: AppConfig,
    experiment_input: List[str],
    force: bool = False,
    perm_remove: bool = False,
    only_checkpoints: bool = False,
    only_artifacts: bool = False
):
    """
    Deletes specified experiments or runs.

    Args:
        config: The application configuration object.
        experiment_input (List[str]): List of experiment/run strings to delete.
        force (bool): If True, deletes without asking for confirmation.
        perm_remove (bool): If True, permanently removes rather than trashing.
        only_checkpoints (bool): If True, deletes only checkpoints.
        only_artifacts (bool): If True, deletes only artifacts.
    """
    if not experiment_input:
        raise InvalidInputError("No experiments provided. Please provide at least one experiment or use 'all'.")

    # Resolve the experiments and runs to be deleted
    # Use get_experiments from datastore to get structured data
    experiments_to_delete = get_experiments(config, experiment_input, list_all_runs_default=True)

    # Generate the actual file paths
    del_paths = _generate_experiment_paths(config, experiments_to_delete, only_ckpt=only_checkpoints, only_artifacts=only_artifacts)

    if not del_paths:
        print("[yellow]No matching experiments or runs found for deletion.[/yellow]")
        return

    # Show what will be deleted and ask to continue, unless --force is called
    if force:
        _trash_paths(del_paths, permdel_p=perm_remove)
    else:
        if only_checkpoints:
            print('[red]CHECKPOINTS of the following experiments/runs will be deleted:[/red]')
        elif only_artifacts:
            print('[red]ARTIFACTS of the following experiments/runs will be deleted:[/red]')
        else:
            print('[red]The following experiments/runs will be deleted:[/red]')

        # For display, we can reuse the Experiment objects but only show relevant parts
        # Or, we can pass the resolved experiments to a display utility
        # For now, let's just list the paths for confirmation
        for p in del_paths:
            print(f"  - {p}")

        if _y_or_n("Proceed?"):
            _trash_paths(del_paths, permdel_p=perm_remove)
        else:
            raise InvalidInputError("Operation cancelled.")



def promote_experiments(
    config: AppConfig,
    experiment_input: List[str],
    force: bool = False,
    with_checkpoints: bool = False,
    with_artifacts: bool = False
):
    """
    Promotes specified experiments or runs to the results folder.

    Args:
        config: The application configuration object.
        experiment_input (List[str]): List of experiment/run strings to promote.
        force (bool): If True, promotes without asking for confirmation.
        with_checkpoints (bool): If True, includes checkpoints in the promotion.
        with_artifacts (bool): If True, includes artifacts in the promotion.
    """
    if not experiment_input:
        raise InvalidInputError("No experiments provided. Please provide at least one experiment.")

    # Resolve the experiments and runs to be promoted
    experiments_to_promote = get_experiments(config, experiment_input, list_all_runs_default=True)

    # Generate the actual file paths
    promote_paths_list = _generate_experiment_paths(config, experiments_to_promote, only_ckpt=False)

    if not promote_paths_list:
        print("[yellow]No matching experiments or runs found for promotion.[/yellow]")
        return

    def ignore_func(directory: Path, contents: List[str]) -> List[str]:
        ignored = []
        if not with_checkpoints:
            if 'checkpoints' in contents:
                ignored.append('checkpoints')
        
        promote_defaults = config.get_command_defaults('promote')
        promote_artifacts_default = promote_defaults.get('promote_artifacts_default', False)
        
        if not with_artifacts and not promote_artifacts_default:
             if 'artifacts' in contents:
                ignored.append('artifacts')
        
        return ignored

    if force:
        for source_path in promote_paths_list:
            relative_path = source_path.relative_to(config.logs_dir)
            destination_path = config.results_dir / relative_path
            if destination_path.exists():
                print(f"[yellow]Warning: Destination {destination_path} already exists. Skipping.[/yellow]")
                continue
            shutil.copytree(source_path, destination_path, ignore=ignore_func)
    else:
        print(f'[red]The following experiments/runs will be promoted to {config.results_dir}:[/red]')
        for p in promote_paths_list:
            print(f"  - {p}")

        if _y_or_n("Proceed?"):
            for source_path in promote_paths_list:
                relative_path = source_path.relative_to(config.logs_dir)
                destination_path = config.results_dir / relative_path
                if destination_path.exists():
                    print(f"[yellow]Warning: Destination {destination_path} already exists. Skipping.[/yellow]")
                    continue
                shutil.copytree(source_path, destination_path, ignore=ignore_func)
        else:
            raise InvalidInputError("Operation cancelled.")