import mysql.connector
from mysql.connector import Error
import pandas as pd

DB_HOST     = "localhost"
DB_USER     = "root"
DB_PASSWORD = "root123"
DB_NAME     = "swiggy_finance"


def get_connection(database=DB_NAME):
    cfg = dict(host=DB_HOST, user=DB_USER, password=DB_PASSWORD, charset="utf8mb4")
    if database:
        cfg["database"] = database
    return mysql.connector.connect(**cfg)


# ──────────────────────────────────────────────
# INIT
# ──────────────────────────────────────────────
def init_database():
    conn = get_connection(database=None)
    cur  = conn.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    cur.execute(f"USE {DB_NAME}")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INT AUTO_INCREMENT PRIMARY KEY,
            name          VARCHAR(100)  NOT NULL,
            email         VARCHAR(100)  UNIQUE NOT NULL,
            password_hash VARCHAR(255)  NOT NULL,
            created_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Insert default user if not exists
    cur.execute("SELECT id FROM users WHERE id = 1")
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO users (id, name, email, password_hash) VALUES (1, 'Main User', 'user@example.com', 'none')"
        )

    cur.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id               INT AUTO_INCREMENT PRIMARY KEY,
            user_id          INT           NOT NULL,
            date             DATE          NOT NULL,
            type             VARCHAR(10)   NOT NULL,
            category         VARCHAR(30)   NOT NULL,
            amount           DECIMAL(12,2) NOT NULL,
            payment_mode     VARCHAR(10)   DEFAULT 'cash',
            orders_completed INT           DEFAULT NULL,
            hours_worked     DECIMAL(5,2)  DEFAULT NULL,
            liters           DECIMAL(6,2)  DEFAULT NULL,
            bunk_name        VARCHAR(100)  DEFAULT NULL,
            upi_app          VARCHAR(50)   DEFAULT NULL,
            expense_category VARCHAR(100)  DEFAULT NULL,
            description      TEXT          DEFAULT NULL,
            created_at       TIMESTAMP     DEFAULT CURRENT_TIMESTAMP,
            updated_at       TIMESTAMP     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS savings_goals (
            id            INT AUTO_INCREMENT PRIMARY KEY,
            user_id       INT           NOT NULL,
            title         VARCHAR(200)  NOT NULL,
            target_amount DECIMAL(12,2) NOT NULL,
            saved_amount  DECIMAL(12,2) DEFAULT 0,
            deadline      DATE          DEFAULT NULL,
            icon          VARCHAR(10)   DEFAULT '🎯',
            created_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    cur.close()
    conn.close()


# ──────────────────────────────────────────────
# USERS
# ──────────────────────────────────────────────
def create_user(name, email, password_hash):
    conn = get_connection()
    cur  = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
            (name, email, password_hash)
        )
        conn.commit()
        return cur.lastrowid
    except Error as e:
        if e.errno == 1062:
            return None          # duplicate email
        raise
    finally:
        cur.close(); conn.close()


def get_user_by_email(email):
    conn = get_connection()
    cur  = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE email = %s", (email,))
    user = cur.fetchone()
    cur.close(); conn.close()
    return user


# ──────────────────────────────────────────────
# TRANSACTIONS
# ──────────────────────────────────────────────
def add_transaction(user_id, d):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        INSERT INTO transactions
            (user_id, date, type, category, amount, payment_mode,
             orders_completed, hours_worked, liters, bunk_name,
             upi_app, expense_category, description)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        user_id, d["date"], d["type"], d["category"], d["amount"],
        d.get("payment_mode", "cash"),
        d.get("orders_completed"), d.get("hours_worked"),
        d.get("liters"),           d.get("bunk_name"),
        d.get("upi_app"),          d.get("expense_category"),
        d.get("description", ""),
    ))
    conn.commit()
    row_id = cur.lastrowid
    cur.close(); conn.close()
    return row_id


def get_transactions_df(user_id, start_date=None, end_date=None,
                        txn_type=None, category=None):
    conn   = get_connection()
    query  = "SELECT * FROM transactions WHERE user_id = %s"
    params = [user_id]
    if start_date:
        query += " AND date >= %s"; params.append(start_date)
    if end_date:
        query += " AND date <= %s"; params.append(end_date)
    if txn_type:
        query += " AND type = %s";  params.append(txn_type)
    if category:
        query += " AND category = %s"; params.append(category)
    query += " ORDER BY date DESC, created_at DESC"
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df


