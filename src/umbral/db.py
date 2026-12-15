"""Conexión SQLite y esquema (diseño: modelo de datos)."""

import sqlite3

from flask import current_app, g

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS entity (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    name TEXT NOT NULL,
    nif TEXT NOT NULL,
    address TEXT NOT NULL,
    postal_code TEXT NOT NULL,
    city TEXT NOT NULL,
    province TEXT NOT NULL,
    law_49_2002 INTEGER NOT NULL DEFAULT 1,
    beneficiary_art16 INTEGER NOT NULL DEFAULT 1,
    signer_name TEXT NOT NULL,
    signer_role TEXT NOT NULL,
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS donors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL CHECK (kind IN ('fisica', 'juridica')),
    name TEXT NOT NULL,
    nif TEXT NOT NULL UNIQUE,
    address TEXT NOT NULL,
    postal_code TEXT NOT NULL,
    city TEXT NOT NULL,
    province TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS donations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id INTEGER NOT NULL REFERENCES donors(id) ON DELETE RESTRICT,
    date TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    payment_method TEXT NOT NULL,
    purpose TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_donations_donor ON donations(donor_id);
CREATE INDEX IF NOT EXISTS idx_donations_date ON donations(date);

CREATE TABLE IF NOT EXISTS certificates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    donation_id INTEGER NOT NULL UNIQUE REFERENCES donations(id),
    number TEXT NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    seq INTEGER NOT NULL,
    issued_at TEXT NOT NULL,
    UNIQUE (year, seq)
);

-- Certificado anual (R8): uno por donante y ejercicio, con numeración propia.
-- total_cents y donation_count guardan lo certificado al emitir para detectar cambios posteriores.
CREATE TABLE IF NOT EXISTS annual_certificates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id INTEGER NOT NULL REFERENCES donors(id),
    year INTEGER NOT NULL,
    number TEXT NOT NULL UNIQUE,
    seq INTEGER NOT NULL,
    total_cents INTEGER NOT NULL CHECK (total_cents > 0),
    donation_count INTEGER NOT NULL CHECK (donation_count > 0),
    issued_at TEXT NOT NULL,
    UNIQUE (donor_id, year),
    UNIQUE (year, seq)
);

-- Donaciones periódicas (R9): el plan programado. Las cuotas recibidas son filas de donations.
CREATE TABLE IF NOT EXISTS recurring_donations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id INTEGER NOT NULL REFERENCES donors(id) ON DELETE RESTRICT,
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    frequency TEXT NOT NULL CHECK (frequency IN ('mensual', 'trimestral', 'semestral', 'anual')),
    start_date TEXT NOT NULL,
    end_date TEXT,
    payment_method TEXT NOT NULL,
    purpose TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'activa' CHECK (status IN ('activa', 'pausada', 'cancelada')),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

# Columnas añadidas después de la primera versión: se crean también en bases de datos existentes.
MIGRATIONS = {
    "donations": {
        "recurring_id": "INTEGER REFERENCES recurring_donations(id)",
        "occurrence_date": "TEXT",
    },
}

# Una cuota de una recurrencia solo puede registrarse una vez (evita duplicados).
POST_MIGRATION = """
CREATE UNIQUE INDEX IF NOT EXISTS idx_donations_occurrence
    ON donations(recurring_id, occurrence_date) WHERE recurring_id IS NOT NULL;
"""

DEFAULT_ENTITY = {
    "name": "Fundación Umbral",
    "nif": "G99123457",
    "address": "Calle del Umbral, 12",
    "postal_code": "50001",
    "city": "Zaragoza",
    "province": "Zaragoza",
    "law_49_2002": 1,
    "beneficiary_art16": 1,
    "signer_name": "Lucía Ferrer Alba",
    "signer_role": "Secretaria del Patronato",
}


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(db=None):
    db = db or get_db()
    db.executescript(SCHEMA)
    for table, columns in MIGRATIONS.items():
        present = {row["name"] for row in db.execute(f"PRAGMA table_info({table})")}
        for column, definition in columns.items():
            if column not in present:
                db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
    db.executescript(POST_MIGRATION)
    exists = db.execute("SELECT 1 FROM entity WHERE id = 1").fetchone()
    if not exists:
        columns = ", ".join(DEFAULT_ENTITY)
        marks = ", ".join("?" for _ in DEFAULT_ENTITY)
        db.execute(f"INSERT INTO entity (id, {columns}) VALUES (1, {marks})", tuple(DEFAULT_ENTITY.values()))
    db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()
