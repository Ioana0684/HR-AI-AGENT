import json
import re
from typing import Any, Dict, List

from llama_index.core import Settings
from llama_index.core.prompts import PromptTemplate


SYSTEM_PROMPT = """
Ești un asistent HR pentru screening de candidați.

Primești:
- Job Description (JD)
- Fragmente relevante din CV-uri (context)

Returnează STRICT un JSON valid, FĂRĂ text în plus, cu schema exactă:

{
  "match_score": number între 0 și 100,
  "strengths": [string],
  "gaps": [string],
  "recommendation": "Shortlist" | "Maybe" | "Reject",
  "notes": string
}

Reguli:
- "match_score" să reflecte potrivirea generală.
- "strengths" = puncte tari concrete (tehnologii, proiecte, rezultate).
- "gaps" = lipsuri față de JD (skill-uri, ani exp, tooling).
- "recommendation" să fie coerentă cu scorul.
- "notes" = rezumat scurt, practic, pentru recruiter.
""".strip()

TEMPLATE = PromptTemplate(
    SYSTEM_PROMPT
    + "\n\nJob Description:\n{job}\n\nCV context:\n{context}\n\nJSON:"
)


def extract_json(text: str):
    text = (text or "").strip()

    # 1) încearcă direct
    try:
        return json.loads(text)
    except Exception:
        pass

    # 2) caută un obiect JSON complet { ... }
    m = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if m:
        return json.loads(m.group(0))

    # 3) dacă modelul a returnat doar "chei": ... fără acolade,
    # înfășurăm în { } și încercăm din nou
    # (ex: începe cu "match_score": 80)
    if '"match_score"' in text:
        # taie tot ce e înainte de prima cheie "match_score"
        start = text.find('"match_score"')
        candidate = "{" + text[start:] + "}"
        # elimină eventuale triple backticks
        candidate = candidate.replace("```json", "").replace("```", "").strip()
        return json.loads(candidate)

    raise ValueError(f"Nu am găsit JSON în răspunsul LLM:\n{text}")

    return json.loads(match.group(0))


def _clamp_score(score: Any) -> int:
    try:
        s = int(round(float(score)))
    except Exception:
        return 0
    return max(0, min(100, s))


def _normalize_reco(rec: Any) -> str:
    allowed = {"Shortlist", "Maybe", "Reject"}
    if isinstance(rec, str):
        rec2 = rec.strip().capitalize()
        # Capitalize() strică "Shortlist" uneori; normalize manual:
        if rec.strip().lower() == "shortlist":
            rec2 = "Shortlist"
        if rec.strip().lower() == "maybe":
            rec2 = "Maybe"
        if rec.strip().lower() == "reject":
            rec2 = "Reject"
        if rec2 in allowed:
            return rec2
    return "Maybe"


def screen_candidate(retriever, job_description: str) -> Dict[str, Any]:
    """
    1) Retrieve: luăm fragmente relevante din CV-uri
    2) LLM: un singur apel care produce JSON-ul final
    """
    nodes = retriever.retrieve(job_description)

    if not nodes:
        # caz rar, dar tratăm frumos
        return {
            "match_score": 0,
            "strengths": [],
            "gaps": ["No CV content retrieved"],
            "recommendation": "Reject",
            "notes": "Nu am putut extrage fragmente relevante din CV-uri pentru acest JD.",
        }

    # limităm contextul ca să nu îți explodeze promptul
    chunks: List[str] = []
    for n in nodes:
        try:
            chunks.append(n.get_content())
        except Exception:
            chunks.append(str(n))

    context = "\n\n---\n\n".join(chunks)
    # limită simplă: taie contextul dacă e gigantic (ajută la timeouts)
    if len(context) > 12000:
        context = context[:12000] + "\n...[truncated]"

    prompt = TEMPLATE.format(job=job_description, context=context)

    # Un singur apel la LLM
    llm = Settings.llm
    if llm is None:
        raise RuntimeError("Settings.llm nu este setat. Verifică app/config.py și init_llamaindex().")

    # În llama-index, llm.complete() merge bine pentru prompt text.
    resp = llm.complete(prompt)
    text = getattr(resp, "text", None) or str(resp)

    data = extract_json(text)

    # normalizare output ca să fie stabil
    data_out = {
        "match_score": _clamp_score(data.get("match_score", 0)),
        "strengths": data.get("strengths", []) if isinstance(data.get("strengths", []), list) else [],
        "gaps": data.get("gaps", []) if isinstance(data.get("gaps", []), list) else [],
        "recommendation": _normalize_reco(data.get("recommendation", "Maybe")),
        "notes": str(data.get("notes", "")).strip(),
    }

    return data_out

