from flask import Flask, render_template, request
import pandas as pd
import re

print("🔥 FILE STARTED")

app = Flask(__name__)

# 🔥 LOAD DATA
df = pd.read_csv("expenses.csv")

# 🔥 CLEAN DATA
df["Type"] = df["Type"].str.strip().str.lower()
df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")


def rag_bot(query):
    print("🔥 FUNCTION CALLED:", query)

    query = query.lower()

    # 🔥 CATEGORY MAP
    categories = {
        "food": "food",
        "rent": "rent",
        "utilities": "utilities",
        "investment": "invest",
        "shopping": "shop",
        "other": "other",
        "health": "health",
        "salary": "salary",
        "travel": "travel",
        "entertainment": "entertain"
    }

    selected_category = None
    for key in categories:
        if key in query:
            selected_category = categories[key]
            break

    # 🔥 KEYWORDS
    want_income = "income" in query
    want_expense = "expense" in query
    want_balance = "balance" in query

    # =========================
    # 🔥 DATE SEARCH (01/01/2020)
    # =========================
    date_pattern = re.search(r'(\d{1,2})/(\d{1,2})/(\d{4})', query)

    if date_pattern:
        day, month, year = map(int, date_pattern.groups())

        try:
            search_date = pd.Timestamp(year=year, month=month, day=day)
        except:
            return "❌ Invalid date"

        filtered = df[df["Date"] == search_date]

        if filtered.empty:
            return "❌ No transactions found"

        income = filtered[filtered["Type"]=="income"]["Amount"].sum()
        expense = filtered[filtered["Type"]=="expense"]["Amount"].sum()
        balance = income - expense

        if want_balance:
            return f"💰 Balance on {day}-{month}-{year}: ₹{balance}"

        if want_income:
            return f"💵 Income on {day}-{month}-{year}: ₹{income}"

        if want_expense:
            return f"💸 Expense on {day}-{month}-{year}: ₹{expense}"

        if selected_category:
            amt = filtered[
                filtered["Category"].str.lower().str.contains(selected_category)
            ]["Amount"].sum()

            return f"📅 {selected_category.capitalize()} on {day}-{month}-{year}: ₹{amt}"

        # FULL REPORT
        result = f"📅 Date Report ({day}-{month}-{year})\n\n"

        for name, key in categories.items():
            amt = filtered[
                filtered["Category"].str.lower().str.contains(key)
            ]["Amount"].sum()

            result += f"{name.capitalize()}: ₹{amt}\n"

        result += f"\n💵 Income: ₹{income}\n💸 Expense: ₹{expense}\n💰 Balance: ₹{balance}"

        return result

    # =========================
    # 🔥 MONTH SEARCH
    # =========================
    months = {
        "jan":1, "january":1,
        "feb":2, "february":2,
        "mar":3, "march":3,
        "apr":4, "april":4,
        "may":5,
        "jun":6, "june":6,
        "jul":7, "july":7,
        "aug":8, "august":8,
        "sep":9, "september":9,
        "oct":10, "october":10,
        "nov":11, "november":11,
        "dec":12, "december":12
    }

    selected_month = None
    for key in months:
        if key in query:
            selected_month = months[key]
            break

    years = re.findall(r'\d{4}', query)

    if selected_month and len(years) == 1:
        year = int(years[0])

        filtered = df[
            (df["Date"].dt.month == selected_month) &
            (df["Date"].dt.year == year)
        ]

        if filtered.empty:
            return "❌ No transactions found"

        income = filtered[filtered["Type"]=="income"]["Amount"].sum()
        expense = filtered[filtered["Type"]=="expense"]["Amount"].sum()
        balance = income - expense

        if want_balance:
            return f"💰 Balance in {selected_month}-{year}: ₹{balance}"

        if want_income:
            return f"💵 Income in {selected_month}-{year}: ₹{income}"

        if want_expense:
            return f"💸 Expense in {selected_month}-{year}: ₹{expense}"

        if selected_category:
            amt = filtered[
                filtered["Category"].str.lower().str.contains(selected_category)
            ]["Amount"].sum()

            return f"📊 {selected_category.capitalize()} in {selected_month}-{year}: ₹{amt}"

        return f"""📊 Monthly Report ({selected_month}-{year})

💵 Income: ₹{income}
💸 Expense: ₹{expense}
💰 Balance: ₹{balance}
"""

    # =========================
    # 🔥 YEAR SEARCH
    # =========================
    elif len(years) == 1:
        year = int(years[0])

        filtered = df[df["Date"].dt.year == year]

        if filtered.empty:
            return "❌ No transactions found"

        income = filtered[filtered["Type"]=="income"]["Amount"].sum()
        expense = filtered[filtered["Type"]=="expense"]["Amount"].sum()
        balance = income - expense

        if want_balance:
            return f"💰 Balance in {year}: ₹{balance}"

        if want_income:
            return f"💵 Income in {year}: ₹{income}"

        if want_expense:
            return f"💸 Expense in {year}: ₹{expense}"

        if selected_category:
            amt = filtered[
                filtered["Category"].str.lower().str.contains(selected_category)
            ]["Amount"].sum()

            return f"📆 {selected_category.capitalize()} in {year}: ₹{amt}"

        return f"""📆 Yearly Report ({year})

💵 Income: ₹{income}
💸 Expense: ₹{expense}
💰 Balance: ₹{balance}
"""

    return "👉 Try: 01/01/2020 balance, jan 2020 food, 2020 income"


@app.route("/", methods=["GET","POST"])
def chat():
    reply = ""

    if request.method == "POST":
        user_msg = request.form["msg"]
        print("USER INPUT:", user_msg)
        reply = rag_bot(user_msg)
        print("BOT REPLY:", reply)

    return render_template("chat.html", reply=reply)


if __name__ == "__main__":
    print("🚀 Starting server...")
    app.run(debug=True, port=5000, use_reloader=False)