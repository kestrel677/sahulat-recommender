# Project synopsis

## Sahulat AI

Sahulat AI is an explainable Streamlit recommender for selecting local service providers. A user supplies a service and area, optionally a customer ID and date; the system validates the request, filters providers, ranks candidates, explains each recommendation, writes an audit log, and stores the request and recommendations in SQLite.

The ranking combines seven transparent components: Bayesian-shrunk review quality (0.30), completion reliability (0.20), profile rating (0.15), verification (0.10), availability (0.10), personal history (0.10), and experience (0.05). Review and reliability estimates use a prior strength of 5 to avoid over-rewarding tiny samples.

The clean data pack has 1,200 customers, 180 providers, 17 services, 8,073 bookings, 2,274 reviews, and 3,166 availability records. It has no missing or duplicate values in these tables, and the checked relationships are valid. However, only 27.8% of bookings match the provider’s listed area, and profile ratings correlate -0.07 with mean actual reviews.

Evaluation uses a time split at 1 August 2026: 6,697 training bookings, 1,881 training reviews, and 703 held-out completed booking cases. The hybrid with personal history has Recall@1/3/5 of 0.095/0.299/0.484; random expectation is 0.095/0.285/0.475. A completion model has AUC 0.515. The small apparent differences, overlapping confidence intervals, and weak downstream correlations (hybrid rho 0.08, p=0.50) support the honest conclusion: the synthetic history contains no learnable choice pattern, so every method performs about the same as random. The app remains useful as a transparent filtering and decision-support interface, not as a validated predictor of customer choice.
