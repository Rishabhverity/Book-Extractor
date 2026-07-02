import fitz  # PyMuPDF
import requests
import json
import re


pdf_path = "book6.pdf"
model = "llama3.2:1b"


def ask_llama(prompt):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": {
                "num_predict": 3000, #length of output 
                "num_ctx": 8192 #tokens used 
            }
        },
        timeout=180
    )

    response.raise_for_status()
    return response.json()["response"]


def safe_json_parse(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")

        if start != -1 and end != -1:
            try:
                return json.loads(text[start:end + 1])
            except json.JSONDecodeError:
                return None

    return None


def extract_whole_book_text(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""

    for page_number in range(len(doc)):
        page = doc[page_number]
        page_text = page.get_text()

        text += f"\n--- PAGE {page_number + 1} ---\n"
        text += page_text

    return text


def clean_text(text):
    lines = text.splitlines()
    cleaned_lines = []

    for line in lines:
        line = line.strip()

        if not line:
            continue

        #remove repeated header/footer text if your book has it
        if "Foundation Level | Handbook" in line:
            continue

        #remove page number patterns like: 12 | 45
        if re.match(r"^\d+\s*\|\s*\d+$", line):
            continue

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def chunk_text(text, max_chars=12000):
    chunks = []

    for i in range(0, len(text), max_chars):
        chunks.append(text[i:i + max_chars])

    return chunks


def summarize_chunk(chunk, chunk_number, total_chunks):
    prompt = f"""
You are summarizing part of a technical book.

This is chunk {chunk_number} of {total_chunks}.

Use only the provided text.
Do not invent information.
Do not summarize the table of contents.
Do not output markdown.
Output exactly one valid JSON object.

Return a detailed but focused summary of the important ideas, explanations, definitions, and examples in this chunk.

JSON format:
{{
  "chunk_summary": "<detailed summary in 15-20 sentences. Do not make it shorter than 15 sentences.>"
}}

Text:
{chunk}
"""

    result = ask_llama(prompt)
    parsed = safe_json_parse(result)

    if parsed is None:
        print("Invalid JSON from model.")
        print(result)
        return None

    return parsed["chunk_summary"]


def create_final_book_summary(chunk_summaries):
    combined_text = "\n".join(chunk_summaries)

    prompt = f"""
    You are creating a detailed summary of an entire technical book.

    Use only the chunk summaries provided below.
    Do not invent information.
    Do not output markdown.
    Output exactly one valid JSON object.

    Important:
    - Do NOT make the summary short.
    - The final summary must be detailed.
    - Each section must contain multiple complete sentences.
    - Avoid repeating the same idea.
    - Include definitions, methods, practices, examples, and important explanations where available.

    JSON format:
    {{
    "book_summary": {{
        "overview": "<5-7 sentences>",
        "core_concepts": "<8-10 sentences>",
        "methods_and_practices": "<8-10 sentences>",
        "important_details": "<8-10 sentences>",
        "conclusion": "<5-7 sentences>"
    }},
    "main_ideas": [
        "<main idea 1 with detailed explanation>",
        "<main idea 2 with detailed explanation>",
        "<main idea 3 with detailed explanation>",
        "<main idea 4 with detailed explanation>",
        "<main idea 5 with detailed explanation>",
        "<main idea 6 with detailed explanation>",
        "<main idea 7 with detailed explanation>"
    ]
    }}

    Chunk summaries:
    {combined_text}
    """

    result = ask_llama(prompt)
    return safe_json_parse(result)


def summarize_whole_book():
    print("Extracting text from PDF...")

    text = extract_whole_book_text(pdf_path)
    text = clean_text(text)

    print("Total characters extracted:", len(text))

    chunks = chunk_text(text, max_chars=12000)

    print("Total chunks:", len(chunks))

    chunk_summaries = []

    for index, chunk in enumerate(chunks, start=1):
        print(f"Summarizing chunk {index} of {len(chunks)}...")

        summary = summarize_chunk(
            chunk=chunk,
            chunk_number=index,
            total_chunks=len(chunks)
        )

        if summary:
            chunk_summaries.append(summary)

    print("Creating final detailed book summary...")

    final_summary = create_final_book_summary(chunk_summaries)

    if final_summary is None:
        print("Could not create final summary.")
        return

    with open("detailed_book_summary.json", "w", encoding="utf-8") as f:
        json.dump(final_summary, f, indent=2, ensure_ascii=False)

    print("\nDone.")
    print("Saved to detailed_book_summary.json")
    print(json.dumps(final_summary, indent=2, ensure_ascii=False))


summarize_whole_book()