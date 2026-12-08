import uuid


from . import tools, approvals, audit
from .guardrails import check_input, check_output
from .memory import AgentMemory
from .limits import register_run, check_agent_limits


MEMORY = AgentMemory()

def choose_tool(goal):
    """Choose the correct tool based on the user's request."""


    text = str(goal).lower()

    if any(word in text for word in ("email", "e-mail", "send")):
        return (
        "draft_email",
        {
            "to": "customer@example.com",
            "subject": "FreshMart Sales Report",
            "body": "The FreshMart sales report is ready for your review."
        },
        "The request asks for an email draft, so I will prepare it for human approval."
    )

    if any(word in text for word in ("crm", "update customer", "change membership")):
        return (
            "update_crm",
            {
                "customer_id": "1001",
                "field": "membership_type",
                "value": "Gold"
            },
            "The request asks for a CRM update, so I will prepare it for human approval."
        )

    if "sales" in text or "revenue" in text:
        months = [
            "January", "February", "March", "April",
            "May", "June", "July", "August",
            "September", "October", "November", "December"
        ]


        month = next(
            (month for month in months if month.lower() in text),
            "November"
        )


        return (
            "query_sales",
            {"month": month},
            "The request asks for monthly sales, so I will read sales data."
        )
        
    if any(
        word in text
        for word in (
            "policy", "refund", "product", "employee",
            "support", "document", "delivery", "company"
        )
    ):
        return (
            "search_kb",
            {"query": goal},
            "The request asks for FreshMart information, so I will search the knowledge base."
        )

    if "churn" in text:
        return (
            "predict_business",
            {"kind": "churn"},
            "I will check the saved customer churn output."
        )


    if "forecast" in text or "revenue prediction" in text:
        return (
            "predict_business",
            {"kind": "revenue"},
            "I will check the saved revenue prediction output."
        )


    if "ticket" in text or "sentiment" in text:
        return (
            "predict_business",
            {"kind": "ticket"},
            "I will check the saved ticket intelligence output."
        )


    if "segment" in text:
        return (
            "predict_business",
            {"kind": "segmentation"},
            "I will check the saved customer segmentation output."
        )

    if "report" in text or "summary" in text:
        return (
            "summary_report",
            {"topic": goal},
            "I will prepare a short report summary."
        )


    raise ValueError(
        "Please ask about sales, revenue, policies, refunds, products, "
        "employees, support tickets, churn, segmentation, email, CRM or reports."
    )




def run_agent(goal, user_id="demo_user"):
    """Run one business request through the agent."""


    run_id = str(uuid.uuid4())

    allowed, safe_goal = check_input(goal)


    if not allowed:
        audit.log_step(
            run_id,
            1,
            "Check the request",
            "BLOCK",
            {},
            safe_goal,
            "BLOCKED"
        )


        return {
            "run_id": run_id,
            "status": "BLOCKED",
            "answer": safe_goal,
            "steps": []
        }


    try:
        register_run(user_id)

        MEMORY.add_message(user_id, "user", safe_goal)

        tool_name, arguments, explanation = choose_tool(safe_goal)

        estimated_tokens = len(safe_goal.split()) * 2

        check_agent_limits(0, estimated_tokens)


        observation = tools.execute_tool(
            tool_name,
            arguments,
            run_id,
            approvals
        )

        step = {
            "step": 1,
            "thought": explanation,
            "action": tool_name,
            "action_input": arguments,
            "observation": observation
        }

        audit.log_step(
            run_id,
            1,
            explanation,
            tool_name,
            arguments,
            observation
        )

        if observation.get("status") == "PENDING_APPROVAL":
            pending_action = observation.get("pending_action", {})
            action_id = pending_action.get("id", "Not available")


            answer = (
                "This action is waiting for human approval. "
                f"Pending action ID: {action_id}."
            )


            status = "PENDING_APPROVAL"


        else:
            answer = str(observation.get("result", observation))
            status = "COMPLETED"

        safe, final_answer = check_output(answer)


        if not safe:
            status = "BLOCKED_OUTPUT"

        MEMORY.add_message(user_id, "assistant", final_answer)


        return {
            "run_id": run_id,
            "status": status,
            "answer": final_answer,
            "steps": [step],
            "short_term_memory": MEMORY.get_messages(user_id)
        }


    except Exception as error:

        audit.log_step(
            run_id,
            1,
            "Handle an error",
            "ERROR",
            {},
            str(error),
            "ERROR"
        )


        return {
            "run_id": run_id,
            "status": "ERROR",
            "answer": str(error),
            "steps": []
        }

def resolve_pending_action(action_id, decision):
    """Record a human approval or rejection decision."""


    result = approvals.decide_action(action_id, decision)


    return {
        "action": result,
        "message": (
            "The human decision has been recorded. "
            "This demo does not send real emails or update an external CRM."
        )
    }