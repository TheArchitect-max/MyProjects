#!/usr/bin/env python3
"""Reproduce the 29 November publication from the frozen canonical records."""
# Historical financial reproduction: never overwrite the current reviewed publication.
from pathlib import Path as _GuardPath
import json as _guard_json
_guard_root=_GuardPath(__file__).resolve().parents[1]
if (_guard_root/'audits/PORTFOLIO_MAIN_STATUS_20261210.json').exists():
 raise SystemExit('Historical generation blocked on the current publication. Use a detached checkout of the original dated snapshot.')

import subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for command in [[sys.executable,'tools/sync_project_publications.py'],[sys.executable,'tools/build_project_factsheets.py'],[sys.executable,'tools/build_pages.py'],['node','tools/build_calculation_check.cjs']]:
 subprocess.run(command,cwd=R,check=True)
