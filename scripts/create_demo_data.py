"""Compatibilité : crée les données de démonstration MySQL via scripts/seed_demo.py.

Usage recommandé :
    python scripts/seed_demo.py
    ROTATE_ADMIN=1 RESET_DEMO_PASSWORDS=1 python scripts/seed_demo.py
"""
from pathlib import Path
import runpy

runpy.run_path(str(Path(__file__).with_name("seed_demo.py")), run_name="__main__")
