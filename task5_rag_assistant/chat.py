"""Grounded Gemini answer generation with citations and safe fallback."""
import os
from dotenv import load_dotenv
load_dotenv()

NO_ANSWER = "I don't have information on that in the available FreshMart documents."

def build_prompt(question, retrieved):
    evidence = []
    for item in retrieved:
        meta = item.get("metadata", {})
        source = meta.get("source", "unknown")
        page = meta.get("page")
        page_text = f", Page {page}" if page else ""
        evidence.append(f"[Source: {source}{page_text}]\n{item['text']}")
    return (
        "You are the FreshMart internal knowledge assistant. Answer only from the evidence below. "
        "Do not invent facts. If the evidence does not answer the question, reply exactly: "
        f"{NO_ANSWER} Add inline citations in the format [Source: filename, Page X] when page is known; "
        "otherwise use [Source: filename].\n\n"
        f"EVIDENCE:\n{chr(10).join(evidence)}\n\nQUESTION: {question}\nANSWER:"
    )

def answer_question(question, retrieved):
    if not retrieved:
        return NO_ANSWER
    prompt = build_prompt(question, retrieved)
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "Relevant retrieved evidence:\n\n" + "\n\n".join(
            f"[Source: {x.get('metadata', {}).get('source', 'unknown')}]\n{x['text']}"
            for x in retrieved
        )
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        model = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
        response = client.models.generate_content(model=model, contents=prompt)
        return response.text or NO_ANSWER
    except Exception as exc:
        return f"Gemini answer generation failed. Retrieved evidence is available. Error: {exc}"

def stream_answer(question, retrieved):
    # Stream Gemini output when configured; otherwise stream retrieved evidence.
    api_key = os.getenv("GEMINI_API_KEY")
    if not retrieved:
        yield NO_ANSWER
        return
    prompt = build_prompt(question, retrieved)
    if not api_key:
        text = "Relevant retrieved evidence:\n\n" + "\n\n".join(
            f"[Source: {x.get('metadata', {}).get('source', 'unknown')}]\n{x['text']}"
            for x in retrieved
        )
        for word in text.split(" "):
            yield word + " "
        return
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        model = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
        for part in client.models.generate_content_stream(model=model, contents=prompt):
            if part.text:
                yield part.text
    except Exception as exc:
        yield f"Gemini streaming failed: {exc}"
