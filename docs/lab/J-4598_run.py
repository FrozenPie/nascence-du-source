"""Run a lab script with live telemetry writers switched off: python docs/lab/J-4598_run.py SCRIPT [args]."""
import runpy, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from core import telemetry
telemetry.enter_lab_mode()
sys.argv = sys.argv[1:]
sys.path.insert(0, str(Path(sys.argv[0]).resolve().parent))
runpy.run_path(sys.argv[0], run_name="__main__")
