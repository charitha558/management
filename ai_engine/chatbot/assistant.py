"""
Construction AI Assistant Chatbot Engine.

Uses Google Gemini API with live database context (projects, budgets, materials,
workers, uploaded document summaries) when GEMINI_API_KEY is configured.
Provides an intelligent, strictly labeled database-grounded Demo fallback when
the API key is not present.
"""

from typing import Any, Dict, List


def _build_context_summary(context: Dict[str, Any]) -> str:
    projects = context.get("projects", [])
    low_materials = context.get("low_stock_materials", [])
    workers = context.get("worker_stats", {})
    docs = context.get("recent_documents", [])

    lines = ["=== LIVE CONSTRUCTION DATABASE CONTEXT ==="]
    lines.append(f"Total tracked projects: {len(projects)}")
    for p in projects[:8]:
        rem = max(0.0, float(p.get("total_budget", 0)) - float(p.get("spent_budget", 0)))
        lines.append(
            f"- {p.get('project_code')} | {p.get('name')} | Status: {p.get('status')} | "
            f"Progress: {p.get('progress_pct')}% | Budget: ₹{p.get('total_budget'):,.0f} | "
            f"Remaining: ₹{rem:,.0f} | Area: {p.get('area_sqft')} sqft | Floors: {p.get('floors')}"
        )

    if low_materials:
        lines.append("\nLow-stock materials:")
        for m in low_materials:
            lines.append(
                f"- {m.get('name')} ({m.get('category')}): {m.get('available_quantity')} {m.get('unit')} "
                f"(reorder at {m.get('reorder_level')})"
            )
    else:
        lines.append("\nLow-stock materials: None currently below reorder threshold.")

    if workers:
        lines.append(
            f"\nWorkforce: {workers.get('total', 0)} total workers, "
            f"{workers.get('available', 0)} available, {workers.get('assigned', 0)} assigned."
        )

    if docs:
        lines.append("\nRecent uploaded documents:")
        for d in docs[:3]:
            lines.append(f"- {d.get('filename')}: {(d.get('summary') or '')[:220]}")

    return "\n".join(lines)


