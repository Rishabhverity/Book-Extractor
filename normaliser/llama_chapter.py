import fitz  # PyMuPDF
import requests
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed

pdf_path = "book6.pdf"
model = "llama3.2:3b"
max_workers=3


def ask_llama(prompt, num_predict=650):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "keep_alive": "20m",
            "options": {
                "num_predict": num_predict,
                "num_ctx": 8192,
                "temperature": 0
            }
        },
        timeout=240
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


def clean_text(text):
    lines = text.splitlines()
    cleaned_lines = []

    for line in lines:
        line = line.strip()

        if not line:
            continue

        # Remove repeated headers / footers if PDF has them
        if "Foundation Level | Handbook" in line:
            continue

        # Remove page number patterns like: 12 | 45
        if re.match(r"^\d+\s*\|\s*\d+$", line):
            continue

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def get_chapters_from_embedded_toc(doc):
    toc = doc.get_toc()

    if not toc:
        return []

    print("Embedded TOC found")

    # Only use main chapters, not subheadings
    level_1_items = [item for item in toc if item[0] == 1]
    chapters = []
    for index, item in enumerate(level_1_items):
        level, title, start_page = item

        if index + 1 < len(level_1_items):
            end_page = level_1_items[index + 1][2] - 1
        else:
            end_page = len(doc)

        chapters.append({
            "title": title,
            "start_page": start_page,
            "end_page": end_page
        })

    return chapters

def extract_pages(doc, start_page, end_page):
    parts = []

    for page_number in range(start_page - 1, end_page):
        page = doc[page_number]
        page_text = page.get_text()

        parts.append(f"\n--- PAGE {page_number + 1} ---\n")
        parts.append(page_text)

    return "".join(parts)

def should_skip_chapter(title):
    title = title.lower().strip()

    exact_skip_titles = [
        "contents",
        "content",
        "table of contents",
        "version history",
        "references",
        "bibliography",
        "index",
        "glossary",
        "tool support"
    ]

    return title in exact_skip_titles

def chunk_text(text, max_chars=10000):
    chunks = []

    for i in range(0, len(text), max_chars):
        chunks.append(text[i:i + max_chars])

    return chunks


def summarize_chapter_chunk(chapter_title, chunk, chunk_number, total_chunks):
    prompt = f"""
You are summarizing one part of a chapter from a technical book.

Chapter title:
{chapter_title}

This is chunk {chunk_number} of {total_chunks} for this chapter.

Use only the provided text.
Do not invent information.
Do not summarize the table of contents.
Do not output markdown.
Output exactly one valid JSON object.

JSON format:
{{
  "chunk_summary": "<focused summary of this chapter chunk in 4-5 sentences>"
}}

Text:
{chunk}
"""

    result = ask_llama(prompt,num_predict=350)
    parsed = safe_json_parse(result)

    if parsed is None:
        print("Invalid JSON from model:")
        #print(result)
        return None

    return parsed.get("chunk_summary")


def create_final_chapter_summary(chapter_title, chunk_summaries):
    combined_text = "\n".join(chunk_summaries)

    prompt = f"""
You are creating a chapter-wise summary for a technical book.

Chapter title:
{chapter_title}

Use only the chunk summaries provided below.
Do not invent information.
Do not output markdown.
Output exactly one valid JSON object.

JSON format:
{{
  "chapter_title": "{chapter_title}",
  "chapter_summary": "<clear chapter summary in 6-8 sentences>",
  "key_points": [
    "<key point 1>",
    "<key point 2>",
    "<key point 3>",
    "<key point 4>",
    "<key point 5>"
  ]
}}

Chunk summaries:
{combined_text}
"""

    result = ask_llama(prompt,num_predict=650)
    return safe_json_parse(result)


