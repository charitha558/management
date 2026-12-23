"""Document Intelligence routes: PDF upload, text extraction, chunking, search & Q&A."""

import shutil
import uuid
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from ai_engine.document_analysis.processor import (
    deserialize_chunks,
    extract_key_details,
    extract_text_from_file,
    serialize_chunks_for_storage,
    split_into_chunks,
    summarize_or_query_document,
)
from app.config import DOCUMENTS_DIR, settings
from app.database import get_db
from app.models.entities import UploadedDocument, User
from app.schemas.schemas import DocumentAnalyzeRequest
from app.utils.security import get_optional_user

router = APIRouter(prefix="/documents", tags=["Document Intelligence"])

ALLOWED_DOC_EXTENSIONS = {".pdf", ".txt", ".md", ".csv"}


@router.get("")
def list_documents(db: Session = Depends(get_db)):
    docs = db.query(UploadedDocument).order_by(UploadedDocument.uploaded_at.desc()).all()
    return [
        {
            "id": d.id,
            "project_id": d.project_id,
            "original_filename": d.original_filename,
            "file_size_bytes": d.file_size_bytes,
            "page_count": d.page_count,
            "chunk_count": d.chunk_count,
            "summary": d.summary,
            "key_details": d.key_details_json or {},
            "analysis_mode": d.analysis_mode,
            "uploaded_at": d.uploaded_at.isoformat(),
        }
        for d in docs
    ]


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    project_id: Optional[int] = Form(default=None),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    ext = Path(file.filename or "document.pdf").suffix.lower()
    if ext not in ALLOWED_DOC_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext}'. Allowed: PDF, TXT, MD, CSV.",
        )

    stored_name = f"{uuid.uuid4().hex}{ext}"
    dest = DOCUMENTS_DIR / stored_name
    with dest.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    file_size = dest.stat().st_size
    extracted = extract_text_from_file(str(dest))
    full_text = extracted.get("text", "")
    chunks = split_into_chunks(full_text)
    key_details = extract_key_details(full_text)
    summary_res = summarize_or_query_document(
        chunks=chunks,
        question="",
        api_key=settings.GEMINI_API_KEY,
        gemini_model=settings.GEMINI_MODEL,
    )

    doc = UploadedDocument(
        project_id=project_id,
        uploaded_by=current_user.id if current_user else None,
        original_filename=file.filename or stored_name,
        stored_filename=stored_name,
        file_path=str(dest),
        file_size_bytes=file_size,
        page_count=extracted.get("page_count", 0),
        extracted_text=full_text[:40000],
        chunk_count=len(chunks),
        summary=summary_res["answer"],
        key_details_json=key_details,
        embeddings_json=serialize_chunks_for_storage(chunks),
        analysis_mode=summary_res["analysis_mode"],
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    return {
        "id": doc.id,
        "original_filename": doc.original_filename,
        "file_size_bytes": doc.file_size_bytes,
        "page_count": doc.page_count,
        "chunk_count": doc.chunk_count,
        "summary": doc.summary,
        "key_details": key_details,
        "analysis_mode": doc.analysis_mode,
        "ai_powered": summary_res["ai_powered"],
        "uploaded_at": doc.uploaded_at.isoformat(),
        "extraction_engine": extracted.get("engine"),
        "extraction_error": extracted.get("error"),
    }


@router.post("/analyze")
def analyze_document(payload: DocumentAnalyzeRequest, db: Session = Depends(get_db)):
    doc = db.query(UploadedDocument).filter(UploadedDocument.id == payload.document_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    chunks = deserialize_chunks(doc.embeddings_json)
    if not chunks and doc.extracted_text:
        chunks = split_into_chunks(doc.extracted_text)

    res = summarize_or_query_document(
        chunks=chunks,
        question=payload.question or "",
        api_key=settings.GEMINI_API_KEY,
        gemini_model=settings.GEMINI_MODEL,
    )

    if not (payload.question or "").strip():
        doc.summary = res["answer"]
        doc.analysis_mode = res["analysis_mode"]
        db.commit()

    return {
        "document_id": doc.id,
        "filename": doc.original_filename,
        "question": payload.question or "Summary",
        **res,
    }


@router.delete("/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(UploadedDocument).filter(UploadedDocument.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    path = Path(doc.file_path)
    if path.exists():
        path.unlink(missing_ok=True)
    db.delete(doc)
    db.commit()
    return {"message": "Document deleted.", "id": document_id}
