# MovieLens data preparation

See MovieLens_README.txt for the original terms. GroupLens identifies this as a development dataset that may change. The results describe only the fingerprinted September 2018 snapshot. Any MovieLens-derived material remains subject to the same GroupLens conditions. Review the commercial-use condition against the intended competition before submitting.

The official [GroupLens archive](https://files.grouplens.org/datasets/movielens/ml-latest-small.zip) includes the original README, attribution and terms. Read those terms before use. This bundle excludes the raw data and model binaries. Use the exact snapshot with 100,836 ratings. No source license has been selected.

From 01_Source_Code install the locked dependencies in a Python 3.11 virtual environment. Run python -m src.audit to download and verify the archive, or put the original ZIP in data/raw first. Run python prepare_release.py to generate the historical inputs and refit using the frozen configuration. This does not rescore the holdout.

Harper, F. Maxwell, and Joseph A. Konstan. The MovieLens Datasets: History and Context. ACM Transactions on Interactive Intelligent Systems, 2015. https://doi.org/10.1145/2827872
