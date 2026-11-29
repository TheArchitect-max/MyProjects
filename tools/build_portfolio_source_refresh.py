#!/usr/bin/env python3
"""Reproduce the 29 November publication from the frozen canonical records."""
import subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for command in [[sys.executable,'tools/sync_project_publications.py'],[sys.executable,'tools/build_project_factsheets.py'],[sys.executable,'tools/build_pages.py'],['node','tools/build_calculation_check.cjs']]:
 subprocess.run(command,cwd=R,check=True)
