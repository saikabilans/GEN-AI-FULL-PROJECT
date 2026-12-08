import csv
from pathlib import Path
from decimal import Decimal, InvalidOperation

from fastapi import APIRouter
from backend.schemas import ChatRequest
from backend.services.Genai_service import ask_gemini

router = APIRouter(prefix="/api", tags=["Chat"])

BASE_DIR = Path(__file__).resolve().parents[2]

SALES_FILE = BASE_DIR / "data" / "raw" / "sales.csv"
EMPLOYEES_FILE = BASE_DIR / "data" / "raw" / "employees.csv"


def get_total_sales_revenue():
    if not SALES_FILE.exists():
        return {"status": "error", "message": "Sales file not found."}

    total_revenue = Decimal("0")
    total_bills = 0

    try:
        with open(SALES_FILE, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            if "net_amount_inr" not in (reader.fieldnames or []):
                return {"status": "error", "message": "net_amount_inr column is missing."}

            for row in reader:
                amount = row.get("net_amount_inr", "").strip()
                if amount:
                    total_revenue += Decimal(amount)
                    total_bills += 1

        return {
            "status": "success",
            "total_sales_revenue_inr": float(total_revenue),
            "formatted_revenue": f"₹{total_revenue:,.2f}",
            "total_bills": total_bills
        }

    except (OSError, InvalidOperation, ValueError) as error:
        return {"status": "error", "message": str(error)}


def get_employee_data():
    if not EMPLOYEES_FILE.exists():
        return {"status": "error", "message": "Employee file not found."}

    try:
        with open(EMPLOYEES_FILE, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            employees = list(reader)

        return {
            "status": "success",
            "total_employees": len(employees),
            "employees": employees
        }

    except Exception as error:
        return {"status": "error", "message": str(error)}


def answer_employee_question(message):
    result = get_employee_data()

    if result["status"] == "error":
        return result

    employees = result["employees"]
    question = message.lower()

    if not employees:
        return {"status": "success", "answer": "No employee records found."}

    if any(word in question for word in [
        "how many", "total employees", "employee count",
        "number of employees", "staff count"
    ]):
        return {
            "status": "success",
            "answer": f"There are {len(employees)} employees in the company."
        }

    if "average" in question and "salary" in question:
        salaries = []

        for employee in employees:
            try:
                salaries.append(
                    Decimal(employee.get("monthly_salary_inr", "").strip())
                )
            except (InvalidOperation, ValueError):
                continue

        if not salaries:
            return {"status": "error", "message": "No valid salary records found."}

        average = sum(salaries) / len(salaries)

        return {
            "status": "success",
            "answer": f"Average monthly salary is ₹{average:,.2f}."
        }

    if "department" in question:
        departments = {}

        for employee in employees:
            department = employee.get("department", "Unknown")
            departments[department] = departments.get(department, 0) + 1

        return {
            "status": "success",
            "answer": "Employee count by department:",
            "departments": departments
        }

    if "list employees" in question or "show employees" in question:
        return {
            "status": "success",
            "answer": "Employee records:",
            "employees": employees
        }

    return {
        "status": "success",
        "total_employees": len(employees),
        "employees": employees
    }


@router.post("/chat")
def chat(request: ChatRequest):
    message = request.message.strip()
    lower_message = message.lower()

    if not message:
        return {"status": "error", "message": "Please enter a question."}

    revenue_keywords = [
        "total sales revenue",
        "total revenue",
        "sales revenue",
        "net sales",
        "total sales"
    ]

    if any(keyword in lower_message for keyword in revenue_keywords):
        return get_total_sales_revenue()

    employee_keywords = [
        "employee",
        "employees",
        "staff",
        "department",
        "monthly salary",
        "employee salary",
        "joining date",
        "branch employee"
    ]

    if any(keyword in lower_message for keyword in employee_keywords):
        return answer_employee_question(message)

    return ask_gemini(message)