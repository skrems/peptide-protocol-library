import argparse
import csv
import sqlite3
from pathlib import Path

DB_PATH = Path("data/peptides.db")

def get_or_create_peptide(conn, name, aliases="", category="", summary=""):
    row = conn.execute("SELECT id FROM peptides WHERE name = ?", (name,)).fetchone()
    if row:
        peptide_id = row[0]
        conn.execute(
            "UPDATE peptides SET aliases = COALESCE(NULLIF(?, ''), aliases), category = COALESCE(NULLIF(?, ''), category), summary = COALESCE(NULLIF(?, ''), summary) WHERE id = ?",
            (aliases, category, summary, peptide_id),
        )
        return peptide_id
    cur = conn.execute(
        "INSERT INTO peptides (name, aliases, category, summary) VALUES (?, ?, ?, ?)",
        (name, aliases, category, summary),
    )
    return cur.lastrowid

def get_or_create_protocol(conn, peptide_id, r):
    protocol_name = (r.get("protocol_name") or f"{r.get('peptide_name')} Protocol").strip()
    row = conn.execute(
        "SELECT id FROM protocols WHERE peptide_id = ? AND protocol_name = ?",
        (peptide_id, protocol_name),
    ).fetchone()
    if row:
        return row[0]

    cur = conn.execute(
        '''
        INSERT INTO protocols
        (peptide_id, protocol_name, source_url, source_title, vial_strength, route, typical_range,
         frequency, cycle_length, timing, rest_period, goal, disclaimer, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''',
        (
            peptide_id,
            protocol_name,
            (r.get("source_url") or "").strip(),
            (r.get("source_title") or "").strip(),
            (r.get("vial_strength") or "").strip(),
            (r.get("route") or "").strip(),
            (r.get("typical_range") or "").strip(),
            (r.get("frequency") or "").strip(),
            (r.get("cycle_length") or "").strip(),
            (r.get("timing") or "").strip(),
            (r.get("rest_period") or "").strip(),
            (r.get("goal") or "").strip(),
            (r.get("disclaimer") or "").strip(),
            (r.get("notes") or "").strip(),
        ),
    )
    return cur.lastrowid

def import_protocol_csv(csv_path):
    if not DB_PATH.exists():
        raise SystemExit("Database not found. Run: python3 init_db.py")

    with sqlite3.connect(DB_PATH) as conn, open(csv_path, newline="", encoding="utf-8-sig") as f:
        conn.execute("PRAGMA foreign_keys = ON;")
        reader = csv.DictReader(f)
        count = 0

        for r in reader:
            peptide_name = (r.get("peptide_name") or "").strip()
            if not peptide_name:
                continue

            peptide_id = get_or_create_peptide(
                conn,
                peptide_name,
                (r.get("aliases") or "").strip(),
                (r.get("category") or "").strip(),
                (r.get("summary") or "").strip(),
            )
            protocol_id = get_or_create_protocol(conn, peptide_id, r)

            conn.execute(
                '''
                INSERT INTO protocol_steps
                (protocol_id, step_order, week_range, dose, dose_unit, dose_mg, units, ml, frequency, timing, duration, rest_period, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''',
                (
                    protocol_id,
                    int(r.get("step_order") or 1),
                    (r.get("week_range") or "").strip(),
                    (r.get("dose") or "").strip(),
                    (r.get("dose_unit") or "").strip(),
                    (r.get("dose_mg") or "").strip(),
                    (r.get("units") or "").strip(),
                    (r.get("ml") or "").strip(),
                    (r.get("step_frequency") or r.get("frequency") or "").strip(),
                    (r.get("step_timing") or r.get("timing") or "").strip(),
                    (r.get("duration") or "").strip(),
                    (r.get("step_rest_period") or r.get("rest_period") or "").strip(),
                    (r.get("step_notes") or "").strip(),
                ),
            )

            # Add reconstitution once per protocol if provided on row 1
            if str(r.get("step_order") or "1") == "1" and (r.get("vial_amount") or "").strip():
                conn.execute(
                    '''
                    INSERT INTO reconstitution
                    (peptide_id, protocol_id, vial_amount, vial_unit, diluent_ml, concentration_mg_per_ml,
                     mcg_per_unit, mg_per_unit, unit_type, instructions, storage_notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''',
                    (
                        peptide_id,
                        protocol_id,
                        float(r.get("vial_amount") or 0),
                        (r.get("vial_unit") or "mg").strip(),
                        float(r.get("diluent_ml") or 0),
                        float(r.get("concentration_mg_per_ml") or 0),
                        float(r.get("mcg_per_unit") or 0),
                        float(r.get("mg_per_unit") or 0),
                        (r.get("unit_type") or "U-100 insulin syringe").strip(),
                        (r.get("reconstitution_instructions") or "").strip(),
                        (r.get("storage_notes") or "").strip(),
                    ),
                )
            count += 1

        conn.commit()

    print(f"Imported {count} protocol step(s) from {csv_path}")

