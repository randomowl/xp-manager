from setuptools import setup, find_packages

setup(
    name='xp_manager',
    version='0.1',
    packages=find_packages(),
    install_requires=[
        "typer",
        "textual",
        "trash-cli",
        "rapidfuzz",
        "pyfzf"
    ],
    description='XP Experiment Manager',
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    entry_points={
        'console_scripts': [
            'xp = xp_manager.cli:app',
        ],
    },
    extras_require={
        'dev': [
            'pytest',
        ],
    },
)
