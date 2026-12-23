"""
Document Intelligence Engine:
1. Extract text from PDFs using PyMuPDF (fitz) or plain text files.
2. Split text into overlapping chunks via LangChain RecursiveCharacterTextSplitter
   (with a clean built-in chunker fallback).
3. Build searchable vector embeddings using Scikit-learn TF-IDF + Cosine Similarity
   so semantic/keyword retrieval works completely offline without external APIs.
4. Extract structured project hints (budgets, dates, percentages, contact details).
5. Summarize or answer Q&A using Google Gemini API when GEMINI_API_KEY is configured,
   or honestly return extractive chunk-based results in Demo mode.
"""

import json
import re
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False

try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    LANGCHAIN_SPLITTER_AVAILABLE = True
except ImportError:
    LANGCHAIN_SPLITTER_AVAILABLE = False

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


def extract_text_from_file(file_path: str) -> Dict[str, Any]:
    """Extract full text and page count from a PDF or text document."""
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext == ".pdf":
        if not PYMUPDF_AVAILABLE:
            return {
                "text": "",
                "page_count": 0,
                "engine": "PyMuPDF unavailable",
                "error": "PyMuPDF (fitz) is not installed in the backend environment.",
            }
        doc = fitz.open(str(path))
        pages = []
        for page_num, page in enumerate(doc, start=1):
            content = page.get_text("text").strip()
            if content:
                pages.append(f"[Page {page_num}]\n{content}")
        page_count = len(doc)
        doc.close()
        return {"text": "\n\n".join(pages), "page_count": page_count, "engine": "PyMuPDF"}

    # Plain text / CSV / MD fallback
    raw = path.read_text(encoding="utf-8", errors="ignore").strip()
    return {"text": raw, "page_count": 1, "engine": "Text Reader"}


def split_into_chunks(text: str, chunk_size: int = 750, chunk_overlap: int = 120) -> List[str]:
    """Split document text into overlapping chunks for retrieval."""
    clean = text.strip()
    if not clean:
        return []
    if LANGCHAIN_SPLITTER_AVAILABLE:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        return [c.strip() for c in splitter.split_text(clean) if c.strip()]

    # Built-in fallback splitter
    chunks: List[str] = []
    start = 0
    while start < len(clean):
        end = start + chunk_size
        chunk = clean[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += max(chunk_size - chunk_overlap, 100)
    return chunks


def extract_key_details(text: str) -> Dict[str, Any]:
    """Extract notable factual patterns from construction documents via regex."""
    inr_amounts = re.findall(r"(?:₹|Rs\.?|INR)\s?[\d,]+(?:\.\d{1,2})?(?:\s?(?:Cr|Crore|Lakh|Lakhs|L|K))?", text, re.IGNORECASE)
    percentages = re.findall(r"\b\d{1,3}(?:\.\d{1,2})?%", text)
    dates = re.findall(r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})\b", text)
    emails = re.findall(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)

    keywords_found = []
    domain_terms = [
        "cement", "steel", "concrete", "foundation", "slab", "reinforcement",
        "sand", "bricks", "gravel", "budget", "invoice", "safety", "delay",
        "completion", "labour", "excavation", "mep", "electrical", "plumbing",
    ]
    lower_text = text.lower()
    for term in domain_terms:
        if term in lower_text:
            keywords_found.append(term.title())

    return {
        "amounts_mentioned": list(dict.fromkeys(inr_amounts))[:8],
        "percentages_mentioned": list(dict.fromkeys(percentages))[:8],
        "dates_mentioned": list(dict.fromkeys(dates))[:8],
        "emails_mentioned": list(dict.fromkeys(emails))[:5],
        "construction_keywords": keywords_found,
        "word_count": len(text.split()),
    }


