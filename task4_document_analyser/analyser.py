import json
import os
import sys
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
from docx import Document

from .prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

PROJECT_FOLDER = Path(__file__).resolve().parents[1]
OUTPUT_FOLDER = PROJECT_FOLDER / "data" / "processed"
DOCUMENT_FOLDERS = [
    PROJECT_FOLDER / "documents",
    PROJECT_FOLDER / "data" / "raw",
]

# Keep the request reasonably small for the API.
MAX_TEXT_LENGTH = 30000


def get_gemini_settings():
    """Read the Gemini API key and model name from the .env file."""
    load_dotenv(PROJECT_FOLDER / ".env")

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. Add it to the .env file in your project folder."
        )

    return api_key, model_name


def find_document(document_name):
    """Find the requested file inside documents/ or data/raw/."""
    safe_file_name = Path(document_name).name

    for folder in DOCUMENT_FOLDERS:
        if folder.exists():
            for file_path in folder.rglob(safe_file_name):
                if file_path.is_file():
                    return file_path

    raise FileNotFoundError(
        f"Could not find {safe_file_name}. Check documents/ and data/raw/."
    )


def read_document(file_path):
    """Read text from common business document formats."""
    extension = file_path.suffix.lower()

    if extension == ".pdf":
        pdf = PdfReader(str(file_path))
        page_text = []

        for page_number, page in enumerate(pdf.pages, start=1):
            page_text.append(
                f"Page {page_number}:\n{page.extract_text() or ''}"
            )

        document_text = "\n\n".join(page_text)

    elif extension in [".txt", ".md"]:
        document_text = file_path.read_text(
            encoding="utf-8", errors="replace"
        )

    elif extension == ".json":
        data = json.loads(file_path.read_text(encoding="utf-8"))
        document_text = json.dumps(data, ensure_ascii=False, indent=2)

    elif extension == ".csv":
        table = pd.read_csv(file_path)
        document_text = table.to_string(index=False)

    elif extension in [".xlsx", ".xls"]:
        excel_file = pd.ExcelFile(file_path)
        sheet_text = []

        for sheet_name in excel_file.sheet_names:
            table = pd.read_excel(file_path, sheet_name=sheet_name)
            sheet_text.append(
                f"Sheet: {sheet_name}\n{table.to_string(index=False)}"
            )

        document_text = "\n\n".join(sheet_text)

    elif extension == ".docx":
        word_file = Document(str(file_path))
        paragraphs = [
            paragraph.text
            for paragraph in word_file.paragraphs
            if paragraph.text.strip()
        ]

        for table in word_file.tables:
            for row in table.rows:
                paragraphs.append(
                    " | ".join(cell.text for cell in row.cells)
                )

        document_text = "\n".join(paragraphs)

    else:
        raise ValueError(
            "Unsupported file. Use PDF, TXT, MD, CSV, JSON, XLSX, XLS or DOCX."
        )

    if not document_text.strip():
        raise ValueError("The selected document does not contain readable text.")

    return document_text[:MAX_TEXT_LENGTH]


def ask_gemini_to_analyse(document_name, document_text, api_key, model_name):
    """Send the document to Gemini and ask for a structured JSON analysis."""
    gemini_client = genai.Client(api_key=api_key)

    prompt = USER_PROMPT_TEMPLATE.format(
        document_name=document_name,
        document_content=document_text,
    )

    response = gemini_client.models.generate_content(
        model=model_name,
        contents=SYSTEM_PROMPT + "\n\n" + prompt,
        config={
            "response_mime_type": "application/json",
            "temperature": 0.2,
        },
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    analysis = json.loads(response.text)

    if not isinstance(analysis, dict):
        raise ValueError("Gemini did not return a JSON object.")

    return analysis


def save_analysis(document_path, analysis):
    """Save the analysis result as a JSON file."""
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_FOLDER / f"{document_path.stem}_analysis.json"

    result = {
        "source_file": document_path.name,
        "analysis": analysis,
    }

    output_file.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return output_file


def main():
    """Run the document analysis from start to finish."""
    print("\n=== FreshMart Document Analyser ===")

    document_name = input(
        "Enter the document filename (example: company_details.json): "
    ).strip()

    if not document_name:
        print("Please enter a document filename.")
        return

    try:
        api_key, model_name = get_gemini_settings()

        document_path = find_document(document_name)
        print(f"\nFound document: {document_path.name}")

        document_text = read_document(document_path)
        print("Document read successfully.")

        print(f"Sending document to Gemini ({model_name})...")
        analysis = ask_gemini_to_analyse(
            document_path.name,
            document_text,
            api_key,
            model_name,
        )

        output_file = save_analysis(document_path, analysis)

        print("\nDocument analysis completed successfully.")
        print(f"JSON report saved to: {output_file}")
        print("\nAnalysis preview:")
        print(json.dumps(analysis, ensure_ascii=False, indent=2)[:4000])

    except Exception as error:
        print(f"\nCould not complete Task 4: {error}")
        print(
            "Check your Gemini API key, model name, internet connection, "
            "document filename and API quota."
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
