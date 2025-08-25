# XP Experiment Manager

Facilities to manage experiments, such as listing/ deleting experiments and their runs, monitoring metrics through plots, and much more.

# Installation:
- copy the base folder 'xp_manager' to your preferred location <my_path>, for example /home/user/my_scripts/xp_manager.
- change directory and install:
  	 cd <my_path>
	 pip install -e .
- set a config file describing your projects.
         mkdir -p ~/.config/xp_manager
	 copy config.toml to the config folder
	 
- make XP capable of auto-completing in your shell:
  	 xp --install-completion <bash | zsh | fish>
- the script is ready to be used! In the shell, type the 'xp --help' command and hit ENTER to get started.
