"""Request logging and SQLite persistence around the recommender."""
import logging
import sqlite3
import time
from contextlib import closing

import pandas as pd

from .config import DB_FILE, LOG_FILE
from .recommender import RecoError, recommend


def setup_logging():
    """Configure the notebook's file logger without duplicate handlers."""
    logger = logging.getLogger("sahulat"); logger.setLevel(logging.INFO)
    for handler in list(logger.handlers): logger.removeHandler(handler)
    handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler); logger.propagate = False
    return logger


logger = setup_logging()


def sql(query, params=(), fetch=False):
    """Execute one SQLite statement and optionally fetch its rows."""
    with closing(sqlite3.connect(DB_FILE)) as con:
        cur = con.execute(query, params); out = cur.fetchall() if fetch else cur.lastrowid
        con.commit(); return out


def init_db():
    """Create persistence tables if they do not already exist."""
    sql("""CREATE TABLE IF NOT EXISTS requests(
        id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, customer_id TEXT, service TEXT, area TEXT,
        date TEXT, k INTEGER, status TEXT, n_results INTEGER, latency_ms REAL, message TEXT)""")
    sql("""CREATE TABLE IF NOT EXISTS recommendations(
        request_id INTEGER, rank INTEGER, provider_id TEXT, score REAL, why TEXT)""")


init_db()


def safe_recommend(service, area, customer_id=None, date=None, k=5, allow_outside_area=False):
    """Run recommend with error handling, logging, and SQLite storage; never raise."""
    t0 = time.time(); out = dict(results=pd.DataFrame(), warnings=[], message="")
    try:
        out = recommend(service, area, customer_id, date, k, allow_outside_area)
        status = "ok" if len(out["results"]) else "empty"
        logger.info("request service=%s area=%s customer=%s date=%s k=%s -> %s (%d results)", service, area, customer_id, date, k, status, len(out["results"]))
        for warning in out["warnings"]: logger.warning("%s", warning)
    except RecoError as error:
        status, out["message"] = "invalid_input", str(error); logger.warning("invalid input: %s", error)
    except Exception as error:
        status, out["message"] = "error", "Something went wrong. The error was logged."; logger.exception("unexpected error: %s", error)
    ms = (time.time() - t0) * 1000
    rid = sql("INSERT INTO requests(ts,customer_id,service,area,date,k,status,n_results,latency_ms,message) VALUES(datetime('now'),?,?,?,?,?,?,?,?,?)", (customer_id or None, str(service), str(area), date, int(k) if isinstance(k, int) else None, status, len(out["results"]), round(ms, 1), out["message"]))
    for _, row in out["results"].iterrows(): sql("INSERT INTO recommendations VALUES(?,?,?,?,?)", (rid, int(row["rank"]), row.provider_id, float(row.score), row.why))
    out["status"], out["latency_ms"] = status, ms
    return out
