"""Input validation, ranking, and explanations for recommendations."""
import numpy as np
import pandas as pd

from .config import WEIGHTS
from .data import AREAS, SERVICE_NAMES, availability, customers, bookings, rev_full
from .stats import build_history, build_provider_stats, static_components


class RecoError(Exception):
    """Raised for invalid user input so a UI can show a friendly message."""


STATS_ALL = build_provider_stats(bookings, rev_full)
HIST_ALL = build_history(bookings, rev_full)
COMP_ALL = static_components(STATS_ALL)


def _match(value, options, label):
    for option in options:
        if str(value).strip().lower() == option.lower(): return option
    raise RecoError(f"Unknown {label} '{value}'. Please choose one of: {', '.join(options)}")


def explain(p, contrib, contrib_mean, area, in_area, n_slots, date, slot_list, pers):
    """Create the notebook's human-readable explanation for one provider."""
    parts = [f"serves {area}" if in_area else f"does NOT list {area} (outside your area)"]
    parts.append("verified" if p.verified else "not verified yet")
    parts.append(f"{p.review_mean:.1f}/5 from {int(p.n_reviews)} reviews" if p.n_reviews > 0 else f"no reviews yet (profile rating {p.rating_avg:.1f})")
    if p.n_resolved > 0: parts.append(f"completed {int(p.n_completed)} of {int(p.n_resolved)} resolved bookings")
    parts.append(f"{n_slots} open slot(s) on {date}: {', '.join(slot_list)}" if date else f"{n_slots} open slots this week")
    if pers > 0.5: parts.append("you booked and liked them before")
    elif pers > 0: parts.append("you have booked them before")
    elif pers < 0: parts.append("you had a poor experience with them before (ranked lower)")
    names = {"reviews": "review quality", "reliability": "reliability", "profile": "profile rating", "verified": "verification", "availability": "availability", "experience": "experience"}
    edge = contrib.drop(labels=["personal"], errors="ignore") - contrib_mean.drop(labels=["personal"], errors="ignore")
    text = "; ".join(parts)
    if edge.max() > 1e-9: text += f". Its edge over the other options: {names[edge.idxmax()]}."
    return text


def recommend(service, area, customer_id=None, date=None, k=5, allow_outside_area=False, st=None, comp=None, hist=None, avail=None):
    """Rank matching providers; raise RecoError for invalid input."""
    st, comp, hist, avail = STATS_ALL if st is None else st, COMP_ALL if comp is None else comp, HIST_ALL if hist is None else hist, availability if avail is None else avail
    warns = []
    if not isinstance(k, (int, np.integer)) or not 1 <= k <= 20: raise RecoError("k must be a whole number between 1 and 20.")
    if service is None or str(service).strip() == "": raise RecoError("Please choose a service.")
    if area is None or str(area).strip() == "": raise RecoError("Please choose an area.")
    service, area = _match(service, SERVICE_NAMES, "service"), _match(area, AREAS, "area")
    if customer_id not in (None, ""):
        customer_id = str(customer_id).strip().upper()
        if customer_id not in set(customers.customer_id): warns.append(f"Customer '{customer_id}' not found: showing non-personalised results."); customer_id = None
    else: customer_id = None
    cand = st[st.service_name == service].copy(); cand["in_area"] = cand.areas.apply(lambda values: area in values)
    if not allow_outside_area: cand = cand[cand.in_area]
    if cand.empty: return dict(results=pd.DataFrame(), warnings=warns, message=f"No provider offers {service} in {area}. Try 'show providers outside my area' or another area.")
    av = avail[avail.provider_id.isin(cand.index)]
    if date: av = av[av.date == str(date)]
    slots = av.groupby("provider_id").slot.apply(lambda s: sorted(s))
    cand["n_slots"] = slots.apply(len).reindex(cand.index).fillna(0).astype(int)
    if date:
        cand = cand[cand.n_slots > 0]
        if cand.empty: return dict(results=pd.DataFrame(), warnings=warns, message=f"No {service} provider in {area} has an open slot on {date}. Try another date.")
    X = comp.loc[cand.index, ["reviews", "reliability", "profile", "verified", "experience"]].copy()
    X["availability"] = cand.n_slots / cand.n_slots.max() if cand.n_slots.max() > 0 else 0.0
    X["personal"] = [hist.get((customer_id, provider), 0.0) if customer_id else 0.0 for provider in cand.index]
    contrib = X[list(WEIGHTS)] * pd.Series(WEIGHTS); cand["score"] = contrib.sum(axis=1)
    order = cand.assign(_out=~cand.in_area).sort_values(["_out", "score"], ascending=[True, False]).head(k)
    rows = []
    for rank, (pid, p) in enumerate(order.iterrows(), start=1):
        sl = slots.get(pid, []) if date else []
        rows.append(dict(rank=rank, provider_id=pid, provider=p.provider_name, verified=p.verified, profile_rating=p.rating_avg, reviews=int(p.n_reviews), score=round(float(p.score), 3), why=explain(p, contrib.loc[pid], contrib.mean(), area, p.in_area, int(p.n_slots), date, sl, X.loc[pid, "personal"]), **{f"c_{c}": round(float(contrib.loc[pid, c]), 4) for c in WEIGHTS}))
    res = pd.DataFrame(rows); msg = f"{len(res)} recommendation(s) for {service} in {area}" + (f" on {date}" if date else "") + "."
    return dict(results=res, message=msg, warnings=warns)