def update_transaction(txn_id, user_id, d):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        UPDATE transactions SET
            date=%s, type=%s, category=%s, amount=%s, payment_mode=%s,
            orders_completed=%s, hours_worked=%s, liters=%s, bunk_name=%s,
            upi_app=%s, expense_category=%s, description=%s
        WHERE id=%s AND user_id=%s
    """, (
        d["date"], d["type"], d["category"], d["amount"],
        d.get("payment_mode","cash"),
        d.get("orders_completed"), d.get("hours_worked"),
        d.get("liters"),           d.get("bunk_name"),
        d.get("upi_app"),          d.get("expense_category"),
        d.get("description",""),
        txn_id, user_id,
    ))
    conn.commit()
    cur.close(); conn.close()


def delete_transaction(txn_id, user_id):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("DELETE FROM transactions WHERE id=%s AND user_id=%s", (txn_id, user_id))
    conn.commit()
    cur.close(); conn.close()


# ──────────────────────────────────────────────
# AGGREGATIONS
# ──────────────────────────────────────────────
def get_summary(user_id, start_date=None, end_date=None):
    """Returns dict with totals per category."""
    conn   = get_connection()
    query  = """
        SELECT category, SUM(amount) as total
        FROM transactions
        WHERE user_id = %s
    """
    params = [user_id]
    if start_date:
        query += " AND date >= %s"; params.append(start_date)
    if end_date:
        query += " AND date <= %s"; params.append(end_date)
    query += " GROUP BY category"
    cur = conn.cursor(dictionary=True)
    cur.execute(query, params)
    rows = cur.fetchall()
    cur.close(); conn.close()
    return {r["category"]: float(r["total"]) for r in rows}


def get_daily_series(user_id, days=30):
    """Daily income/expense totals for the last N days."""
    conn = get_connection()
    query = """
        SELECT date, type, SUM(amount) as total
        FROM transactions
        WHERE user_id = %s AND date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
        GROUP BY date, type
        ORDER BY date
    """
    df = pd.read_sql(query, conn, params=[user_id, days])
    conn.close()
    return df


def get_monthly_series(user_id, months=12):
    """Monthly income/expense totals for the last N months."""
    conn  = get_connection()
    query = """
        SELECT DATE_FORMAT(date, '%%Y-%%m') as month, type, SUM(amount) as total
        FROM transactions
        WHERE user_id = %s AND date >= DATE_SUB(CURDATE(), INTERVAL %s MONTH)
        GROUP BY month, type
        ORDER BY month
    """
    df = pd.read_sql(query, conn, params=[user_id, months])
    conn.close()
    return df


def get_category_breakdown(user_id, start_date=None, end_date=None):
    conn   = get_connection()
    query  = "SELECT category, SUM(amount) as total FROM transactions WHERE user_id=%s"
    params = [user_id]
    if start_date:
        query += " AND date >= %s"; params.append(start_date)
    if end_date:
        query += " AND date <= %s"; params.append(end_date)
    query += " GROUP BY category"
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df


def get_daily_summary_today(user_id):
    conn  = get_connection()
    query = """
        SELECT type, category, SUM(amount) as total,
               SUM(COALESCE(orders_completed,0)) as orders,
               SUM(COALESCE(hours_worked,0)) as hours
        FROM transactions
        WHERE user_id=%s AND date = CURDATE()
        GROUP BY type, category
    """
    cur = conn.cursor(dictionary=True)
    cur.execute(query, (user_id,))
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


# ──────────────────────────────────────────────
# SAVINGS GOALS
# ──────────────────────────────────────────────
def get_goals(user_id):
    conn = get_connection()
    df   = pd.read_sql("SELECT * FROM savings_goals WHERE user_id=%s ORDER BY created_at DESC",
                       conn, params=[user_id])
    conn.close()
    return df


def add_goal(user_id, title, target, saved, deadline, icon):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        INSERT INTO savings_goals (user_id, title, target_amount, saved_amount, deadline, icon)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, (user_id, title, target, saved, deadline, icon))
    conn.commit()
    cur.close(); conn.close()


def update_goal_saved(goal_id, user_id, saved_amount):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("UPDATE savings_goals SET saved_amount=%s WHERE id=%s AND user_id=%s",
                (saved_amount, goal_id, user_id))
    conn.commit()
    cur.close(); conn.close()


def delete_goal(goal_id, user_id):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("DELETE FROM savings_goals WHERE id=%s AND user_id=%s", (goal_id, user_id))
    conn.commit()
    cur.close(); conn.close()
