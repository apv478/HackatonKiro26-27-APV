"""Persistencia. Todas las consultas son parametrizadas (R7.3)."""

import sqlite3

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


# ---------- Panel (R5) ----------

def dashboard_stats(year):
    db = get_db()
    totals = db.execute(
        "SELECT COUNT(*) AS donations, COALESCE(SUM(amount_cents), 0) AS total, "
        "COUNT(DISTINCT donor_id) AS active_donors FROM donations"
    ).fetchone()
    year_row = db.execute(
        "SELECT COUNT(*) AS donations, COALESCE(SUM(amount_cents), 0) AS total "
        "FROM donations WHERE substr(date, 1, 4) = ?", (str(year),)
    ).fetchone()
    donors = db.execute("SELECT COUNT(*) FROM donors").fetchone()[0]
    certificates = db.execute("SELECT COUNT(*) FROM certificates").fetchone()[0]
    recurrent = db.execute(
        "SELECT COUNT(*) FROM (SELECT donor_id FROM donations GROUP BY donor_id HAVING COUNT(*) >= 3)"
    ).fetchone()[0]
    return {
        "total_cents": totals["total"],
        "donation_count": totals["donations"],
        "average_cents": totals["total"] // totals["donations"] if totals["donations"] else 0,
        "donor_count": donors,
        "year": year,
        "year_total_cents": year_row["total"],
        "year_count": year_row["donations"],
        "certificate_count": certificates,
        "pending_certificates": totals["donations"] - certificates,
        "recurrent_donors": recurrent,
    }


def totals_by_purpose(year):
    return get_db().execute(
        "SELECT purpose, COUNT(*) AS n, SUM(amount_cents) AS total FROM donations "
        "WHERE substr(date, 1, 4) = ? GROUP BY purpose ORDER BY total DESC", (str(year),)
    ).fetchall()


def totals_by_month(year):
    rows = get_db().execute(
        "SELECT CAST(substr(date, 6, 2) AS INTEGER) AS m, SUM(amount_cents) AS total FROM donations "
        "WHERE substr(date, 1, 4) = ? GROUP BY m", (str(year),)
    ).fetchall()
    by_month = {row["m"]: row["total"] for row in rows}
    return [by_month.get(m, 0) for m in range(1, 13)]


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
    with db:  # sqlite3: confirma al salir o deshace si hay excepción
        seq = db.execute("SELECT COALESCE(MAX(seq), 0) + 1 FROM certificates WHERE year = ?", (year,)).fetchone()[0]
        db.execute(
            "INSERT INTO certificates (donation_id, number, year, seq, issued_at) VALUES (?, ?, ?, ?, ?)",
            (donation_id, f"UMB-{year}-{seq:04d}", year, seq, issued_on.isoformat()),
        )
    return get_certificate(donation_id)


def donor_totals_by_year(donor_id):
    """{ejercicio: céntimos} donados a la entidad por un donante (para la condición de recurrencia)."""
    rows = get_db().execute(
        "SELECT CAST(substr(date, 1, 4) AS INTEGER) AS y, SUM(amount_cents) AS total "
        "FROM donations WHERE donor_id = ? GROUP BY y", (donor_id,)
    ).fetchall()
    return {row["y"]: row["total"] for row in rows}


def donors_with_donations_in_year(year):
    """Donantes con alguna donación en el ejercicio y su número de donaciones (modelo 182)."""
    return get_db().execute(
        "SELECT d.*, COUNT(n.id) AS donation_count FROM donors d JOIN donations n ON n.donor_id = d.id "
        "WHERE substr(n.date, 1, 4) = ? GROUP BY d.id ORDER BY d.name COLLATE NOCASE", (str(year),)
    ).fetchall()


# ---------- Certificados anuales (R8) ----------

def donations_for_year(donor_id, year):
    """Donaciones computables de un donante en un ejercicio, por fecha."""
    return get_db().execute(
        "SELECT * FROM donations WHERE donor_id = ? AND substr(date, 1, 4) = ? ORDER BY date, id",
        (donor_id, str(year)),
    ).fetchall()


