import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path
from typing import List

from xp_manager.core.services import _y_or_n, _generate_experiment_paths, _trash_paths, delete_experiments, promote_experiments
from xp_manager.core.exceptions import InvalidInputError, ExperimentNotFoundError
from xp_manager.core.data_models import Experiment, Run
from xp_manager.config import AppConfig

# --- Tests for _y_or_n ---
def test_y_or_n_yes_input():
    with patch('builtins.input', return_value='y'):
        assert _y_or_n('Proceed?') is True

def test_y_or_n_no_input():
    with patch('builtins.input', return_value='n'):
        assert _y_or_n('Proceed?') is False

def test_y_or_n_yes_case_insensitive():
    with patch('builtins.input', return_value='Yes'):
        assert _y_or_n('Proceed?') is True

def test_y_or_n_no_case_insensitive():
    with patch('builtins.input', return_value='No'):
        assert _y_or_n('Proceed?') is False

def test_y_or_n_invalid_then_yes():
    with patch('builtins.input', side_effect=['invalid', 'y']):
        assert _y_or_n('Proceed?') is True

def test_y_or_n_invalid_then_no():
    with patch('builtins.input', side_effect=['invalid', 'n']):
        assert _y_or_n('Proceed?') is False

# --- Tests for _generate_experiment_paths ---

@pytest.fixture
def mock_config():
    config = MagicMock(spec=AppConfig)
    config.logs_dir = MagicMock(spec=Path)
    config.logs_dir.__str__.return_value = "/mock/logs"
    config.results_dir = MagicMock(spec=Path)
    config.results_dir.__str__.return_value = "/mock/results"
    config.get_command_defaults.return_value = {}
    return config

@pytest.fixture
def mock_path_factory():
    """Fixture to create mock Path objects with configurable behavior."""
    def _factory(path_str, is_dir=True, exists=True, iterdir_returns=None, **kwargs):
        mock_instance = MagicMock(spec=Path, **kwargs)
        mock_instance.__str__.return_value = path_str
        mock_instance.name = Path(path_str).name
        mock_instance.exists.return_value = exists
        mock_instance.is_dir.return_value = is_dir
        mock_instance.iterdir.return_value = iterdir_returns if iterdir_returns is not None else []

        def truediv_side_effect(other, **kwargs):
            new_path_str = f"{path_str}/{other}"
            # Default sub-paths to not exist unless explicitly configured later
            return _factory(new_path_str, exists=False, **kwargs)
        mock_instance.__truediv__.side_effect = truediv_side_effect

        def relative_to_side_effect(other):
            if isinstance(other, MagicMock):
                return Path(path_str).relative_to(Path(str(other)))
            return Path(path_str).relative_to(other)
        mock_instance.relative_to.side_effect = relative_to_side_effect

        return mock_instance
    return _factory

@pytest.fixture
def mock_experiment_with_runs(mock_path_factory):
    exp_path_str = "/mock/logs/exp1"
    run1_path_str = f"{exp_path_str}/run1"
    run2_path_str = f"{exp_path_str}/run2"

    mock_exp_path = mock_path_factory(exp_path_str)
    mock_run1_path = mock_path_factory(run1_path_str)
    mock_run2_path = mock_path_factory(run2_path_str)

    # Configure sub-paths to exist
    (mock_run1_path / "checkpoints").exists.return_value = True
    (mock_run1_path / "artifacts").exists.return_value = True
    (mock_run2_path / "checkpoints").exists.return_value = True
    (mock_run2_path / "artifacts").exists.return_value = True

    mock_exp = MagicMock(spec=Experiment)
    mock_exp.path = mock_exp_path
    mock_exp.runs = [
        MagicMock(spec=Run, path=mock_run1_path),
        MagicMock(spec=Run, path=mock_run2_path)
    ]
    return mock_exp

