import argparse
import csv
import sqlite3
from pathlib import Path

DB_PATH = Path("data/peptides.db")

QUERY = '''
SELECT
    p.name AS peptide_name,
    p.aliases,
    p.category,
    p.summary,
    pr.protocol_name,
    pr.source_url,
    pr.source_title,
    pr.vial_strength,
    pr.route,
    pr.typical_range,
    pr.frequency,
    pr.cycle_length,
    pr.timing,
    pr.rest_period,
    pr.goal,
    pr.disclaimer,
    pr.notes,
    ps.step_order,
    ps.week_range,
    ps.dose,
    ps.dose_unit,
    ps.dose_mg,
    ps.units,
    ps.ml,
    ps.frequency AS step_frequency,
    ps.timing AS step_timing,
    ps.duration,
    ps.rest_period AS step_rest_period,
    ps.notes AS step_notes
FROM protocols pr
JOIN peptides p ON p.id = pr.peptide_id
LEFT JOIN protocol_steps ps ON ps.protocol_id = pr.id
ORDER BY p.name, pr.protocol_name, ps.step_order;
'''

def main():
    parser = argparse.ArgumentParser(description="Export protocols from SQLite to CSV.")
    parser.add_argument("--output", default="protocols_export.csv")
    args = parser.parse_args()

    if not DB_PATH.exists():
        raise SystemExit("Database not found. Run: python3 init_db.py")

    with sqlite3.connect(DB_PATH) as conn, open(args.output, "w", newline="", encoding="utf-8") as f:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(QUERY).fetchall()
        fieldnames = rows[0].keys() if rows else []
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(dict(row))

    print(f"Exported {len(rows)} row(s) to {args.output}")

if __name__ == "__main__":
    main()
