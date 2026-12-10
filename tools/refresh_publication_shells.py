#!/usr/bin/env python3
"""Refresh current HTML shells and cache identities without changing price data."""
from pathlib import Path
import subprocess,sys,re
R=Path(__file__).resolve().parents[1]
# The approved generator writes only hub shells, transcript pages and the sitemap.
subprocess.run([sys.executable,'tools/build_pages.py'],cwd=R,check=True)
for path in R.rglob('*.html'):
 if '.git' in path.parts:continue
 old=path.read_text()
 new=re.sub(r'audio-player\.js\?v=music3\b','audio-player.js?v=music4',old)
 if old!=new:path.write_text(new)
print('Current page shells, sitemap and cache identifiers synchronized.')

from publish_brand_independence import apply as apply_brand_independence
apply_brand_independence()
