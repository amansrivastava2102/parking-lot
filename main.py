"""
Parking Lot Management System
Entry point — run this file to launch the interactive CLI.

Usage:
    python main.py
"""

import sys
import os

# Ensure the project root is on sys.path
sys.path.insert(0, os.path.dirname(__file__))

from src.cli import run

if __name__ == "__main__":
    run()
