"""
Smart Kirana Pro - SQLite database layer
Stores products, bills, bill items, payments, expenses, customers and audit events.
All money values are stored as integer paise to avoid floating-point rounding.
"""
from __future__ import annotations
import sqlite3
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, timezone

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "smart_kirana.db"

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT UNIQUE,
    barcode TEXT UNIQUE,
    name TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'General',
    unit TEXT NOT NULL DEFAULT 'pcs',
    purchase_price_paise INTEGER NOT NULL DEFAULT 0 CHECK(purchase_price_paise >= 0),
    selling_price_paise INTEGER NOT NULL DEFAULT 0 CHECK(selling_price_paise >= 0),
    stock_qty REAL NOT NULL DEFAULT 0 CHECK(stock_qty >= 0),
    low_stock_qty REAL NOT NULL DEFAULT 5 CHECK(low_stock_qty >= 0),
    gst_rate REAL NOT NULL DEFAULT 0 CHECK(gst_rate >= 0),
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_no TEXT NOT NULL UNIQUE,
    customer_id INTEGER REFERENCES customers(id),
    subtotal_paise INTEGER NOT NULL CHECK(subtotal_paise >= 0),
    discount_paise INTEGER NOT NULL DEFAULT 0 CHECK(discount_paise >= 0),
    tax_paise INTEGER NOT NULL DEFAULT 0 CHECK(tax_paise >= 0),
    total_paise INTEGER NOT NULL CHECK(total_paise >= 0),
    status TEXT NOT NULL CHECK(status IN ('PENDING','PAID','PARTIALLY_PAID','CANCELLED','REFUNDED')),
    created_at TEXT NOT NULL,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS bill_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bill_id INTEGER NOT NULL REFERENCES bills(id),
    product_id INTEGER REFERENCES products(id),
    product_name TEXT NOT NULL,
    quantity REAL NOT NULL CHECK(quantity > 0),
    unit_price_paise INTEGER NOT NULL CHECK(unit_price_paise >= 0),
    unit_cost_paise INTEGER NOT NULL DEFAULT 0 CHECK(unit_cost_paise >= 0),
    line_total_paise INTEGER NOT NULL CHECK(line_total_paise >= 0)
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bill_id INTEGER NOT NULL REFERENCES bills(id),
    method TEXT NOT NULL CHECK(method IN ('CASH','UPI','CARD','OTHER')),
    amount_paise INTEGER NOT NULL CHECK(amount_paise > 0),
    status TEXT NOT NULL CHECK(status IN ('PENDING','CONFIRMED','FAILED','REFUNDED')),
    provider TEXT,
    provider_order_id TEXT UNIQUE,
    provider_payment_id TEXT UNIQUE,
    merchant_reference TEXT,
    upi_transaction_ref TEXT,
    verification_source TEXT NOT NULL DEFAULT 'MANUAL',
    verified_at TEXT,
    created_at TEXT NOT NULL,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS webhook_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    provider TEXT NOT NULL,
    provider_event_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    received_at TEXT NOT NULL,
    processed_at TEXT,
    processing_status TEXT NOT NULL DEFAULT 'RECEIVED' CHECK(processing_status IN ('RECEIVED','PROCESSED','IGNORED','FAILED')),
    UNIQUE(provider, provider_event_id)
);

CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,
    description TEXT,
    amount_paise INTEGER NOT NULL CHECK(amount_paise > 0),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS stock_movements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL REFERENCES products(id),
    movement_type TEXT NOT NULL CHECK(movement_type IN ('OPENING','PURCHASE','SALE','RETURN','ADJUSTMENT')),
    quantity REAL NOT NULL,
    reference TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id INTEGER,
    details TEXT,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_bills_created_at ON bills(created_at);
