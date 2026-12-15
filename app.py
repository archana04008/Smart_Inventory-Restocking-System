<<<<<<< HEAD
import streamlit as st
from datetime import datetime
import base64
import pandas as pd
from db_connection import fetch_df, execute
from inventory import (
    get_low_stock, get_expiring, get_dead_stock, 
    record_sale, record_purchase, record_waste, record_return
)
st.set_page_config(page_title="Smart Inventory", page_icon="🛒", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #f8f9fa; }
    [data-testid="stMetricValue"] { font-size: 28px; color: #2c3e50; font-weight: 700; }
    [data-testid="stMetricLabel"] { font-size: 14px; color: #7f8c8d; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; }
    .supplier-card {
        background-color: white; padding: 20px; border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05); border-left: 5px solid #3498db; margin-bottom: 15px;
    }
    .supplier-title { margin: 0; color: #2c3e50; font-size: 20px; font-weight: bold; }
    .supplier-detail { color: #555; font-size: 14px; margin: 5px 0; }
    .badge-best { background-color: #f1c40f; color: #fff; padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: bold; }
    .stButton>button { border-radius: 8px; font-weight: 600; transition: all 0.3s ease; }
    .stButton>button:hover { transform: translateY(-2px); box-shadow: 0 4px 8px rgba(0,0,0,0.1); }
</style>
""", unsafe_allow_html=True)

PRODUCT_IMAGES = {
    'Whole Milk 1L': 'https://images.unsplash.com/photo-1550583724-b2692b85b150?w=100&h=100&fit=crop',
    'Whole Wheat Bread': 'https://images.unsplash.com/photo-1509440159596-0249088772ff?w=100&h=100&fit=crop',
    'Cheddar Cheese 200g': 'https://images.unsplash.com/photo-1618164435735-413d3b066c9a?w=100&h=100&fit=crop',
    'Potato Chips Large': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQ-wypMTtfYkR4pxYbx9XkP4me0CdcIObs1oqyqz9WIUA&s=100',
    'Cola 1L': 'https://images.unsplash.com/photo-1629203849820-fdd70d49c38e?w=100&h=100&fit=crop',
}
DEFAULT_PROD_IMG = 'https://images.unsplash.com/photo-1583258292688-d0213dc5a3a8?w=100&h=100&fit=crop'

SUPPLIER_IMAGES = {
    'FreshFarms Ltd': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS7NaC25orhRuof0qcGh1squK31C6k6HFoYAtABrK4YfA&s=100',
    'DairyDirect': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT9J4Qfsx6Aqz6vDPVXJyXXu25XLGZpD6rx69Hr7NWIgA&s=100',
    'SnackWorld': 'https://images.unsplash.com/photo-1599490659213-e2b9527bd087?w=100&h=100&fit=crop',
    'BeverageHub': 'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=100&h=100&fit=crop',
}
DEFAULT_SUP_IMG = 'https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?w=100&h=100&fit=crop'

def get_base64_image(image_path):
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except:
        return ""

USERS = {
    "manager": {"password": "manager123", "role": "manager"},
    "customer": {"password": "customer123", "role": "customer"},
    "ram": {"password": "ram123", "role": "customer"}
}

if "cart" not in st.session_state: st.session_state.cart = []

def login_screen():
    img_base64 = get_base64_image("logo.png")
    if img_base64:
        logo_html = f'<img src="data:image/png;base64,{img_base64}" width="140" style="margin-bottom: 15px;">'
    else:
        logo_html = '<h1 style="font-size: 70px; margin: 0;">🛒</h1>'

    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); padding: 40px 30px; border-radius: 20px; text-align: center; color: #fff; box-shadow: 0 10px 20px rgba(0,0,0,0.2); margin-bottom: 20px;">
        {logo_html}
        <h1 style="margin:0; font-size:45px; letter-spacing: 1px;">Smart Inventory</h1>
        <p style="font-size:16px; opacity:0.9; margin-top: 10px;">Manage Stock. Stop Waste. Grow Sales.</p>
    </div>
    """, unsafe_allow_html=True)
    
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        with st.form("login_form"):
            st.markdown("### **Welcome Back**")
            user = st.text_input("👤 Username")
            pwd  = st.text_input("🔒 Password", type="password")
            ok   = st.form_submit_button("🚀 Login", use_container_width=True, type="primary")
        if ok:
            if user in USERS and USERS[user]["password"] == pwd:
                st.session_state.logged_in = True
                st.session_state.user = user
                st.session_state.role = USERS[user]["role"]
                st.session_state.cart = []
                st.rerun()
            else:
                st.error("❌ Wrong credentials")

if not st.session_state.get("logged_in"):
    login_screen()
    st.stop()

with st.sidebar:
    try:
        st.image("logo.png", width=80)
    except:
        st.markdown("## 🛒")
    st.markdown("### **Smart Inventory**")
    st.caption(f"👤 {st.session_state.user.upper()} ({st.session_state.role})")
    if st.button("🔄 Clear Cache & Refresh", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()
    st.divider()
    if st.session_state.role == "manager":
        expiry_days = st.slider("Expiry Alert Window (Days)", 1, 30, 7)
        dead_days   = st.slider("Dead Stock Window (Days)", 15, 120, 45)

# 👔 MANAGER DASHBOARD

if st.session_state.role == "manager":
    col_logo, col_title = st.columns([1, 8])
    with col_logo:
        try:
            st.image("logo.png", width=100)
        except:
            st.markdown("# 🛒")
    with col_title:
        st.title("Retailer Command Center")
        st.markdown("Welcome back! Here is your store's health at a glance.")
    
    k = fetch_df("""
        SELECT 
            (SELECT COUNT(*) FROM products WHERE is_active) AS total_prod, 
            (SELECT COALESCE(SUM(b.quantity_remaining * p.unit_cost),0) FROM batches b JOIN products p ON p.product_id = b.product_id WHERE b.status='ACTIVE') AS inv_value,
            (SELECT COUNT(*) FROM v_live_stock WHERE current_stock <= reorder_level) AS total_low,
            (SELECT COALESCE(SUM((t.unit_price - p.unit_cost) * t.quantity),0) FROM transactions t JOIN products p ON p.product_id=t.product_id WHERE t.txn_type='SALE' AND t.txn_date >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)) AS profit_30d
    """).iloc[0]
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Products", int(k['total_prod']))
    c2.metric("Inventory Value", f"₹{float(k['inv_value']):,.2f}")
    c3.metric("⚠️ Low Stock Alerts", int(k['total_low']))
    c4.metric("📈 Est. Profit (30d)", f"₹{float(k['profit_30d']):,.2f}")
    
    st.divider()
    
    t1, t2, t3, t4, t5, t6 = st.tabs([
        "📊 **Dashboard**", "🛒 **Quick Actions**", "📦 **Inventory & Expiry**", 
        "📉 **Loss Prevention**", "🤝 **Suppliers & Profit**", "👥 **Customer History**"
    ])

    # TAB 1: DASHBOARD
    with t1:
        st.markdown("### **📈 Profit & Loss Overview**")
        pnl = fetch_df("""
            SELECT 
                DATE_FORMAT(t.txn_date, '%Y-%m-01') AS month,
                SUM(CASE WHEN t.txn_type = 'SALE' THEN t.quantity * t.unit_price ELSE 0 END) AS revenue,
                SUM(CASE WHEN t.txn_type = 'SALE' THEN t.quantity * p.unit_cost ELSE 0 END) AS cogs,
                SUM(CASE WHEN t.txn_type = 'WASTE' THEN t.quantity * p.unit_cost ELSE 0 END) AS waste_loss
            FROM transactions t JOIN products p ON p.product_id = t.product_id
            GROUP BY 1 ORDER BY 1
        """)
        
        if not pnl.empty:
            pnl['month'] = pd.to_datetime(pnl['month'])
            pnl['profit'] = pnl['revenue'] - pnl['cogs'] - pnl['waste_loss']
            pnl.set_index('month', inplace=True)
            st.area_chart(pnl[['revenue', 'cogs', 'profit']], color=["#2ecc71", "#e74c3c", "#3498db"])
            st.caption("🟢 Revenue | 🔴 Cost of Goods (COGS) | 🔵 Net Profit")
            st.download_button("⬇️ Download P&L Data", pnl.to_csv(), "profit_loss.csv", "text/csv")

        st.divider()
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("#### **🏷️ Sales by Category**")
            cat_sales = fetch_df("""
                SELECT c.category_name, SUM(t.quantity * t.unit_price) as revenue
                FROM transactions t JOIN products p ON p.product_id = t.product_id
                JOIN categories c ON c.category_id = p.category_id
                WHERE t.txn_type='SALE' GROUP BY c.category_name ORDER BY revenue DESC
            """)
            if not cat_sales.empty:
                st.bar_chart(cat_sales.set_index('category_name'), color="#f39c12")
                
        with col_b:
            st.markdown("#### **💸 Expenditure (Purchases)**")
            exp_df = fetch_df("SELECT DATE_FORMAT(txn_date, '%Y-%m-01') as month, SUM(quantity * unit_price) as spend FROM transactions WHERE txn_type='PURCHASE' GROUP BY 1 ORDER BY 1")
            if not exp_df.empty:
                exp_df['month'] = pd.to_datetime(exp_df['month'])
                st.bar_chart(exp_df.set_index('month'), color="#9b59b6")
            else:
                st.info("No purchase history recorded yet.")

    # TAB 2: QUICK ACTIONS
    with t2:
        st.markdown("### **🛒 Daily Operations**")
        c_pos, c_pur = st.columns(2)
        
        with c_pos:
            st.markdown("#### **🧾 Record Walk-in Sale**")
            prods = fetch_df("SELECT product_id, product_name, selling_price FROM products WHERE is_active")
            stores = fetch_df("SELECT store_id, store_name FROM stores")
            
            with st.form("pos_sale_form"):
                p_sel = st.selectbox("Product", prods.product_id, format_func=lambda x: prods.loc[prods.product_id==x, 'product_name'].iloc[0])
                s_sel = st.selectbox("Store", stores.store_id, format_func=lambda x: stores.loc[stores.store_id==x, 'store_name'].iloc[0])
                qty = st.number_input("Quantity Sold", 1, 100, 1)
                price = st.number_input("Price (₹)", 0.0, value=float(prods.loc[prods.product_id==p_sel, 'selling_price'].iloc[0]))
                if st.form_submit_button("💵 Record Sale", type="primary"):
                    res = record_sale(int(p_sel), int(s_sel), int(qty), float(price), reference=f"WALK-{datetime.now().strftime('%H%M%S')}")
                    if res['shortfall'] > 0:
                        st.warning(f"⚠️ Only {res['sold']} units available.")
                    else:
                        st.success(f"✅ Sold {qty} units successfully!")
                        st.rerun()
            
            st.markdown("##### **📋 Recent Walk-in Log**")
            walk_log = fetch_df("""
                SELECT t.txn_date AS Date, p.product_name AS Product, t.quantity AS Qty, (t.quantity * t.unit_price) AS Total
                FROM transactions t JOIN products p ON p.product_id = t.product_id
                WHERE t.reference LIKE 'WALK-%'
                ORDER BY t.txn_date DESC LIMIT 5
            """)
            if not walk_log.empty:
                st.dataframe(walk_log, use_container_width=True, hide_index=True)
            else:
                st.info("No walk-in sales recorded yet.")

        with c_pur:
            st.markdown("#### **📦 Receive New Stock**")
            prods_p = fetch_df("SELECT product_id, product_name, unit_cost FROM products WHERE is_active")
            
            with st.form("purchase_form"):
                p_pur = st.selectbox("Product", prods_p.product_id, format_func=lambda x: prods_p.loc[prods_p.product_id==x, 'product_name'].iloc[0], key="pur_p")
                s_pur = st.selectbox("Store", stores.store_id, format_func=lambda x: stores.loc[stores.store_id==x, 'store_name'].iloc[0], key="pur_s")
                qty_pur = st.number_input("Quantity Received", 1, 1000, 50)
                cost_pur = st.number_input("Unit Cost (₹)", 0.0, value=float(prods_p.loc[prods_p.product_id==p_pur, 'unit_cost'].iloc[0]))
                if st.form_submit_button("📦 Add to Inventory", type="primary"):
                    record_purchase(int(p_pur), int(s_pur), int(qty_pur), float(cost_pur))
                    st.success("Stock added successfully!")
                    st.rerun()

    # TAB 3: INVENTORY & EXPIRY
    with t3:
        st.markdown("### **📦 Stock & Expiry Management**")
        
        st.markdown("#### **🔴 Low Stock Reorders (With Categories)**")
        low = get_low_stock()
        if not low.empty:
            low['Suggested Order'] = low['deficit'] + 20
            display_low = low[['product_name', 'category_name', 'store_name', 'current_stock', 'Suggested Order']]
            display_low.columns = ['Product', 'Category', 'Store', 'Current Stock', 'Suggested Order Qty']
            st.dataframe(display_low, use_container_width=True)
            st.download_button("⬇️ Download Low Stock List", display_low.to_csv(index=False), "low_stock.csv", "text/csv")
        else:
            st.success("✅ Stock levels are healthy.")

        st.divider()
        
        st.markdown("#### **⏰ Expiry Analysis & Discounts**")
        exp = get_expiring(expiry_days)
        
        if not exp.empty:
            risk_val = fetch_df(f"""
                SELECT COALESCE(SUM(b.quantity_remaining * p.unit_cost), 0) as val
                FROM batches b JOIN products p ON p.product_id = b.product_id
                WHERE b.status = 'ACTIVE' AND b.expiry_date <= DATE_ADD(CURRENT_DATE, INTERVAL {expiry_days} DAY)
            """).iloc[0]['val']
            
            col_exp1, col_exp2 = st.columns([1, 2])
            with col_exp1:
                st.metric("💸 Value at Risk", f"₹{float(risk_val):,.2f}", help="Total cost value of items expiring soon.")
            with col_exp2:
                st.warning(f"⚠️ {len(exp)} batches are expiring within {expiry_days} days.")
            
            exp_display = exp[['product_name', 'store_name', 'batch_code', 'quantity_remaining', 'days_to_expiry']]
            st.dataframe(exp_display, use_container_width=True)
            st.download_button("⬇️ Download Expiry List", exp_display.to_csv(index=False), "expiry_list.csv", "text/csv")
            
            with st.form("discount_form"):
                st.markdown("**Apply Discount to Expiring Item**")
                exp_prod_names = exp['product_name'].unique()
                prod_df = fetch_df("SELECT product_id, product_name, selling_price FROM products WHERE is_active")
                
                selected_name = st.selectbox("Select Product", exp_prod_names)
                selected_prod_id = prod_df.loc[prod_df['product_name'] == selected_name, 'product_id'].iloc[0]
                current_price = prod_df.loc[prod_df['product_id'] == selected_prod_id, 'selling_price'].iloc[0]
                
                st.info(f"Current Selling Price: **₹{current_price:.2f}**")
                disc_pct = st.slider("Discount %", 10, 70, 30, step=5)
                
                if st.form_submit_button("Apply Discount"):
                    new_price = current_price * (1 - (disc_pct / 100))
                    execute("UPDATE products SET selling_price = %s WHERE product_id = %s", (new_price, selected_prod_id))
                    st.success(f"✅ Price dropped to ₹{new_price:.2f}!")
                    st.rerun()
        else:
            st.success(f"✅ No items expiring within {expiry_days} days.")

    # TAB 4: LOSS PREVENTION
    with t4:
        st.markdown("### **📉 Returns & Damages (Stock Balancing)**")
        c_ret, c_wst = st.columns(2)
        prods_rt = fetch_df("SELECT product_id, product_name FROM products WHERE is_active")
        stores_rt = fetch_df("SELECT store_id, store_name FROM stores")
        
        with c_ret:
            st.markdown("#### **✅ Log Customer Return**")
            with st.form("return_form"):
                rp = st.selectbox("Product", prods_rt.product_id, format_func=lambda x: prods_rt.loc[prods_rt.product_id==x, 'product_name'].iloc[0], key="rp")
                rs = st.selectbox("Store", stores_rt.store_id, format_func=lambda x: stores_rt.loc[stores_rt.store_id==x, 'store_name'].iloc[0], key="rs")
                rq = st.number_input("Quantity Returned", 1, 100, 1)
                if st.form_submit_button("Process Return"):
                    record_return(int(rp), int(rs), int(rq), 0)
                    st.success("Return processed. Stock added!")
                    st.rerun()
                    
        with c_wst:
            st.markdown("#### **💀 Damage / Expired Waste**")
            with st.form("waste_form"):
                wp = st.selectbox("Product", prods_rt.product_id, format_func=lambda x: prods_rt.loc[prods_rt.product_id==x, 'product_name'].iloc[0], key="wp")
                ws = st.selectbox("Store", stores_rt.store_id, format_func=lambda x: stores_rt.loc[stores_rt.store_id==x, 'store_name'].iloc[0], key="ws")
                wq = st.number_input("Quantity Wasted", 1, 100, 1)
                if st.form_submit_button("Log Waste"):
                    record_waste(int(wp), int(ws), int(wq))
                    st.success("Waste logged. Stock deducted!")
                    st.rerun()

        st.divider()
        st.markdown("#### **📋 Customer Return History**")
        ret_log = fetch_df("""
            SELECT t.txn_date AS Date, p.product_name AS Product, s.store_name AS Store, t.quantity AS Qty, t.notes AS Reason
            FROM transactions t 
            JOIN products p ON p.product_id = t.product_id 
            JOIN stores s ON s.store_id = t.store_id
            WHERE t.txn_type = 'RETURN' 
            ORDER BY t.txn_date DESC
        """)
        if not ret_log.empty:
            st.dataframe(ret_log, use_container_width=True)
            st.download_button("⬇️ Download Return Log", ret_log.to_csv(index=False), "return_history.csv", "text/csv")
        else:
            st.info("No customer returns recorded yet.")

    # TAB 5: SUPPLIERS
    with t5:
        st.markdown("### **🤝 Supplier Leaderboard & Profit Analysis**")
        
        sups = fetch_df("""
            SELECT 
                s.supplier_name, s.contact_email, s.phone, s.city, s.lead_time_days, s.rating,
                COALESCE(SUM(CASE WHEN t.txn_type = 'PURCHASE' THEN t.quantity * t.unit_price ELSE 0 END), 0) AS total_spend,
                COALESCE(SUM(CASE WHEN t.txn_type = 'SALE' THEN t.quantity * t.unit_price ELSE 0 END), 0) AS total_revenue,
                COALESCE(SUM(CASE WHEN t.txn_type = 'SALE' THEN (t.unit_price - p.unit_cost) * t.quantity ELSE 0 END), 0) AS total_profit
            FROM suppliers s 
            LEFT JOIN products p ON p.supplier_id = s.supplier_id
            LEFT JOIN transactions t ON t.product_id = p.product_id
            GROUP BY s.supplier_name, s.contact_email, s.phone, s.city, s.lead_time_days, s.rating
            ORDER BY total_profit DESC
        """)
        
        if not sups.empty:
            st.download_button("⬇️ Download Supplier Data", sups.to_csv(index=False), "supplier_analysis.csv", "text/csv")
            best_dealer = sups.iloc[0]
            
            st.markdown(f"""
            <div class="supplier-card" style="border-left: 5px solid #f1c40f;">
                <h3 style="margin:0; color:#2c3e50;">🏆 Best Performing Supplier</h3>
                <p style="font-size:24px; font-weight:bold; color:#f39c12; margin:10px 0;">{best_dealer['supplier_name']}</p>
                <p style="margin:0;">Generated <b>₹{best_dealer['total_profit']:,.2f}</b> in profit for your store with a rating of ⭐ {best_dealer['rating']}.</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.divider()
            m1, m2, m3 = st.columns(3)
            m1.metric("Total Spend", f"₹{sups['total_spend'].sum():,.2f}")
            m2.metric("Total Revenue", f"₹{sups['total_revenue'].sum():,.2f}")
            m3.metric("Total Profit", f"₹{sups['total_profit'].sum():,.2f}")
            
            st.divider()
            st.markdown("#### **Profit vs Spend per Supplier**")
            st.bar_chart(sups.set_index('supplier_name')[['total_spend', 'total_profit']], color=["#e74c3c", "#2ecc71"])
            
            st.divider()
            st.markdown("#### **Supplier Contact Directory**")
            
            for _, row in sups.iterrows():
                img = SUPPLIER_IMAGES.get(row['supplier_name'], DEFAULT_SUP_IMG)
                badge = '<span class="badge-best">🏆 TOP DEALER</span>' if row['supplier_name'] == best_dealer['supplier_name'] else ''
                
                c_img, c_info = st.columns([1, 5])
                with c_img:
                    st.image(img, width=100)
                with c_info:
                    st.markdown(f"""
                    <div class="supplier-card">
                        <h4 class="supplier-title">{row['supplier_name']} &nbsp; {badge}</h4>
                        <p class="supplier-detail">📧 <b>Email:</b> {row['contact_email']} &nbsp;|&nbsp; 📞 <b>Phone:</b> {row['phone']}</p>
                        <p class="supplier-detail">📍 <b>Town:</b> {row['city']} &nbsp;|&nbsp; ⏱️ <b>Lead Time:</b> {row['lead_time_days']} days &nbsp;|&nbsp; ⭐ <b>Rating:</b> {row['rating']}/5</p>
                        <hr style="margin: 10px 0;">
                        <p class="supplier-detail">💰 <b>Total Spent:</b> ₹{row['total_spend']:,.2f} &nbsp;|&nbsp; 📈 <b>Profit Generated:</b> <span style="color:green; font-weight:bold;">₹{row['total_profit']:,.2f}</span></p>
                    </div>
                    """, unsafe_allow_html=True)

    # TAB 6: CUSTOMER DETAILS
    with t6:
        st.markdown("### **👥 Customer Insights & Billing History**")
        
        cust_stats = fetch_df("""
            SELECT 
                SUBSTRING_INDEX(SUBSTRING_INDEX(t.reference, '-', 2), '-', -1) AS customer_name,
                COUNT(DISTINCT t.reference) AS total_orders,
                SUM(t.quantity) AS total_items,
                SUM(t.quantity * t.unit_price) AS total_spent,
                MAX(t.txn_date) AS last_purchase
            FROM transactions t
            WHERE t.txn_type = 'SALE' AND t.reference LIKE 'CUST-%'
            GROUP BY customer_name
            ORDER BY total_spent DESC
        """)
        
        if not cust_stats.empty:
            cust_stats['customer_name'] = cust_stats['customer_name'].str.title()
            st.markdown("#### **Top Customers (Lifetime Value)**")
            st.dataframe(cust_stats, use_container_width=True)
            st.download_button("⬇️ Download Customer Stats", cust_stats.to_csv(index=False), "customer_stats.csv", "text/csv")
            
            st.divider()
            st.markdown("#### **Detailed Bill History**")
            bills = fetch_df("""
                SELECT 
                    t.reference AS order_id,
                    SUBSTRING_INDEX(SUBSTRING_INDEX(t.reference, '-', 2), '-', -1) AS customer,
                    GROUP_CONCAT(p.product_name SEPARATOR ', ') AS items,
                    SUM(t.quantity) AS total_qty,
                    SUM(t.quantity * t.unit_price) AS total_bill,
                    MIN(t.txn_date) AS bill_date
                FROM transactions t
                JOIN products p ON p.product_id = t.product_id
                WHERE t.txn_type = 'SALE' AND t.reference LIKE 'CUST-%'
                GROUP BY t.reference
                ORDER BY bill_date DESC
            """)
            
            display_bills = bills[['customer', 'bill_date', 'order_id', 'items', 'total_qty', 'total_bill']]
            display_bills.columns = ['Customer', 'Date', 'Order ID', 'Items', 'Total Qty', 'Total Bill (₹)']
            display_bills['Customer'] = display_bills['Customer'].str.title()
            st.dataframe(display_bills, use_container_width=True)
            st.download_button("⬇️ Download All Bills", display_bills.to_csv(index=False), "customer_bills.csv", "text/csv")
        else:
            st.info("No online customer orders recorded yet.")

# 🛍️ CUSTOMER DASHBOARD

elif st.session_state.role == "customer":
    st.title(f"🛍️ Welcome, {st.session_state.user.title()}!")
    
    c_t1, c_t2, c_t3 = st.tabs(["🛒 **Shop**", "🧺 **My Cart**", "🧾 **My History**"])
    
    with c_t1:
        st.markdown("### **Featured Products**")
        prods = fetch_df("""
            SELECT p.product_id, p.product_name, c.category_name, p.selling_price, 
                   COALESCE(SUM(b.quantity_remaining), 0) AS stock
            FROM products p LEFT JOIN categories c ON p.category_id = c.category_id
            LEFT JOIN batches b ON p.product_id = b.product_id AND b.status = 'ACTIVE'
            WHERE p.is_active = TRUE GROUP BY p.product_id, p.product_name, c.category_name, p.selling_price
            HAVING COALESCE(SUM(b.quantity_remaining), 0) > 0 ORDER BY p.product_name
        """)
        
        cols = st.columns(3)
        for idx, row in prods.iterrows():
            with cols[idx % 3]:
                c_img, c_txt = st.columns([1, 2])
                with c_img:
                    img = PRODUCT_IMAGES.get(row['product_name'], DEFAULT_PROD_IMG)
                    st.image(img, width=80)
                with c_txt:
                    st.markdown(f"**{row['product_name']}**")
                    st.caption(f"Cat: {row['category_name']} | Stock: {row['stock']}")
                    st.markdown(f"Price: **₹{row['selling_price']:.2f}**")
                
                with st.form(f"add_{row['product_id']}"):
                    qty = st.number_input("Qty", 1, 10, 1, key=f"q_{row['product_id']}")
                    if st.form_submit_button("Add to Cart"):
                        st.session_state.cart.append({
                            "product_id": int(row['product_id']), "product_name": row['product_name'],
                            "store_id": 1, "store_name": "Local Grocery",
                            "price": float(row['selling_price']), "qty": int(qty)
                        })
                        st.success("Added!")
                st.divider()

    with c_t2:
        st.markdown("### **Review Your Cart**")
        if not st.session_state.cart:
            st.info("Your cart is empty.")
        else:
            total = 0
            for i, item in enumerate(st.session_state.cart):
                c1, c2, c3, c4 = st.columns([3, 2, 1, 1])
                c1.markdown(f"**{item['product_name']}**")
                c2.write(f"Qty: {item['qty']}")
                cost = item['price'] * item['qty']
                total += cost
                c3.write(f"₹{cost:.2f}")
                if c4.button("🗑️", key=f"del_{i}"):
                    st.session_state.cart.pop(i)
                    st.rerun()
            st.divider()
            st.markdown(f"### **Total: ₹{total:.2f}**")
            
            if st.button("✅ Checkout", type="primary", use_container_width=True):
                ref = f"CUST-{st.session_state.user}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                success = True
                for item in st.session_state.cart:
                    r = record_sale(item['product_id'], item['store_id'], item['qty'], item['price'], reference=ref)
                    if r['shortfall'] > 0:
                        st.error(f"Ran out of {item['product_name']}!")
                        success = False
                if success:
                    st.balloons()
                    st.success("Purchase Successful!")
                    st.session_state.cart = []
                    st.rerun()

    with c_t3:
        st.markdown("### **My Purchase History**")
        
        hist = fetch_df("""
            SELECT t.reference AS order_id, MIN(t.txn_date) AS order_date, 
                   GROUP_CONCAT(p.product_name SEPARATOR ', ') AS items_purchased, 
                   SUM(t.quantity * t.unit_price) AS total_paid
            FROM transactions t JOIN products p ON p.product_id = t.product_id
            WHERE t.txn_type = 'SALE' AND t.reference LIKE %s
            GROUP BY t.reference ORDER BY MIN(t.txn_date) DESC
        """, (f"CUST-{st.session_state.user}-%",))
        
        if not hist.empty:
            display_hist = hist[['order_date', 'order_id', 'items_purchased', 'total_paid']]
            display_hist.columns = ['Date', 'Order ID', 'Items', 'Total Paid (₹)']
            
            st.dataframe(display_hist, use_container_width=True)
            st.markdown(f"### **Lifetime Spend: ₹{hist['total_paid'].sum():,.2f}**")
            st.download_button("⬇️ Download Receipts", display_hist.to_csv(index=False), "my_receipts.csv", "text/csv")
        else:
=======
import streamlit as st
from datetime import datetime
import base64
import pandas as pd
from db_connection import fetch_df, execute
from inventory import (
    get_low_stock, get_expiring, get_dead_stock, 
    record_sale, record_purchase, record_waste, record_return
)
st.set_page_config(page_title="Smart Inventory", page_icon="🛒", layout="wide")

# ---------------------- CLASSIC CSS STYLING ----------------------
st.markdown("""
<style>
    .stApp { background-color: #f8f9fa; }
    [data-testid="stMetricValue"] { font-size: 28px; color: #2c3e50; font-weight: 700; }
    [data-testid="stMetricLabel"] { font-size: 14px; color: #7f8c8d; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; }
    .supplier-card {
        background-color: white; padding: 20px; border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05); border-left: 5px solid #3498db; margin-bottom: 15px;
    }
    .supplier-title { margin: 0; color: #2c3e50; font-size: 20px; font-weight: bold; }
    .supplier-detail { color: #555; font-size: 14px; margin: 5px 0; }
    .badge-best { background-color: #f1c40f; color: #fff; padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: bold; }
    .stButton>button { border-radius: 8px; font-weight: 600; transition: all 0.3s ease; }
    .stButton>button:hover { transform: translateY(-2px); box-shadow: 0 4px 8px rgba(0,0,0,0.1); }
</style>
""", unsafe_allow_html=True)

# ---------------------- IMAGES ----------------------
PRODUCT_IMAGES = {
    'Whole Milk 1L': 'https://images.unsplash.com/photo-1550583724-b2692b85b150?w=100&h=100&fit=crop',
    'Whole Wheat Bread': 'https://images.unsplash.com/photo-1509440159596-0249088772ff?w=100&h=100&fit=crop',
    'Cheddar Cheese 200g': 'https://images.unsplash.com/photo-1618164435735-413d3b066c9a?w=100&h=100&fit=crop',
    'Potato Chips Large': 'https://images.unsplash.com/photo-1566478989037-e924e949d97b?w=100&h=100&fit=crop',
    'Cola 1L': 'https://images.unsplash.com/photo-1629203849820-fdd70d49c38e?w=100&h=100&fit=crop',
}
DEFAULT_PROD_IMG = 'https://images.unsplash.com/photo-1583258292688-d0213dc5a3a8?w=100&h=100&fit=crop'

SUPPLIER_IMAGES = {
    'FreshFarms Ltd': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS7NaC25orhRuof0qcGh1squK31C6k6HFoYAtABrK4YfA&s=100',
    'DairyDirect': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT9J4Qfsx6Aqz6vDPVXJyXXu25XLGZpD6rx69Hr7NWIgA&s=100',
    'SnackWorld': 'https://images.unsplash.com/photo-1599490659213-e2b9527bd087?w=100&h=100&fit=crop',
    'BeverageHub': 'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=100&h=100&fit=crop',
}
DEFAULT_SUP_IMG = 'https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?w=100&h=100&fit=crop'

def get_base64_image(image_path):
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except:
        return ""

USERS = {
    "manager": {"password": "manager123", "role": "manager"},
    "customer": {"password": "customer123", "role": "customer"},
    "john": {"password": "john123", "role": "customer"}
}

if "cart" not in st.session_state: st.session_state.cart = []

# ---------------------- LOGIN ----------------------
def login_screen():
    img_base64 = get_base64_image("logo.png")
    if img_base64:
        logo_html = f'<img src="data:image/png;base64,{img_base64}" width="140" style="margin-bottom: 15px;">'
    else:
        logo_html = '<h1 style="font-size: 70px; margin: 0;">🛒</h1>'

    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); padding: 40px 30px; border-radius: 20px; text-align: center; color: #fff; box-shadow: 0 10px 20px rgba(0,0,0,0.2); margin-bottom: 20px;">
        {logo_html}
        <h1 style="margin:0; font-size:45px; letter-spacing: 1px;">Smart Inventory</h1>
        <p style="font-size:16px; opacity:0.9; margin-top: 10px;">Manage Stock. Stop Waste. Grow Sales.</p>
    </div>
    """, unsafe_allow_html=True)
    
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        with st.form("login_form"):
            st.markdown("### **Welcome Back**")
            user = st.text_input("👤 Username")
            pwd  = st.text_input("🔒 Password", type="password")
            ok   = st.form_submit_button("🚀 Login", use_container_width=True, type="primary")
        if ok:
            if user in USERS and USERS[user]["password"] == pwd:
                st.session_state.logged_in = True
                st.session_state.user = user
                st.session_state.role = USERS[user]["role"]
                st.session_state.cart = []
                st.rerun()
            else:
                st.error("❌ Wrong credentials")
        st.caption("Demo Logins → **manager** / **manager123** OR **customer** / **customer123**")

if not st.session_state.get("logged_in"):
    login_screen()
    st.stop()

# ---------------------- SIDEBAR ----------------------
with st.sidebar:
    try:
        st.image("logo.png", width=80)
    except:
        st.markdown("## 🛒")
    st.markdown("### **Smart Inventory**")
    st.caption(f"👤 {st.session_state.user.upper()} ({st.session_state.role})")
    if st.button("🔄 Clear Cache & Refresh", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()
    st.divider()
    if st.session_state.role == "manager":
        expiry_days = st.slider("Expiry Alert Window (Days)", 1, 30, 7)
        dead_days   = st.slider("Dead Stock Window (Days)", 15, 120, 45)

# 👔 MANAGER DASHBOARD
# ==========================================================
if st.session_state.role == "manager":
    col_logo, col_title = st.columns([1, 8])
    with col_logo:
        try:
            st.image("logo.png", width=100)
        except:
            st.markdown("# 🛒")
    with col_title:
        st.title("Retailer Command Center")
        st.markdown("Welcome back! Here is your store's health at a glance.")
    
    k = fetch_df("""
        SELECT 
            (SELECT COUNT(*) FROM products WHERE is_active) AS total_prod, 
            (SELECT COALESCE(SUM(b.quantity_remaining * p.unit_cost),0) FROM batches b JOIN products p ON p.product_id = b.product_id WHERE b.status='ACTIVE') AS inv_value,
            (SELECT COUNT(*) FROM v_live_stock WHERE current_stock <= reorder_level) AS total_low,
            (SELECT COALESCE(SUM((t.unit_price - p.unit_cost) * t.quantity),0) FROM transactions t JOIN products p ON p.product_id=t.product_id WHERE t.txn_type='SALE' AND t.txn_date >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)) AS profit_30d
    """).iloc[0]
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Products", int(k['total_prod']))
    c2.metric("Inventory Value", f"₹{float(k['inv_value']):,.2f}")
    c3.metric("⚠️ Low Stock Alerts", int(k['total_low']))
    c4.metric("📈 Est. Profit (30d)", f"₹{float(k['profit_30d']):,.2f}")
    
    st.divider()
    
    t1, t2, t3, t4, t5, t6 = st.tabs([
        "📊 **Dashboard**", "🛒 **Quick Actions**", "📦 **Inventory & Expiry**", 
        "📉 **Loss Prevention**", "🤝 **Suppliers & Profit**", "👥 **Customer History**"
    ])

    # TAB 1: DASHBOARD
    with t1:
        st.markdown("### **📈 Profit & Loss Overview**")
        pnl = fetch_df("""
            SELECT 
                DATE_FORMAT(t.txn_date, '%Y-%m-01') AS month,
                SUM(CASE WHEN t.txn_type = 'SALE' THEN t.quantity * t.unit_price ELSE 0 END) AS revenue,
                SUM(CASE WHEN t.txn_type = 'SALE' THEN t.quantity * p.unit_cost ELSE 0 END) AS cogs,
                SUM(CASE WHEN t.txn_type = 'WASTE' THEN t.quantity * p.unit_cost ELSE 0 END) AS waste_loss
            FROM transactions t JOIN products p ON p.product_id = t.product_id
            GROUP BY 1 ORDER BY 1
        """)
        
        if not pnl.empty:
            pnl['month'] = pd.to_datetime(pnl['month'])
            pnl['profit'] = pnl['revenue'] - pnl['cogs'] - pnl['waste_loss']
            pnl.set_index('month', inplace=True)
            st.area_chart(pnl[['revenue', 'cogs', 'profit']], color=["#2ecc71", "#e74c3c", "#3498db"])
            st.caption("🟢 Revenue | 🔴 Cost of Goods (COGS) | 🔵 Net Profit")
            st.download_button("⬇️ Download P&L Data", pnl.to_csv(), "profit_loss.csv", "text/csv")

        st.divider()
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("#### **🏷️ Sales by Category**")
            cat_sales = fetch_df("""
                SELECT c.category_name, SUM(t.quantity * t.unit_price) as revenue
                FROM transactions t JOIN products p ON p.product_id = t.product_id
                JOIN categories c ON c.category_id = p.category_id
                WHERE t.txn_type='SALE' GROUP BY c.category_name ORDER BY revenue DESC
            """)
            if not cat_sales.empty:
                st.bar_chart(cat_sales.set_index('category_name'), color="#f39c12")
                
        with col_b:
            st.markdown("#### **💸 Expenditure (Purchases)**")
            exp_df = fetch_df("SELECT DATE_FORMAT(txn_date, '%Y-%m-01') as month, SUM(quantity * unit_price) as spend FROM transactions WHERE txn_type='PURCHASE' GROUP BY 1 ORDER BY 1")
            if not exp_df.empty:
                exp_df['month'] = pd.to_datetime(exp_df['month'])
                st.bar_chart(exp_df.set_index('month'), color="#9b59b6")
            else:
                st.info("No purchase history recorded yet.")

    # TAB 2: QUICK ACTIONS
    with t2:
        st.markdown("### **🛒 Daily Operations**")
        c_pos, c_pur = st.columns(2)
        
        with c_pos:
            st.markdown("#### **🧾 Record Walk-in Sale**")
            prods = fetch_df("SELECT product_id, product_name, selling_price FROM products WHERE is_active")
            stores = fetch_df("SELECT store_id, store_name FROM stores")
            
            with st.form("pos_sale_form"):
                p_sel = st.selectbox("Product", prods.product_id, format_func=lambda x: prods.loc[prods.product_id==x, 'product_name'].iloc[0])
                s_sel = st.selectbox("Store", stores.store_id, format_func=lambda x: stores.loc[stores.store_id==x, 'store_name'].iloc[0])
                qty = st.number_input("Quantity Sold", 1, 100, 1)
                price = st.number_input("Price (₹)", 0.0, value=float(prods.loc[prods.product_id==p_sel, 'selling_price'].iloc[0]))
                if st.form_submit_button("💵 Record Sale", type="primary"):
                    res = record_sale(int(p_sel), int(s_sel), int(qty), float(price), reference=f"WALK-{datetime.now().strftime('%H%M%S')}")
                    if res['shortfall'] > 0:
                        st.warning(f"⚠️ Only {res['sold']} units available.")
                    else:
                        st.success(f"✅ Sold {qty} units successfully!")
                        st.rerun()
            
            st.markdown("##### **📋 Recent Walk-in Log**")
            walk_log = fetch_df("""
                SELECT t.txn_date AS Date, p.product_name AS Product, t.quantity AS Qty, (t.quantity * t.unit_price) AS Total
                FROM transactions t JOIN products p ON p.product_id = t.product_id
                WHERE t.reference LIKE 'WALK-%'
                ORDER BY t.txn_date DESC LIMIT 5
            """)
            if not walk_log.empty:
                st.dataframe(walk_log, use_container_width=True, hide_index=True)
            else:
                st.info("No walk-in sales recorded yet.")

        with c_pur:
            st.markdown("#### **📦 Receive New Stock**")
            prods_p = fetch_df("SELECT product_id, product_name, unit_cost FROM products WHERE is_active")
            
            with st.form("purchase_form"):
                p_pur = st.selectbox("Product", prods_p.product_id, format_func=lambda x: prods_p.loc[prods_p.product_id==x, 'product_name'].iloc[0], key="pur_p")
                s_pur = st.selectbox("Store", stores.store_id, format_func=lambda x: stores.loc[stores.store_id==x, 'store_name'].iloc[0], key="pur_s")
                qty_pur = st.number_input("Quantity Received", 1, 1000, 50)
                cost_pur = st.number_input("Unit Cost (₹)", 0.0, value=float(prods_p.loc[prods_p.product_id==p_pur, 'unit_cost'].iloc[0]))
                if st.form_submit_button("📦 Add to Inventory", type="primary"):
                    record_purchase(int(p_pur), int(s_pur), int(qty_pur), float(cost_pur))
                    st.success("Stock added successfully!")
                    st.rerun()

    # TAB 3: INVENTORY & EXPIRY
    with t3:
        st.markdown("### **📦 Stock & Expiry Management**")
        
        st.markdown("#### **🔴 Low Stock Reorders (With Categories)**")
        low = get_low_stock()
        if not low.empty:
            low['Suggested Order'] = low['deficit'] + 20
            display_low = low[['product_name', 'category_name', 'store_name', 'current_stock', 'Suggested Order']]
            display_low.columns = ['Product', 'Category', 'Store', 'Current Stock', 'Suggested Order Qty']
            st.dataframe(display_low, use_container_width=True)
            st.download_button("⬇️ Download Low Stock List", display_low.to_csv(index=False), "low_stock.csv", "text/csv")
        else:
            st.success("✅ Stock levels are healthy.")

        st.divider()
        
        st.markdown("#### **⏰ Expiry Analysis & Discounts**")
        exp = get_expiring(expiry_days)
        
        if not exp.empty:
            risk_val = fetch_df(f"""
                SELECT COALESCE(SUM(b.quantity_remaining * p.unit_cost), 0) as val
                FROM batches b JOIN products p ON p.product_id = b.product_id
                WHERE b.status = 'ACTIVE' AND b.expiry_date <= DATE_ADD(CURRENT_DATE, INTERVAL {expiry_days} DAY)
            """).iloc[0]['val']
            
            col_exp1, col_exp2 = st.columns([1, 2])
            with col_exp1:
                st.metric("💸 Value at Risk", f"₹{float(risk_val):,.2f}", help="Total cost value of items expiring soon.")
            with col_exp2:
                st.warning(f"⚠️ {len(exp)} batches are expiring within {expiry_days} days.")
            
            exp_display = exp[['product_name', 'store_name', 'batch_code', 'quantity_remaining', 'days_to_expiry']]
            st.dataframe(exp_display, use_container_width=True)
            st.download_button("⬇️ Download Expiry List", exp_display.to_csv(index=False), "expiry_list.csv", "text/csv")
            
            with st.form("discount_form"):
                st.markdown("**Apply Discount to Expiring Item**")
                exp_prod_names = exp['product_name'].unique()
                prod_df = fetch_df("SELECT product_id, product_name, selling_price FROM products WHERE is_active")
                
                selected_name = st.selectbox("Select Product", exp_prod_names)
                selected_prod_id = prod_df.loc[prod_df['product_name'] == selected_name, 'product_id'].iloc[0]
                current_price = prod_df.loc[prod_df['product_id'] == selected_prod_id, 'selling_price'].iloc[0]
                
                st.info(f"Current Selling Price: **₹{current_price:.2f}**")
                disc_pct = st.slider("Discount %", 10, 70, 30, step=5)
                
                if st.form_submit_button("Apply Discount"):
                    new_price = current_price * (1 - (disc_pct / 100))
                    execute("UPDATE products SET selling_price = %s WHERE product_id = %s", (new_price, selected_prod_id))
                    st.success(f"✅ Price dropped to ₹{new_price:.2f}!")
                    st.rerun()
        else:
            st.success(f"✅ No items expiring within {expiry_days} days.")

    # TAB 4: LOSS PREVENTION
    with t4:
        st.markdown("### **📉 Returns & Damages (Stock Balancing)**")
        c_ret, c_wst = st.columns(2)
        prods_rt = fetch_df("SELECT product_id, product_name FROM products WHERE is_active")
        stores_rt = fetch_df("SELECT store_id, store_name FROM stores")
        
        with c_ret:
            st.markdown("#### **✅ Log Customer Return**")
            with st.form("return_form"):
                rp = st.selectbox("Product", prods_rt.product_id, format_func=lambda x: prods_rt.loc[prods_rt.product_id==x, 'product_name'].iloc[0], key="rp")
                rs = st.selectbox("Store", stores_rt.store_id, format_func=lambda x: stores_rt.loc[stores_rt.store_id==x, 'store_name'].iloc[0], key="rs")
                rq = st.number_input("Quantity Returned", 1, 100, 1)
                if st.form_submit_button("Process Return"):
                    record_return(int(rp), int(rs), int(rq), 0)
                    st.success("Return processed. Stock added!")
                    st.rerun()
                    
        with c_wst:
            st.markdown("#### **💀 Damage / Expired Waste**")
            with st.form("waste_form"):
                wp = st.selectbox("Product", prods_rt.product_id, format_func=lambda x: prods_rt.loc[prods_rt.product_id==x, 'product_name'].iloc[0], key="wp")
                ws = st.selectbox("Store", stores_rt.store_id, format_func=lambda x: stores_rt.loc[stores_rt.store_id==x, 'store_name'].iloc[0], key="ws")
                wq = st.number_input("Quantity Wasted", 1, 100, 1)
                if st.form_submit_button("Log Waste"):
                    record_waste(int(wp), int(ws), int(wq))
                    st.success("Waste logged. Stock deducted!")
                    st.rerun()

        st.divider()
        st.markdown("#### **📋 Customer Return History**")
        ret_log = fetch_df("""
            SELECT t.txn_date AS Date, p.product_name AS Product, s.store_name AS Store, t.quantity AS Qty, t.notes AS Reason
            FROM transactions t 
            JOIN products p ON p.product_id = t.product_id 
            JOIN stores s ON s.store_id = t.store_id
            WHERE t.txn_type = 'RETURN' 
            ORDER BY t.txn_date DESC
        """)
        if not ret_log.empty:
            st.dataframe(ret_log, use_container_width=True)
            st.download_button("⬇️ Download Return Log", ret_log.to_csv(index=False), "return_history.csv", "text/csv")
        else:
            st.info("No customer returns recorded yet.")

    # TAB 5: SUPPLIERS
    with t5:
        st.markdown("### **🤝 Supplier Leaderboard & Profit Analysis**")
        
        sups = fetch_df("""
            SELECT 
                s.supplier_name, s.contact_email, s.phone, s.city, s.lead_time_days, s.rating,
                COALESCE(SUM(CASE WHEN t.txn_type = 'PURCHASE' THEN t.quantity * t.unit_price ELSE 0 END), 0) AS total_spend,
                COALESCE(SUM(CASE WHEN t.txn_type = 'SALE' THEN t.quantity * t.unit_price ELSE 0 END), 0) AS total_revenue,
                COALESCE(SUM(CASE WHEN t.txn_type = 'SALE' THEN (t.unit_price - p.unit_cost) * t.quantity ELSE 0 END), 0) AS total_profit
            FROM suppliers s 
            LEFT JOIN products p ON p.supplier_id = s.supplier_id
            LEFT JOIN transactions t ON t.product_id = p.product_id
            GROUP BY s.supplier_name, s.contact_email, s.phone, s.city, s.lead_time_days, s.rating
            ORDER BY total_profit DESC
        """)
        
        if not sups.empty:
            st.download_button("⬇️ Download Supplier Data", sups.to_csv(index=False), "supplier_analysis.csv", "text/csv")
            best_dealer = sups.iloc[0]
            
            st.markdown(f"""
            <div class="supplier-card" style="border-left: 5px solid #f1c40f;">
                <h3 style="margin:0; color:#2c3e50;">🏆 Best Performing Supplier</h3>
                <p style="font-size:24px; font-weight:bold; color:#f39c12; margin:10px 0;">{best_dealer['supplier_name']}</p>
                <p style="margin:0;">Generated <b>₹{best_dealer['total_profit']:,.2f}</b> in profit for your store with a rating of ⭐ {best_dealer['rating']}.</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.divider()
            m1, m2, m3 = st.columns(3)
            m1.metric("Total Spend", f"₹{sups['total_spend'].sum():,.2f}")
            m2.metric("Total Revenue", f"₹{sups['total_revenue'].sum():,.2f}")
            m3.metric("Total Profit", f"₹{sups['total_profit'].sum():,.2f}")
            
            st.divider()
            st.markdown("#### **Profit vs Spend per Supplier**")
            st.bar_chart(sups.set_index('supplier_name')[['total_spend', 'total_profit']], color=["#e74c3c", "#2ecc71"])
            
            st.divider()
            st.markdown("#### **Supplier Contact Directory**")
            
            for _, row in sups.iterrows():
                img = SUPPLIER_IMAGES.get(row['supplier_name'], DEFAULT_SUP_IMG)
                badge = '<span class="badge-best">🏆 TOP DEALER</span>' if row['supplier_name'] == best_dealer['supplier_name'] else ''
                
                c_img, c_info = st.columns([1, 5])
                with c_img:
                    st.image(img, width=100)
                with c_info:
                    st.markdown(f"""
                    <div class="supplier-card">
                        <h4 class="supplier-title">{row['supplier_name']} &nbsp; {badge}</h4>
                        <p class="supplier-detail">📧 <b>Email:</b> {row['contact_email']} &nbsp;|&nbsp; 📞 <b>Phone:</b> {row['phone']}</p>
                        <p class="supplier-detail">📍 <b>Town:</b> {row['city']} &nbsp;|&nbsp; ⏱️ <b>Lead Time:</b> {row['lead_time_days']} days &nbsp;|&nbsp; ⭐ <b>Rating:</b> {row['rating']}/5</p>
                        <hr style="margin: 10px 0;">
                        <p class="supplier-detail">💰 <b>Total Spent:</b> ₹{row['total_spend']:,.2f} &nbsp;|&nbsp; 📈 <b>Profit Generated:</b> <span style="color:green; font-weight:bold;">₹{row['total_profit']:,.2f}</span></p>
                    </div>
                    """, unsafe_allow_html=True)

    # TAB 6: CUSTOMER DETAILS
    with t6:
        st.markdown("### **👥 Customer Insights & Billing History**")
        
        cust_stats = fetch_df("""
            SELECT 
                SUBSTRING_INDEX(SUBSTRING_INDEX(t.reference, '-', 2), '-', -1) AS customer_name,
                COUNT(DISTINCT t.reference) AS total_orders,
                SUM(t.quantity) AS total_items,
                SUM(t.quantity * t.unit_price) AS total_spent,
                MAX(t.txn_date) AS last_purchase
            FROM transactions t
            WHERE t.txn_type = 'SALE' AND t.reference LIKE 'CUST-%'
            GROUP BY customer_name
            ORDER BY total_spent DESC
        """)
        
        if not cust_stats.empty:
            cust_stats['customer_name'] = cust_stats['customer_name'].str.title()
            st.markdown("#### **Top Customers (Lifetime Value)**")
            st.dataframe(cust_stats, use_container_width=True)
            st.download_button("⬇️ Download Customer Stats", cust_stats.to_csv(index=False), "customer_stats.csv", "text/csv")
            
            st.divider()
            st.markdown("#### **Detailed Bill History**")
            bills = fetch_df("""
                SELECT 
                    t.reference AS order_id,
                    SUBSTRING_INDEX(SUBSTRING_INDEX(t.reference, '-', 2), '-', -1) AS customer,
                    GROUP_CONCAT(p.product_name SEPARATOR ', ') AS items,
                    SUM(t.quantity) AS total_qty,
                    SUM(t.quantity * t.unit_price) AS total_bill,
                    MIN(t.txn_date) AS bill_date
                FROM transactions t
                JOIN products p ON p.product_id = t.product_id
                WHERE t.txn_type = 'SALE' AND t.reference LIKE 'CUST-%'
                GROUP BY t.reference
                ORDER BY bill_date DESC
            """)
            
            display_bills = bills[['customer', 'bill_date', 'order_id', 'items', 'total_qty', 'total_bill']]
            display_bills.columns = ['Customer', 'Date', 'Order ID', 'Items', 'Total Qty', 'Total Bill (₹)']
            display_bills['Customer'] = display_bills['Customer'].str.title()
            st.dataframe(display_bills, use_container_width=True)
            st.download_button("⬇️ Download All Bills", display_bills.to_csv(index=False), "customer_bills.csv", "text/csv")
        else:
            st.info("No online customer orders recorded yet.")

# 🛍️ CUSTOMER DASHBOARD
# ==========================================================
elif st.session_state.role == "customer":
    st.title(f"🛍️ Welcome, {st.session_state.user.title()}!")
    
    c_t1, c_t2, c_t3 = st.tabs(["🛒 **Shop**", "🧺 **My Cart**", "🧾 **My History**"])
    
    with c_t1:
        st.markdown("### **Featured Products**")
        prods = fetch_df("""
            SELECT p.product_id, p.product_name, c.category_name, p.selling_price, 
                   COALESCE(SUM(b.quantity_remaining), 0) AS stock
            FROM products p LEFT JOIN categories c ON p.category_id = c.category_id
            LEFT JOIN batches b ON p.product_id = b.product_id AND b.status = 'ACTIVE'
            WHERE p.is_active = TRUE GROUP BY p.product_id, p.product_name, c.category_name, p.selling_price
            HAVING COALESCE(SUM(b.quantity_remaining), 0) > 0 ORDER BY p.product_name
        """)
        
        cols = st.columns(3)
        for idx, row in prods.iterrows():
            with cols[idx % 3]:
                c_img, c_txt = st.columns([1, 2])
                with c_img:
                    img = PRODUCT_IMAGES.get(row['product_name'], DEFAULT_PROD_IMG)
                    st.image(img, width=80)
                with c_txt:
                    st.markdown(f"**{row['product_name']}**")
                    st.caption(f"Cat: {row['category_name']} | Stock: {row['stock']}")
                    st.markdown(f"Price: **₹{row['selling_price']:.2f}**")
                
                with st.form(f"add_{row['product_id']}"):
                    qty = st.number_input("Qty", 1, 10, 1, key=f"q_{row['product_id']}")
                    if st.form_submit_button("Add to Cart"):
                        st.session_state.cart.append({
                            "product_id": int(row['product_id']), "product_name": row['product_name'],
                            "store_id": 1, "store_name": "Local Grocery",
                            "price": float(row['selling_price']), "qty": int(qty)
                        })
                        st.success("Added!")
                st.divider()

    with c_t2:
        st.markdown("### **Review Your Cart**")
        if not st.session_state.cart:
            st.info("Your cart is empty.")
        else:
            total = 0
            for i, item in enumerate(st.session_state.cart):
                c1, c2, c3, c4 = st.columns([3, 2, 1, 1])
                c1.markdown(f"**{item['product_name']}**")
                c2.write(f"Qty: {item['qty']}")
                cost = item['price'] * item['qty']
                total += cost
                c3.write(f"₹{cost:.2f}")
                if c4.button("🗑️", key=f"del_{i}"):
                    st.session_state.cart.pop(i)
                    st.rerun()
            st.divider()
            st.markdown(f"### **Total: ₹{total:.2f}**")
            
            if st.button("✅ Checkout", type="primary", use_container_width=True):
                ref = f"CUST-{st.session_state.user}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                success = True
                for item in st.session_state.cart:
                    r = record_sale(item['product_id'], item['store_id'], item['qty'], item['price'], reference=ref)
                    if r['shortfall'] > 0:
                        st.error(f"Ran out of {item['product_name']}!")
                        success = False
                if success:
                    st.balloons()
                    st.success("Purchase Successful!")
                    st.session_state.cart = []
                    st.rerun()

    with c_t3:
        st.markdown("### **My Purchase History**")
        
        hist = fetch_df("""
            SELECT t.reference AS order_id, MIN(t.txn_date) AS order_date, 
                   GROUP_CONCAT(p.product_name SEPARATOR ', ') AS items_purchased, 
                   SUM(t.quantity * t.unit_price) AS total_paid
            FROM transactions t JOIN products p ON p.product_id = t.product_id
            WHERE t.txn_type = 'SALE' AND t.reference LIKE %s
            GROUP BY t.reference ORDER BY MIN(t.txn_date) DESC
        """, (f"CUST-{st.session_state.user}-%",))
        
        if not hist.empty:
            display_hist = hist[['order_date', 'order_id', 'items_purchased', 'total_paid']]
            display_hist.columns = ['Date', 'Order ID', 'Items', 'Total Paid (₹)']
            
            st.dataframe(display_hist, use_container_width=True)
            st.markdown(f"### **Lifetime Spend: ₹{hist['total_paid'].sum():,.2f}**")
            st.download_button("⬇️ Download Receipts", display_hist.to_csv(index=False), "my_receipts.csv", "text/csv")
        else:
>>>>>>> 5c1fdb361d14d4ba15db703a486c6a1223bf136d
            st.info("No purchases yet.")