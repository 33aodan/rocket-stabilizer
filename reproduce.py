"""Recreate the processed tables and plots. Original recordings are read only."""
from pathlib import Path
import os
import subprocess
import sys

root=Path(__file__).resolve().parent
scripts=sorted(root.glob('experiments/*/analysis/*.py'))
assert len(scripts)==9
scripts.extend(root/'simulation'/f for f in ('leveling.py','plot_response.py','gain_study.py'))
for path in scripts:
    print('Running',path.relative_to(root),flush=True)
    subprocess.run([sys.executable, '-B', str(path)],cwd=path.parent,check=True,
                   env=dict(os.environ, MPLBACKEND='Agg',PYTHONUTF8='1'))
print('Completed',len(scripts),'analysis and simulation scripts.')
