# Test and evaluation results

## Pytest

Actual `python -m pytest -v` output: **13 passed, 2 warnings in 1.78s**. The warnings were a Pandas future-compatibility warning and a pytest cache permission warning; neither test failed.

| Test from actual verbose output | Result |
|---|---|
| `test_normal_electrician_dha` | PASSED |
| `test_personalised_customer` | PASSED |
| `test_date_filter` | PASSED |
| `test_invalid_service_name` | PASSED |
| `test_invalid_area` | PASSED |
| `test_invalid_k_zero` | PASSED |
| `test_empty_service_text` | PASSED |
| `test_uncovered_service_area` | PASSED |
| `test_unknown_customer_cold_start` | PASSED |
| `test_date_outside_availability_window` | PASSED |
| `test_case_and_spacing_matching` | PASSED |
| `test_outside_area_option` | PASSED |
| `test_no_train_test_leakage` | PASSED |

## Time-split evaluation

Actual evaluation input: **6,697** training bookings, **703** held-out completed-booking cases, and **1,881** training reviews.

| K | Method | Recall@K (HitRate) | Precision@K | 95% CI |
|---:|---|---:|---:|---|
| 1 | Random (expected) | 0.095 | 0.095 | — |
| 1 | Popularity | 0.090 | 0.090 | 0.068–0.111 |
| 1 | Profile rating | 0.108 | 0.108 | 0.085–0.131 |
| 1 | Review score | 0.067 | 0.067 | 0.050–0.087 |
| 1 | Hybrid (provider-only) | 0.098 | 0.098 | 0.077–0.121 |
| 1 | Hybrid + personal history | 0.095 | 0.095 | 0.075–0.118 |
| 3 | Random (expected) | 0.285 | 0.095 | — |
| 3 | Popularity | 0.269 | 0.090 | 0.236–0.302 |
| 3 | Profile rating | 0.293 | 0.098 | 0.259–0.326 |
| 3 | Review score | 0.265 | 0.088 | 0.232–0.297 |
| 3 | Hybrid (provider-only) | 0.299 | 0.100 | 0.267–0.333 |
| 3 | Hybrid + personal history | 0.299 | 0.100 | 0.265–0.333 |
| 5 | Random (expected) | 0.475 | 0.095 | — |
| 5 | Popularity | 0.499 | 0.100 | 0.462–0.538 |
| 5 | Profile rating | 0.496 | 0.099 | 0.458–0.533 |
| 5 | Review score | 0.455 | 0.091 | 0.420–0.492 |
| 5 | Hybrid (provider-only) | 0.488 | 0.098 | 0.448–0.523 |
| 5 | Hybrid + personal history | 0.484 | 0.097 | 0.445–0.521 |

Additional real evaluation outputs: Spearman rho=0.08, p=0.50 for the training hybrid score versus future mean review; rho=-0.07, p=0.55 for profile rating; and logistic-regression completion AUC=0.515 (0.5 is chance). These results do not establish an advantage over random choice.
