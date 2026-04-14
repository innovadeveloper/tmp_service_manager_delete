"""
Reemplaza los tres archivos de texto plano:
  pool.db        → tabla ports
  streams.db     → tabla streams
  stream_keys.db → índice cubierto por streams (company, unit, cam)
"""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from config import settings


def init_db() -> None:
    Path(settings.state_dir).mkdir(parents=True, exist_ok=True)
    with _conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS ports (
                port INTEGER PRIMARY KEY
            );

            CREATE TABLE IF NOT EXISTS streams (
                mpid    INTEGER PRIMARY KEY,
                v_rtp   INTEGER NOT NULL,
                a_rtp   INTEGER NOT NULL,
                company TEXT    NOT NULL,
                unit    TEXT    NOT NULL,
                cam     TEXT    NOT NULL
            );

            CREATE UNIQUE INDEX IF NOT EXISTS idx_stream_key
                ON streams (company, unit, cam);
        """)


@contextmanager
def _conn():
    conn = sqlite3.connect(settings.db_path, isolation_level=None)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


# ── pool de puertos ──────────────────────────────────────────────────────────

def allocated_ports() -> set[int]:
    with _conn() as conn:
        rows = conn.execute("SELECT port FROM ports").fetchall()
    return {r["port"] for r in rows}


def reserve_ports(v_rtp: int, a_rtp: int) -> None:
    with _conn() as conn:
        conn.execute("BEGIN EXCLUSIVE")
        conn.execute("INSERT INTO ports (port) VALUES (?)", (v_rtp,))
        conn.execute("INSERT INTO ports (port) VALUES (?)", (a_rtp,))
        conn.execute("COMMIT")


def free_ports(v_rtp: int, a_rtp: int) -> None:
    with _conn() as conn:
        conn.execute("DELETE FROM ports WHERE port IN (?, ?)", (v_rtp, a_rtp))


# ── streams ──────────────────────────────────────────────────────────────────

def find_stream_by_key(company: str, unit: str, cam: str) -> sqlite3.Row | None:
    with _conn() as conn:
        return conn.execute(
            "SELECT * FROM streams WHERE company=? AND unit=? AND cam=?",
            (company, unit, cam),
        ).fetchone()


def find_stream_by_id(mpid: int) -> sqlite3.Row | None:
    with _conn() as conn:
        return conn.execute(
            "SELECT * FROM streams WHERE mpid=?", (mpid,)
        ).fetchone()


def save_stream(mpid: int, v_rtp: int, a_rtp: int, company: str, unit: str, cam: str) -> None:
    with _conn() as conn:
        conn.execute(
            "INSERT INTO streams (mpid, v_rtp, a_rtp, company, unit, cam) VALUES (?,?,?,?,?,?)",
            (mpid, v_rtp, a_rtp, company, unit, cam),
        )


def delete_stream(mpid: int) -> None:
    with _conn() as conn:
        conn.execute("DELETE FROM streams WHERE mpid=?", (mpid,))


def list_all_streams() -> list[sqlite3.Row]:
    with _conn() as conn:
        return conn.execute("SELECT * FROM streams").fetchall()
