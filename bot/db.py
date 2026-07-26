"""
طبقة قاعدة البيانات (SQLite).

كل عمليات التخزين والاسترجاع هنا. الجداول تُنشأ تلقائياً عند أول تشغيل.
تعدّد المستخدمين: كل صف مرتبط بـ owner_id (رقم مستخدم تليغرام)،
وبذلك تكون بيانات كل مستخدم منفصلة تماماً عن غيره.
"""

import sqlite3
from datetime import datetime

from config import DB_PATH

# تصنيفات افتراضية تُنشأ لكل مستخدم جديد.
DEFAULT_INCOME_CATS = ["مبيعات", "خدمات", "أخرى"]
DEFAULT_EXPENSE_CATS = ["رواتب", "إيجار", "مشتريات", "فواتير", "أخرى"]


def _conn():
    """فتح اتصال جديد بقاعدة البيانات مع تفعيل الوصول بالأعمدة بالاسم."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """إنشاء الجداول إن لم تكن موجودة. تُستدعى مرّة عند بدء التشغيل."""
    with _conn() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id         INTEGER PRIMARY KEY,      -- رقم مستخدم تليغرام
                name       TEXT,
                role       TEXT DEFAULT 'user',
                created_at TEXT
            );

            CREATE TABLE IF NOT EXISTS categories (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id INTEGER NOT NULL,
                name     TEXT NOT NULL,
                type     TEXT NOT NULL              -- 'income' أو 'expense'
            );

            CREATE TABLE IF NOT EXISTS transactions (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id    INTEGER NOT NULL,
                type        TEXT NOT NULL,          -- 'income' أو 'expense'
                amount      REAL NOT NULL,
                category_id INTEGER,
                note        TEXT,
                marketer_id INTEGER,                -- إن كانت مبيعة مسوّق
                created_at  TEXT
            );

            CREATE TABLE IF NOT EXISTS marketers (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id   INTEGER NOT NULL,
                name       TEXT NOT NULL,
                phone      TEXT,
                commission REAL DEFAULT 0,          -- نسبة مئوية
                created_at TEXT
            );

            CREATE TABLE IF NOT EXISTS products (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id   INTEGER NOT NULL,
                name       TEXT NOT NULL,
                quantity   INTEGER DEFAULT 0,
                cost       REAL DEFAULT 0,
                price      REAL DEFAULT 0,
                created_at TEXT
            );
            """
        )


def _now():
    return datetime.now().isoformat(timespec="seconds")


