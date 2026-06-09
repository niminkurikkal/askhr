# app.py - Flask web server for AskHR

from flask import Flask, render_template, request, session, redirect, url_for, jsonify
import os
from dotenv import load_dotenv
from groq import Groq
from auth import login, register
from rag import load_policies, search_policy
from mcp_tools import get_leave_balance

load_dotenv()
app = Flask(__name__)
app.secret_key = "askhr_secret_key_2024"
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

load_policies()

def ask_hr(question, employee):
    policy_context = search_policy(question)

    personal_keywords = ["my leave", "how many left", "remaining", "i have", "balance", "used", "how much leave", "how many do i have", "pending", "leave balance", "leaves do i", "how many leaves"]
    is_personal = any(keyword in question.lower() for keyword in personal_keywords)

    leave_balance_context = ""
    if is_personal:
        leave_balance_context = f"\n\nEmployee's Current Leave Balance:\n{get_leave_balance(employee)}"

    system_prompt = f"""You are AskHR, a helpful HR assistant for employees.

The logged-in employee is:
- Name: {employee['name']}
- Employee ID: {employee['id']}
- Department: {employee['department']}

Relevant HR Policy:
{policy_context}
{leave_balance_context}

Answer the employee's question clearly and concisely.
Only use information provided above. Do not make anything up.
You have direct access to the employee's live leave balance. Never tell the employee to check an HR portal — you already have their data. Use it."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ]
    )
    return response.choices[0].message.content


@app.route("/", methods=["GET", "POST"])
def login_page():
    error = None
    if request.method == "POST":
        employee_id = request.form.get("employee_id")
        password = request.form.get("password")
        employee, err = login(employee_id, password)
        if employee:
            session["employee"] = employee
            session["chat_history"] = []
            return redirect(url_for("chat_page"))
        else:
            error = err
    return render_template("login.html", error=error)


@app.route("/chat")
def chat_page():
    if "employee" not in session:
        return redirect(url_for("login_page"))
    return render_template("chat.html", employee=session["employee"], history=session.get("chat_history", []))


@app.route("/ask", methods=["POST"])
def ask():
    if "employee" not in session:
        return jsonify({"error": "Not logged in"}), 401
    question = request.json.get("question")
    employee = session["employee"]
    answer = ask_hr(question, employee)

    history = session.get("chat_history", [])
    history.append({"question": question, "answer": answer})
    session["chat_history"] = history

    return jsonify({"answer": answer})


@app.route("/register", methods=["GET", "POST"])
def register_page():
    error = None
    if request.method == "POST":
        employee_id = request.form.get("employee_id")
        name = request.form.get("name")
        department = request.form.get("department")
        password = request.form.get("password")
        ok, message = register(employee_id, name, department, password)
        if ok:
            employee, _ = login(employee_id, password)
            session["employee"] = employee
            session["chat_history"] = []
            return redirect(url_for("chat_page"))
        else:
            error = message
    return render_template("register.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))


if __name__ == "__main__":
    app.run(debug=True)