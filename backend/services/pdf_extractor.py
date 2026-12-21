import pymupdf

def extract_pdf_text(file_path):

    document = pymupdf.open(file_path)

    try:
        extracted_pages = []

        for page_number, page in enumerate(document):

            text = page.get_text()

            extracted_pages.append({
                "page": page_number + 1,
                "text": text
            })

        return extracted_pages

    finally:
        document.close()