@pytest.fixture
def mock_experiment_without_runs(mock_path_factory):
    exp_path_str = "/mock/logs/exp_no_runs"
    mock_exp_path = mock_path_factory(exp_path_str)

    mock_run_dir1_path = mock_path_factory(f"{exp_path_str}/runA")
    mock_run_dir1_path.is_dir.return_value = True
    (mock_run_dir1_path / "checkpoints").exists.return_value = True
    (mock_run_dir1_path / "artifacts").exists.return_value = False

    mock_run_dir2_path = mock_path_factory(f"{exp_path_str}/runB")
    mock_run_dir2_path.is_dir.return_value = True
    (mock_run_dir2_path / "checkpoints").exists.return_value = False
    (mock_run_dir2_path / "artifacts").exists.return_value = True

    mock_exp_path.iterdir.return_value = [mock_run_dir1_path, mock_run_dir2_path]

    mock_exp = MagicMock(spec=Experiment)
    mock_exp.path = mock_exp_path
    mock_exp.runs = []
    return mock_exp

def test_generate_experiment_paths_invalid_input(mock_config, mock_path_factory):
    with pytest.raises(InvalidInputError, match="Cannot specify both --only-checkpoints and --only-artifacts."):
        _generate_experiment_paths(mock_config, [], only_ckpt=True, only_artifacts=True)

def test_generate_experiment_paths_basic_with_runs(mock_config, mock_experiment_with_runs, mock_path_factory):
    experiments = [mock_experiment_with_runs]
    paths = _generate_experiment_paths(mock_config, experiments)
    assert len(paths) == 2
    assert str(paths[0]) == "/mock/logs/exp1/run1"
    assert str(paths[1]) == "/mock/logs/exp1/run2"

def test_generate_experiment_paths_basic_without_runs(mock_config, mock_experiment_without_runs, mock_path_factory):
    experiments = [mock_experiment_without_runs]
    paths = _generate_experiment_paths(mock_config, experiments)
    assert len(paths) == 1
    assert str(paths[0]) == "/mock/logs/exp_no_runs"

def test_generate_experiment_paths_only_ckpt_with_runs(mock_config, mock_experiment_with_runs, mock_path_factory):
    experiments = [mock_experiment_with_runs]
    paths = _generate_experiment_paths(mock_config, experiments, only_ckpt=True)
    assert len(paths) == 2
    assert str(paths[0]) == "/mock/logs/exp1/run1/checkpoints"
    assert str(paths[1]) == "/mock/logs/exp1/run2/checkpoints"

def test_generate_experiment_paths_only_ckpt_without_runs(mock_config, mock_experiment_without_runs, mock_path_factory):
    experiments = [mock_experiment_without_runs]
    paths = _generate_experiment_paths(mock_config, experiments, only_ckpt=True)
    assert len(paths) == 1
    assert str(paths[0]) == "/mock/logs/exp_no_runs/runA/checkpoints"

def test_generate_experiment_paths_only_artifacts_with_runs(mock_config, mock_experiment_with_runs, mock_path_factory):
    experiments = [mock_experiment_with_runs]
    paths = _generate_experiment_paths(mock_config, experiments, only_artifacts=True)
    assert len(paths) == 2
    assert str(paths[0]) == "/mock/logs/exp1/run1/artifacts"
    assert str(paths[1]) == "/mock/logs/exp1/run2/artifacts"

def test_generate_experiment_paths_only_artifacts_without_runs(mock_config, mock_experiment_without_runs, mock_path_factory):
    experiments = [mock_experiment_without_runs]
    paths = _generate_experiment_paths(mock_config, experiments, only_artifacts=True)
    assert len(paths) == 1
    assert str(paths[0]) == "/mock/logs/exp_no_runs/runB/artifacts"

def test_generate_experiment_paths_no_ckpt_found(mock_config, mock_path_factory):
    mock_exp_path = mock_path_factory("/mock/logs/exp_no_ckpt", iterdir_returns=[])

    mock_exp = MagicMock(spec=Experiment)
    mock_exp.path = mock_exp_path
    mock_exp.runs = []

    with pytest.raises(ExperimentNotFoundError, match="The experiment\\(s\\) have no checkpoints to be removed"):
        _generate_experiment_paths(mock_config, [mock_exp], only_ckpt=True)

def test_generate_experiment_paths_no_artifacts_found(mock_config, mock_path_factory):
    mock_exp = MagicMock(spec=Experiment)
    mock_exp.path = mock_path_factory("/mock/logs/exp_no_artifacts", iterdir_returns=[])
    mock_exp.runs = []

    with pytest.raises(ExperimentNotFoundError, match="The experiment\\(s\\) have no artifacts to be removed"):
        _generate_experiment_paths(mock_config, [mock_exp], only_artifacts=True)

