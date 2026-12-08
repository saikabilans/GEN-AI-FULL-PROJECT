from pathlib import Path
import calendar
import re
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DATA = PROJECT_ROOT / "data" / "processed"




TOOL_SCHEMAS = {
    "query_sales": {
        "required": ["month"],
        "description": "Read total sales for a month from the processed sales file."
    },
    "search_kb": {
        "required": ["query"],
        "description": "Search FreshMart documents stored in Qdrant."
    },
    "predict_business": {
        "required": ["kind"],
        "description": "Check saved churn, revenue or ticket model outputs."
    },
    "draft_email": {
        "required": ["to", "subject", "body"],
        "description": "Prepare an email draft for human approval."
    },
    "update_crm": {
        "required": ["customer_id", "field", "value"],
        "description": "Prepare a CRM change for human approval."
    },
    "summary_report": {
        "required": ["topic"],
        "description": "Create a short report request summary."
    }
}

TOOL_RISK = {
    "query_sales": "READ",
    "search_kb": "READ",
    "predict_business": "READ",
    "summary_report": "READ",
    "draft_email": "REQUIRES_APPROVAL",
    "update_crm": "REQUIRES_APPROVAL"
}




def query_sales(month):
    import pandas as pd


    possible_files = [
        PROCESSED_DATA / "cleaned_sales.csv",
        PROCESSED_DATA / "sales.csv"
    ]


    sales_file = next(
        (path for path in possible_files if path.exists()),
        None
    )


    if sales_file is None:
        return "Sales data file was not found in data/processed."


    data = pd.read_csv(sales_file)


    date_column = next(
        (
            column for column in data.columns
            if column.lower() in (
                "date",
                "sale_date",
                "order_date",
                "transaction_date"
            )
        ),
        None
    )


    amount_column = next(
        (
            column for column in data.columns
            if column.lower() in (
                "net_amount_inr",
                "total_amount",
                "amount",
                "sales",
                "revenue"
            )
        ),
        None
    )


    if date_column is None:
        return "The sales date column was not found."


    if amount_column is None:
        return "The sales amount column was not found."


    data[date_column] = pd.to_datetime(
        data[date_column],
        errors="coerce"
    )


    data[amount_column] = pd.to_numeric(
        data[amount_column],
        errors="coerce"
    ).fillna(0)


    requested_month = str(month).strip().lower()


    month_number = None


    for number in range(1, 13):
        full_name = calendar.month_name[number].lower()
        short_name = calendar.month_abbr[number].lower()


        if (
            full_name in requested_month
            or short_name in requested_month
        ):
            month_number = number
            break


    if month_number is None:
        return f"Could not understand the requested month: {month}"


    year_match = re.search(
        r"\b20\d{2}\b",
        requested_month
    )


    selected = data[
        data[date_column].dt.month == month_number
    ]


    if year_match:
        requested_year = int(year_match.group())


        selected = selected[
            selected[date_column].dt.year == requested_year
        ]


    if selected.empty:
        return f"No sales records found for {month}."


    total = selected[amount_column].sum()


    return (
        f"{calendar.month_name[month_number]} sales total: "
        f"Rs. {total:,.2f}. "
        f"Matching rows: {len(selected)}."
    )


def search_kb(query):
    """Search the existing Task 5 Qdrant collection."""


    try:
        from task5_rag_assistant.embeddings import LocalVectorStore


        store = LocalVectorStore()


        try:
            results = store.vector_search(
                query,
                limit=5
            )
        finally:
            store.close()


        if not results:
            return (
                "I don't have information on that "
                "in the indexed documents."
            )


        answer_lines = []


        for item in results:
            source = item.get(
                "metadata", {}
            ).get(
                "source",
                "unknown"
            )


            answer_lines.append(
                f"[Source: {source}] "
                f"{item.get('text', '')[:600]}"
            )


        return "\n\n".join(answer_lines)


    except Exception as error:
        return f"Knowledge search could not run: {error}"




def predict_business(kind):
    """Check existing prediction output files."""


    files = {
        "churn": "customer_features.csv",
        "revenue": "daily_revenue_features.csv",
        "ticket": "ticket_classification.csv",
        "segmentation": "customer_segments.csv"
    }


    kind = str(kind).strip().lower()
    filename = files.get(kind)


    if filename is None:
        return (
            "Choose churn, revenue, ticket or segmentation."
        )


    path = PROCESSED_DATA / filename


    if not path.exists():
        return (
            f"{filename} was not found. "
            "Run the related task first."
        )

    try:
        data = pd.read_csv(path)


        return (
            f"The {kind} output file is available.\n"
            f"Total records: {len(data)}\n"
            f"Columns: {', '.join(data.columns.astype(str))}\n"
            f"Sample records:\n"
            f"{data.head(5).to_string(index=False)}"
        )


    except Exception as error:
        return f"Could not read prediction file: {error}"


def summary_report(topic):
    return (
        f"Report topic: {topic}. "
        "Use the sales, support and knowledge tools "
        "to collect evidence before preparing the final report."
    )


def draft_email(to, subject, body):
    return {
        "to": to,
        "subject": subject,
        "body": body,
        "note": "Draft only. No email has been sent."
    }


def update_crm(customer_id, field, value):
    return {
        "customer_id": customer_id,
        "field": field,
        "value": value,
        "note": "Proposed change only. No real CRM record was changed."
    }


def execute_tool(tool_name, arguments, run_id, approval_module):


    if tool_name not in TOOL_SCHEMAS:
        raise ValueError(
            f"Unknown tool: {tool_name}"
        )


    required = TOOL_SCHEMAS[tool_name]["required"]


    missing = [
        key for key in required
        if key not in arguments
    ]


    if missing:
        raise ValueError(
            f"Missing tool arguments: {missing}"
        )


    if TOOL_RISK[tool_name] == "REQUIRES_APPROVAL":


        pending = approval_module.create_pending_action(
            run_id,
            tool_name,
            arguments
        )


        return {
            "status": "PENDING_APPROVAL",
            "pending_action": pending
        }


    tool_functions = {
        "query_sales": query_sales,
        "search_kb": search_kb,
        "predict_business": predict_business,
        "summary_report": summary_report
    }


    result = tool_functions[tool_name](**arguments)


    return {
        "status": "COMPLETED",
        "result": result
    }