<<<<<<< HEAD
from datetime import date, timedelta
from db_connection import get_connection, fetch_df, fetch_one

def record_sale(product_id, store_id, qty, unit_price, discount_pct=0, reference=None):
    sold, used = 0, []
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT batch_id, quantity_remaining FROM batches
                WHERE product_id=%s AND store_id=%s
                  AND status='ACTIVE' AND quantity_remaining>0
                ORDER BY expiry_date ASC, purchase_date ASC
            """, (product_id, store_id))

            for row in cur.fetchall():
                bid = row['batch_id']
                avail = row['quantity_remaining']
                if sold >= qty: break
                take = min(avail, qty - sold)
                cur.execute("""
                    UPDATE batches SET quantity_remaining = quantity_remaining - %s,
                        status = CASE WHEN quantity_remaining - %s = 0 THEN 'DEPLETED' ELSE 'ACTIVE' END
                    WHERE batch_id = %s
                """, (take, take, bid))
                cur.execute("""
                    INSERT INTO transactions (txn_type, product_id, store_id, batch_id, quantity, unit_price, discount_pct, reference)
                    VALUES ('SALE', %s, %s, %s, %s, %s, %s, %s)
                """, (product_id, store_id, bid, take, unit_price, discount_pct, reference))
                sold += take
                used.append(bid)
            conn.commit()
    return {"sold": sold, "shortfall": qty - sold, "batches": used}

def record_purchase(product_id, store_id, qty, unit_cost, expiry_date=None, reference=None):
    if qty <= 0: raise ValueError("Quantity must be positive")
    if expiry_date is None:
        row = fetch_one("SELECT shelf_life_days FROM products WHERE product_id = %s", (product_id,))
        if row and row['shelf_life_days']:
            expiry_date = date.today() + timedelta(days=row['shelf_life_days'])

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO batches (product_id, store_id, batch_code, quantity_in, quantity_remaining, purchase_date, expiry_date)
                VALUES (%s, %s, %s, %s, %s, CURRENT_DATE, %s)
            """, (product_id, store_id, f"PO-{date.today()}-{product_id}", qty, qty, expiry_date))
            batch_id = cur.lastrowid
            
            cur.execute("""
                INSERT INTO transactions (txn_type, product_id, store_id, batch_id, quantity, unit_price, reference)
                VALUES ('PURCHASE', %s, %s, %s, %s, %s, %s)
            """, (product_id, store_id, batch_id, qty, unit_cost, reference))
            conn.commit()
            return batch_id

def record_waste(product_id, store_id, qty, reason="Expired/Damaged"):
    wasted = 0
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT batch_id, quantity_remaining FROM batches
                WHERE product_id = %s AND store_id = %s AND status = 'ACTIVE' AND quantity_remaining > 0
                ORDER BY expiry_date ASC
            """, (product_id, store_id))
            for row in cur.fetchall():
                bid = row['batch_id']
                avail = row['quantity_remaining']
                if wasted >= qty: break
                take = min(avail, qty - wasted)
                cur.execute("""
                    UPDATE batches SET quantity_remaining = quantity_remaining - %s,
                        status = CASE WHEN quantity_remaining - %s = 0 THEN 'DEPLETED' ELSE 'ACTIVE' END
                    WHERE batch_id = %s
                """, (take, take, bid))
                cur.execute("""
                    INSERT INTO transactions (txn_type, product_id, store_id, batch_id, quantity, notes)
                    VALUES ('WASTE', %s, %s, %s, %s, %s)
                """, (product_id, store_id, bid, take, reason))
                wasted += take
            conn.commit()
            return wasted

def record_return(product_id, store_id, qty, unit_price, reference=None):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT batch_id FROM batches WHERE product_id = %s AND store_id = %s
                ORDER BY purchase_date DESC LIMIT 1
            """, (product_id, store_id))
            row = cur.fetchone()
            batch_id = row['batch_id'] if row else None
            if batch_id:
                cur.execute("UPDATE batches SET quantity_remaining = quantity_remaining + %s, status = 'ACTIVE' WHERE batch_id = %s", (qty, batch_id))
            cur.execute("""
                INSERT INTO transactions (txn_type, product_id, store_id, batch_id, quantity, unit_price, reference)
                VALUES ('RETURN', %s, %s, %s, %s, %s, %s)
            """, (product_id, store_id, batch_id, qty, unit_price, reference))
            conn.commit()
            return qty

def get_low_stock():
    return fetch_df("""
        SELECT p.product_name, c.category_name, s.store_name, v.current_stock, v.reorder_level,
               (v.reorder_level - v.current_stock) AS deficit
        FROM v_live_stock v
        JOIN products p ON p.product_id = v.product_id
        JOIN categories c ON c.category_id = p.category_id
        JOIN stores s ON s.store_id = v.store_id
        WHERE v.current_stock <= v.reorder_level
        ORDER BY deficit DESC
    """)

def get_expiring(days=7):
    return fetch_df("SELECT * FROM v_expiry_risk WHERE days_to_expiry <= %s ORDER BY days_to_expiry ASC", (days,))