def get_annual_certificate(donor_id, year):
    return get_db().execute(
        "SELECT * FROM annual_certificates WHERE donor_id = ? AND year = ?", (donor_id, int(year))
    ).fetchone()


def list_annual_certificates(year=None):
    sql = ("SELECT a.*, d.name AS donor_name FROM annual_certificates a "
           "JOIN donors d ON d.id = a.donor_id")
    params = ()
    if year:
        sql += " WHERE a.year = ?"
        params = (int(year),)
    return get_db().execute(sql + " ORDER BY a.year DESC, a.seq DESC", params).fetchall()


def issue_annual_certificate(donor_id, year, total_cents, donation_count, issued_on):
    """Número UMB-AN-AAAA-NNNN, correlativo por ejercicio. Idempotente: no renumera."""
    existing = get_annual_certificate(donor_id, year)
    if existing:
        return existing
    db = get_db()
    year = int(year)
    with db:
        seq = db.execute("SELECT COALESCE(MAX(seq), 0) + 1 FROM annual_certificates WHERE year = ?",
                         (year,)).fetchone()[0]
        db.execute(
            "INSERT INTO annual_certificates (donor_id, year, number, seq, total_cents, donation_count, issued_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (donor_id, year, f"UMB-AN-{year}-{seq:04d}", seq, total_cents, donation_count, issued_on.isoformat()),
        )
    return get_annual_certificate(donor_id, year)


# ---------- Donaciones periódicas (R9) ----------

RECURRING_SELECT = ("SELECT r.*, d.name AS donor_name, d.nif AS donor_nif, "
                    "(SELECT COUNT(*) FROM donations n WHERE n.recurring_id = r.id) AS received_count, "
                    "(SELECT COALESCE(SUM(amount_cents), 0) FROM donations n WHERE n.recurring_id = r.id) AS received_cents "
                    "FROM recurring_donations r JOIN donors d ON d.id = r.donor_id")


def create_recurring(data):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO recurring_donations (donor_id, amount_cents, frequency, start_date, end_date, payment_method, purpose) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (data["donor_id"], data["amount_cents"], data["frequency"], data["start_date"].isoformat(),
         data["end_date"].isoformat() if data["end_date"] else None, data["payment_method"], data["purpose"]),
    )
    db.commit()
    return cursor.lastrowid


def list_recurring(donor_id=None):
    sql, params = RECURRING_SELECT, ()
    if donor_id:
        sql += " WHERE r.donor_id = ?"
        params = (donor_id,)
    return get_db().execute(sql + " ORDER BY r.status, d.name COLLATE NOCASE", params).fetchall()


def get_recurring(recurring_id):
    return get_db().execute(RECURRING_SELECT + " WHERE r.id = ?", (recurring_id,)).fetchone()


def set_recurring_status(recurring_id, status):
    db = get_db()
    db.execute("UPDATE recurring_donations SET status = ?, updated_at = datetime('now') WHERE id = ?",
               (status, recurring_id))
    db.commit()


def received_occurrences(recurring_id):
    rows = get_db().execute("SELECT occurrence_date FROM donations WHERE recurring_id = ?", (recurring_id,))
    return [row["occurrence_date"] for row in rows]


def register_occurrence(plan, occurrence_date, received_on):
    """Crea la donación de una cuota confirmada. Devuelve None si esa cuota ya estaba registrada."""
    db = get_db()
    try:
        with db:
            cursor = db.execute(
                "INSERT INTO donations (donor_id, date, amount_cents, payment_method, purpose, recurring_id, occurrence_date) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (plan["donor_id"], received_on.isoformat(), plan["amount_cents"], plan["payment_method"],
                 plan["purpose"], plan["id"], occurrence_date.isoformat()),
            )
    except sqlite3.IntegrityError:
        return None
    return cursor.lastrowid


def update_donor(donor_id, data):
    db = get_db()
    assignments = ", ".join(f"{field} = ?" for field in DONOR_FIELDS)
    db.execute(
        f"UPDATE donors SET {assignments}, updated_at = datetime('now') WHERE id = ?",
        tuple(data[field] for field in DONOR_FIELDS) + (donor_id,),
    )
    db.commit()
