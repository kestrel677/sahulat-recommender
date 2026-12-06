# Sahulat AI — Personalised Service Recommendations

Sahulat AI is a transparent provider recommender for local services. It filters providers by service, area, and optionally date availability, then ranks them using Bayesian-shrunk review quality, completion reliability, profile rating, verification, availability, experience, and optional customer history. Each result includes a plain-language explanation.

## Problem

Choosing a service provider is difficult when quality, reliability, availability, and local coverage are scattered across separate records. This project turns the supplied Sahulat data into explainable, persisted recommendations through a Streamlit interface.

## Run

```bash
pip install -r requirements.txt
pip install -e .
python -m pytest
python -m sahulat.evaluation
streamlit run app.py
```

The evaluation command overwrites `docs/evaluation_results.csv` with its real result table. The application logs requests to `sahulat_reco.log` and persists request/recommendation records in `sahulat_reco.db`.

## Technology stack

The implemented application uses Python, Streamlit, Pandas, NumPy, SciPy, scikit-learn, SQLite, and pytest. The dashboard uses Streamlit's built-in charts; Plotly is listed in the project brief but is not imported by the current source code.

## Data audit findings

The six source tables contain no missing values and no duplicate rows: 1,200 customers, 180 providers, 17 services, 8,073 bookings, 2,274 reviews, and 3,166 availability records. Checked foreign-key-style links and the booking/provider service match were all valid.

The important caveat is coverage: only **27.8%** of historical bookings used a provider that listed the booking area. Profile ratings and actual review means are essentially unrelated (correlation **-0.07**). Booking statuses are 4,082 Completed, 1,015 Pending, 1,006 In Progress, 991 Cancelled, and 979 No-show.

## How the recommender works

Stage 1 applies hard filters for the requested service, area, and, when a date is supplied, availability. Stage 2 ranks the remaining providers with a weighted score: reviews 0.30, reliability 0.20, profile 0.15, verified 0.10, availability 0.10, personal 0.10, and experience 0.05. Review quality and completion reliability use Bayesian shrinkage with prior strength 5, reducing the influence of very small samples. Every result includes a plain-language explanation of its evidence and edge over alternatives.

## Evaluation results

The time split trains on 6,697 bookings and 1,881 reviews before 1 August 2026, then evaluates 703 completed bookings on or after that date. At K=1, the hybrid with personal history has Recall@K **0.095**, versus random expectation **0.095**; at K=3, **0.299** versus **0.285**; at K=5, **0.484** versus **0.475**. The provider-only hybrid is **0.098**, **0.299**, and **0.488** respectively. Confidence intervals and the full table are in [docs/evaluation_results.csv](docs/evaluation_results.csv); [docs/test_results.md](docs/test_results.md) holds the pytest results.

This is not evidence of predictive lift: the confidence intervals overlap the random expectations and the synthetic history has no learnable provider-choice pattern. Supporting checks are Spearman rho **0.08** (p=**0.50**) for the training hybrid score against future mean review, rho **-0.07** (p=**0.55**) for profile rating, and a completion-model AUC of **0.515** (where 0.5 is chance). All evaluated methods perform about the same as random.

## Limitations

- The data are synthetic and do not contain a usable signal for predicting which provider a customer will choose.
- The evaluation measures held-out completed bookings, not satisfaction, retention, or business impact.
- Historical geographic coverage is inconsistent with provider area listings (27.8% match), limiting area-based inference from past bookings.
- Availability is a supplied snapshot; the app does not make live bookings or validate real-time capacity.
- Scores are explainable heuristics, not calibrated probabilities or proof of provider quality.

## Project structure

- `src/sahulat/` — `config.py`, `data.py`, `stats.py`, `recommender.py`, `storage.py`, and `evaluation.py`.
- `tests/` — pytest coverage for recommendations, input handling, availability, and train/test leakage.
- `docs/` — project documentation, evaluation output, sample logs, and screenshots.
- `notebooks/` — the Colab notebook version of the analysis and recommender.
- `app.py` — the Streamlit interface.

## Notebook

The Colab version is [notebooks/Sahulat_Recommender_Colab.ipynb](notebooks/Sahulat_Recommender_Colab.ipynb).

## Documentation

- [Project synopsis](docs/synopsis.md)
- [Architecture](docs/architecture.md)
- [Mermaid architecture source](docs/architecture.mmd)
- [Testing report](docs/testing.md)
- [Detailed pytest and evaluation results](docs/test_results.md)
- [Sample logs](docs/sample_logs.md)

## Project links

- Live application: [Streamlit](https://sahulat-recommender-ai-825lyezxzjjsfcjhyqvejc.streamlit.app/)
- Source repository: [GitHub](https://github.com/kestrel677/sahulat-recommender)

## Screenshots

![Recommendations screen](docs/screenshots/01_recommendations.png)

Recommendations returned for a provider search.

![Dashboard screen](docs/screenshots/02_dashboard.png)

Dashboard summary of the supplied data.

![Saved requests screen](docs/screenshots/03_saved_requests.png)

Persisted recommendation requests and results.
