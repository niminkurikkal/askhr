# main.py - AskHR Final Polished Version

import os
from groq import Groq
from dotenv import load_dotenv
from auth import login_prompt
from rag import load_policies, search_policy
from mcp_tools import get_leave_balance

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def divider():
    print("  " + "-" * 43)

def ask_hr(question, employee):
    policy_context = search_policy(question)

    personal_keywords = ["my leave", "how many left", "remaining", "i have", "balance", "used", "how much leave", "how many do i have"]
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
Only use information provided above. Do not make anything up."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ]
    )

    return response.choices[0].message.content


def chat_loop(employee):
    print()
    divider()
    print(f"  👤 Logged in as : {employee['name']}")
    print(f"  🏢 Department   : {employee['department']}")
    print(f"  🪪 Employee ID  : {employee['id']}")
    divider()
    print()
    print("  Ask me anything about HR policies.")
    print("  Type 'quit' to exit.")
    print()

    while True:
        divider()
        question = input("  You    : ").strip()
        divider()

        if not question:
            continue
        if question.lower() in ["quit", "exit", "bye"]:
            print()
            print("  ════════════════════════════════════════════")
            print(f"  Goodbye, {employee['name']}! Have a great day. 👋")
            print("  ════════════════════════════════════════════")
            print()
            break

        answer = ask_hr(question, employee)
        print()
        print("  AskHR  :")
        print()
        for line in answer.split("\n"):
            print(f"  {line}")
        print()


def main():
    print()
    print("  ════════════════════════════════════════════")
    print("           Welcome to AskHR ✨")
    print("      Your AI-powered HR Assistant")
    print("  ════════════════════════════════════════════")
    print()

    print("  ⚙️  Loading HR policies...", end=" ")
    load_policies()
    print("Done!")
    print()

    employee = login_prompt()
    if not employee:
        return

    chat_loop(employee)


if __name__ == "__main__":
    main()