"""Prompts and strict output schemas for the GenAI step (D-028, D-040). Bump PROMPT_VERSION on any change.

Rules shared by both prompts: use only the facts given; never invent people, amounts, dates or documents;
say when something is a likely explanation rather than a fact; never output a rank, score or severity.
"""
import json

PROMPT_VERSION = "v2"  # v2 (D-042): tone task gets its own rules; no source IDs inside text

RULES = """Rules you must follow:
1. Use ONLY the FACTS, TRANSCRIPT and NEWS given below. Do not use outside knowledge.
2. Never invent people, names, amounts, percentages, dates or documents. Every number you write outside a quote must appear exactly in FACTS. Do not calculate new numbers. The TRANSCRIPT and NEWS may mention other figures: do not repeat any of those figures unless the same figure appears in FACTS. Do not put source IDs inside sentences; list them only in the source_ids fields.
3. When you explain why something happened, or what it implies, and the inputs do not state it directly, call it a likely or possible explanation (for example "likely because..."). This applies everywhere: summary, themes, risks and next action. Do not say a trend will continue unless management says so.
4. Do not output any rank, score, priority or severity, and do not recommend a rating or price target.
5. Quotes must be copied word for word from the TRANSCRIPT.
6. Every statement must cite at least one source ID from the inputs (a FACT key such as F.eps_diluted, the transcript ID, or a news ID), listed only in its source_ids field."""

TONE_RULES = """Rules you must follow:
1. Use ONLY the TRANSCRIPT given below. Do not use outside knowledge.
2. Never invent people, names, amounts, percentages, dates or documents.
3. Do not output any rank, score, priority or severity.
4. The evidence_quote must be copied word for word from the TRANSCRIPT.
5. The reason must be plain prose: do not include any source IDs, field names or brackets in it."""

TONE_PROMPT = """You are a research assistant helping an equity analyst. Read the earnings call TRANSCRIPT and classify management's tone.

Tone labels:
- positive: confident, upbeat outlook, no material concerns raised.
- neutral: steady, in line, balanced.
- cautious: results may be fine, but management signals slowing trends, hesitancy or a weaker outlook.
- negative: clear deterioration, a miss, a guidance cut or rising losses, discussed defensively.

{rules}

Return the tone, an evidence_quote that is ONE complete sentence copied character for character from the transcript (no ellipses, no edits, no speaker label), and a one-sentence reason.

TRANSCRIPT (source ID {transcript_id}):
{transcript}
"""

DRAFT_PROMPT = """You are a research assistant drafting a first-pass issuer update for an equity analyst, who will review and edit it before anything is published.
Issuer: {issuer_name} ({ticker}), sector: {sector}. Quarter: {quarter}. Results reported on {report_date}.

{rules}

Write:
- summary: 2 to 3 sentences on what happened this quarter.
- results_vs_consensus: 2 to 4 statements comparing reported results with consensus, using FACTS.
- key_themes: 2 to 3 themes from the call, each with a verbatim quote and its source ID.
- risks: 1 to 3 risks; set basis to "stated_fact" if the inputs state it, or "likely_explanation" if you are inferring it.
- next_action: one concrete next step for the analyst before publishing (for example a question to put to management or a figure to verify), with a rationale.

FACTS (key: value):
{facts}

MANAGEMENT TONE (from a separate reading of the call): {tone}

NEWS before decision time:
{news}

TRANSCRIPT (source ID {transcript_id}):
{transcript}
"""


def _obj(props, required=None):
    return {"type": "object", "additionalProperties": False, "required": required or list(props), "properties": props}


S = {"type": "string"}
IDS = {"type": "array", "items": S}
TONE_SCHEMA = _obj({"tone": {"type": "string", "enum": ["positive", "neutral", "cautious", "negative"]},
                    "evidence_quote": S, "reason": S})
DRAFT_SCHEMA = _obj({
    "summary": S,
    "results_vs_consensus": {"type": "array", "items": _obj({"statement": S, "source_ids": IDS})},
    "key_themes": {"type": "array", "items": _obj({"theme": S, "quote": S, "source_id": S})},
    "risks": {"type": "array", "items": _obj({"risk": S, "basis": {"type": "string", "enum": ["stated_fact", "likely_explanation"]},
                                               "source_ids": IDS})},
    "next_action": _obj({"action": S, "rationale": S, "source_ids": IDS}),
})


def response_format(name, schema):
    return json.dumps({"type": "json_schema", "json_schema": {"name": name, "schema": schema, "strict": True}})