# --- Tests for _trash_paths ---
def test_trash_paths_permanent_deletion(mock_path_factory):
    mock_dir_path = mock_path_factory("/mock/logs/exp_to_delete", is_dir=True)
    mock_file_path = mock_path_factory("/mock/logs/exp_to_delete/file.txt", is_dir=False)
    paths_to_delete = [mock_dir_path, mock_file_path]

    with patch('xp_manager.core.services.shutil.rmtree') as mock_rmtree:
        with patch('xp_manager.core.services.os.remove') as mock_os_remove:
            _trash_paths(paths_to_delete, permdel_p=True)

            mock_rmtree.assert_called_once_with(mock_dir_path)
            mock_os_remove.assert_called_once_with(mock_file_path)

def test_trash_paths_with_trash_cli(mock_path_factory):
    mock_path1 = mock_path_factory("/mock/logs/exp1")
    mock_path2 = mock_path_factory("/mock/logs/exp2")
    paths_to_delete = [mock_path1, mock_path2]

    with patch('xp_manager.core.services.shutil.which', return_value="/usr/bin/trash") as mock_shutil_which:
        with patch('xp_manager.core.services.os.system') as mock_os_system:
            _trash_paths(paths_to_delete, permdel_p=False)

            mock_shutil_which.assert_called_once_with('trash')
            mock_os_system.assert_called_once_with('trash /mock/logs/exp1 /mock/logs/exp2')

def test_trash_paths_no_trash_cli(mock_path_factory):
    mock_path1 = mock_path_factory("/mock/logs/exp1")
    paths_to_delete = [mock_path1]

    with patch('xp_manager.core.services.shutil.which', return_value=None) as mock_shutil_which:
        with patch('xp_manager.core.services.os.system') as mock_os_system:
            _trash_paths(paths_to_delete, permdel_p=False)

            mock_shutil_which.assert_called_once_with('trash')
            mock_os_system.assert_not_called()

# --- Tests for delete_experiments ---

@pytest.fixture
def mock_experiments_to_delete(mock_path_factory):
    exp_path_str = "/mock/logs/exp_del"
    run_path_str = f"{exp_path_str}/run_del"

    mock_exp_path = mock_path_factory(exp_path_str)
    mock_run_path = mock_path_factory(run_path_str)

    mock_exp = MagicMock(spec=Experiment)
    mock_exp.path = mock_exp_path
    mock_exp.runs = [MagicMock(spec=Run, path=mock_run_path)]
    return [mock_exp]

def test_delete_experiments_invalid_input():
    mock_config = MagicMock(spec=AppConfig)
    with pytest.raises(InvalidInputError, match="No experiments provided. Please provide at least one experiment or use 'all'."):
        delete_experiments(mock_config, [])

def test_delete_experiments_forced_deletion(mock_config, mock_experiments_to_delete, mock_path_factory):
    experiment_input = ["exp_del"]
    mock_del_paths = [mock_path_factory("/mock/logs/exp_del/run_del")]

    with patch('xp_manager.core.services.get_experiments', return_value=mock_experiments_to_delete) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=mock_del_paths) as mock_generate_paths:
            with patch('xp_manager.core.services._trash_paths') as mock_trash_paths:
                with patch('xp_manager.core.services._y_or_n') as mock_y_or_n:
                    # Ensure destination path does not exist for this test
                    mock_dest_path = mock_path_factory("/mock/results/exp_prom/run_prom", exists=False)
                    with patch('xp_manager.core.services.Path', side_effect=lambda p, is_dir=True, exists=True: mock_dest_path if str(p) == str(mock_dest_path) else mock_path_factory(p, is_dir=is_dir, exists=exists)):
                        delete_experiments(mock_config, experiment_input, force=True)

                        mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                        mock_generate_paths.assert_called_once_with(mock_config, mock_experiments_to_delete, only_ckpt=False, only_artifacts=False)
                        mock_trash_paths.assert_called_once_with(mock_del_paths, permdel_p=False)
                        mock_y_or_n.assert_not_called()

