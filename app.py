import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="Smart Expense Analyzer",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Smart Expense Analyzer")
st.write("A simple dashboard to analyze expenses and gain financial insights.")

# -----------------------------
# FILE UPLOAD
# -----------------------------
uploaded_file = st.file_uploader("📂 Upload Expense CSV File", type=["csv"])

if uploaded_file is not None:
    data = pd.read_csv(uploaded_file)

    # -----------------------------
    # DATA PREPARATION
    # -----------------------------
    data["Date"] = pd.to_datetime(data["Date"])
    data["Month"] = data["Date"].dt.strftime("%B")

    def categorize_expense(description):
        description = description.lower()
        if "uber" in description or "ola" in description:
            return "Transport"
        elif "grocery" in description:
            return "Groceries"
        elif "electricity" in description:
            return "Utilities"
        elif "restaurant" in description:
            return "Food"
        elif "netflix" in description:
            return "Entertainment"
        elif "amazon" in description:
            return "Shopping"
        elif "recharge" in description:
            return "Mobile"
        elif "salary" in description:
            return "Income"
        else:
            return "Other"

    data["Category"] = data["Description"].apply(categorize_expense)

    # -----------------------------
    # SIDEBAR FILTERS
    # -----------------------------
    st.sidebar.header("🔍 Filters")

    selected_month = st.sidebar.selectbox(
        "Select Month",
        options=["All"] + sorted(data["Month"].unique().tolist())
    )

    selected_category = st.sidebar.selectbox(
        "Select Category",
        options=["All"] + sorted(data["Category"].unique().tolist())
    )

    filtered_data = data.copy()

    if selected_month != "All":
        filtered_data = filtered_data[filtered_data["Month"] == selected_month]

    if selected_category != "All":
        filtered_data = filtered_data[filtered_data["Category"] == selected_category]

    # -----------------------------
    # SUMMARY CARDS
    # -----------------------------
    total_income = filtered_data[filtered_data["Amount"] > 0]["Amount"].sum()
    total_expense = filtered_data[filtered_data["Amount"] < 0]["Amount"].sum()
    net_balance = total_income + total_expense

    col1, col2, col3 = st.columns(3)
    col1.metric("💵 Total Income", f"₹ {total_income}")
    col2.metric("💸 Total Expense", f"₹ {abs(total_expense)}")
    col3.metric("💰 Net Balance", f"₹ {net_balance}")

    st.divider()

    # -----------------------------
    # DATA TABLE
    # -----------------------------
    st.subheader("📄 Filtered Expense Data")
    st.dataframe(filtered_data, use_container_width=True)

    # -----------------------------
    # CATEGORY-WISE EXPENSE CHART
    # -----------------------------
    expense_data = filtered_data[filtered_data["Amount"] < 0]
    category_summary = expense_data.groupby("Category")["Amount"].sum().abs()

    st.subheader("📊 Expense Distribution by Category")

    if not category_summary.empty:
        fig, ax = plt.subplots()
        category_summary.plot(kind="bar", ax=ax)
        ax.set_xlabel("Category")
        ax.set_ylabel("Amount Spent")
        ax.set_title("Category-wise Expenses")
        plt.xticks(rotation=45)
        st.pyplot(fig)
    else:
        st.info("No expense data available for selected filters.")

    # -----------------------------
    # INSIGHTS SECTION
    # -----------------------------
    st.subheader("🧠 Key Insights")

    if not category_summary.empty and total_income > 0:
        highest_category = category_summary.idxmax()
        highest_amount = category_summary.max()
        savings_rate = (net_balance / total_income) * 100

        st.write(f"🔹 Highest spending category: **{highest_category} (₹ {highest_amount})**")
        st.write(f"🔹 Savings rate: **{savings_rate:.2f}%**")

        if savings_rate < 20:
            st.warning("⚠️ Your savings rate is low. Consider reducing expenses.")
        else:
            st.success("✅ Good savings behavior. Keep it up!")

else:
    st.info("👆 Upload a CSV file to start analyzing your expenses.")

#python -m streamlit run app.py