def _demo_assistant_reply(question: str, context: Dict[str, Any]) -> str:
    q = question.lower()
    projects: List[Dict[str, Any]] = context.get("projects", [])
    low_materials: List[Dict[str, Any]] = context.get("low_stock_materials", [])
    docs: List[Dict[str, Any]] = context.get("recent_documents", [])

    if "cement" in q:
        if projects:
            p = projects[0]
            area = float(p.get("area_sqft") or 1000)
            est_bags = round(area * 0.4)  # Standard thumb rule: ~0.4 bags per sq.ft
            return (
                f"Using the standard thumb rule (~0.4 bags of 50 kg OPC cement per sq.ft of built-up area), "
                f"for **{p.get('name')}** ({area:,.0f} sq.ft), an indicative requirement is roughly "
                f"**{est_bags:,} bags**. For exact structural quantities, please consult your structural "
                "engineer's BOQ or use the Cost Estimation module."
            )
        return "As a general rule of thumb, RCC construction uses roughly 0.4 bags (50 kg) of cement per sq.ft. Check the Cost Estimation module for custom calculations."

    if "low" in q or "material" in q or "stock" in q or "shortage" in q:
        if low_materials:
            items = "\n".join(
                f"• **{m['name']}** — {m['available_quantity']} {m['unit']} available (reorder level: {m['reorder_level']})"
                for m in low_materials
            )
            return f"The following materials are currently below their reorder threshold:\n\n{items}\n\nRecommendation: Issue purchase orders soon to avoid site idle time."
        return "Good news — none of your tracked materials are currently below their reorder level."

    if "budget" in q or "remaining" in q or "cost" in q or "spend" in q:
        total_b = sum(float(p.get("total_budget", 0)) for p in projects)
        total_s = sum(float(p.get("spent_budget", 0)) for p in projects)
        rem = max(0.0, total_b - total_s)
        util = (total_s / total_b * 100) if total_b else 0.0
        return (
            f"Across **{len(projects)} tracked projects** in the database:\n"
            f"• Total Budget: **₹{total_b:,.0f}**\n"
            f"• Spent Budget: **₹{total_s:,.0f}** ({util:.1f}% utilized)\n"
            f"• Remaining Budget: **₹{rem:,.0f}**"
        )

    if "delay" in q or "risk" in q or "reason" in q:
        delayed = [p for p in projects if p.get("status") == "Delayed"]
        delayed_text = (
            ", ".join(f"{p['name']} ({p['progress_pct']}%)" for p in delayed)
            if delayed else "none currently marked Delayed"
        )
        return (
            f"Currently delayed projects: **{delayed_text}**.\n\n"
            "Common delay drivers tracked by this system:\n"
            "1. Material supply shortages (cement/steel lead times).\n"
            "2. Labour availability gaps and absenteeism.\n"
            "3. Adverse weather interrupting concreting and excavation.\n"
            "4. Schedule lag between elapsed time and actual milestone progress.\n\n"
            "Try the **Delay Prediction** module to evaluate specific project parameters."
        )

    if "pdf" in q or "document" in q or "summarize" in q or "summary" in q:
        if docs:
            latest = docs[0]
            return (
                f"Latest uploaded document: **{latest['filename']}**\n\n"
                f"{latest.get('summary') or 'No summary generated yet — open Document Intelligence to analyze it.'}"
            )
        return "No construction PDFs have been uploaded yet. Head to **Document Intelligence** to upload a PDF, extract text with PyMuPDF, and generate a summary."

    if "status" in q or "project" in q:
        if not projects:
            return "No projects are currently stored in the database."
        summary_lines = [
            f"• **{p['name']}** ({p['project_code']}): {p['status']} — {p['progress_pct']}% complete"
            for p in projects[:6]
        ]
        return "Current project status snapshot:\n\n" + "\n".join(summary_lines)

    if "improve" in q or "suggest" in q or "recommend" in q or "progress" in q:
        return (
            "Actionable steps to accelerate construction progress:\n"
            "1. **Resolve low-stock alerts first** so crews never wait on cement, steel, or bricks.\n"
            "2. **Parallelize non-dependent tasks** (e.g., internal MEP rough-ins while exterior plastering progresses).\n"
            "3. **Track daily planned vs. actual progress** in the Progress Monitoring module.\n"
            "4. **Pre-plan weather contingencies** for curing and outdoor excavation.\n"
            "5. **Reallocate idle workers** from Completed/Available pools to Delayed sites."
        )

    return (
        "I am the **Construction AI Assistant** running in Demo Mode (live database context enabled; add `GEMINI_API_KEY` in `.env` for Google Gemini generative responses).\n\n"
        "Try asking me:\n"
        "• *What is the current project status?*\n"
        "• *Which materials are running low?*\n"
        "• *What is the remaining project budget?*\n"
        "• *How much cement is required?*\n"
        "• *What are the possible reasons for project delays?*\n"
        "• *Summarize my construction PDF.*\n"
        "• *Give suggestions to improve project progress.*"
    )


def generate_assistant_response(
    question: str,
    context: Dict[str, Any],
    api_key: str = "",
    gemini_model: str = "gemini-2.5-flash",
) -> Dict[str, Any]:
    """Answer user query via Google Gemini API when available, else honest Demo fallback."""
    context_text = _build_context_summary(context)

    if api_key:
        try:
            from google import genai
            client = genai.Client(api_key=api_key)
            prompt = (
                "You are 'Construction AI Assistant', an expert civil engineering and construction management advisor. "
                "Answer clearly, concisely, and practically using INR (₹) for currency. Use the live database context below "
                "when answering project-specific questions. Never invent data not supported by the context.\n\n"
                f"{context_text}\n\n"
                f"USER QUESTION: {question}\n\nANSWER:"
            )
            response = client.models.generate_content(model=gemini_model, contents=prompt)
            text_out = (response.text or "").strip()
            if text_out:
                return {
                    "reply": text_out,
                    "source_mode": "gemini_ai",
                    "model_label": f"Google Gemini AI ({gemini_model})",
                    "is_demo_response": False,
                }
        except Exception:
            pass

    return {
        "reply": _demo_assistant_reply(question, context),
        "source_mode": "demo_fallback",
        "model_label": "Demo Fallback Response (Database-grounded; Gemini API key not configured)",
        "is_demo_response": True,
    }
