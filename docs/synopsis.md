# Sahulat AI — Personalised Service Recommendations

## Project title

**Sahulat AI — Personalised Service Recommendations**
FemHack 2026 / Saylani IT Hackathon

## Problem statement

Finding a local service provider can require comparing scattered information about service coverage, reviews, reliability, availability, and verification. Users also need to understand why a provider was suggested.

## Target audience

People seeking local household, health, education, bill-payment, and other services in the areas represented in the supplied Sahulat data.

## Proposed solution

Sahulat AI is a Streamlit application where a user selects a service and area, with optional date and customer ID. It returns ranked providers, a plain-language explanation for each result, and saves each search for later viewing.

## AI / recommendation approach

The system first applies hard filters for service, area, and optional date availability. It then uses an explainable weighted ranking: Bayesian-shrunk review quality (0.30), completion reliability (0.20), profile rating (0.15), verification (0.10), availability (0.10), customer history (0.10), and experience (0.05). The shrinkage prior is 5, reducing the effect of very small review or booking samples.

## Dataset used

The supplied clean Sahulat data pack contains six CSV tables: 1,200 customers, 180 providers, 17 services, 8,073 bookings, 2,274 reviews, and 3,166 availability records.

## Technology stack

Python, Streamlit, Pandas, NumPy, SciPy, scikit-learn, SQLite, and pytest. The application uses Streamlit charts; Plotly is not imported by the current source code.

## Success criteria

Accept valid searches, reject invalid inputs clearly, return explainable ranked matches when data supports them, respect date availability and area choices, and retain request/recommendation history in SQLite.

## Current limitations

The supplied data is synthetic. Its held-out evaluation does not show predictive lift over random provider choice, so scores are decision-support heuristics rather than calibrated quality probabilities. Availability is a static snapshot, not live booking capacity; the app does not create bookings. Historical area coverage is also inconsistent with provider area lists.
