"""Vérifie l'exécution des 30 requêtes SQL de démonstration (lecture seule).

Usage : python scripts/verify_sql_queries.py
Ne modifie aucune donnée et n'affiche aucun secret.
"""
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import services as svc  # noqa: E402

SQL_FILE = ROOT / "LIVRABLES_BD1/06_SQL/30_REQUETES_BD1.sql"


def load_queries() -> list[tuple[str, str]]:
    content = SQL_FILE.read_text(encoding="utf-8")
    parts = re.split(r"\n(?=-- (?:S|I|A)\d{2} —)", content)
    queries: list[tuple[str, str]] = []
    for part in parts:
        match = re.search(r"-- ((?:S|I|A)\d{2}) — (.+)", part)
        if not match or "SELECT" not in part:
            continue
        body = part.split(";", 1)[0]
        queries.append((match.group(1), body[body.index("SELECT"):].strip()))
    return queries


def main() -> int:
    load_dotenv(ROOT / ".env")
    url = svc.normalize_database_url(os.environ.get("DATABASE_URL", ""))
    if not url:
        print("DATABASE_URL manquant.")
        return 2
    queries = load_queries()
    if len(queries) != 30:
        print(f"Nombre de requêtes inattendu : {len(queries)}/30.")
        return 2
    failures: list[tuple[str, str]] = []
    engine = create_engine(url)
    with engine.connect() as conn:
        for query_id, query in queries:
            try:
                conn.execute(text(query)).fetchall()
            except Exception as exc:  # noqa: BLE001
                failures.append((query_id, str(exc).splitlines()[0]))
    if failures:
        for query_id, error in failures:
            print(f"{query_id} FAIL : {error}")
        return 1
    print(f"OK : {len(queries)}/30 requêtes exécutées en lecture seule.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
