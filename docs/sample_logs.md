# Sample logs

`src/sahulat/storage.py` configures the `sahulat` logger to write `timestamp | level | message` records to `sahulat_reco.log`. The entries below are representative excerpts from the existing log file. Customer identifiers have been masked; `None` means no customer ID was supplied.

```text
2026-12-06 13:17:05,316 | INFO | request service=Electrician area=DHA customer=None date=None k=5 -> ok (2 results)
2026-12-06 13:17:05,433 | INFO | request service=Plumber area=Clifton customer=None date=2026-12-08 k=5 -> ok (5 results)
2026-12-06 13:17:05,518 | WARNING | invalid input: Unknown service 'Astronaut'. Please choose one of: [valid services omitted]
2026-12-06 13:17:05,579 | INFO | request service=Carpenter area=Gulistan-e-Johar customer=None date=None k=5 -> empty (0 results)
2026-12-06 13:17:05,644 | INFO | request service=Plumber area=DHA customer=C***** date=None k=5 -> ok (5 results)
2026-12-06 13:17:05,644 | WARNING | Customer 'C*****' not found: showing non-personalised results.
```

| Event | Meaning |
|---|---|
| Successful recommendation (`INFO`, `ok`) | A valid request completed and returned the logged number of ranked providers. The date example confirms an availability-constrained search. |
| Validation warning (`WARNING`, `invalid input`) | The request failed input validation before ranking. The application returns `invalid_input` to the interface. |
| Empty recommendation (`INFO`, `empty`) | Input was valid, but no provider matched the filter conditions. |
| Unknown-customer warning | The search continues without personalisation so a typo or new customer does not block results. |

The current implementation logs recommendation and validation activity, including unexpected exceptions through `logger.exception`. It does **not** emit separate SQLite insert/query log entries, although it does save requests and recommendation rows to `sahulat_reco.db`.

To generate real logs, run the app with `streamlit run app.py`, submit a recommendation search, and view the **Logs** tab or open `sahulat_reco.log`. Running `python -m pytest -v` also creates log events because several tests call `safe_recommend`.
