"""Run the notebook in a fresh kernel before training the baseline."""
import asyncio
import logging
import os
import sys
from pathlib import Path
import nbformat
from nbconvert.preprocessors import ExecutePreprocessor
from movielens_baseline import validated, baseline
from src.loading import ROOT


def main() -> None:
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    logging.info("Validating raw tables")
    data = validated()
    path = ROOT / "notebooks/01_exploratory_data_analysis.ipynb"
    os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]
    notebook = nbformat.read(path, as_version=4)
    logging.info("Executing EDA in a clean kernel")
    ExecutePreprocessor(timeout=180, kernel_name="python3").preprocess(
        notebook, {"metadata": {"path": str(ROOT)}})
    nbformat.validate(notebook)
    nbformat.write(notebook, path)
    logging.info("Preparing splits, fitting on train and scoring validation")
    print(baseline(data))


if __name__ == "__main__":
    main()
