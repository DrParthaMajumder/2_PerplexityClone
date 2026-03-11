"""Summarization utilities for Tavily search results using Gemini.

Purpose:
- Build a prompt and call Gemini to produce a Perplexity-style JSON summary with citations.

Key functions:
- summarize_using_gemeni(query, titles, contents, urls): single public entry that constructs
  references and combined content, invokes the LLM, parses JSON, and sanitizes output text.

Environment:
- Requires GEMINI_API_KEY in environment (.env loaded via python-dotenv).

Output shape (simplified):
- {"answer": [{"type": "paragraph|heading|bullet|code", "text": str, "citations": [int]}],
   "references": [{"index": int, "title": str, "url": str}]}
"""

import os
import json
import re
from typing import Dict, Any
from typing import List
from typing import Optional

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()


def _build_llm(model: str = "gemini-2.5-flash", temperature: float = 0.2) -> ChatGoogleGenerativeAI:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY")
    return ChatGoogleGenerativeAI(model=model, temperature=temperature, api_key=api_key)

def _sanitize_answer_text(data: Dict[str, Any]) -> None:
    """Strip code fences and normalize whitespace in 'text' of answer blocks."""
    ans = data.get("answer")
    if not isinstance(ans, list):
        return
    for blk in ans:
        txt = blk.get("text") if isinstance(blk, dict) else None
        if isinstance(txt, str):
            # Remove code fences
            cleaned = re.sub(r"```(json)?\n?|```", "", txt)
            # Collapse excessive newlines/spaces
            cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
            cleaned = cleaned.strip()
            blk["text"] = cleaned
 

def _strip_code_fences(text: str) -> str:
    return re.sub(r"```(?:json)?\s*|```", "", text or "").strip()


def _extract_first_json_object(text: str) -> Optional[str]:
    """Extract the first balanced JSON object substring from text."""
    if not isinstance(text, str):
        return None
    s = text
    start = s.find("{")
    if start == -1:
        return None
    depth = 0
    in_str = False
    escape = False
    for i in range(start, len(s)):
        ch = s[i]
        if in_str:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            continue
        else:
            if ch == '"':
                in_str = True
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return s[start : i + 1]
    return None


def _repair_and_load_json(raw: str) -> Optional[Dict[str, Any]]:
    """Try to recover a dict from imperfect LLM output.

    Handles:
    - markdown code fences
    - extra text before/after JSON
    - JSON returned as a quoted string (double-encoded)
    """
    if not isinstance(raw, str) or not raw.strip():
        return None

    cleaned = _strip_code_fences(raw)

    # Try direct parse first
    try:
        obj = json.loads(cleaned)
        if isinstance(obj, dict):
            return obj
        if isinstance(obj, str):
            # Sometimes the model returns a JSON string containing JSON.
            try:
                obj2 = json.loads(obj)
                if isinstance(obj2, dict):
                    return obj2
            except Exception:
                return None
        return None
    except Exception:
        pass

    # Try extracting the first balanced JSON object
    extracted = _extract_first_json_object(cleaned)
    if not extracted:
        extracted = _extract_first_json_object(raw)
    if not extracted:
        return None

    try:
        obj = json.loads(extracted)
        if isinstance(obj, dict):
            return obj
        return None
    except Exception:
        return None


def summarize_using_gemeni(
    query: str,
    titles: List[str],
    contents: List[str],
    urls: List[str],
    model: str = "gemini-2.5-flash",
    temperature: float = 0.2,
    session_context: str | None = None,
) -> Dict[str, Any]:
    """Multi-source JSON with citations mapped to provided references (1..N), using Gemini."""
    # Build references array and combined content
    refs = []
    for i, (t, u) in enumerate(zip(titles or [], urls or []), start=1):
        refs.append({"index": i, "title": (t or "").strip(), "url": (u or "").strip()})
    combined_content = "\n\n---\n\n".join([(c or "").strip() for c in (contents or []) if c])

    schema = {
        "answer": [
            {"type": "paragraph", "text": "string", "citations": [1]},
            {"type": "heading", "text": "string"},
            {"type": "bullet", "text": "string", "citations": [1]},
            {"type": "code", "text": "string"},
        ],
        "references": [{"index": 1, "title": "string", "url": "string"}],
    }

    # Build prompt and LLM chain inline for clarity
    llm = _build_llm(model=model, temperature=temperature)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a precise research assistant. Return ONLY valid minified JSON per the schema."
                "Do not include any text before or after the JSON.",
            ),
            (
                "human",
                "Query:\n{query}\n\n"
                "Session context (optional, newest first):\n{session_context}\n\n"
                "Combined Content (from multiple sources):\n{combined_content}\n\n"
                "References (indices 1..N):\n{references_json}\n\n"
                "Output schema:\n{schema}\n\n"
                "Instructions:\n"
                "- Use citations [i] where claims are supported by reference index i.\n"
                "- Populate references EXACTLY from the provided list (keep index/title/url).\n"
                "- Use 'type' in: paragraph, heading, bullet, code.\n"
                "- Return STRICT JSON only.\n"
                "- Do NOT include markdown code fences (``` ... ```).\n"
                "- Do NOT place JSON examples inside any 'text' field; 'text' must be plain sentences.\n"
                "- Do NOT use markdown formatting (no bold, italics, lists). Use plain sentences without ** or _ markers.\n"
                "- Be descriptive. Provide at least two substantial paragraphs (3-10 sentences each) that explain context, actors, dates, and implications in clear prose.\n"
                "- After the paragraphs, provide 3-6 concise bullet points that capture the most important takeaways; each bullet should be a full sentence.\n"
                "- Prefer recent, well-sourced facts; if the user asks for 'today' or 'latest', focus on the most recent developments supported by references.",
            ),
        ]
    )
    raw = (prompt | llm | StrOutputParser()).invoke(
        {
            "query": query or "",
            "session_context": session_context or "",
            "combined_content": combined_content or "",
            "references_json": json.dumps(refs, separators=(",", ":")),
            "schema": json.dumps(schema, separators=(",", ":")),
        }
    )

    try:
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("Root must be an object")
        data.setdefault("answer", [])
        data.setdefault("references", refs)
        _sanitize_answer_text(data)
        return data
    except Exception:
        repaired = _repair_and_load_json(raw)
        if isinstance(repaired, dict):
            repaired.setdefault("answer", [])
            repaired.setdefault("references", refs)
            _sanitize_answer_text(repaired)
            return repaired
        return {
            "answer": [{"type": "paragraph", "text": raw}],
            "references": refs,
        }