def retrieve_relevant_chunks(chunks: List[str], query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    """Retrieve the most relevant chunks using TF-IDF vector cosine similarity."""
    if not chunks:
        return []
    if not query.strip():
        return [{"index": i, "score": 1.0, "text": c} for i, c in enumerate(chunks[:top_k])]

    if SKLEARN_AVAILABLE and len(chunks) > 0:
        try:
            vectorizer = TfidfVectorizer(stop_words="english")
            matrix = vectorizer.fit_transform(chunks + [query])
            sims = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
            ranked_indices = np.argsort(sims)[::-1][:top_k]
            return [
                {"index": int(idx), "score": round(float(sims[idx]), 4), "text": chunks[int(idx)]}
                for idx in ranked_indices
            ]
        except Exception:
            pass

    # Keyword overlap fallback
    q_words = set(re.findall(r"\w+", query.lower()))
    scored = []
    for i, c in enumerate(chunks):
        c_words = set(re.findall(r"\w+", c.lower()))
        overlap = len(q_words & c_words)
        scored.append((overlap, i, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [{"index": i, "score": float(s), "text": c} for s, i, c in scored[:top_k]]


def summarize_or_query_document(
    chunks: List[str],
    question: str = "",
    api_key: str = "",
    gemini_model: str = "gemini-2.5-flash",
) -> Dict[str, Any]:
    """Generate a summary or answer a question over document chunks."""
    if not chunks:
        return {
            "answer": "No readable text could be extracted from this document. If it is a scanned image PDF, OCR is required.",
            "relevant_chunks": [],
            "analysis_mode": "No Extractable Text",
            "ai_powered": False,
        }

    relevant = retrieve_relevant_chunks(chunks, question or "project summary budget timeline materials", top_k=4)
    context_block = "\n\n---\n\n".join(item["text"] for item in relevant)

    if api_key:
        try:
            from google import genai
            client = genai.Client(api_key=api_key)
            if question.strip():
                prompt = (
                    "Answer the user's question strictly using the following construction document excerpts. "
                    "If the information is not present in the excerpts, clearly state that.\n\n"
                    f"EXCERPTS:\n{context_block}\n\n"
                    f"QUESTION: {question}\n\nANSWER:"
                )
            else:
                prompt = (
                    "Provide a concise, well-structured executive summary of this construction document. "
                    "Highlight scope, key amounts/costs, materials, timelines, and any risks mentioned.\n\n"
                    f"EXCERPTS:\n{context_block}"
                )
            response = client.models.generate_content(model=gemini_model, contents=prompt)
            text_out = (response.text or "").strip()
            if text_out:
                return {
                    "answer": text_out,
                    "relevant_chunks": relevant,
                    "analysis_mode": f"Gemini AI ({gemini_model}) + TF-IDF Vector Retrieval",
                    "ai_powered": True,
                }
        except Exception:
            pass

    # Honest extractive demo fallback when Gemini API key is missing
    if question.strip():
        top_excerpt = relevant[0]["text"] if relevant else chunks[0]
        answer = (
            "[Demo Extractive Retrieval — Add GEMINI_API_KEY for full Generative AI answers]\n\n"
            f"Most relevant excerpt found for \"{question}\":\n\n"
            f"{top_excerpt[:900]}{'...' if len(top_excerpt) > 900 else ''}"
        )
    else:
        lead = " ".join(c[:350] for c in chunks[:2]).strip()
        answer = (
            "[Demo Extractive Summary — Add GEMINI_API_KEY for Gemini AI summarization]\n\n"
            f"Extracted {len(chunks)} searchable text chunk(s). Key opening excerpt:\n\n"
            f"{lead[:950]}{'...' if len(lead) > 950 else ''}"
        )

    return {
        "answer": answer,
        "relevant_chunks": relevant,
        "analysis_mode": "PyMuPDF + TF-IDF Vector Search (Demo Fallback — No Gemini Key)",
        "ai_powered": False,
    }


def serialize_chunks_for_storage(chunks: List[str]) -> str:
    """Serialize chunk store cleanly as JSON string in database."""
    return json.dumps({"chunks": chunks, "vectorizer": "tfidf_on_demand"})


def deserialize_chunks(embeddings_json: str | None) -> List[str]:
    """Read stored text chunks back from database JSON field."""
    if not embeddings_json:
        return []
    try:
        data = json.loads(embeddings_json)
        if isinstance(data, dict):
            return list(data.get("chunks", []))
        return []
    except Exception:
        return []
