import fitz


ROMAN_PAGES = [
    "i", "ii", "iii", "iv", "v",
    "vi", "vii", "viii", "ix", "x",
    "xi", "xii", "xiii", "xiv", "xv",
    "xvi", "xvii", "xviii", "xix", "xx"
]


def extract_embedded_toc(doc):
    toc = doc.get_toc()

    if not toc:
        return None

    toc_items = []

    for item in toc:
        level, title, page_num = item

        toc_items.append({
            "title": title,
            "page_number": str(page_num),
            "level": level
        })

    return toc_items


def extract_visible_contents_page(doc, max_pages=10):
    for i in range(min(max_pages, len(doc))):
        page = doc[i]
        text = page.get_text()

        if "CONTENTS" not in text.upper():
            continue

        lines = text.splitlines()
        toc_items = []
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
            is_page = last_word.isdigit() or last_word.lower() in ROMAN_PAGES

            if is_page and len(parts) > 1:
                title = " ".join(parts[:-1])

                if pending_title:
                    title = pending_title + " " + title
                    pending_title = ""

                toc_items.append({
                    "title": title,
                    "page_number": last_word,
                    "level": "section"
                })

            elif is_page and pending_title:
                toc_items.append({
                    "title": pending_title,
                    "page_number": last_word,
                    "level": "section"
                })

                pending_title = ""

            else:
                pending_title = line

        if toc_items:
            return toc_items

    return None


def extract_toc_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)

    embedded_toc = extract_embedded_toc(doc)

    if embedded_toc:
        return {
            "table_of_contents_found": True,
            "method": "embedded_toc",
            "toc_items": embedded_toc
        }

    visible_toc = extract_visible_contents_page(doc)

    if visible_toc:
        return {
            "table_of_contents_found": True,
            "method": "visible_contents_page",
            "toc_items": visible_toc
        }

    return {
        "table_of_contents_found": False,
        "method": "not_found",
        "toc_items": []
    }