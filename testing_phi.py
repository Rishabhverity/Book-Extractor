import fitz  # PyMuPDF
import requests
import json
import re


pdf_path = "book6.pdf"
model = "phi3.5:3.8b"


BAD_PLACEHOLDERS = [
    "<clear technical summary",
    "<5-8 sentence summary",
    "<important term",
    "<key point",
    "important term 1",
    "key point 1",
    "summary in 5-8 sentences",
    "write a real",
    "placeholder"
]


def ask_phi(prompt):
    print("sending prompt")

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": {
                "num_predict": 2500,
                "num_ctx": 8192
            }
        },
        timeout=180
    )

    print("received response")
    response.raise_for_status()
    return response.json()["response"]


def safe_json_parse(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)

    if not match:
        raise ValueError("No JSON object found in model response.")

    json_text = match.group(0)

    try:
        return json.loads(json_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Could not parse extracted JSON: {e}")


def contains_placeholder(value):
    if isinstance(value, str):
        lower_value = value.lower()
        return any(bad in lower_value for bad in BAD_PLACEHOLDERS)

    if isinstance(value, list):
        return any(contains_placeholder(item) for item in value)

    if isinstance(value, dict):
        return any(contains_placeholder(v) for v in value.values())

    return False


def validate_summary_object(obj):

    required_fields = [
        "title",
        "start_page",
        "end_page",
        "summary",
        "key_terms",
        "key_points"
    ]

    for field in required_fields:
        if field not in obj:
            return False, f"Missing field: {field}"

    if not isinstance(obj["summary"], str) or len(obj["summary"].strip()) < 80:
        return False, "Summary is too short or invalid."

    if not isinstance(obj["key_terms"], list):
        return False, "key_terms must be a list."

    if not isinstance(obj["key_points"], list):
        return False, "key_points must be a list."

    if contains_placeholder(obj):
        return False, "Output contains placeholder text."

    return True, "Valid output."


def get_chapters_from_embedded_toc(doc):
    toc = doc.get_toc()

    if not toc:
        return []

    print("Embedded TOC found")

    chapters = []
    level_1_items = [item for item in toc if item[0] == 1]

    for index, item in enumerate(level_1_items):
        level, title, start_page = item

        if index + 1 < len(level_1_items):
            end_page = level_1_items[index + 1][2] - 1
        else:
            end_page = len(doc)

        chapters.append({
            "title": title.strip(),
            "start_page": start_page,
            "end_page": end_page
        })

    return chapters


def extract_pages_from_doc(doc, start_page, end_page):
    print(f"extracting pages {start_page} to {end_page}")

    text = ""

    for i in range(start_page - 1, min(end_page, len(doc))):
        page = doc[i]
        page_text = page.get_text()

        text += f"\n--- PAGE {i + 1} ---\n"
        text += page_text

    text = text.strip()

    print("characters extracted:", len(text))
    return text


def trim_text_for_context(text, max_chars=22000):
    if len(text) <= max_chars:
        return text

    print("Chapter text too long. Trimming for context window.")

    first_part = text[:15000]
    last_part = text[-7000:]

    return first_part + "\n\n[... middle content removed because chapter is long ...]\n\n" + last_part


def build_prompt(chapter_title, start_page, end_page, chapter_text, retry=False):
    strict_retry_text = ""

    if retry:
        strict_retry_text = """
IMPORTANT RETRY INSTRUCTION:
Your previous answer was invalid.
Do not use placeholder text.
Do not use angle brackets like <key point>.
Do not copy the JSON instructions.
You must fill every field with real content from the provided text.
"""

    return f"""
You are a technical book summarization assistant.

Your task is to summarize ONE technical chapter or section using only the provided text.

{strict_retry_text}

Return only one valid JSON object.
Do not include markdown.
Do not include explanations outside JSON.
Do not include placeholder values.
Do not use angle brackets.
Do not invent information.
Do not summarize the whole book.
Summarize only the provided chapter text.

Chapter title:
{chapter_title}

Page range:
Start page: {start_page}
End page: {end_page}

Required JSON structure:
{{
  "title": "actual chapter title",
  "start_page": actual_start_page_number,
  "end_page": actual_end_page_number,
  "summary": "A real 5 to 8 sentence technical summary based only on the provided text.",
  "key_terms": ["real technical term 1", "real technical term 2", "real technical term 3"],
  "key_points": ["real key point 1", "real key point 2", "real key point 3", "real key point 4", "real key point 5"]
}}

Rules:
1. The summary must be 5 to 8 complete sentences.
2. key_terms must contain real technical terms from the text.
3. key_points must contain real learning points from the text.
4. If the text is incomplete, mention that the summary is based only on the provided pages.
5. If there are fewer than 3 useful key terms, return only the useful ones.
6. If there are fewer than 5 useful key points, return only the useful ones.
7. Never write strings like "<important term 1>" or "<key point 1>".
8. Never leave template text in the output.

Text to summarize:
{chapter_text}
"""


def summarize_single_chapter(title, start_page, end_page, chapter_text):
    chapter_text = trim_text_for_context(chapter_text)

    prompt = build_prompt(
        title,
        start_page,
        end_page,
        chapter_text,
        retry=False
    )

    result = ask_phi(prompt)

    try:
        parsed = safe_json_parse(result)
        is_valid, message = validate_summary_object(parsed)

        if is_valid:
            return parsed

        print("Bad output detected:", message)
        print("Retrying with stricter prompt...")

    except Exception as e:
        print("Could not parse first response:", e)
        print("Retrying with stricter prompt...")

    retry_prompt = build_prompt(
        title,
        start_page,
        end_page,
        chapter_text,
        retry=True
    )

    retry_result = ask_phi(retry_prompt)

    try:
        parsed_retry = safe_json_parse(retry_result)
        is_valid, message = validate_summary_object(parsed_retry)

        if is_valid:
            return parsed_retry

        print("Retry output still invalid:", message)
        print("Saving fallback summary.")

    except Exception as e:
        print("Could not parse retry response:", e)
        print("Saving fallback summary.")

    fallback = {
        "title": title,
        "start_page": start_page,
        "end_page": end_page,
        "summary": "The model could not generate a reliable summary for this chapter. The extracted text may be too short, incomplete, badly formatted, or too difficult for the local model to process safely.",
        "key_terms": [],
        "key_points": []
    }

    return fallback


def summarize_all_chapters():
    doc = fitz.open(pdf_path)

    chapters = get_chapters_from_embedded_toc(doc)

    if not chapters:
        print("No embedded TOC found.")
        print("Next step: add visible Contents page extraction.")
        return

    print("\nChapters detected:")
    for chapter in chapters:
        print(chapter)

    all_summaries = []

    for chapter in chapters:
        title = chapter["title"]
        start_page = chapter["start_page"]
        end_page = chapter["end_page"]

        print("\n" + "=" * 60)
        print(f"Summarizing: {title}")
        print(f"Pages: {start_page} to {end_page}")

        chapter_text = extract_pages_from_doc(doc, start_page, end_page)

        if len(chapter_text.strip()) < 100:
            print("Skipping chapter because extracted text is too short.")

            all_summaries.append({
                "title": title,
                "start_page": start_page,
                "end_page": end_page,
                "summary": "This chapter could not be summarized because very little text was extracted from the PDF pages.",
                "key_terms": [],
                "key_points": []
            })

            continue

        summary = summarize_single_chapter(
            title,
            start_page,
            end_page,
            chapter_text
        )

        all_summaries.append(summary)

        print("\nSummary created:")
        print(json.dumps(summary, indent=2, ensure_ascii=False))

    output_file = "chapter_summaries_phi.json"

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_summaries, f, indent=2, ensure_ascii=False)

    print("\nDone.")
    print(f"Saved all summaries to {output_file}")


summarize_all_chapters()