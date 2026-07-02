import fitz
import re

pdf_path = "book2.pdf"


def extract_embedded_toc(doc):
    toc = doc.get_toc()  #checks embedded toc in pdf

    if not toc:
        return False

    print("embedded toc found:\n")

    for item in toc:
        level, title, page_num = item
        indentation = "  " * (level - 1)
        print(f"{indentation}{title} (Page {page_num})")

    return True


def extract_contents_page(doc, max_pages=10):
    for i in range(min(max_pages, len(doc))):
        page = doc[i]
        text = page.get_text()

        if "CONTENTS" in text.upper():
            print(f"contents page found on pdf page {i + 1}:\n")

            lines = text.splitlines()
            pending_title=""

            roman_pages = ["i", "ii", "iii", "iv", "v","vi", "vii", "viii", "ix", "x","xi", "xii", "xiii", "xiv", "xv"]

            pending_title = ""

            for line in lines:
                line = line.strip()
                if not line:
                    continue
                if line.upper() == "CONTENTS":
                    continue

                parts = line.split()
                if not parts:
                    continue

                last_word = parts[-1]
                is_page = last_word.isdigit() or last_word.lower() in roman_pages

                if is_page and len(parts) > 1:
                    title = " ".join(parts[:-1])

                    if pending_title:
                        title = pending_title + " " + title
                        pending_title = ""

                    print(f"{title} (Page {last_word})")

                elif is_page and pending_title:
                    print(f"{pending_title} (Page {last_word})")
                    pending_title = ""

                else:
                    pending_title = line

            return True

    print("no visible contents page found.")
    return False


def extract_toc(pdf_path):
    doc = fitz.open(pdf_path)

    embedded_found = extract_embedded_toc(doc)

    if not embedded_found:
        print("no embedded toc found. Searching visible contents pages \n")
        return extract_contents_page(doc)
    return True

extract_toc(pdf_path)