def summarize_chapter(doc, chapter):
    title = chapter["title"]
    start_page = chapter["start_page"]
    end_page = chapter["end_page"]

    print(f"\nSummarizing chapter: {title}")
    print(f"Pages: {start_page} to {end_page}")

    chapter_text = extract_pages(doc, start_page, end_page)
    chapter_text = clean_text(chapter_text)
    direct_limit = 18000

    if len(chapter_text) <= direct_limit:
        print("Using direct chapter summary.")

        summary = summarize_chapter_direct(title, chapter_text)

        if summary is not None:
            summary["start_page"]=start_page
            summary["end+page"]=end_page
            return summary

        print("Direct summary failed. Falling back to chunks.")
    else:
        print("chapter too large, falling back on chunks")

    chunks = chunk_text(chapter_text, max_chars=18000) #changed from 10 to 18 for less chunks

    print(f"Chapter chunks: {len(chunks)}")

    chunk_summaries = [None]*len(chunks)
    futures={}

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        
      for index, chunk in enumerate(chunks, start=1):
        print(f"Summarizing chunk {index} of {len(chunks)} for chapter: {title}")

        future=executor.submit(
            summarize_chapter_chunk,
            title,
            chunk,
            index,
            len(chunks)
        )
        futures[future]=index
      for future in as_completed(futures):
        index=futures[future]
        try:
            summary=future.result()
            if summary:
                chunk_summaries[index-1]=summary
            print(f"finished chunk {index} of {len(chunks)} for chapter {title}")
        except Exception as e:
            print(f"chunk {index} failed for chapter {title} {e}")
    chunk_summaries=[summary for summary in chunk_summaries if summary]

    if not chunk_summaries:
        return {
            "chapter_title": title,
            "chapter_summary": "Could not summarize this chapter.",
            "start_page":start_page,
            "end_page":end_page,
            "key_points": []
        }

    '''final_chapter_summary = create_final_chapter_summary(title, chunk_summaries)

    if final_chapter_summary is None: 
        return {
            "chapter_title": title,
            "chapter_summary": "".join(chunk_summaries),
            "key_points": []
        }

    return final_chapter_summary'''
    
    return {
      "chapter_title": title,
      "chapter_summary": "\n\n".join(chunk_summaries),
      "start_page":start_page,
      "end_page":end_page,
      "key_points": []
}

#SUMMARISING SMALL CHAPTERS DIRECTLY AND CHUNKING BIG ONES 
def summarize_chapter_direct(chapter_title, chapter_text):
    prompt = f"""
    You are summarizing one chapter from a technical book.

    Chapter title:
    {chapter_title}

    Use only the chapter text provided.
    Do not invent information.
    Do not summarize the whole book.
    Do not output markdown.
    Output exactly one valid JSON object.

    JSON format:
    {{
    "chapter_title": "{chapter_title}",
    "chapter_summary": "<clear chapter summary in 6-8 sentences>",
    "key_points": [
        "<key point 1>",
        "<key point 2>",
        "<key point 3>",
        "<key point 4>",
        "<key point 5>"
    ]
    }}

    Chapter text:
    {chapter_text}
    """

    result = ask_llama(prompt,num_predict=650)
    return safe_json_parse(result)


def summarize_book_chapter_wise(pdf_path):
    print("Opening PDF...")

    doc = fitz.open(pdf_path)

    try:
        chapters = get_chapters_from_embedded_toc(doc)

        if not chapters:
            return {
                "success": False,
                "book": pdf_path,
                "model": model,
                "chapter_summaries": [],
                "error": "No embedded table of contents found."
            }

        print("\nChapters detected:")

        for chapter in chapters:
            print(chapter)

        all_chapter_summaries = []

        for chapter in chapters:
            if should_skip_chapter(chapter["title"]):
                print(f"Skipping {chapter['title']}")
                continue

            summary = summarize_chapter(doc, chapter)

            if summary is not None:
                all_chapter_summaries.append(summary)

        # This is a Python dictionary.
        # FastAPI will automatically convert it to JSON.
        output = {
            "success": True,
            "book": pdf_path,
            "model": model,
            "chapter_summaries": all_chapter_summaries
        }

        # Optional: also save the result as a JSON file.
        with open(
            "chapter_wise_summary.json",
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                output,
                file,
                indent=2,
                ensure_ascii=False
            )

        print("\nDone.")

        return output

    finally:
        doc.close()

if __name__ == "__main__":
    summarize_book_chapter_wise(pdf_path)