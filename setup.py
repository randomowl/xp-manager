from setuptools import setup, find_packages

setup(
    name='xp_manager',
    version='0.1',
    packages=find_packages(),
    install_requires=[
        "typer",
        "textual",
        "trash-cli",
        "rapidfuzz"
    ],
    description='XP Experiment Manager',
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    entry_points={
        'console_scripts': [
            'xp = xp_manager.main:run_cli',
            'xpm = xp_manager.tui:tui_main',
        ],
    },
)
