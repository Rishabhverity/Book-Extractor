import fitz  # for pymupdf
import requests
import json

pdf_path = "book.pdf"
model = "llama3.2:1b"

def extract_pages(pdf_path, start_page=6, end_page=6):
    print("opening pdf")
    doc = fitz.open(pdf_path)
    text = ""

    for i in range(start_page - 1, min(end_page, len(doc))):
        print(f"extracting page {i+1}")
        page = doc[i]
        text += f"\n--- PAGE {i+1} ---\n"
        text += page.get_text()

    print("done extracting")
    print("characters extracted:", len(text))
    return text

def ask_llama(prompt):
    print("sending prompt")

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": {
                "num_predict": 1000
            }
        },
        timeout=180
    )

    print("received response")
    response.raise_for_status()
    return response.json()["response"]

pdf_text = extract_pages(pdf_path, start_page=6, end_page=6)
print("----- TEXT SENT TO LLAMA -----")
print(pdf_text)
print("----- END TEXT -----")

prompt = f"""
Extract ALL table of contents entries from the text below.

Rules:
- Return exactly ONE JSON object.
- Extract every line under CONTENTS that has a title and page number.
- Keep roman numerals exactly as written, for example vii, ix, x, xv.
- Do not change page numbers.
- Do not include any item that is not in the CONTENTS list.
- Do not summarize instead of extracting.
- Do not copy the example values.

Return JSON only in this structure:

{{
  "table_of_contents_found": true,
  "toc_items": [
    {{
      "title": "",
      "page_number": "",
      "level": "section"
    }}
  ],
  "important_details": [],
  "short_context_summary": ""
}}

TEXT:
{pdf_text}
"""
result = ask_llama(prompt)
print(result)