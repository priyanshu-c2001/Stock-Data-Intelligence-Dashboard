"""
Data seeding script — fetches stock data from yfinance and populates the database.

Usage:
    python scripts/seed_data.py
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, SessionLocal, Base
from app.models import Company, StockData
from app.config import STOCK_UNIVERSE
from app.services.data_fetcher import fetch_all_stocks


def seed():
    print("=" * 60)
    print("  Stock Data Intelligence Dashboard — Data Seeder")
    print("=" * 60)

    # Create tables
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # ── Step 1: Seed Companies ───────────────────────
        print("\n📋 Seeding companies...")
        db.query(Company).delete()
        db.commit()

        for symbol, info in STOCK_UNIVERSE.items():
            company = Company(
                symbol=symbol,
                name=info["name"],
                sector=info["sector"],
            )
            db.add(company)
        db.commit()
        print(f"  ✓ {len(STOCK_UNIVERSE)} companies added\n")

        # ── Step 2: Fetch & Seed Stock Data ──────────────
        print("📈 Fetching stock data from Yahoo Finance (1 year)...")
        print("   This may take a minute...\n")

        db.query(StockData).delete()
        db.commit()

        df = fetch_all_stocks(period="1y")

        if df.empty:
            print("  ✗ No data fetched. Check your internet connection.")
            return

        # ── Step 3: Bulk insert into DB ──────────────────
        print("\n💾 Inserting into database...")
        records = df.to_dict(orient="records")

        batch_size = 500
        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            db.bulk_insert_mappings(StockData, batch)
            db.commit()
            print(f"  → Inserted {min(i + batch_size, len(records))}/{len(records)} rows")

        print(f"\n{'=' * 60}")
        print(f"  ✓ Seeding complete! {len(records)} records in database.")
        print(f"{'=' * 60}")

    except Exception as e:
        db.rollback()
        print(f"\n✗ Error during seeding: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
