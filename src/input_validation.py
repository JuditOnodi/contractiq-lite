
from pathlib import Path
import hashlib

from docx import Document
import pymupdf


def calculate_sha1(file_path):
    """Calculate a SHA-1 fingerprint from the original file contents."""
    sha1 = hashlib.sha1()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha1.update(chunk)

    return sha1.hexdigest()


def load_contract_text(file_path):
    """
    Validate a contract file and extract its readable text.

    Supported formats:
    - Word (.docx)
    - Digitally readable PDF (.pdf)
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Contract file not found: {path}")

    if not path.is_file():
        raise ValueError("The supplied path is not a file.")

    extension = path.suffix.lower()

    if extension not in [".docx", ".pdf"]:
        raise ValueError(
            "Unsupported file format. Please provide a .docx or .pdf file."
        )

    try:
        if extension == ".docx":
            document = Document(path)

            text_parts = []

            for paragraph in document.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text.strip())

            for table in document.tables:
                for row in table.rows:
                    row_text = " | ".join(
                        cell.text.strip() for cell in row.cells
                    )
                    if row_text.strip():
                        text_parts.append(row_text)

            contract_text = "\n".join(text_parts)

        else:
            pdf = pymupdf.open(path)

            try:
                contract_text = "\n".join(
                    page.get_text() for page in pdf
                )
            finally:
                pdf.close()

    except Exception as error:
        if path.stat().st_size == 0:
            raise ValueError(
                "The contract file is empty. Please provide a readable contract."
            ) from error

        raise ValueError(
            f"Could not read the contract file: {error}"
        ) from error

    if not contract_text.strip():
        raise ValueError(
            "The contract contains no readable text. "
            "Scanned PDFs and empty documents are not supported."
        )

    return contract_text


def validate_contract(file_path):
    """Return the extracted text and SHA-1 fingerprint."""
    contract_text = load_contract_text(file_path)
    fingerprint = calculate_sha1(file_path)

    return {
        "file_name": Path(file_path).name,
        "file_type": Path(file_path).suffix.lower(),
        "contract_text": contract_text,
        "contract_fingerprint": fingerprint,
    }
