"""summarizer_streaming.py

Purpose
- This module implements the **LLM streaming layer**: it tries to obtain partial text as the
  model generates it (token/chunk streaming), using LangChain's `chain.stream(...)`.

Why this file exists (LLM streaming)
- There are typically two distinct streaming layers in an app:
  - **LLM streaming**: get partial output from the model provider as it is generated.
  - **HTTP/SSE streaming**: send those partial updates (plus metadata) over the network to the browser.
- This module is responsible only for the first layer (LLM streaming). It does *not* format
  Server-Sent Events (SSE) and it does not manage HTTP responses.

What it provides
- `summarize_text_stream(...)`:
  - Builds a research-style prompt (Markdown answer + bracket citations like `[1]`).
  - Streams the answer text if the model/transport supports it.
  - Falls back to non-streaming (`chain.invoke(...)`) when streaming is unavailable.
- `direct_answer_stream(...)`:
  - Streams a direct answer without browsing/search/citations.

Streaming contract
- Both public functions yield **plain text chunks** (strings). They are consumed by higher-level
  pipeline/controller code which decides how to deliver those chunks to clients (e.g., via SSE).
"""

import argparse
import functools
import json
import logging
import os
import sys
import time
from typing import Generator, List, Optional

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from google.api_core.exceptions import ServiceUnavailable


load_dotenv()

logger = logging.getLogger(__name__)


def _build_llm(model: str = "gemini-2.5-flash", temperature: float = 0.2) -> ChatGoogleGenerativeAI:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY")
    return ChatGoogleGenerativeAI(model=model, temperature=temperature, api_key=api_key)


@functools.lru_cache(maxsize=8)
def _get_llm(model: str, temperature: float):
    return _build_llm(model=model, temperature=temperature)


_SUMMARIZE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a precise research assistant. Write a helpful answer in GitHub-flavored Markdown. "
            "Use headings, bullet lists, and short paragraphs where helpful. "
            "Use bracket citations like [1] that refer to the provided references indices. "
            "Do not output JSON.",
        ),
        (
            "human",
            "Query:\n{query}\n\n"
            "Session context (optional, newest first):\n{session_context}\n\n"
            "Combined Content:\n{combined_content}\n\n"
            "References:\n{references_json}\n\n"
            "Return only the Markdown answer.",
        ),
    ]
)


_DIRECT_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "Answer directly without browsing, tools, or citations. Be concise and do not fabricate sources. "
            "Use the provided session context only if relevant and do not contradict it.",
        ),
        ("human", "Session context:\n{session_context}\n\nQuery:\n{query}"),
    ]
)

# Generator[yield_type, send_type, return_type]
def _try_stream_text(chain, vars: dict, max_retries: int = 3) -> Optional[Generator[str, None, None]]:
    for attempt in range(max_retries):
        try:
            stream_iter = chain.stream(vars)
            break
        except ServiceUnavailable as e:
            if attempt == max_retries - 1:
                logger.error(f"Gemini API unavailable after {max_retries} retries: {e}")
                return None
            wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
            logger.warning(f"Gemini API overloaded, retry {attempt + 1}/{max_retries} in {wait_time}s")
            time.sleep(wait_time)
        except Exception:
            return None

    def _gen() -> Generator[str, None, None]:
        for chunk in stream_iter:
            try:
                if hasattr(chunk, "content"):
                    text = chunk.content
                else:
                    text = str(chunk)
            except Exception:
                text = str(chunk)
            if text:
                yield text

    return _gen()


def summarize_text_stream(
    query: str,
    titles: List[str],
    contents: List[str],
    urls: List[str],
    session_context: str | None = None,
) -> Generator[str, None, None]:
    refs = []
    for i, (t, u) in enumerate(zip(titles or [], urls or []), start=1):
        refs.append({"index": i, "title": (t or "").strip(), "url": (u or "").strip()})

    combined_content = "\n\n---\n\n".join([(c or "").strip() for c in (contents or []) if c])

    llm = _get_llm(model="gemini-2.5-flash", temperature=0.2)
    prompt = _SUMMARIZE_PROMPT

    chain = prompt | llm | StrOutputParser()
    vars = {
        "query": query or "",
        "session_context": session_context or "",
        "combined_content": combined_content or "",
        "references_json": json.dumps(refs, ensure_ascii=False),
    }

    streamed = _try_stream_text(chain, vars) # no text has been generated yet
    if streamed is not None:
        logger.info("REAL STREAMING STARTED")
        for t in streamed: # Text is produced lazily, meaning only when you iterate over the generator:
            yield t        
        return

    text = chain.invoke(vars) 
    logger.warning("FALLBACK TO NON-STREAMING")
    if text:
        yield str(text)


def direct_answer_stream(query: str, session_context: str | None = None) -> Generator[str, None, None]:
    llm = _get_llm(model="gemini-2.5-flash", temperature=0.3)
    prompt = _DIRECT_PROMPT

    chain = prompt | llm | StrOutputParser()
    vars = {"query": query or "", "session_context": session_context or ""}

    streamed = _try_stream_text(chain, vars)
    if streamed is not None:
        for t in streamed:
            yield t
        return

    text = chain.invoke(vars)
    if text:
        yield str(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["summarize", "direct"], default="direct")
    parser.add_argument("--query", required=True)
    parser.add_argument("--context", default="")
    parser.add_argument("--title", action="append", default=[])
    parser.add_argument("--content", action="append", default=[])
    parser.add_argument("--url", action="append", default=[])
    args = parser.parse_args()

    if args.mode == "direct":
        gen = direct_answer_stream(args.query, session_context=args.context or None)
    else:
        gen = summarize_text_stream(
            query=args.query,
            titles=list(args.title or []),
            contents=list(args.content or []),
            urls=list(args.url or []),
            session_context=args.context or None,
        )

    for part in gen:
        sys.stdout.write(str(part))
        sys.stdout.flush()