def test_delete_experiments_with_confirmation_yes(mock_config, mock_experiments_to_delete, mock_path_factory):
    experiment_input = ["exp_del"]
    mock_del_paths = [mock_path_factory("/mock/logs/exp_del/run_del")]

    with patch('xp_manager.core.services.get_experiments', return_value=mock_experiments_to_delete) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=mock_del_paths) as mock_generate_paths:
            with patch('xp_manager.core.services._trash_paths') as mock_trash_paths:
                with patch('xp_manager.core.services._y_or_n', return_value=True) as mock_y_or_n:
                    with patch('xp_manager.core.services.print') as mock_rich_print:
                        delete_experiments(mock_config, experiment_input, force=False)

                        mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                        mock_generate_paths.assert_called_once_with(mock_config, mock_experiments_to_delete, only_ckpt=False, only_artifacts=False)
                        mock_y_or_n.assert_called_once_with("Proceed?")
                        mock_trash_paths.assert_called_once_with(mock_del_paths, permdel_p=False)
                        mock_rich_print.assert_any_call('[red]The following experiments/runs will be deleted:[/red]')
                        mock_rich_print.assert_any_call(f"  - {mock_del_paths[0]}")

def test_delete_experiments_with_confirmation_no(mock_config, mock_experiments_to_delete, mock_path_factory):
    experiment_input = ["exp_del"]
    mock_del_paths = [mock_path_factory("/mock/logs/exp_del/run_del")]

    with patch('xp_manager.core.services.get_experiments', return_value=mock_experiments_to_delete) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=mock_del_paths) as mock_generate_paths:
            with patch('xp_manager.core.services._trash_paths') as mock_trash_paths:
                with patch('xp_manager.core.services._y_or_n', return_value=False) as mock_y_or_n:
                    with patch('xp_manager.core.services.print') as mock_rich_print:
                        with pytest.raises(InvalidInputError, match="Operation cancelled."):
                            delete_experiments(mock_config, experiment_input, force=False)

                        mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                        mock_generate_paths.assert_called_once_with(mock_config, mock_experiments_to_delete, only_ckpt=False, only_artifacts=False)
                        mock_y_or_n.assert_called_once_with("Proceed?")
                        mock_trash_paths.assert_not_called()
                        mock_rich_print.assert_any_call('[red]The following experiments/runs will be deleted:[/red]')
                        mock_rich_print.assert_any_call(f"  - {mock_del_paths[0]}")

def test_delete_experiments_no_matching_found(mock_config):
    experiment_input = ["non_existent_exp"]

    with patch('xp_manager.core.services.get_experiments', return_value=[]) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=[]) as mock_generate_paths:
            with patch('xp_manager.core.services._trash_paths') as mock_trash_paths:
                with patch('xp_manager.core.services.print') as mock_rich_print:
                    delete_experiments(mock_config, experiment_input)

                    mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                    mock_generate_paths.assert_called_once_with(mock_config, [], only_ckpt=False, only_artifacts=False)
                    mock_rich_print.assert_called_once_with("[yellow]No matching experiments or runs found for deletion.[/yellow]")

def test_delete_experiments_only_checkpoints(mock_config, mock_experiments_to_delete, mock_path_factory):
    experiment_input = ["exp_del"]
    mock_del_paths = [mock_path_factory("/mock/logs/exp_del/run_del/checkpoints")]

    with patch('xp_manager.core.services.get_experiments', return_value=mock_experiments_to_delete) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=mock_del_paths) as mock_generate_paths:
            with patch('xp_manager.core.services._trash_paths') as mock_trash_paths:
                with patch('xp_manager.core.services._y_or_n', return_value=True) as mock_y_or_n:
                    with patch('xp_manager.core.services.print') as mock_rich_print:
                        delete_experiments(mock_config, experiment_input, only_checkpoints=True)

                        mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                        mock_generate_paths.assert_called_once_with(mock_config, mock_experiments_to_delete, only_ckpt=True, only_artifacts=False)
                        mock_y_or_n.assert_called_once_with("Proceed?")
                        mock_trash_paths.assert_called_once_with(mock_del_paths, permdel_p=False)
                        mock_rich_print.assert_any_call('[red]CHECKPOINTS of the following experiments/runs will be deleted:[/red]')

