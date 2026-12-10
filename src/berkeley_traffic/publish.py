"""Render the Quarto website and report PDF from executed notebooks.

Quarto writes execution results back into notebook sources, so this module
never lets Quarto execute the editable notebooks. It reuses the notebook
runner from :mod:`berkeley_traffic.build`, which executes every numbered
notebook in a fresh kernel into build/executed, stages those executed copies
with the site pages and saved figures under build/site, and renders from
there into the ignored _site/ directory.
"""

from __future__ import annotations
import argparse
import shutil
import subprocess
from berkeley_traffic.build import execute_notebooks
from berkeley_traffic.sources import REPO_ROOT

SITE_SOURCES = ["_quarto.yml", "index.qmd", "reproduce.qmd", "styles.css"]
MAIN_REPORT = "06_main_report.ipynb"


def stage_site(execute=True):
    """Assemble a Quarto project under build/site from executed notebooks.

    Quarto writes execution results back into notebook sources, so the site
    is rendered from the executed copies in build/executed instead. The
    staging directory receives the Quarto configuration and pages, every
    executed notebook, and the saved figures the pages reference. Returns the
    staging path. With execute=False, previously executed copies are reused.
    """
    if execute:
        execute_notebooks()
    executed = REPO_ROOT / "build/executed"
    notebooks = sorted(executed.glob("[0-9][0-9]_*.ipynb"))
    if not notebooks:
        raise FileNotFoundError("No executed notebooks; run make all first")
    stage = REPO_ROOT / "build/site"
    shutil.rmtree(stage, ignore_errors=True)
    (stage / "notebooks").mkdir(parents=True)
    for name in SITE_SOURCES:
        shutil.copy2(REPO_ROOT / name, stage / name)
    for path in notebooks:
        shutil.copy2(path, stage / "notebooks" / path.name)
    shutil.copytree(REPO_ROOT / "outputs/figures", stage / "outputs/figures",
                    ignore=shutil.ignore_patterns(".gitkeep"))
    return stage


def render_site(execute=True):
    """Execute the notebooks, stage them, and render the website into _site.

    Requires the quarto command on PATH, and a LaTeX engine for the PDF of
    the main report. The rendered site is written to the ignored _site/
    directory at the repository root; sources are not modified.
    """
    stage = stage_site(execute)
    output = REPO_ROOT / "_site"
    subprocess.run(["quarto", "render", "--output-dir", str(output)],
                   cwd=stage, check=True)
    print(f"Rendered website: {output}")


def render_pdf(execute=True):
    """Render only the main report to PDF, saving it under build/.

    Uses the same staged project as the website so that figures and
    captions resolve identically. Requires quarto and a LaTeX engine.
    """
    import shutil
    stage = stage_site(execute)
    subprocess.run(["quarto", "render", f"notebooks/{MAIN_REPORT}", "--to", "pdf",
                    "--output-dir", str(stage / "_pdf")], cwd=stage, check=True)
    pdf = stage / "_pdf/notebooks" / MAIN_REPORT.replace(".ipynb", ".pdf")
    if not pdf.exists():
        pdf = stage / "_pdf" / MAIN_REPORT.replace(".ipynb", ".pdf")
    target = REPO_ROOT / "build" / pdf.name
    shutil.copy2(pdf, target)
    print(f"Rendered PDF: {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["site", "pdf"])
    parser.add_argument("--no-execute", action="store_true",
                        help="reuse build/executed instead of executing notebooks")
    args = parser.parse_args()
    render_site(not args.no_execute) if args.target == "site" else render_pdf(not args.no_execute)
