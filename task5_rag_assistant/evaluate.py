"""Basic retrieval smoke test. This is not a RAGAS faithfulness evaluation."""
import json
from pathlib import Path
from .retrieval import HybridRetriever

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = Path(__file__).with_name("golden_questions.json")

def main():
    cases = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    retriever = HybridRetriever()
    passed = 0
    try:
        for case in cases:
            results = retriever.search(case["question"], top_k=5)
            found = bool(results)
            passed += int(found)
            print(f"{'PASS' if found else 'FAIL'}: {case['question']} ({len(results)} results)")
    finally:
        retriever.close()
    print(f"Retrieval smoke-test result: {passed}/{len(cases)} questions returned results.")
    print("Note: This checks retrieval only; it does not calculate RAGAS faithfulness.")
if __name__ == "__main__":
    main()
