# Project Tasks

## [x] 1. Project Setup
    - [x] 1.1. Create a new directory `lazypub` for the application source code, instead of a `src` in `textual-template-gemini`, the main file should be here. 
    - [x] 1.2. COPY the relevant files from `textual-template-gemini` to `lazypub`. The relevant files are the contents of the `src` directory, the `config.toml` file, and the `.gitignore` file.
    - [x] 1.3. Create a `lazypub` package within the `src` directory.
    - [x] 1.4. Adapt the existing `main.py` to be the entry point for LazyPub, with the command `lazypub`.
    - [x] 1.5. Create a `requirements.txt` file with the necessary dependencies (`textual`, `pubs`).
    - [x] 1.6. Generate `PUBS_DOCS.md` by capturing the output of `pubs -h` and `pubs <command> -h` for all commands.
    - [x] 1.7. Initialize a git repository.
    - [x] 1.8. Check the .gitignore file to exclude `textual-template-gemini/`, `.venv/`, `__pycache__/`, `*.pyc`, and `debug.log`. Check it before adding anything, maybe it is already there.
  
