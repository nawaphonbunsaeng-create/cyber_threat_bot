
import os
import pymupdf
from docx import Document


def extract_text(file_path):
    """Extract text from PDF, DOCX and TXT files."""

    if not os.path.isfile(file_path):
        raise FileNotFoundError("ไม่พบไฟล์ที่ระบุ")

    extension = os.path.splitext(file_path)[1].lower()

    # PDF
    if extension == ".pdf":
        text = []

        try:
            with pymupdf.open(file_path) as pdf:
                if pdf.is_encrypted:
                    raise ValueError("ไฟล์ PDF มีการเข้ารหัส")

                for page in pdf:
                    page_text = page.get_text("text")

                    if isinstance(page_text, str) and page_text.strip():
                        text.append(page_text)

        except ValueError:
            raise
        except Exception as e:
            raise ValueError("ไม่สามารถอ่านไฟล์ PDF ได้") from e

        return "\n".join(text)

    # DOCX
    elif extension == ".docx":
        try:
            doc = Document(file_path)
            text = []

            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text.append(paragraph.text)

            for table in doc.tables:
                for row in table.rows:
                    row_text = " ".join(
                        cell.text for cell in row.cells
                    )
                    if row_text.strip():
                        text.append(row_text)

            for section in doc.sections:
                for paragraph in section.header.paragraphs:
                    if paragraph.text.strip():
                        text.append(paragraph.text)

                for paragraph in section.footer.paragraphs:
                    if paragraph.text.strip():
                        text.append(paragraph.text)

            return "\n".join(text)

        except Exception as e:
            raise ValueError("ไม่สามารถอ่านไฟล์ DOCX ได้") from e

    # TXT
    elif extension == ".txt":
        for encoding in ["utf-8-sig", "utf-8", "cp874", "tis-620"]:
            try:
                with open(file_path, "r", encoding=encoding) as file:
                    return file.read()
            except UnicodeDecodeError:
                continue

        raise ValueError("ไม่สามารถอ่านไฟล์ TXT ได้")

    else:
        raise ValueError("รองรับเฉพาะ PDF, DOCX และ TXT")
