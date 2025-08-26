#!/usr/bin/env python3

# ============================== 
#  Experiment Manager: tools for managing experiments
# ============================== 
# Script written by LS, 2024.


# ---------------------- Preamble -----------------------------
import os
import sys
from .config import AppConfig
from .cli import app

def run_cli():
    config = AppConfig()
    app(config)

if __name__ == "__main__":
    run_cli()