"""Load the existing verified Microsoft runtime before importing ONNX on Windows."""
from pathlib import Path
import runpy
import sys

here = Path(__file__).resolve().parent
scripts = here.parents[1]/"plugins/narrated-demo/skills/narrated-demo/scripts"
sys.path.insert(0, str(scripts))
try:
    import native_runtime
    library = native_runtime.prepare()
finally:
    sys.path.pop(0)
if sys.platform == "win32" and not library:
    raise RuntimeError("This experiment requires the verified VCLibs Desktop runtime")
runpy.run_path(str(here/"probe.py"), run_name="__main__")
