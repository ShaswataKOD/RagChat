import asyncio

from beanie import PydanticObjectId

from src.model.document import UploadedDocument, DocumentStatus
from src.rag.pipeline import ingest_document


async def process_document(
    ctx,
    file_path: str,
    user_id: str,
    document_id: str,
):
    document = await UploadedDocument.get(
        PydanticObjectId(document_id)
    )

    if document is None:
        raise ValueError("Document not found")

    try:
        document.status = DocumentStatus.PROCESSING
        await document.save()

        await asyncio.to_thread(
            ingest_document,
            file_path,
            user_id,
            document_id,
        )

        document.status = DocumentStatus.COMPLETED
        await document.save()

        return {
            "document_id": document_id,
            "status": "completed",
        }

    except Exception:
        document.status = DocumentStatus.FAILED
        await document.save()
        raise