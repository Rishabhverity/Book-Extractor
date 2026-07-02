import fitz  # PyMuPDF
import json
import re
import os
from dotenv import load_dotenv
from openai import OpenAI



load_dotenv()  

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError("api key not found")

pdf_path = "book7.pdf"

model = "openai/gpt-4o-mini"


client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
    default_headers={
        "HTTP-Referer": "http://localhost",
        "X-OpenRouter-Title": "PDF Chapter Summarizer",
    },
)

def ask_llama(prompt, num_predict=650):
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0,
        max_tokens=num_predict,
    )

    return completion.choices[0].message.content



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

        # Remove repeated headers / footers if your PDF has them
        if "Foundation Level | Handbook" in line:
            continue

        # Remove page number patterns like: 12 | 45
        if re.match(r"^\d+\s*\|\s*\d+$", line):
            continue

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)



# TOC / CHAPTER DETECTION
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


bad_chapters = [
    "cover",
    "about the author",
    "title page",
    "copyright page",
    "copyrights page",
    "contents",
    "content",
    "contents at a glance",
    "table of contents",
    "preface",
    "version history",
    "references",
    "bibliography",
    "index",
    "glossary",
    "appendix"
]


def should_skip_chapter(title):
    title = title.lower().strip()

    for bad_title in bad_chapters:
        if title == bad_title or title.startswith(bad_title):
            return True

    return False

# CHUNKING
def chunk_text(text, max_chars=50000):
    
    chunks = []

    for i in range(0, len(text), max_chars):
        chunks.append(text[i:i + max_chars])

    return chunks

#summarizes one piece of big chaoter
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

Write this as part of the final chapter summary.
Make it clear, concise, and non-repetitive.
Use 3-4 focused sentences.

Text:
{chunk}
"""

    result = ask_llama(prompt, num_predict=300)
    return result.strip()


#combines hcunk summaries into 1 chap summary
'''def create_final_chapter_summary(chapter_title, chunk_summaries):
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

    result = ask_llama(prompt, num_predict=650)
    return safe_json_parse(result)'''

#summarizes small chapters directly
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

    result = ask_llama(prompt, num_predict=450)
    return safe_json_parse(result)

#handles 1 chapyer
def summarize_chapter(doc, chapter):
    title = chapter["title"]
    start_page = chapter["start_page"]
    end_page = chapter["end_page"]

    print(f"\nSummarizing chapter: {title}")
    print(f"Pages: {start_page} to {end_page}")

    chapter_text = extract_pages(doc, start_page, end_page)
    chapter_text = clean_text(chapter_text)

    direct_limit = 50000

    if len(chapter_text) <= direct_limit:
        print("Using direct chapter summary.")

        summary = summarize_chapter_direct(title, chapter_text)

        if summary is not None:
            return summary

        print("Direct summary failed. Falling back to chunks.")
    else:
        print("Chapter too large, falling back on chunks.")

    chunks = chunk_text(chapter_text, max_chars=50000)

    print(f"Chapter chunks: {len(chunks)}")

    chunk_summaries = []

    for index, chunk in enumerate(chunks, start=1):
        print(f"Summarizing chunk {index} of {len(chunks)} for chapter: {title}")

        summary = summarize_chapter_chunk(
            chapter_title=title,
            chunk=chunk,
            chunk_number=index,
            total_chunks=len(chunks)
        )

        if summary:
            chunk_summaries.append(summary)

    if not chunk_summaries:
        return {
                "chapter_title": title,
                "chapter_summary": "Could not summarize this chapter.",
                "key_points": []
            }

    return {
            "chapter_title": title,
            "chapter_summary": " ".join(chunk_summaries),
            "key_points": []
        }

#handles whole book
def summarize_book_chapter_wise(pdf_path):
    print("Opening PDF...")

    doc = fitz.open(pdf_path)

    chapters = get_chapters_from_embedded_toc(doc)

    if not chapters:
        print("No embedded TOC found.")
        print("For chapter-wise summaries, embedded TOC is the safest method.")
        return None

    print("\nChapters detected:")

    for chapter in chapters:
        print(chapter)

    all_chapter_summaries = []

    output = {
        "book": pdf_path,
        "model": model,
        "chapter_summaries": all_chapter_summaries
    }

    for chapter in chapters:
        if should_skip_chapter(chapter["title"]):
            print(f"Skipping {chapter['title']}")
            continue

        summary = summarize_chapter(doc, chapter)
        all_chapter_summaries.append(summary)

        # Save after every chapter so progress is not lost
        with open("chapter_wise_summary.json", "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)

    print("\nDone.")
    print("Saved to chapter_wise_summary.json")

    return output

if __name__ == "__main__":
    summarize_book_chapter_wise(pdf_path)