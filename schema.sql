
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS peptides (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    aliases TEXT,
    category TEXT,
    summary TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS protocols (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    peptide_id INTEGER NOT NULL,
    protocol_name TEXT NOT NULL,
    source_url TEXT,
    source_title TEXT,
    vial_strength TEXT,
    route TEXT,
    typical_range TEXT,
    frequency TEXT,
    cycle_length TEXT,
    timing TEXT,
    rest_period TEXT,
    goal TEXT,
    disclaimer TEXT,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (peptide_id) REFERENCES peptides(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS protocol_steps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    protocol_id INTEGER NOT NULL,
    step_order INTEGER NOT NULL DEFAULT 1,
    week_range TEXT,
    dose TEXT,
    dose_unit TEXT,
    dose_mg TEXT,
    units TEXT,
    ml TEXT,
    frequency TEXT,
    timing TEXT,
    duration TEXT,
    rest_period TEXT,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (protocol_id) REFERENCES protocols(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS reconstitution (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    peptide_id INTEGER NOT NULL,
    protocol_id INTEGER,
    vial_amount REAL,
    vial_unit TEXT DEFAULT 'mg',
    diluent_ml REAL,
    concentration_mg_per_ml REAL,
    mcg_per_unit REAL,
    mg_per_unit REAL,
    unit_type TEXT,
    instructions TEXT,
    storage_notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (peptide_id) REFERENCES peptides(id) ON DELETE CASCADE,
    FOREIGN KEY (protocol_id) REFERENCES protocols(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS supplies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    protocol_id INTEGER NOT NULL,
    item TEXT NOT NULL,
    duration TEXT,
    quantity TEXT,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (protocol_id) REFERENCES protocols(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS protocol_sections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    protocol_id INTEGER NOT NULL,
    section_name TEXT NOT NULL,
    section_text TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (protocol_id) REFERENCES protocols(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS source_pages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT NOT NULL UNIQUE,
    title TEXT,
    h1 TEXT,
    snippet TEXT,
    indexed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