def get_dead_stock(days=45):
    return fetch_df("""
        SELECT ls.product_name, ls.store_name, ls.current_stock
        FROM v_live_stock ls 
        LEFT JOIN (
            SELECT DISTINCT product_id, store_id FROM transactions 
            WHERE txn_type='SALE' AND txn_date >= DATE_SUB(CURRENT_DATE, INTERVAL %s DAY)
        ) r ON r.product_id = ls.product_id AND r.store_id = ls.store_id
        WHERE ls.current_stock > 0 AND r.product_id IS NULL 
        ORDER BY ls.current_stock DESC
=======
from datetime import date, timedelta
from db_connection import get_connection, fetch_df, fetch_one

def record_sale(product_id, store_id, qty, unit_price, discount_pct=0, reference=None):
    sold, used = 0, []
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT batch_id, quantity_remaining FROM batches
                WHERE product_id=%s AND store_id=%s
                  AND status='ACTIVE' AND quantity_remaining>0
                ORDER BY expiry_date ASC, purchase_date ASC
            """, (product_id, store_id))

            for row in cur.fetchall():
                bid = row['batch_id']
                avail = row['quantity_remaining']
                if sold >= qty: break
                take = min(avail, qty - sold)
                cur.execute("""
                    UPDATE batches SET quantity_remaining = quantity_remaining - %s,
                        status = CASE WHEN quantity_remaining - %s = 0 THEN 'DEPLETED' ELSE 'ACTIVE' END
                    WHERE batch_id = %s
                """, (take, take, bid))
                cur.execute("""
                    INSERT INTO transactions (txn_type, product_id, store_id, batch_id, quantity, unit_price, discount_pct, reference)
                    VALUES ('SALE', %s, %s, %s, %s, %s, %s, %s)
                """, (product_id, store_id, bid, take, unit_price, discount_pct, reference))
                sold += take
                used.append(bid)
            conn.commit()
    return {"sold": sold, "shortfall": qty - sold, "batches": used}

def record_purchase(product_id, store_id, qty, unit_cost, expiry_date=None, reference=None):
    if qty <= 0: raise ValueError("Quantity must be positive")
    if expiry_date is None:
        row = fetch_one("SELECT shelf_life_days FROM products WHERE product_id = %s", (product_id,))
        if row and row['shelf_life_days']: expiry_date = date.today() + timedelta(days=row['shelf_life_days'])

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO batches (product_id, store_id, batch_code, quantity_in, quantity_remaining, purchase_date, expiry_date)
                VALUES (%s, %s, %s, %s, %s, CURRENT_DATE, %s)
            """, (product_id, store_id, f"PO-{date.today()}-{product_id}", qty, qty, expiry_date))
            batch_id = cur.lastrowid
            
            cur.execute("""
                INSERT INTO transactions (txn_type, product_id, store_id, batch_id, quantity, unit_price, reference)
                VALUES ('PURCHASE', %s, %s, %s, %s, %s, %s)
            """, (product_id, store_id, batch_id, qty, unit_cost, reference))
            conn.commit()
            return batch_id

def record_waste(product_id, store_id, qty, reason="Expired/Damaged"):
    wasted = 0
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT batch_id, quantity_remaining FROM batches
                WHERE product_id = %s AND store_id = %s AND status = 'ACTIVE' AND quantity_remaining > 0
                ORDER BY expiry_date ASC
            """, (product_id, store_id))
            for row in cur.fetchall():
                bid = row['batch_id']
                avail = row['quantity_remaining']
                if wasted >= qty: break
                take = min(avail, qty - wasted)
                cur.execute("""
                    UPDATE batches SET quantity_remaining = quantity_remaining - %s,
                        status = CASE WHEN quantity_remaining - %s = 0 THEN 'DEPLETED' ELSE 'ACTIVE' END
                    WHERE batch_id = %s
                """, (take, take, bid))
                cur.execute("""
                    INSERT INTO transactions (txn_type, product_id, store_id, batch_id, quantity, notes)
                    VALUES ('WASTE', %s, %s, %s, %s, %s)
                """, (product_id, store_id, bid, take, reason))
                wasted += take
            conn.commit()
            return wasted

def record_return(product_id, store_id, qty, unit_price, reference=None):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT batch_id FROM batches WHERE product_id = %s AND store_id = %s
                ORDER BY purchase_date DESC LIMIT 1
            """, (product_id, store_id))
            row = cur.fetchone()
            batch_id = row['batch_id'] if row else None
            if batch_id:
                cur.execute("UPDATE batches SET quantity_remaining = quantity_remaining + %s, status = 'ACTIVE' WHERE batch_id = %s", (qty, batch_id))
            cur.execute("""
                INSERT INTO transactions (txn_type, product_id, store_id, batch_id, quantity, unit_price, reference)
                VALUES ('RETURN', %s, %s, %s, %s, %s, %s)
            """, (product_id, store_id, batch_id, qty, unit_price, reference))
            conn.commit()
            return qty

# FIXED: Added the category JOIN
def get_low_stock():
    return fetch_df("""
        SELECT p.product_name, c.category_name, s.store_name, v.current_stock, v.reorder_level,
               (v.reorder_level - v.current_stock) AS deficit
        FROM v_live_stock v
        JOIN products p ON p.product_id = v.product_id
        JOIN categories c ON c.category_id = p.category_id
        JOIN stores s ON s.store_id = v.store_id
        WHERE v.current_stock <= v.reorder_level
        ORDER BY deficit DESC
    """)

def get_expiring(days=7):
    return fetch_df("SELECT * FROM v_expiry_risk WHERE days_to_expiry <= %s ORDER BY days_to_expiry ASC", (days,))

def get_dead_stock(days=45):
    return fetch_df("""
        SELECT ls.product_name, ls.store_name, ls.current_stock
        FROM v_live_stock ls 
        LEFT JOIN (
            SELECT DISTINCT product_id, store_id FROM transactions 
            WHERE txn_type='SALE' AND txn_date >= DATE_SUB(CURRENT_DATE, INTERVAL %s DAY)
        ) r ON r.product_id = ls.product_id AND r.store_id = ls.store_id
        WHERE ls.current_stock > 0 AND r.product_id IS NULL 
        ORDER BY ls.current_stock DESC
>>>>>>> 5c1fdb361d14d4ba15db703a486c6a1223bf136d
    """, (days,))