def test_delete_experiments_only_artifacts(mock_config, mock_experiments_to_delete, mock_path_factory):
    experiment_input = ["exp_del"]
    mock_del_paths = [mock_path_factory("/mock/logs/exp_del/run_del/artifacts")]

    with patch('xp_manager.core.services.get_experiments', return_value=mock_experiments_to_delete) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=mock_del_paths) as mock_generate_paths:
            with patch('xp_manager.core.services._trash_paths') as mock_trash_paths:
                with patch('xp_manager.core.services._y_or_n', return_value=True) as mock_y_or_n:
                    with patch('xp_manager.core.services.print') as mock_rich_print:
                        delete_experiments(mock_config, experiment_input, only_artifacts=True)

                        mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                        mock_generate_paths.assert_called_once_with(mock_config, mock_experiments_to_delete, only_ckpt=False, only_artifacts=True)
                        mock_y_or_n.assert_called_once_with("Proceed?")
                        mock_trash_paths.assert_called_once_with(mock_del_paths, permdel_p=False)
                        mock_rich_print.assert_any_call('[red]ARTIFACTS of the following experiments/runs will be deleted:[/red]')

# --- Tests for promote_experiments ---

@pytest.fixture
def mock_experiments_to_promote(mock_path_factory):
    exp_path_str = "/mock/logs/exp_prom"
    run_path_str = f"{exp_path_str}/run_prom"

    mock_exp_path = mock_path_factory(exp_path_str)
    mock_run_path = mock_path_factory(run_path_str)

    mock_exp = MagicMock(spec=Experiment)
    mock_exp.path = mock_exp_path
    mock_exp.runs = [MagicMock(spec=Run, path=mock_run_path)]
    return [mock_exp]

def test_promote_experiments_invalid_input():
    mock_config = MagicMock(spec=AppConfig)
    with pytest.raises(InvalidInputError, match="No experiments provided. Please provide at least one experiment."):
        promote_experiments(mock_config, [])

def test_promote_experiments_forced_promotion(mock_config, mock_experiments_to_promote, mock_path_factory):
    experiment_input = ["exp_prom"]
    mock_promote_paths = [mock_path_factory("/mock/logs/exp_prom/run_prom")]

    with patch('xp_manager.core.services.get_experiments', return_value=mock_experiments_to_promote) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=mock_promote_paths) as mock_generate_paths:
            with patch('xp_manager.core.services.shutil.copytree') as mock_copytree:
                with patch('xp_manager.core.services._y_or_n') as mock_y_or_n:
                    # Ensure destination path does not exist for this test
                    mock_dest_path = mock_path_factory("/mock/results/exp_prom/run_prom", exists=False)
                    with patch('xp_manager.core.services.Path', side_effect=lambda p: mock_dest_path if str(p) == "/mock/results/exp_prom/run_prom" else mock_path_factory(p)):
                        promote_experiments(mock_config, experiment_input, force=True)

                        mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                        mock_generate_paths.assert_called_once_with(mock_config, mock_experiments_to_promote, only_ckpt=False)
                        mock_copytree.assert_called_once()
                        assert mock_copytree.call_args[0][0] == mock_promote_paths[0] # source_path
                        assert str(mock_copytree.call_args[0][1]) == "/mock/results/exp_prom/run_prom" # destination_path
                        assert callable(mock_copytree.call_args[1]['ignore']) # ignore is a callable
                        mock_y_or_n.assert_not_called()

def test_promote_experiments_with_confirmation_yes(mock_config, mock_experiments_to_promote, mock_path_factory):
    experiment_input = ["exp_prom"]
    mock_promote_paths = [mock_path_factory("/mock/logs/exp_prom/run_prom")]

    with patch('xp_manager.core.services.get_experiments', return_value=mock_experiments_to_promote) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=mock_promote_paths) as mock_generate_paths:
            with patch('xp_manager.core.services.shutil.copytree') as mock_copytree:
                with patch('xp_manager.core.services._y_or_n', return_value=True) as mock_y_or_n:
                    with patch('xp_manager.core.services.print') as mock_rich_print:
                        # Ensure destination path does not exist for this test
                        mock_dest_path = mock_path_factory("/mock/results/exp_prom/run_prom", exists=False)
                        with patch('xp_manager.core.services.Path', side_effect=lambda p: mock_dest_path if str(p) == "/mock/results/exp_prom/run_prom" else mock_path_factory(p)):
                            promote_experiments(mock_config, experiment_input, force=False)

                            mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                            mock_generate_paths.assert_called_once_with(mock_config, mock_experiments_to_promote, only_ckpt=False)
                            mock_y_or_n.assert_called_once_with("Proceed?")
                            mock_copytree.assert_called_once()
                            mock_rich_print.assert_any_call(f'[red]The following experiments/runs will be promoted to {mock_config.results_dir}:[/red]')
                            mock_rich_print.assert_any_call(f"  - {mock_promote_paths[0]}")

