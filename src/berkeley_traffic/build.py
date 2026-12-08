"""Reproduce data or execute numbered notebooks using the active interpreter."""

from __future__ import annotations
import argparse
import json
import sys
import tempfile
from pathlib import Path
from berkeley_traffic.sources import REPO_ROOT


def build_data():
    """Rebuild all data artifacts offline from verified committed snapshots."""
    from berkeley_traffic.coverage import main as coverage
    from berkeley_traffic.events import prepare_all_events
    from berkeley_traffic.geography import build_geographic_artifacts
    from berkeley_traffic.panel import build_panel_artifacts

    coverage()
    prepare_all_events()
    build_geographic_artifacts()
    build_panel_artifacts()


def execute_notebooks():
    """Execute all numbered notebooks in order, saving copies under build/.

    Source notebooks are never overwritten. A temporary kernel specification
    pins execution to sys.executable, avoiding another user's global kernel.
    Raises on a missing notebook sequence or any cell execution error.
    """
    import nbformat
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    from jupyter_client.kernelspec import KernelSpecManager

    notebooks = sorted((REPO_ROOT / "notebooks").glob("[0-9][0-9]_*.ipynb"))
    if not notebooks or [int(p.name[:2]) for p in notebooks] != list(
        range(1, len(notebooks) + 1)
    ):
        raise ValueError(
            "Numbered notebooks must form a consecutive sequence starting at 01"
        )
    output = REPO_ROOT / "build/executed"
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="berkeley-kernel-") as tmp:
        spec = Path(tmp) / "berkeley-build"
        spec.mkdir()
        (spec / "kernel.json").write_text(
            json.dumps(
                {
                    "argv": [
                        sys.executable,
                        "-m",
                        "ipykernel_launcher",
                        "-f",
                        "{connection_file}",
                    ],
                    "display_name": "Berkeley build",
                    "language": "python",
                }
            )
        )
        for path in notebooks:
            print("Executing", path.name, flush=True)
            notebook = nbformat.read(path, as_version=4)
            manager = KernelManager(
                kernel_name="berkeley-build",
                kernel_spec_manager=KernelSpecManager(kernel_dirs=[tmp]),
            )
            try:
                NotebookClient(
                    notebook,
                    km=manager,
                    timeout=600,
                    resources={"metadata": {"path": str(REPO_ROOT)}},
                ).execute()
                nbformat.write(notebook, output / path.name)
            finally:
                if manager.has_kernel:
                    manager.shutdown_kernel(now=True)
    print(f"Executed {len(notebooks)} notebooks; output: build/executed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["data", "notebooks"])
    target = parser.parse_args().target
    build_data() if target == "data" else execute_notebooks()
