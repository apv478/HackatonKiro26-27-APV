"""Persistencia. Todas las consultas son parametrizadas (R7.3)."""

from .db import get_db

ENTITY_FIELDS = ("name", "nif", "address", "postal_code", "city", "province",
                 "law_49_2002", "beneficiary_art16", "signer_name", "signer_role")
DONOR_FIELDS = ("kind", "name", "nif", "address", "postal_code", "city", "province")


# ---------- Entidad (R1) ----------

def get_entity():
    return get_db().execute("SELECT * FROM entity WHERE id = 1").fetchone()


def save_entity(data):
    db = get_db()
    assignments = ", ".join(f"{field} = ?" for field in ENTITY_FIELDS)
    db.execute(
        f"UPDATE entity SET {assignments}, updated_at = datetime('now') WHERE id = 1",
        tuple(data[field] for field in ENTITY_FIELDS),
    )
    db.commit()


# ---------- Donantes (R2) ----------

def list_donors(query=""):
    sql = """
        SELECT d.*, COUNT(n.id) AS donation_count, COALESCE(SUM(n.amount_cents), 0) AS total_cents,
               MAX(n.date) AS last_date
        FROM donors d LEFT JOIN donations n ON n.donor_id = d.id
    """
    params = ()
    query = (query or "").strip()
    if query:
        sql += " WHERE d.name LIKE ? ESCAPE '\\' OR d.nif LIKE ? ESCAPE '\\'"
        like = "%" + query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        params = (like, like.upper())
    sql += " GROUP BY d.id ORDER BY d.name COLLATE NOCASE"
    return get_db().execute(sql, params).fetchall()


def get_donor(donor_id):
    return get_db().execute("SELECT * FROM donors WHERE id = ?", (donor_id,)).fetchone()


def find_donor_by_nif(nif):
    return get_db().execute("SELECT * FROM donors WHERE nif = ?", (nif,)).fetchone()


def create_donor(data):
    db = get_db()
    cursor = db.execute(
        f"INSERT INTO donors ({', '.join(DONOR_FIELDS)}) VALUES ({', '.join('?' for _ in DONOR_FIELDS)})",
        tuple(data[field] for field in DONOR_FIELDS),
    )
    db.commit()
    return cursor.lastrowid


def donor_options():
    return get_db().execute("SELECT id, name, nif FROM donors ORDER BY name COLLATE NOCASE").fetchall()


# ---------- Donaciones (R3) ----------

DONATION_SELECT = """
    SELECT n.*, d.name AS donor_name, d.nif AS donor_nif, c.number AS certificate_number
    FROM donations n
    JOIN donors d ON d.id = n.donor_id
    LEFT JOIN certificates c ON c.donation_id = n.id
"""


def create_donation(data):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO donations (donor_id, date, amount_cents, payment_method, purpose) VALUES (?, ?, ?, ?, ?)",
        (data["donor_id"], data["date"].isoformat(), data["amount_cents"], data["payment_method"], data["purpose"]),
    )
    db.commit()
    return cursor.lastrowid


def list_donations(donor_id=None, year=None, limit=None):
    sql, params, where = DONATION_SELECT, [], []
    if donor_id:
        where.append("n.donor_id = ?")
        params.append(donor_id)
    if year:
        where.append("substr(n.date, 1, 4) = ?")
        params.append(str(year))
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY n.date DESC, n.id DESC"
    if limit:
        sql += " LIMIT ?"
        params.append(int(limit))
    return get_db().execute(sql, params).fetchall()


def get_donation(donation_id):
    return get_db().execute(DONATION_SELECT + " WHERE n.id = ?", (donation_id,)).fetchone()


def donation_years():
    rows = get_db().execute("SELECT DISTINCT substr(date, 1, 4) AS y FROM donations ORDER BY y DESC").fetchall()
    return [row["y"] for row in rows]


# ---------- Certificados (R4.2) ----------

def get_certificate(donation_id):
    return get_db().execute("SELECT * FROM certificates WHERE donation_id = ?", (donation_id,)).fetchone()


def issue_certificate(donation_id, donation_date, issued_on):
    """Asigna número UMB-AAAA-NNNN correlativo por ejercicio. Idempotente: no renumera."""
    existing = get_certificate(donation_id)
    if existing:
        return existing
    db = get_db()
    year = int(str(donation_date)[:4])
    with db:  # transacción
        seq = db.execute("SELECT COALESCE(MAX(seq), 0) + 1 FROM certificates WHERE year = ?", (year,)).fetchone()[0]
        db.execute(
            "INSERT INTO certificates (donation_id, number, year, seq, issued_at) VALUES (?, ?, ?, ?, ?)",
            (donation_id, f"UMB-{year}-{seq:04d}", year, seq, issued_on.isoformat()),
        )
    return get_certificate(donation_id)


def update_donor(donor_id, data):
    db = get_db()
    assignments = ", ".join(f"{field} = ?" for field in DONOR_FIELDS)
    db.execute(
        f"UPDATE donors SET {assignments}, updated_at = datetime('now') WHERE id = ?",
        tuple(data[field] for field in DONOR_FIELDS) + (donor_id,),
    )
    db.commit()