def test_promote_experiments_with_confirmation_no(mock_config, mock_experiments_to_promote, mock_path_factory):
    experiment_input = ["exp_prom"]
    mock_promote_paths = [mock_path_factory("/mock/logs/exp_prom/run_prom")]

    with patch('xp_manager.core.services.get_experiments', return_value=mock_experiments_to_promote) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=mock_promote_paths) as mock_generate_paths:
            with patch('xp_manager.core.services.shutil.copytree') as mock_copytree:
                with patch('xp_manager.core.services._y_or_n', return_value=False) as mock_y_or_n:
                    with patch('xp_manager.core.services.print') as mock_rich_print:
                        # Ensure destination path does not exist for this test
                        mock_dest_path = mock_path_factory("/mock/results/exp_prom/run_prom", exists=False)
                        with patch('xp_manager.core.services.Path', side_effect=lambda p: mock_dest_path if str(p) == str(mock_dest_path) else mock_path_factory(p)):
                            with pytest.raises(InvalidInputError, match="Operation cancelled."):
                                promote_experiments(mock_config, experiment_input, force=False)

                            mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                            mock_generate_paths.assert_called_once_with(mock_config, mock_experiments_to_promote, only_ckpt=False)
                            mock_y_or_n.assert_called_once_with("Proceed?")
                            mock_copytree.assert_not_called()
                            mock_rich_print.assert_any_call(f'[red]The following experiments/runs will be promoted to {mock_config.results_dir}:[/red]')
                            mock_rich_print.assert_any_call(f"  - {mock_promote_paths[0]}")

def test_promote_experiments_no_matching_found(mock_config):
    experiment_input = ["non_existent_exp"]

    with patch('xp_manager.core.services.get_experiments', return_value=[]) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=[]) as mock_generate_paths:
            with patch('xp_manager.core.services.shutil.copytree') as mock_copytree:
                with patch('xp_manager.core.services.print') as mock_rich_print:
                    promote_experiments(mock_config, experiment_input)

                    mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                    mock_generate_paths.assert_called_once_with(mock_config, [], only_ckpt=False)
                    mock_copytree.assert_not_called()
                    mock_rich_print.assert_called_once_with("[yellow]No matching experiments or runs found for promotion.[/yellow]")

def test_promote_experiments_with_checkpoints(mock_config, mock_experiments_to_promote, mock_path_factory):
    experiment_input = ["exp_prom"]
    mock_promote_paths = [mock_path_factory("/mock/logs/exp_prom/run_prom")]

    with patch('xp_manager.core.services.get_experiments', return_value=mock_experiments_to_promote) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=mock_promote_paths) as mock_generate_paths:
            with patch('xp_manager.core.services.shutil.copytree') as mock_copytree:
                with patch('xp_manager.core.services._y_or_n', return_value=True) as mock_y_or_n:
                    with patch('xp_manager.core.services.print') as mock_rich_print:
                        # Ensure destination path does not exist for this test
                        mock_dest_path = mock_path_factory("/mock/results/exp_prom/run_prom", exists=False)
                        with patch('xp_manager.core.services.Path', side_effect=lambda p: mock_dest_path if str(p) == "/mock/results/exp_prom/run_prom" else mock_path_factory(p)):
                            promote_experiments(mock_config, experiment_input, with_checkpoints=True)

                            mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                            mock_generate_paths.assert_called_once_with(mock_config, mock_experiments_to_promote, only_ckpt=False)
                            mock_y_or_n.assert_called_once_with("Proceed?")
                            mock_copytree.assert_called_once()
                            # Assert that the ignore function was called and 'checkpoints' was NOT ignored
                            ignore_func = mock_copytree.call_args[1]['ignore']
                            assert 'checkpoints' not in ignore_func(Path("dummy"), ['checkpoints', 'artifacts'])

