import logging


logger = logging.getLogger(__name__)


def download_file_as_bytes(bot, file_id: str) -> bytes:
    logger.debug(
        "[file_utils.download_file_as_bytes] Downloading Telegram file",
        extra={"file_id": file_id},
    )
    file_info = bot.get_file(file_id)
    file_bytes = bot.download_file(file_info.file_path)
    logger.debug(
        "[file_utils.download_file_as_bytes] File downloaded",
        extra={"file_id": file_id, "bytes": len(file_bytes)},
    )
    return file_bytes


def is_pdf_bytes(data: bytes) -> bool:
    result = data.startswith(b"%PDF")
    logger.debug(
        "[file_utils.is_pdf_bytes] Checked PDF signature",
        extra={"is_pdf": result, "bytes": len(data)},
    )
    return result


def detect_document_kind(file_bytes: bytes, mime_type: str | None, file_name: str | None) -> str:
    if is_pdf_bytes(file_bytes) or mime_type == "application/pdf":
        detected = "pdf"
    elif (mime_type or "").startswith("image/"):
        detected = "image"
    elif file_name and file_name.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
        detected = "image"
    else:
        detected = "unsupported"

    logger.debug(
        "[file_utils.detect_document_kind] Detected document kind",
        extra={"detected": detected, "mime_type": mime_type, "file_name": file_name},
    )
    return detected


def build_attachment_summary(source_type: str, file_name: str | None = None, mime_type: str | None = None) -> str:
    parts = [f"Тип вложения: {source_type}"]
    if file_name:
        parts.append(f"Имя файла: {file_name}")
    if mime_type:
        parts.append(f"MIME: {mime_type}")
    summary = "; ".join(parts)
    logger.debug(
        "[file_utils.build_attachment_summary] Built attachment summary",
        extra={"summary": summary},
    )
    return summary
