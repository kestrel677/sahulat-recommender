"""Provider evidence, customer history, and static score components."""
import numpy as np
import pandas as pd

from .config import PRIOR_M, RESOLVED
from .data import providers


def build_provider_stats(bk, rv, m=PRIOR_M):
    """Compute per-provider evidence using only the supplied bookings and reviews."""
    gm = rv.rating.mean()
    r = rv.groupby("provider_id").rating.agg(r_sum="sum", n_reviews="count")
    res = bk[bk.status.isin(RESOLVED)].assign(done=lambda d: d.status == "Completed")
    gc = res.done.mean()
    c = res.groupby("provider_id").done.agg(n_resolved="size", n_completed="sum")
    st = providers.set_index("provider_id")[["provider_name", "service_id", "service_name", "areas",
                                                "verified", "rating_avg", "years_experience"]].join(r).join(c)
    for col in ["r_sum", "n_reviews", "n_resolved", "n_completed"]:
        st[col] = st[col].fillna(0)
    st["review_mean"] = np.where(st.n_reviews > 0, st.r_sum / st.n_reviews.replace(0, np.nan), np.nan)
    st["review_bayes"] = (st.r_sum + m * gm) / (st.n_reviews + m)
    st["completion"] = (st.n_completed + m * gc) / (st.n_resolved + m)
    st["n_bookings"] = bk.groupby("provider_id").size().reindex(st.index).fillna(0)
    return st


def build_history(bk, rv):
    """Return customer/provider sentiment: liked, neutral, or disliked."""
    done = bk[bk.status == "Completed"][["booking_id", "customer_id", "provider_id"]]
    done = done.merge(rv[["booking_id", "rating"]], on="booking_id", how="left")
    pair = done.groupby(["customer_id", "provider_id"]).rating.agg(["mean", "size"])
    val = {}
    for (customer, provider), row in pair.iterrows():
        if pd.isna(row["mean"]): val[(customer, provider)] = 0.5
        elif row["mean"] >= 4: val[(customer, provider)] = 1.0
        elif row["mean"] <= 2: val[(customer, provider)] = -1.0
        else: val[(customer, provider)] = 0.0
    return val


def static_components(st):
    """Return provider-only signals, each scaled from zero to one."""
    c = pd.DataFrame(index=st.index)
    c["reviews"] = (st.review_bayes - 1) / 4
    c["reliability"] = st.completion
    c["profile"] = (st.rating_avg - 1) / 4
    c["verified"] = st.verified.astype(float)
    c["experience"] = st.years_experience.clip(upper=20) / 20
    return c
