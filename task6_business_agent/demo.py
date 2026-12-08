from .agent import run_agent

if __name__ == "__main__":
    examples = [
        "Show November sales for FreshMart.",
        "Find the FreshMart refund policy.",
        "Prepare an email to a customer about the sales report."
    ]

    for request in examples:
        print("\nREQUEST:", request)
        result = run_agent(request)
        print("STATUS:", result["status"])
        print("ANSWER:", result["answer"])
        for step in result.get("steps", []):
            print("THOUGHT:", step["thought"])
            print("ACTION:", step["action"])
            print("OBSERVATION:", step["observation"])
