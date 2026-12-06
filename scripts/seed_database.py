
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.database import Base, engine, SessionLocal
from backend.app.models.incident import Incident

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_incident_candidates.csv"
)


def clean_value(value):
    if pd.isna(value):
        return None
    return value


def seed_database():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")

    print("Initializing SQLite database...")

    Base.metadata.create_all(bind=engine)

    print("Database tables initialized.")

    df = pd.read_csv(DATA_FILE)

    print(f"Loaded {len(df)} candidate records from CSV.")

    session = SessionLocal()

    try:
        inserted = 0
        updated = 0

        for record in df.to_dict(orient="records"):

            candidate_id = str(record["candidate_id"])

            incident = session.query(Incident).filter_by(
                candidate_id=candidate_id
            ).first()

            values = {
                key: clean_value(value)
                for key, value in record.items()
            }

            values["window_start"] = (
                pd.to_datetime(values["window_start"]).to_pydatetime()
                if values.get("window_start") is not None
                else None
            )

            if values.get("isolation_forest_flag") is not None:
                values["isolation_forest_flag"] = int(
                    values["isolation_forest_flag"]
                )

            if incident:
                for key, value in values.items():
                    setattr(incident, key, value)
                updated += 1
            else:
                session.add(Incident(**values))
                inserted += 1

        session.commit()

        total = session.query(Incident).count()

        print("\nDatabase seeding completed!")
        print(f"New records inserted: {inserted}")
        print(f"Existing records updated: {updated}")
        print(f"Total records in SQLite: {total}")

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


if __name__ == "__main__":
    seed_database()
