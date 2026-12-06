"""Reproduce the notebook's time-split evaluation and save its result table."""
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .config import CUTOFF, EVALUATION_RESULTS_FILE, RESOLVED, WEIGHTS
from .data import bookings, providers, rev_full, services
from .stats import build_history, build_provider_stats, static_components


def run_evaluation():
    """Run the unchanged notebook evaluation and return table plus secondary metrics."""
    cutoff = pd.Timestamp(CUTOFF)
    bk_tr, bk_te = bookings[bookings.booked_at < cutoff], bookings[(bookings.booked_at >= cutoff) & (bookings.status == "Completed")]
    rv_tr, rv_te = rev_full[rev_full.reviewed_at < cutoff], rev_full[rev_full.reviewed_at >= cutoff]
    assert bk_tr.booked_at.max() < cutoff <= bk_te.booked_at.min(); assert not set(bk_tr.booking_id) & set(bk_te.booking_id); assert rv_tr.reviewed_at.max() < cutoff
    st_tr, hist_tr = build_provider_stats(bk_tr, rv_tr), build_history(bk_tr, rv_tr); comp_tr = static_components(st_tr)
    w_eval = {key: value for key, value in WEIGHTS.items() if key not in ("availability", "personal")}; scale = sum(w_eval.values())
    hybrid_static = sum(comp_tr[column] * weight for column, weight in w_eval.items()) / scale; w_pers = 0.10
    by_service = {service: list(group.index) for service, group in st_tr.groupby("service_id")}
    static_scores = {"Popularity": st_tr.n_bookings, "Profile rating": st_tr.rating_avg, "Review score": st_tr.review_bayes, "Hybrid (provider-only)": hybrid_static}
    methods = list(static_scores) + ["Hybrid + personal history"]
    def rank_of(true_p, cands, score): return sorted(cands, key=lambda p: (-score[p], p)).index(true_p) + 1
    ranks = {method: [] for method in methods}; n_cands = []
    for _, row in bk_te.iterrows():
        cands = by_service[row.service_id]; n_cands.append(len(cands))
        for method, score in static_scores.items(): ranks[method].append(rank_of(row.provider_id, cands, score))
        pers = {provider: hist_tr.get((row.customer_id, provider), 0.0) for provider in cands}
        score = {provider: hybrid_static[provider] * (1 - w_pers) + w_pers * pers[provider] for provider in cands}
        ranks["Hybrid + personal history"].append(rank_of(row.provider_id, cands, score))
    ranks, n_cands = {method: np.array(values) for method, values in ranks.items()}, np.array(n_cands)
    rng = np.random.default_rng(42)
    def boot_ci(hits, B=2000):
        idx = rng.integers(0, len(hits), (B, len(hits))); return np.percentile(hits[idx].mean(axis=1), [2.5, 97.5])
    rows = []
    for k in (1, 3, 5):
        rnd = np.mean(np.minimum(k, n_cands) / n_cands)
        rows.append(dict(K=k, method="Random (expected)", **{"Recall@K (=HitRate)": rnd, "Precision@K": rnd / k, "95% CI low": np.nan, "95% CI high": np.nan}))
        for method in methods:
            hit = (ranks[method] <= k).astype(float); lo, hi = boot_ci(hit)
            rows.append(dict(K=k, method=method, **{"Recall@K (=HitRate)": hit.mean(), "Precision@K": hit.mean() / k, "95% CI low": lo, "95% CI high": hi}))
    evaluation = pd.DataFrame(rows)
    fut = rv_te.groupby("provider_id").rating.agg(["mean", "size"]).query("size >= 3")
    rho_h, p_h = stats.spearmanr(hybrid_static.loc[fut.index], fut["mean"]); rho_p, p_p = stats.spearmanr(st_tr.rating_avg.loc[fut.index], fut["mean"])
    d = bookings[bookings.status.isin(RESOLVED)].merge(services[["service_id", "min_price_pkr", "max_price_pkr"]], on="service_id").merge(providers[["provider_id", "rating_avg", "years_experience", "verified", "areas"]], on="provider_id")
    d["y"] = (d.status == "Completed").astype(int); d["lead_days"] = (d.scheduled_for - d.booked_at.dt.normalize()).dt.days; d["price_pos"] = (d.quoted_price_pkr - d.min_price_pkr) / (d.max_price_pkr - d.min_price_pkr); d["area_match"] = [area in values for area, values in zip(d.area, d.areas)]; d["verified"] = d.verified.astype(int)
    features = ["lead_days", "price_pos", "rating_avg", "years_experience", "verified", "area_match", "booked_at"]
    x = d[features].copy(); x["booked_at"] = x.booked_at.dt.month; x = pd.concat([x, pd.get_dummies(d.channel, prefix="ch")], axis=1).astype(float); tr = d.booked_at < cutoff
    clf = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(x[tr], d.y[tr]); auc = roc_auc_score(d.y[~tr], clf.predict_proba(x[~tr])[:, 1])
    return evaluation, {"train_bookings": len(bk_tr), "test_cases": len(bk_te), "train_reviews": len(rv_tr), "rho_h": rho_h, "p_h": p_h, "rho_p": rho_p, "p_p": p_p, "auc": auc}


def main():
    """Execute evaluation, write CSV, and print the notebook's reported outputs."""
    evaluation, metrics = run_evaluation(); EVALUATION_RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True); evaluation.to_csv(EVALUATION_RESULTS_FILE, index=False)
    print(f"train bookings: {metrics['train_bookings']}   test cases (completed bookings): {metrics['test_cases']}   train reviews: {metrics['train_reviews']}")
    print(evaluation.round(3).to_string(index=False))
    print(f"Spearman(train hybrid score, future mean review) over providers: rho={metrics['rho_h']:.2f}, p={metrics['p_h']:.2f}")
    print(f"Spearman(profile rating,      future mean review): rho={metrics['rho_p']:.2f}, p={metrics['p_p']:.2f}")
    print(f"Logistic regression predicting booking completion (time split): AUC = {metrics['auc']:.3f}  (0.5 = no better than chance)")
    print(f"Saved: {EVALUATION_RESULTS_FILE}")


if __name__ == "__main__": main()
