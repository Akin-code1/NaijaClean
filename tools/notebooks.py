from pathlib import Path

import nbformat
from nbclient import NotebookClient

for path in sorted(Path("examples").glob("*.ipynb")):
    print(path, flush=True)
    nb = nbformat.read(path, as_version=4)
    nbformat.validate(nb)
    NotebookClient(nb, timeout=90, kernel_name="python3").execute()
