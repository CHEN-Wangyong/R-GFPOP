"""Run each task in an isolated output directory."""

from pathlib import Path
import argparse, gzip, os, shutil, subprocess, sys

root = Path(__file__).resolve().parent
src = root / "src"
ref = root / "reference"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "task",
    choices=["quick", "test", "replay", "full", "gfpop", "calls", "figures"],
    nargs="?",
    default="quick",
)
task = parser.parse_args().task
out = root / "outputs" / task
out.mkdir(exist_ok=True, parents=True)
env = dict(
    os.environ,
    PYTHONPATH=str(src),
    OPENBLAS_NUM_THREADS="1",
    MPLBACKEND="Agg",
    PYTHONDONTWRITEBYTECODE="1",
    PYTHONOPTIMIZE="0",
)


def run(*args):
    subprocess.run(args, cwd=out, env=env, check=True)


def py(script, *args):
    run(sys.executable, root / script, *args)


run(
    os.getenv("CXX", "g++"),
    "-std=c++17",
    "-O3",
    "-fPIC",
    "-shared",
    src / "solver.cpp",
    "-o",
    "solver.so",
)
def plot():
    for script in ("simulation", "target_plot", "examples"):
        py(f"figures/{script}.py")

if task == "figures":
    shutil.copy(ref / "summary.csv", out)
    plot()
    for name in ("Figure_1.tex", "Figure_S5.tex"):
        shutil.copy(root / "figures" / name, out / "paper")
        subprocess.run(["pdflatex", "-halt-on-error", "-interaction=nonstopmode", name],
                       cwd=out / "paper", env=env, check=True)
elif task == "quick":
    py("examples/example.py")
elif task == "test":
    shutil.copy(root / "tests/cases.txt", out)
    py("tests/test.py")
    py("tests/spikes.py")
elif task == "gfpop":
    py("src/samples.py")
    run("Rscript", src / "match.R")
    py("src/checkpackage.py")
elif task == "calls":
    py("src/calls.py")
else:
    if task == "full":
        py("src/simulate.py", "5000")
    else:
        with gzip.open(ref / "replications.csv.gz", "rb") as f, open(
            out / "raw.csv", "wb"
        ) as g:
            shutil.copyfileobj(f, g)
    py("src/summarize.py")
    py("src/sensitivity.py", ".")
    py("src/verify.py")
    py("analysis/paired_jaccard.py", "raw.csv")
    with (out / "peak_overlap.csv").open("w") as f:
        subprocess.run([sys.executable, root / "analysis/peak_overlap.py", "raw.csv"],
                       cwd=out, env=env, check=True, stdout=f)
    import pandas as pd

    for p in sorted(ref.glob("*.csv")):
        pd.testing.assert_frame_equal(
            pd.read_csv(p),
            pd.read_csv(out / p.name),
            atol=1e-10,
            rtol=1e-10,
            check_dtype=False,
        )
        print("Verified", p.name, flush=True)
    py("analysis/paper.py")
    py("analysis/records.py")
    plot()
print("Completed", task, "in", out)
