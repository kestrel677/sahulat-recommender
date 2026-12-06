"""Sahulat AI: Personalised Service Recommendations (Streamlit frontend).

Run from the project root:   streamlit run app.py

This file only draws the interface. All recommendation logic lives in src/sahulat
(safe_recommend validates input, ranks providers, writes the log file and saves to SQLite).
Everything shown here comes from the real data files, the real recommender and the real database.
"""
import html
import sqlite3
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

st.set_page_config(page_title="Sahulat AI", page_icon="🛠️", layout="wide")

# ---------------------------------------------------------------- backend import
try:
    from sahulat.storage import safe_recommend
except Exception as exc:  # show a friendly message instead of a traceback
    st.error(f"Could not load the recommender from src/sahulat/storage.py: {exc}")
    st.stop()

try:
    from sahulat import config as _cfg
except Exception:
    _cfg = None


def _setting(names, default):
    """Read a path setting from sahulat.config if it exists, else use the default."""
    for n in names:
        if _cfg is not None and hasattr(_cfg, n):
            return getattr(_cfg, n)
    return default


def _as_path(value) -> Path:
    p = Path(value)
    return p if p.is_absolute() else ROOT / p


DB_PATH = _as_path(_setting(["DB_FILE", "DB_PATH", "DATABASE_PATH"], "sahulat_reco.db"))
LOG_PATH = _as_path(_setting(["LOG_FILE", "LOG_PATH"], "sahulat_reco.log"))
DATA_DIR = _as_path(_setting(["DATA_DIR", "DATA_PATH", "CLEAN_DIR"], "data/Sahulat_Data_Pack/clean"))
if not (DATA_DIR / "bookings.csv").exists():
    DATA_DIR = ROOT / "data" / "Sahulat_Data_Pack" / "clean"

