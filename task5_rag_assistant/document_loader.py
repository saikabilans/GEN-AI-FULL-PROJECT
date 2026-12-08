"""Load supported documents from the project documents/ and data/raw/ folders."""
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parents[1]
SEARCH_FOLDERS = [ROOT / "documents", ROOT / "data" / "raw"]

def _read_text_file(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".json":
        return json.dumps(json.loads(path.read_text(encoding="utf-8")), ensure_ascii=False, indent=2)
    if suffix == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            return "\n".join(", ".join(row) for row in csv.reader(f))
    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        pages = []
        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            pages.append(f"[Page {page_number}]\n{text}")
        return "\n\n".join(pages)
    if suffix == ".docx":
        from docx import Document
        doc = Document(str(path))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    if suffix in {".xlsx", ".xls"}:
        from openpyxl import load_workbook
        workbook = load_workbook(path, read_only=True, data_only=True)
        output = []
        for sheet in workbook.worksheets:
            output.append(f"[Sheet: {sheet.title}]")
            for row in sheet.iter_rows(values_only=True):
                values = [str(v) for v in row if v is not None]
                if values:
                    output.append(" | ".join(values))
        return "\n".join(output)
    return ""

def load_all_documents():
    documents = []
    for folder in SEARCH_FOLDERS:
        if not folder.exists():
            continue
        for path in folder.rglob("*"):
            if not path.is_file() or path.name.startswith("~$"):
                continue
            try:
                content = _read_text_file(path)
                if content.strip():
                    documents.append({
                        "text": content,
                        "metadata": {
                            "source": path.name,
                            "source_path": str(path.relative_to(ROOT)),
                            "file_type": path.suffix.lower().lstrip("."),
                            "page": None,
                            "section": None
                        }
                    })
            except Exception as exc:
                print(f"Skipped {path.name}: {exc}")
    print(f"Loaded {len(documents)} documents.")
    return documents
