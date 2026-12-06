# Architecture

```mermaid
flowchart LR
    U[User] --> UI[Streamlit app<br/>app.py]
    UI --> SR[safe_recommend]
    SR --> R[Validation, filtering,<br/>ranking and explanations]
    D[(Clean CSV data<br/>customers, providers, services,<br/>bookings, reviews, availability)] --> R
    R --> SR
    SR --> UI
    SR --> L[sahulat_reco.log]
    SR --> DB[(SQLite<br/>sahulat_reco.db)]

    D --> E[Time-split evaluation]
    E --> CSV[docs/evaluation_results.csv]
    T[pytest] --> R
```

`app.py` only renders the interface. `src/sahulat/recommender.py` implements validation, candidate selection, scoring, and explanations; `src/sahulat/storage.py` wraps it with logging and SQLite persistence. `src/sahulat/evaluation.py` rebuilds provider statistics and history from pre-cutoff data only, evaluates held-out completed bookings, and writes the CSV result table.