CREATE INDEX IF NOT EXISTS idx_payments_bill_id ON payments(bill_id);
CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(status);
CREATE INDEX IF NOT EXISTS idx_products_name ON products(name);
"""

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

@contextmanager
def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("PRAGMA journal_mode = WAL")
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

def initialize():
    with connect() as con:
        con.executescript(SCHEMA)
        defaults = {
            "shop_name": "My Kirana Store",
            "currency": "INR",
            "upi_vpa": "",
            "upi_payee_name": "",
            "upi_mode": "MANUAL",
        }
        for key, value in defaults.items():
            con.execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)", (key, value))

def add_product(name, sku, category, unit, purchase_paise, selling_paise, stock, low_stock, gst_rate=0):
    with connect() as con:
        cur = con.execute("""
            INSERT INTO products
            (name,sku,category,unit,purchase_price_paise,selling_price_paise,stock_qty,low_stock_qty,gst_rate,created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?)
        """, (name.strip(), sku.strip() or None, category.strip() or "General", unit,
              int(purchase_paise), int(selling_paise), float(stock), float(low_stock),
              float(gst_rate), now_iso()))
        pid = cur.lastrowid
        if float(stock) > 0:
            con.execute("""INSERT INTO stock_movements
                (product_id,movement_type,quantity,reference,created_at)
                VALUES (?,'OPENING',?,?,?)""", (pid, float(stock), "Opening stock", now_iso()))
        return pid

def list_products(search=""):
    with connect() as con:
        return con.execute("""
            SELECT * FROM products WHERE active=1 AND
            (name LIKE ? OR COALESCE(sku,'') LIKE ? OR COALESCE(barcode,'') LIKE ?)
            ORDER BY name
        """, (f"%{search}%", f"%{search}%", f"%{search}%")).fetchall()

def create_bill(items, payment_method, amount_received_paise, customer_id=None):
    """
    items: list of dicts with product_id and quantity.
    Payment is recorded as PENDING for UPI, CONFIRMED for cash/card entered by operator.
    A UPI QR scan alone NEVER confirms payment.
    """
    if not items:
        raise ValueError("Add at least one item.")
    method = payment_method.upper()
    if method not in {"CASH", "UPI", "CARD", "OTHER"}:
        raise ValueError("Unsupported payment method.")

    with connect() as con:
        subtotal = 0
        normalized = []
        for item in items:
            product = con.execute("SELECT * FROM products WHERE id=? AND active=1",
                                  (int(item["product_id"]),)).fetchone()
            if not product:
                raise ValueError("A selected product no longer exists.")
            qty = float(item["quantity"])
            if qty <= 0 or qty > float(product["stock_qty"]):
                raise ValueError(f"Invalid quantity or insufficient stock for {product['name']}.")
            line = round(qty * int(product["selling_price_paise"]))
            subtotal += line
            normalized.append((product, qty, line))

        total = subtotal
        received = int(amount_received_paise)
        if received <= 0 or received > total:
            raise ValueError("Payment amount must be greater than zero and no more than the bill total.")
        paid_status = "PENDING" if method == "UPI" else "CONFIRMED"
        bill_status = "PAID" if paid_status == "CONFIRMED" and received == total else (
            "PARTIALLY_PAID" if paid_status == "CONFIRMED" else "PENDING")
        invoice_no = "SK-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        cur = con.execute("""
            INSERT INTO bills(invoice_no,customer_id,subtotal_paise,total_paise,status,created_at)
            VALUES(?,?,?,?,?,?)
        """, (invoice_no, customer_id, subtotal, total, bill_status, now_iso()))
        bill_id = cur.lastrowid

        for product, qty, line in normalized:
            con.execute("""
                INSERT INTO bill_items(bill_id,product_id,product_name,quantity,unit_price_paise,unit_cost_paise,line_total_paise)
                VALUES(?,?,?,?,?,?,?)
            """, (bill_id, product["id"], product["name"], qty,
                  product["selling_price_paise"], product["purchase_price_paise"], line))
            # Pending UPI bills do not reduce stock until payment is independently confirmed.
            if method != "UPI":
                con.execute("UPDATE products SET stock_qty=stock_qty-? WHERE id=?", (qty, product["id"]))
                con.execute("""
                    INSERT INTO stock_movements(product_id,movement_type,quantity,reference,created_at)
                    VALUES(?,'SALE',?,?,?)
                """, (product["id"], -qty, invoice_no, now_iso()))

        con.execute("""
            INSERT INTO payments(bill_id,method,amount_paise,status,verification_source,created_at,notes)
            VALUES(?,?,?,?,?,?,?)
        """, (bill_id, method, received, paid_status,
              "MANUAL" if method != "UPI" else "AWAITING_VERIFICATION", now_iso(),
              "UPI payment must be independently verified." if method == "UPI" else None))
        con.execute("INSERT INTO audit_log(event_type,entity_type,entity_id,details,created_at) VALUES(?,?,?,?,?)",
                    ("BILL_CREATED", "bill", bill_id, invoice_no, now_iso()))
        return bill_id, invoice_no, total

def confirm_manual_upi(payment_id: int, transaction_ref: str):
    """
    Operator-assisted confirmation only after checking the merchant's own bank/UPI app.
    Never treat a screenshot, QR scan, customer claim, or entered reference alone as proof.
    """
    if not transaction_ref.strip():
        raise ValueError("Enter the transaction reference after independently checking receipt in the merchant app.")
    with connect() as con:
        payment = con.execute("SELECT * FROM payments WHERE id=? AND method='UPI'",
                              (payment_id,)).fetchone()
        if not payment or payment["status"] != "PENDING":
            raise ValueError("Pending UPI payment not found.")
        con.execute("""
            UPDATE payments SET status='CONFIRMED', upi_transaction_ref=?,
            verification_source='MERCHANT_APP_CHECK', verified_at=? WHERE id=?
        """, (transaction_ref.strip(), now_iso(), payment_id))
        total_confirmed = con.execute("""
            SELECT COALESCE(SUM(amount_paise),0) FROM payments
            WHERE bill_id=? AND status='CONFIRMED'
        """, (payment["bill_id"],)).fetchone()[0]
        bill_total = con.execute("SELECT total_paise FROM bills WHERE id=?",
                                  (payment["bill_id"],)).fetchone()[0]
        status = "PAID" if total_confirmed >= bill_total else "PARTIALLY_PAID"
        if status == "PAID":
            bill = con.execute("SELECT invoice_no FROM bills WHERE id=?", (payment["bill_id"],)).fetchone()
            bill_items = con.execute("SELECT product_id, quantity FROM bill_items WHERE bill_id=?", (payment["bill_id"],)).fetchall()
            for item in bill_items:
                product = con.execute("SELECT name, stock_qty FROM products WHERE id=?", (item["product_id"],)).fetchone()
                if not product or float(product["stock_qty"]) < float(item["quantity"]):
                    raise ValueError("Payment is verified, but stock is no longer sufficient. Reconcile this bill before closing it.")
                con.execute("UPDATE products SET stock_qty=stock_qty-? WHERE id=?", (float(item["quantity"]), item["product_id"]))
                con.execute("""INSERT INTO stock_movements(product_id,movement_type,quantity,reference,created_at)
                    VALUES(?,'SALE',?,?,?)""", (item["product_id"], -float(item["quantity"]), bill["invoice_no"], now_iso()))
        con.execute("UPDATE bills SET status=? WHERE id=?", (status, payment["bill_id"]))
        con.execute("INSERT INTO audit_log(event_type,entity_type,entity_id,details,created_at) VALUES(?,?,?,?,?)",
                    ("UPI_MANUALLY_CONFIRMED", "payment", payment_id, transaction_ref.strip(), now_iso()))

def dashboard_summary():
    with connect() as con:
        products = con.execute("SELECT COUNT(*) FROM products WHERE active=1").fetchone()[0]
        low = con.execute("SELECT COUNT(*) FROM products WHERE active=1 AND stock_qty<=low_stock_qty").fetchone()[0]
        sales = con.execute("""
            SELECT COALESCE(SUM(total_paise),0) FROM bills
            WHERE status IN ('PAID','PARTIALLY_PAID')
            AND date(created_at)=date('now','localtime')
        """).fetchone()[0]
        return {"products": products, "low_stock": low, "sales_paise": sales}