# ---------------------------------------------------------------- styling
st.markdown(
    """
<style>
:root { --ink:#0f172a; --muted:#475569; --brand:#0f766e; --brand2:#2563eb; --line:#e2e8f0; }
.hero { padding:28px 32px; border-radius:20px; color:#fff; margin-bottom:18px;
  background: radial-gradient(900px 300px at 85% -20%, rgba(56,189,248,.45), transparent 60%),
              linear-gradient(120deg,#0f766e 0%,#1d4ed8 100%);
  box-shadow:0 10px 30px rgba(15,118,110,.25); animation:fadeUp .5s ease both; }
.hero h1 { margin:0 0 6px 0; font-size:2rem; letter-spacing:-.02em; color:#fff; }
.hero p { margin:0; opacity:.92; font-size:1.02rem; }
.card { background:linear-gradient(180deg,#ffffff,#f8fafc); border:1px solid var(--line); border-radius:16px;
  padding:16px 18px; margin:10px 0 2px 0; color:var(--ink); box-shadow:0 2px 10px rgba(15,23,42,.06);
  transition:transform .2s ease, box-shadow .2s ease; animation:fadeUp .45s ease both; }
.card:hover { transform:translateY(-2px); box-shadow:0 10px 24px rgba(15,23,42,.12); }
.card .top { display:flex; align-items:center; gap:12px; flex-wrap:wrap; }
.rank { width:34px; height:34px; border-radius:50%; display:flex; align-items:center; justify-content:center;
  font-weight:700; color:#fff; background:linear-gradient(135deg,#0f766e,#2563eb); }
.name { font-size:1.1rem; font-weight:700; }
.pill { font-size:.78rem; padding:3px 10px; border-radius:999px; border:1px solid var(--line); background:#f1f5f9; color:var(--muted); }
.pill.ok { background:#dcfce7; border-color:#bbf7d0; color:#166534; }
.pill.warn { background:#fef3c7; border-color:#fde68a; color:#92400e; }
.score { margin-left:auto; text-align:right; font-weight:700; color:var(--brand); font-size:1.15rem; }
.score small { display:block; font-weight:500; color:var(--muted); font-size:.72rem; }
.why { margin-top:10px; color:var(--muted); font-size:.93rem; line-height:1.45; }
.bar { height:6px; border-radius:999px; background:#e2e8f0; margin-top:10px; overflow:hidden; }
.bar > span { display:block; height:100%; background:linear-gradient(90deg,#0f766e,#38bdf8); border-radius:999px; }
@keyframes fadeUp { from { opacity:0; transform:translateY(8px);} to { opacity:1; transform:none; } }
button:focus-visible, [role=tab]:focus-visible { outline:3px solid #2563eb !important; outline-offset:2px; }
@media (max-width:640px){ .hero{padding:20px;} .hero h1{font-size:1.5rem;} .score{margin-left:0;text-align:left;} }
@media (prefers-reduced-motion: reduce){ *{animation:none !important; transition:none !important;} }
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------- real data (cached)
@st.cache_data(show_spinner=False)
def load_tables():
    t = {n: pd.read_csv(DATA_DIR / f"{n}.csv") for n in
         ["customers", "providers", "services", "bookings", "reviews", "provider_availability"]}
    return t


try:
    T = load_tables()
except Exception as exc:
    st.error(f"Could not read the data files in {DATA_DIR}: {exc}")
    st.stop()

services_df, providers_df = T["services"], T["providers"]
AREAS = sorted({a for s in providers_df.areas_served for a in s.split(";")})
DATES = sorted(T["provider_availability"].date.unique())
CATEGORIES = ["All categories"] + sorted(services_df.category.unique())


def esc(x) -> str:
    return html.escape(str(x))


# ---------------------------------------------------------------- hero
st.markdown(
    """<div class="hero"><h1>Sahulat AI</h1>
<p>Personalised service recommendations: find a trusted provider for your area, with a clear reason for every suggestion.</p></div>""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- sidebar: search controls
with st.sidebar:
    st.header("Find a provider")
    category = st.selectbox("Service category", CATEGORIES)
    pool = services_df if category == CATEGORIES[0] else services_df[services_df.category == category]
    service = st.selectbox("Service", sorted(pool.service_name))
    area = st.selectbox("Your area", AREAS, index=AREAS.index("DHA") if "DHA" in AREAS else 0)
    date_choice = st.selectbox("Date", ["Any day this week"] + DATES)
    customer = st.text_input("Customer ID (optional)", placeholder="e.g. C00010",
                             help="Adds a personal boost for providers you booked and liked before.")
    k = st.slider("How many recommendations", 1, 10, 5)
    outside = st.checkbox("Also show providers outside my area", value=False)
    go = st.button("Recommend", type="primary")

if go:
    with st.spinner("Finding the best providers..."):
        res = safe_recommend(service, area, customer.strip() or None,
                             None if date_choice == "Any day this week" else date_choice, int(k), bool(outside))
    st.session_state["res"] = res
    st.session_state["query"] = dict(service=service, area=area, date=date_choice)
    st.toast(f"Search finished: {res.get('status', '')}")

tab_rec, tab_dash, tab_hist, tab_logs, tab_about = st.tabs(
    ["Recommendations", "Dashboard", "Recent requests", "Logs", "About"])

# ---------------------------------------------------------------- tab 1: recommendations
with tab_rec:
    res = st.session_state.get("res")
    if res is None:
        st.info("Choose a service and area in the sidebar, then press **Recommend**.")
    else:
        status = res.get("status")
        for w in res.get("warnings", []):
            st.warning(w)
        df = res.get("results", pd.DataFrame())
        if status == "invalid_input":
            st.error(res.get("message", "Invalid input."))
        elif status == "error":
            st.error(res.get("message", "Something went wrong."))
        elif df is None or df.empty:
            st.info(res.get("message", "No providers found."))
        else:
            st.success(res["message"] + f"  (answered in {res.get('latency_ms', 0):.0f} ms)")
            sort_by = st.radio("Sort cards by", ["Recommendation score", "Profile rating", "Number of reviews"],
                               horizontal=True)
            col = {"Recommendation score": "score", "Profile rating": "profile_rating",
                   "Number of reviews": "reviews"}[sort_by]
            view = df.sort_values(col, ascending=False).reset_index(drop=True)
            top_score = max(float(df.score.max()), 1e-9)

            left, right = st.columns([3, 2])
            with left:
                for _, r in view.iterrows():
                    pid = r.provider_id
                    prov = providers_df[providers_df.provider_id == pid].iloc[0]
                    svc = services_df[services_df.service_id == prov.service_id].iloc[0]
                    ver = '<span class="pill ok">Verified</span>' if r.verified else '<span class="pill warn">Not verified</span>'
                    width = max(0, min(100, 100 * float(r.score) / top_score))
                    st.markdown(
                        f"""<div class="card"><div class="top"><div class="rank">{int(r['rank'])}</div>
<div><div class="name">{esc(r.provider)}</div></div>{ver}
<span class="pill">Profile rating {float(r.profile_rating):.1f}</span>
<span class="pill">{int(r.reviews)} reviews</span>
<div class="score">{float(r.score):.3f}<small>match score</small></div></div>
<div class="why">{esc(r.why)}</div>
<div class="bar"><span style="width:{width:.0f}%"></span></div></div>""",
                        unsafe_allow_html=True)
                    with st.expander(f"Details for {r.provider}"):
                        st.write(f"**Service:** {svc.service_name} ({svc.category})")
                        st.write(f"**Typical price range:** PKR {int(svc.min_price_pkr):,} to {int(svc.max_price_pkr):,}")
                        st.write(f"**Experience:** {int(prov.years_experience)} years")
                        st.write(f"**Areas served:** {prov.areas_served.replace(';', ', ')}")
                        st.write(f"**Joined:** {prov.joined_date}")
                        parts = {c[2:]: float(r[c]) for c in view.columns if c.startswith("c_")}
                        st.caption("Score contribution of each signal")
                        st.dataframe(pd.DataFrame({"signal": list(parts), "contribution": list(parts.values())}),
                                     hide_index=True)
            with right:
                st.subheader("Why they ranked this way")
                cols = [c for c in df.columns if c.startswith("c_")]
                chart = df.assign(label=df["rank"].astype(str) + ". " + df.provider).set_index("label")[cols]
                chart.columns = [c[2:] for c in cols]
                st.bar_chart(chart, horizontal=True)
                st.caption("Each bar is the weighted contribution of review quality, reliability, profile rating, "
                           "verification, availability, personal history and experience.")
                st.download_button("Download results (CSV)", df.to_csv(index=False).encode("utf-8"),
                                   file_name="sahulat_recommendations.csv", mime="text/csv")

# ---------------------------------------------------------------- tab 2: dashboard (all numbers computed from the data)
with tab_dash:
    st.subheader("Platform overview (computed from the dataset)")
    b, rv = T["bookings"], T["reviews"]
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Providers", f"{len(providers_df):,}")
    m2.metric("Verified", f"{providers_df.verified.astype(bool).mean():.0%}")
    m3.metric("Customers", f"{len(T['customers']):,}")
    m4.metric("Bookings", f"{len(b):,}")
    m5.metric("Avg review", f"{rv.rating.mean():.2f} / 5")
    c1, c2 = st.columns(2)
    with c1:
        st.caption("Bookings by service")
        st.bar_chart(b.merge(services_df, on="service_id").groupby("service_name").size().sort_values())
    with c2:
        st.caption("Providers per area")
        st.bar_chart(providers_df.assign(a=providers_df.areas_served.str.split(";")).explode("a")
                     .groupby("a").size().sort_values())
    c3, c4 = st.columns(2)
    with c3:
        st.caption("Booking outcomes")
        st.bar_chart(b.status.value_counts())
    with c4:
        st.caption("Review rating distribution")
        st.bar_chart(rv.rating.value_counts().sort_index())

# ---------------------------------------------------------------- tab 3: saved history (SQLite)
with tab_hist:
    st.subheader("Saved requests (SQLite)")
    st.caption("Every search is stored in the database and survives an app restart.")
    try:
        with sqlite3.connect(DB_PATH) as con:
            hist = pd.read_sql_query(
                "SELECT id, ts, customer_id, service, area, date, status, n_results, latency_ms "
                "FROM requests ORDER BY id DESC LIMIT 20", con)
        if hist.empty:
            st.info("No requests saved yet. Run a search first.")
        else:
            st.dataframe(hist, hide_index=True)
            st.write(f"Showing the latest {len(hist)} requests.")
    except Exception as exc:
        st.info(f"No saved history yet ({exc}). Run a search first.")
    if st.button("Refresh history"):
        st.rerun()

# ---------------------------------------------------------------- tab 4: logs
with tab_logs:
    st.subheader("Application log (last 30 lines)")
    try:
        lines = LOG_PATH.read_text(encoding="utf-8").splitlines()[-30:]
        st.code("\n".join(lines) if lines else "(log is empty)", language="text")
    except Exception:
        st.info("No log file yet. Run a search first.")

# ---------------------------------------------------------------- tab 5: about
with tab_about:
    st.subheader("How it works")
    st.markdown(
        """
1. **Filter:** only providers who offer the service, serve your area and (if you pick a date) have an open slot.
2. **Score:** shrunk review average, reliability, profile rating, verification, availability, your own history, experience.
3. **Explain:** every card says why that provider was suggested.
4. **Store and log:** each request is saved in SQLite and written to the log file.

**Honest note:** on this synthetic dataset, evaluation shows every ranking method (including popularity and rating-based
baselines) performs about the same as random on held-out bookings, because the booking history has no learnable pattern.
The filters and explanations are the working product value. Details are in the README.
""")