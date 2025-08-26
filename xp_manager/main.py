#!/usr/bin/env python3

# ============================== 
#  Experiment Manager: tools for managing experiments
# ============================== 
# Script written by LS, 2024.


# ---------------------- Preamble -----------------------------
import os
import sys
from .config import initialize_config

# Initialize configuration
initialize_config()

# ------------------------- Define Typer App -------------------------
from .cli import app

if __name__ == "__main__":
    app()