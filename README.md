# CineMind AI

[![Offline tests](https://github.com/vigneshshakkarabani-source/CineMind-AI/actions/workflows/tests.yml/badge.svg)](https://github.com/vigneshshakkarabani-source/CineMind-AI/actions/workflows/tests.yml)

**A conversational movie recommender built with FastAPI, Streamlit and MovieLens.**

Start with a film, narrow the year range and tell the assistant what to skip. CineMind AI explains each pick using local MovieLens evidence. Recommendations run offline after setup. Online movie artwork is enabled by default. Saved posters work offline. Turn off **Online movie artwork** in the sidebar to disable remote requests for missing posters and spotlight backdrops. Discover supports title, release year, vote count and average rating in either direction.

[Watch the demo](presentation/CineMind_AI_Demo.mp4) · [Read the report](reports/final/CineMind_AI_Project_Report.pdf) · [View slides](presentation/CineMind_AI_Final_Presentation.pdf) · [Run locally](#run-locally)

## Movie posters

After preparing MovieLens, run `python download_posters.py` to populate the local, Git-ignored `data/posters/` directory (about 705 MB). Run again to resume. The downloader uses IMDb IDs for MetaHub, then selected title-specific sources including TMDB and TVDB. The files retain their original image bytes with an .img extension. The cache is separate from the published release.

Two documentaries use screening posters, T2 3-D uses a promotional image, and the Rick and Morty courtroom special and Jon Stewart Has Left the Building use video stills. The app preserves their full frames. Source URLs and exceptions are recorded in [the downloader](download_posters.py).

## Downloads

The [project release](https://github.com/vigneshshakkarabani-source/CineMind-AI/releases/tag/v1.0.0) includes two independent downloads.

- **CineMind_AI_Final_Submission.zip** contains the academic submission with source, notebooks, evaluation results, documentation and demo.
- **CineMind_AI_Resources.zip** contains the raw MovieLens snapshot, processed splits, trained models and review images. Extract into the project root of a fresh checkout to populate `data/` and `artifacts/`. The [GroupLens terms](docs/MovieLens_README.txt) apply to the data and transformations. Commercial use requires prior permission.

Compare each download against `SHA256SUMS.txt` using `Get-FileHash <filename>`. Only load serialized models from a trusted source. To rebuild locally, skip the resources archive and follow the setup below.

![Desktop home](reports/final/screenshots/01_home.png)

## Why build it?

A viewer may remember a mood or a film without knowing what to search for. This project tests which method retrieves future favorites from sparse ratings and gives viewers control over the current list. Anonymous visitors can supply favorites, returning demo viewers start with unseen movies, and feedback changes the list without retraining.

![System](docs/diagrams/01_system_architecture.png)

Python 3.11, pandas, NumPy, scikit-learn and SciPy support preparation and ranking. FastAPI validates requests with Pydantic. Streamlit uses HTTP and Plotly. The seven views cover home, discovery, chat, recommendations, favorites, analytics and project information.

## From ratings to lists

GroupLens ml-latest-small contains 610 viewers, 9,742 movies, 100,836 ratings, 3,683 tag events and 9,742 external ID rows. Only 9,724 titles have ratings. Missing pairs (98.30%) are unknown. The catalog ends in 2018.

- Popularity counts observed ratings of at least four stars.
- Matrix factorization learns a global mean, two biases and a factor dot product by regularized mini-batch SGD. Validation selected 50 dimensions, learning rate 0.005, L2 0.05 and five epochs with seed 42.
- Content similarity is the dot product of unit genre and preference vectors. The historical profile averages binary genres of positive films.
- Hybrid uses α × CF percentile + (1 − α) × content percentile. Validation chose α = 1, reproducing CF. Equal scores prefer smaller movie IDs.

![Learning pipeline](docs/diagrams/02_learning_pipeline.png)

Each viewer’s distinct timestamps are sorted and grouped. Floor cutoffs at 80% and 90% yield 81,493 train, 9,568 validation and 9,775 test events. Five equal cutoffs explain the 58-event difference from the original plan. Validation selected popularity across 543 eligible viewers. Final training used 91,061 events.

## Held-out results

All 9,742 titles minus prior ratings competed without negative sampling. The 562 eligible viewers had at least five prior ratings and a held-out rating ≥ 4. Precision divides hits by ten. Recall divides by positive count. Binary NDCG divides the sum of hits discounted by log₂(rank + 1) by its ideal value. Each viewer contributes equally. Coverage counts unique picks divided by catalog size.

| Model | Validation NDCG | Test P@10 | Test R@10 | Test NDCG@10 | Coverage | Relative NDCG |
|---|---:|---:|---:|---:|---:|---:|
| Popularity | .059236 | .031139 | .047006 | .049435 | 1.037% | baseline |
| Factors | .047162 | .027758 | .041816 | .041844 | .852% | −15.36% |
| Genre | .007536 | .003915 | .007439 | .006324 | 8.294% | −87.21% |
| Hybrid | .047162 | .027758 | .041816 | .041844 | .852% | −15.36% |

Popularity led both comparisons. Its paired 95% bootstrap interval against CF includes zero. Only 20.64% of eligible viewers had a recorded hit with popularity. View [statistics](reports/final/statistical_analysis.md) and [individual failures](reports/final/failure_analysis.md).

## Conversation

![Assistant](reports/final/screenshots/05_ai_chatbot.png)

Try “I liked Shutter Island.” Then “Only movies from 2000 onward.” Then “Skip horror.” Select Seen, ask Why and remove the Horror restriction. The year remains active. Local rules resolve preferences, titles and list positions. An optional provider can extract structured intent for unresolved language. The application filters the catalog, uses genre similarity for explicit tastes, penalizes overlap with dislikes and generates explanations locally. All 20 offline HTTP scenarios passed. These scripts test behavior. MovieLens contains no real conversations or satisfaction labels.

## Run locally

Clone the project or extract the source archive first.

```powershell
git clone https://github.com/vigneshshakkarabani-source/CineMind-AI.git
cd CineMind-AI
```

From the source root in Windows PowerShell with Python 3.11 installed, use the following commands. The lock captures the tested Windows environment. Other platforms can use requirements.txt. Keep the bundled reports and config.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-lock.txt
python -m src.audit
python prepare_release.py
python run_app.py --check
python run_app.py
```

The audit fetches the [official archive](https://files.grouplens.org/datasets/movielens/ml-latest-small.zip) if missing. Alternatively place it at data/raw/ml-latest-small.zip. Preparation rebuilds missing features and refits the four frozen models, preserving existing matching files. No key is needed. Open [CineMind](http://localhost:8501), [API](http://localhost:8000), [Swagger](http://localhost:8000/docs) and [health](http://localhost:8000/health). Use Swagger to create a session, then send its ID to the chat, recommendation or feedback route. GET /analytics returns both comparisons.

Stop the local launcher before running `docker compose up --build`. Use `docker compose down` afterwards. See [Deployment](docs/DEPLOYMENT.md) for mounts and runtime limits.

## Tests and reproduction

```text
python -m pip check
python -m compileall src backend frontend
python -m pytest -v
python run_phase6.py --audit
python run_phase6.py --freeze-config
python run_phase6.py --train-final
python run_phase6.py
python check_application.py
python run_phase6.py --generate-reports
```

Use free ports for check_application.py. For browser verification start the app separately and run `python tests/browser_smoke.py` with Chrome installed. Earlier experiments use run_phase2.py and run_phase3.py in a separate working copy. The original explicit --evaluate-final command was used once after freezing. Existing bundles are verified and reused. Do not discard the manifest or run a new holdout comparison for tuning.

## Release evidence

Use `python run_phase6.py --verify` to check the bundle and `python run_phase6.py --package` for a local ZIP. The default mode verifies each completed stage. It never initiates scoring. After packaging, `python check_rebuild.py` reconstructs a temporary project from the ZIP and the cached GroupLens archive. The locked environment includes the Windows document automation dependency.

Editable sources include diagrams.py, docs/report_source.md, make_report.py, make_slides.py, make_extras.py and record_demo.py. Office PDF export uses local Windows Word and PowerPoint. For a new capture, start the offline app and run record_demo.py using Chrome. It records only the browser and includes silent title cards. Run make_extras.py afterwards. See [the presentation](presentation/CineMind_AI_Final_Presentation.pdf) and [the report](reports/final/CineMind_AI_Project_Report.pdf).

## Repository map

| Path | Purpose |
|---|---|
| data/raw, data/processed, artifacts/final | Local inputs and generated refits |
| config, src, notebooks | Frozen protocol, algorithms and exploration |
| backend, frontend, tests | Services, UI and regression checks |
| reports/final | Metrics, evidence and technical report |
| docs/diagrams, presentation | Design, defense and demo |
| submission | Local export prepared by run_phase6.py --package |

## Limits and attribution

The [original MovieLens README](docs/MovieLens_README.txt) identifies this as a development snapshot. Results apply only to the fingerprinted files. MovieLens-derived material retains the original terms.

The offline benchmark excludes true cold start. Session memory is temporary. No live provider, current streaming catalog or user study is claimed. Richer metadata, time-aware availability, larger datasets and consented user studies are future work.

Harper, F. Maxwell, and Joseph A. Konstan. [The MovieLens Datasets: History and Context](https://doi.org/10.1145/2827872). ACM Transactions on Interactive Intelligent Systems, 2015. GroupLens terms are in the downloaded README. The dataset is excluded from the submission. The owner has not selected a source license.