# ==================================================================
#  المستخدمون
# ==================================================================
def ensure_user(user_id: int, name: str):
    """تسجيل المستخدم إن لم يكن موجوداً، وزرع التصنيفات الافتراضية له."""
    with _conn() as c:
        row = c.execute("SELECT id FROM users WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            role = "user"
            c.execute(
                "INSERT INTO users (id, name, role, created_at) VALUES (?,?,?,?)",
                (user_id, name, role, _now()),
            )
            for n in DEFAULT_INCOME_CATS:
                c.execute(
                    "INSERT INTO categories (owner_id, name, type) VALUES (?,?, 'income')",
                    (user_id, n),
                )
            for n in DEFAULT_EXPENSE_CATS:
                c.execute(
                    "INSERT INTO categories (owner_id, name, type) VALUES (?,?, 'expense')",
                    (user_id, n),
                )


# ==================================================================
#  التصنيفات
# ==================================================================
def get_categories(owner_id: int, type_: str):
    with _conn() as c:
        return c.execute(
            "SELECT * FROM categories WHERE owner_id = ? AND type = ? ORDER BY name",
            (owner_id, type_),
        ).fetchall()


def add_category(owner_id: int, name: str, type_: str):
    with _conn() as c:
        c.execute(
            "INSERT INTO categories (owner_id, name, type) VALUES (?,?,?)",
            (owner_id, name, type_),
        )


def delete_category(owner_id: int, cat_id: int):
    with _conn() as c:
        c.execute(
            "DELETE FROM categories WHERE id = ? AND owner_id = ?", (cat_id, owner_id)
        )


def get_category_name(owner_id: int, cat_id):
    if cat_id is None:
        return "بدون تصنيف"
    with _conn() as c:
        row = c.execute(
            "SELECT name FROM categories WHERE id = ? AND owner_id = ?",
            (cat_id, owner_id),
        ).fetchone()
        return row["name"] if row else "بدون تصنيف"


# ==================================================================
#  العمليات (دخل / مصروف)
# ==================================================================
def add_transaction(owner_id, type_, amount, category_id=None, note=None, marketer_id=None):
    with _conn() as c:
        c.execute(
            """INSERT INTO transactions
               (owner_id, type, amount, category_id, note, marketer_id, created_at)
               VALUES (?,?,?,?,?,?,?)""",
            (owner_id, type_, amount, category_id, note, marketer_id, _now()),
        )


def get_totals(owner_id: int, period: str = "all"):
    """
    إرجاع (إجمالي الدخل, إجمالي المصروف) للفترة المطلوبة.
    period: 'today' | 'month' | 'all'
    """
    where, params = _period_clause(owner_id, period)
    with _conn() as c:
        income = c.execute(
            f"SELECT COALESCE(SUM(amount),0) t FROM transactions WHERE {where} AND type='income'",
            params,
        ).fetchone()["t"]
        expense = c.execute(
            f"SELECT COALESCE(SUM(amount),0) t FROM transactions WHERE {where} AND type='expense'",
            params,
        ).fetchone()["t"]
    return income, expense


def get_totals_by_category(owner_id: int, type_: str, period: str = "all"):
    # نُمرّر بادئة اسم الجدول "t." لتجنّب تعارض عمود owner_id بعد الـ JOIN.
    where, params = _period_clause(owner_id, period, alias="t.")
    with _conn() as c:
        return c.execute(
            f"""SELECT COALESCE(cat.name,'بدون تصنيف') AS name,
                       SUM(t.amount) AS total
                FROM transactions t
                LEFT JOIN categories cat ON cat.id = t.category_id
                WHERE {where} AND t.type = ?
                GROUP BY t.category_id
                ORDER BY total DESC""",
            (*params, type_),
        ).fetchall()


def _period_clause(owner_id: int, period: str, alias: str = ""):
    """
    بناء شرط SQL للفترة الزمنية. يرجع (نص الشرط, قائمة القيم).
    alias: بادئة اسم الجدول (مثل "t.") عند استخدام JOIN لتفادي غموض الأعمدة.
    """
    base = f"{alias}owner_id = ?"
    params = [owner_id]
    if period == "today":
        base += f" AND date({alias}created_at) = date('now','localtime')"
    elif period == "month":
        base += f" AND strftime('%Y-%m', {alias}created_at) = strftime('%Y-%m','now','localtime')"
    # 'all' لا يضيف شرطاً
    return base, params


# ==================================================================
#  المسوّقون
# ==================================================================
def add_marketer(owner_id, name, phone, commission):
    with _conn() as c:
        c.execute(
            "INSERT INTO marketers (owner_id, name, phone, commission, created_at) VALUES (?,?,?,?,?)",
            (owner_id, name, phone, commission, _now()),
        )


def get_marketers(owner_id: int):
    with _conn() as c:
        return c.execute(
            "SELECT * FROM marketers WHERE owner_id = ? ORDER BY name", (owner_id,)
        ).fetchall()


def get_marketer(owner_id: int, marketer_id: int):
    with _conn() as c:
        return c.execute(
            "SELECT * FROM marketers WHERE id = ? AND owner_id = ?",
            (marketer_id, owner_id),
        ).fetchone()


def get_marketer_sales(owner_id: int, marketer_id: int):
    """إجمالي مبيعات مسوّق معيّن (مجموع عمليات الدخل المرتبطة به)."""
    with _conn() as c:
        row = c.execute(
            "SELECT COALESCE(SUM(amount),0) t FROM transactions WHERE owner_id=? AND marketer_id=?",
            (owner_id, marketer_id),
        ).fetchone()
        return row["t"]


def delete_marketer(owner_id: int, marketer_id: int):
    with _conn() as c:
        c.execute(
            "DELETE FROM marketers WHERE id = ? AND owner_id = ?",
            (marketer_id, owner_id),
        )


# ==================================================================
#  المخزن (المنتجات)
# ==================================================================
def add_product(owner_id, name, quantity, cost, price):
    with _conn() as c:
        c.execute(
            "INSERT INTO products (owner_id, name, quantity, cost, price, created_at) VALUES (?,?,?,?,?,?)",
            (owner_id, name, quantity, cost, price, _now()),
        )


def get_products(owner_id: int):
    with _conn() as c:
        return c.execute(
            "SELECT * FROM products WHERE owner_id = ? ORDER BY name", (owner_id,)
        ).fetchall()


def get_product(owner_id: int, product_id: int):
    with _conn() as c:
        return c.execute(
            "SELECT * FROM products WHERE id = ? AND owner_id = ?",
            (product_id, owner_id),
        ).fetchone()


def update_product_quantity(owner_id: int, product_id: int, new_qty: int):
    with _conn() as c:
        c.execute(
            "UPDATE products SET quantity = ? WHERE id = ? AND owner_id = ?",
            (new_qty, product_id, owner_id),
        )


def delete_product(owner_id: int, product_id: int):
    with _conn() as c:
        c.execute(
            "DELETE FROM products WHERE id = ? AND owner_id = ?", (product_id, owner_id)
        )
