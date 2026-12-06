# Testing

## Executed test run

Command: `& .\\.venv\\Scripts\\python.exe -m pytest -v`  
Environment: Python 3.14.6, pytest 9.2.0  
Result: **13 passed, 2 warnings in 4.38s** (6 December 2026).

The warnings were a Pandas future-compatibility warning when a date has no availability rows and a pytest-cache permission warning. No test failed.

| Test ID | Test scenario | Input or condition | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| `test_normal_electrician_dha` | Normal recommendation | `Electrician`, `DHA`, `k=5` | Non-empty, descending scores; all results serve DHA | Passed; returned in-area, descending results | Pass |
| `test_personalised_customer` | Personalisation | A customer/provider pair with positive prior history | Matching provider receives positive personal-score contribution | Passed | Pass |
| `test_date_filter` | Date availability | `Plumber`, `Clifton`, `2026-12-08` | Results mention an open slot | Passed | Pass |
| `test_invalid_service_name` | Invalid input | Service `Astronaut` | Friendly `invalid_input` status | Passed | Pass |
| `test_invalid_area` | Invalid input | Area `Mars` | Friendly `invalid_input` status | Passed | Pass |
| `test_invalid_k_zero` | Boundary input | `k=0` | Friendly `invalid_input` status | Passed | Pass |
| `test_uncovered_service_area` | No matching providers | A real service/area pair with no listed provider | `empty` status | Passed | Pass |
| `test_date_outside_availability_window` | Availability edge case | `Plumber`, `DHA`, `2026-12-25` | `empty` status | Passed | Pass |
| `test_unknown_customer_cold_start` | Unknown customer | `C99999` | Valid non-personalised results plus one warning | Passed | Pass |
| `test_outside_area_option` | Fallback behaviour | Uncovered pair with `allow_outside_area=True` | Results clearly say provider is outside the requested area | Passed | Pass |
| `test_no_train_test_leakage` | Evaluation data separation | Bookings before/after configured cutoff | Train data precedes test data; no shared booking IDs | Passed | Pass |
| Proposed: `test_request_is_persisted` | Direct database persistence | Call `safe_recommend`, then query `requests` | One row has the returned status/result count | Not executed; no direct persistence assertion exists | Proposed |
| Proposed: `test_recommendations_are_linked_to_request` | Direct recommendation persistence | Successful search with results | One stored row per result, linked by `request_id` | Not executed; no direct persistence assertion exists | Proposed |

The existing suite does call `safe_recommend`, which writes to SQLite as a side effect. After the executed run, the existing database contained the `requests` and `recommendations` tables and 88 stored recommendation rows. This is an inspection result, not a test assertion.