def import_sections_csv(csv_path):
    if not Path(csv_path).exists():
        return

    with sqlite3.connect(DB_PATH) as conn, open(csv_path, newline="", encoding="utf-8-sig") as f:
        conn.execute("PRAGMA foreign_keys = ON;")
        reader = csv.DictReader(f)
        count = 0
        for r in reader:
            peptide_name = (r.get("peptide_name") or "").strip()
            protocol_name = (r.get("protocol_name") or "").strip()
            section_name = (r.get("section_name") or "").strip()
            section_text = (r.get("section_text") or "").strip()
            if not peptide_name or not protocol_name or not section_name:
                continue
            row = conn.execute(
                '''
                SELECT pr.id
                FROM protocols pr
                JOIN peptides p ON p.id = pr.peptide_id
                WHERE p.name = ? AND pr.protocol_name = ?
                ''',
                (peptide_name, protocol_name),
            ).fetchone()
            if not row:
                continue
            conn.execute(
                "INSERT INTO protocol_sections (protocol_id, section_name, section_text) VALUES (?, ?, ?)",
                (row[0], section_name, section_text),
            )
            count += 1
        conn.commit()
    print(f"Imported {count} section(s) from {csv_path}")

def import_supplies_csv(csv_path):
    if not Path(csv_path).exists():
        return

    with sqlite3.connect(DB_PATH) as conn, open(csv_path, newline="", encoding="utf-8-sig") as f:
        conn.execute("PRAGMA foreign_keys = ON;")
        reader = csv.DictReader(f)
        count = 0
        for r in reader:
            peptide_name = (r.get("peptide_name") or "").strip()
            protocol_name = (r.get("protocol_name") or "").strip()
            if not peptide_name or not protocol_name:
                continue
            row = conn.execute(
                '''
                SELECT pr.id
                FROM protocols pr
                JOIN peptides p ON p.id = pr.peptide_id
                WHERE p.name = ? AND pr.protocol_name = ?
                ''',
                (peptide_name, protocol_name),
            ).fetchone()
            if not row:
                continue
            conn.execute(
                "INSERT INTO supplies (protocol_id, item, duration, quantity, notes) VALUES (?, ?, ?, ?, ?)",
                (row[0], r.get("item",""), r.get("duration",""), r.get("quantity",""), r.get("notes","")),
            )
            count += 1
        conn.commit()
    print(f"Imported {count} supply record(s) from {csv_path}")

def main():
    parser = argparse.ArgumentParser(description="Import peptide protocol CSV into local SQLite database.")
    parser.add_argument("--csv", required=True, help="Path to protocol CSV file")
    parser.add_argument("--sections-csv", default="", help="Optional sections CSV file")
    parser.add_argument("--supplies-csv", default="", help="Optional supplies CSV file")
    args = parser.parse_args()
    import_protocol_csv(args.csv)
    if args.sections_csv:
        import_sections_csv(args.sections_csv)
    if args.supplies_csv:
        import_supplies_csv(args.supplies_csv)

if __name__ == "__main__":
    main()
