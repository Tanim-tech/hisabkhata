"""The screen. Run with:  streamlit run app.py"""
import pandas as pd
import streamlit as st

import khata

st.set_page_config(page_title="HisabKhata", page_icon="📒", layout="wide")
con = khata.connect()


def save(action, *args, **kwargs):
    """Run a change and show either a success or a clear error message."""
    try:
        action(con, *args, **kwargs)
    except ValueError as error:
        st.error(str(error))
    else:
        st.session_state.message = "Saved."
        st.rerun()


st.title("📒 HisabKhata")
st.caption("Sales, expenses and dues for a small business")
if "message" in st.session_state:
    st.toast(st.session_state.pop("message"))  # a toast does not shift the tabs

sales = pd.DataFrame(khata.sales(con), columns=["id", "day", "customer", "item", "total", "due"])
costs = pd.DataFrame(khata.expenses(con), columns=["id", "day", "category", "amount"])
dash, sale_tab, due_tab, cost_tab = st.tabs(["Dashboard", "Sales", "Dues (Baki)", "Expenses"])

with dash:
    a, b, c, d = st.columns(4)
    a.metric("Total sales", f"৳{sales.total.sum():,.2f}")
    b.metric("Total expenses", f"৳{costs.amount.sum():,.2f}")
    c.metric("Sales − expenses", f"৳{sales.total.sum() - costs.amount.sum():,.2f}")
    d.metric("Customers owe you", f"৳{sales.due.sum():,.2f}")
    months = pd.DataFrame(khata.monthly(con))
    if months.empty:
        st.info("No data yet. Add a sale, or run: python demo_data.py")
    else:
        st.subheader("Month by month")
        st.bar_chart(months.set_index("month")[["sales", "expenses"]], stack=False)
        left, right = st.columns(2)
        left.subheader("Top customers")
        left.dataframe(sales.groupby("customer")["total"].sum().nlargest(5))
        right.subheader("Where money goes")
        right.dataframe(costs.groupby("category")["amount"].sum().sort_values(ascending=False))

with sale_tab:
    with st.form("sale", clear_on_submit=True):
        day = st.date_input("Date")
        customer = st.text_input("Customer")
        item = st.text_input("Item")
        total = st.number_input("Total (৳)", min_value=0.0, step=50.0)
        paid = st.number_input("Paid now (৳)", min_value=0.0, step=50.0)
        if st.form_submit_button("Add sale"):
            save(khata.add_sale, customer, item, total, paid, day)
    st.dataframe(sales, hide_index=True, width="stretch")
    if not sales.empty:
        st.download_button("Download CSV", sales.to_csv(index=False), "sales.csv")
        with st.expander("Delete a wrong sale"):
            chosen = st.selectbox("Sale id", sales.id)
            if st.button("Delete this sale and its payments"):
                save(khata.delete_row, "sales", int(chosen))

with due_tab:
    owing = sales[sales.due > 0]
    if owing.empty:
        st.info("Nobody owes you anything.")
    else:
        st.dataframe(owing, hide_index=True, width="stretch")
        labels = {int(r.id): f"#{r.id} {r.customer}: ৳{r.due:,.2f} due" for r in owing.itertuples()}
        with st.form("payment", clear_on_submit=True):
            sale_id = st.selectbox("Which sale?", list(labels), format_func=labels.get)
            amount = st.number_input("Amount received (৳)", min_value=0.0, step=50.0)
            if st.form_submit_button("Record payment"):
                save(khata.add_payment, sale_id, amount)

with cost_tab:
    with st.form("expense", clear_on_submit=True):
        day = st.date_input("Date")
        category = st.selectbox("Category", ["Stock", "Rent", "Salary", "Transport", "Utilities", "Other"])
        amount = st.number_input("Amount (৳)", min_value=0.0, step=50.0)
        if st.form_submit_button("Add expense"):
            save(khata.add_expense, category, amount, day)
    st.dataframe(costs, hide_index=True, width="stretch")
    if not costs.empty:
        with st.expander("Delete a wrong expense"):
            chosen = st.selectbox("Expense id", costs.id)
            if st.button("Delete this expense"):
                save(khata.delete_row, "expenses", int(chosen))
