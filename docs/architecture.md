# Architecture

The Streamlit application renders the user interface and reads the CSV files for its dashboard and controls. A submitted search is handled by `safe_recommend`, which delegates validation, filtering, ranking, and explanations to the recommender, then logs and persists the completed request. Evaluation and pytest use the same package data and recommendation code.

```mermaid
flowchart LR
    Customer[Customer input: service, area, date, customer ID, result count] --> UI[Streamlit interface: app.py]
    UI -->|submit search| Safe[safe_recommend: storage.py]
    UI -->|dashboard and controls| CsvRead[CSV table reads]

    Safe --> Validation[Input validation]
    Validation --> Engine[Recommendation engine: recommend]
    Engine --> Filter[Provider filtering: service, area, optional availability]
    Filter --> Rank[Provider scoring and ranking]
    Rank --> Explain[Recommendation explanations]
    Explain --> Safe
    Safe -->|results, warnings, status| UI

    Sources[(Clean CSV dataset\ncustomers, providers, services, bookings, reviews, availability)] --> CsvRead
    Sources --> Preprocess[Data preprocessing: data.py]
    Preprocess --> Engine
    CsvRead --> UI

    Safe --> Logging[File logging: sahulat_reco.log]
    Safe --> SQLite[(SQLite: sahulat_reco.db\nrequests and recommendations)]

    Sources --> Evaluation[Time-split evaluation: evaluation.py]
    Preprocess --> Evaluation
    Evaluation --> Results[docs/evaluation_results.csv]
    Tests[pytest: tests/test_recommender.py] --> Safe
    Tests --> Engine
```

`storage.py` initializes the `requests` and `recommendations` SQLite tables, writes a request record for each `safe_recommend` call, and writes one row per returned recommendation. It logs recommendation requests and validation or unexpected errors; database operations themselves are not separately logged.