def test_promote_experiments_with_artifacts(mock_config, mock_experiments_to_promote, mock_path_factory):
    experiment_input = ["exp_prom"]
    mock_promote_paths = [mock_path_factory("/mock/logs/exp_prom/run_prom")]

    with patch('xp_manager.core.services.get_experiments', return_value=mock_experiments_to_promote) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=mock_promote_paths) as mock_generate_paths:
            with patch('xp_manager.core.services.shutil.copytree') as mock_copytree:
                with patch('xp_manager.core.services._y_or_n', return_value=True) as mock_y_or_n:
                    with patch('xp_manager.core.services.print') as mock_rich_print:
                        # Ensure destination path does not exist for this test
                        mock_dest_path = mock_path_factory("/mock/results/exp_prom/run_prom", exists=False)
                        with patch('xp_manager.core.services.Path', side_effect=lambda p: mock_dest_path if str(p) == "/mock/results/exp_prom/run_prom" else mock_path_factory(p)):
                            promote_experiments(mock_config, experiment_input, with_artifacts=True)

                            mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                            mock_generate_paths.assert_called_once_with(mock_config, mock_experiments_to_promote, only_ckpt=False)
                            mock_y_or_n.assert_called_once_with("Proceed?")
                            mock_copytree.assert_called_once()
                            # Assert that the ignore function was called and 'artifacts' was NOT ignored
                            ignore_func = mock_copytree.call_args[1]['ignore']
                            assert 'artifacts' not in ignore_func(Path("dummy"), ['checkpoints', 'artifacts'])

def test_promote_experiments_existing_destination_path(mock_config, mock_experiments_to_promote, mock_path):
    experiment_input = ["exp_prom"]
    mock_promote_paths = [mock_path("/mock/logs/exp_prom/run_prom")]

    # Mock the destination path to exist
    mock_dest_path = mock_path("/mock/results/exp_prom/run_prom")
    mock_dest_path.exists.return_value = True

    # Patch Path to return our mock_dest_path when the destination is created
    with patch('xp_manager.core.services.get_experiments', return_value=mock_experiments_to_promote) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=mock_promote_paths) as mock_generate_paths:
            with patch('xp_manager.core.services.shutil.copytree') as mock_copytree:
                with patch('xp_manager.core.services.print') as mock_rich_print:
                    with patch('xp_manager.core.services.Path') as mock_path_class:
                        mock_path_class.return_value = mock_dest_path
                        promote_experiments(mock_config, experiment_input, force=True)

                        mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                        mock_generate_paths.assert_called_once_with(mock_config, mock_experiments_to_promote, only_ckpt=False)
                        mock_copytree.assert_not_called()
                        mock_rich_print.assert_called_once_with(f"[yellow]Warning: Destination {mock_dest_path} already exists. Skipping.[/yellow]")

def test_promote_experiments_existing_destination_no_force(mock_config, mock_experiments_to_promote, mock_path):
    experiment_input = ["exp_prom"]
    mock_promote_paths = [mock_path("/mock/logs/exp_prom/run_prom")]

    # Mock the destination path to exist
    mock_dest_path = mock_path("/mock/results/exp_prom/run_prom")
    mock_dest_path.exists.return_value = True

    with patch('xp_manager.core.services.get_experiments', return_value=mock_experiments_to_promote) as mock_get_experiments:
        with patch('xp_manager.core.services._generate_experiment_paths', return_value=mock_promote_paths) as mock_generate_paths:
            with patch('xp_manager.core.services.shutil.copytree') as mock_copytree:
                with patch('xp_manager.core.services._y_or_n', return_value=True) as mock_y_or_n:
                    with patch('xp_manager.core.services.print') as mock_rich_print:
                        with patch('xp_manager.core.services.Path') as mock_path_class:
                            mock_path_class.return_value = mock_dest_path
                            promote_experiments(mock_config, experiment_input, force=False)

                            mock_get_experiments.assert_called_once_with(mock_config, experiment_input, list_all_runs_default=True)
                            mock_generate_paths.assert_called_once_with(mock_config, mock_experiments_to_promote, only_ckpt=False)
                            mock_y_or_n.assert_called_once_with("Proceed?")
                            mock_copytree.assert_not_called()
                            mock_rich_print.assert_any_call(f'[red]The following experiments/runs will be promoted to {mock_config.results_dir}:[/red]')
                            mock_rich_print.assert_any_call(f"  - {mock_promote_paths[0]}")
                            mock_rich_print.assert_any_call(f"[yellow]Warning: Destination {mock_dest_path} already exists. Skipping.[/yellow]")