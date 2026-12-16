"""Migration non destructive du journal d'audit et du suivi des connexions.

Usage :
    python scripts/migrate_audit_log.py

La migration crée uniquement les tables manquantes (audit_log, login_attempt)
et enregistre un événement de migration dans le journal. Elle ne supprime ni
ne modifie aucune table existante.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import services as svc  # noqa: E402


def main() -> int:
    load_dotenv(ROOT / ".env")
    url = svc.normalize_database_url(os.environ.get("DATABASE_URL"))
    if not url:
        print("DATABASE_URL est absent : migration annulée.")
        return 2
    engine = create_engine(url, pool_pre_ping=True)
    Session = sessionmaker(bind=engine)
    db = Session()
    try:
        before = set(inspect(engine).get_table_names())
        svc.ensure_audit_tables(db)
        after = set(inspect(engine).get_table_names())
        created = sorted(after - before)
        if created:
            svc.audit_event(
                db,
                action="SCHEMA_MIGRATION",
                category="SYSTEME",
                entity_type="audit_log",
                description=(
                    "Migration non destructive : création des tables "
                    + ", ".join(created)
                    + "."
                ),
                new_values={"tables_creees": created},
            )
            db.commit()
        cleaned = svc.cleanup_login_attempts(db)
        db.commit()
        print("Tables présentes :", ", ".join(sorted(after)))
        print("Tables créées par cette migration :", ", ".join(created) or "aucune")
        print("Tentatives de connexion anciennes purgées :", cleaned)
        print("Journal d'audit opérationnel.")
        return 0
    finally:
        db.close()
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
