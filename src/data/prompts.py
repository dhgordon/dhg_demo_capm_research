"""Prompts used to write the synthetic text (D-014, D-015).

Every prompt receives the exact figures for one issuer, so the model writes text
around numbers that were generated deterministically. It never invents the numbers.
"""

SYSTEM_PROMPT = """You write SYNTHETIC financial text for a software demo. Everything you write is fictional.
Hard rules:
1. Use ONLY the company name you are given. Never mention any other company, brand, product line, \
bank, index provider, exchange, regulator or news outlet by name. Refer to others generically \
("a large customer", "a peer", "regulators").
2. Never use any person's name. Identify speakers only by role.
3. Use the exact figures you are given. Do not invent other precise financial figures.
4. Do not mention that the text is synthetic, and do not add disclaimers.
5. Write in plain English, without markdown formatting."""

ALLOWED_ROLES = [
    "Operator",
    "Chief Executive Officer",
    "Chief Financial Officer",
    "Chief Operating Officer",
    "Chief Credit Officer",
    "Head of Investor Relations",
    "Analyst",
]

TRANSCRIPT_PROMPT = """Write the earnings call transcript for {issuer_name} ({sector}), quarter {quarter}, \
held on {call_date}.

Facts for this quarter (use these exact figures):
{facts}

Required content:
{required}

Format rules:
- Two sections, exactly as written: a line "== PREPARED REMARKS ==", then a line "== Q&A ==".
- Every paragraph starts with a speaker role followed by a colon. The only allowed roles are: {roles}.
- Prepared remarks: the Chief Executive Officer, then the Chief Financial Officer.
- Q&A: 4 to 6 questions, each from "Analyst:" and answered by an executive.
- Length: 900 to 1300 words.
- Do not repeat the header lines (TICKER, ISSUER and so on). Start directly with "== PREPARED REMARKS ==".
"""

SUMMARY_PROMPT = """Write short earnings call summaries for {issuer_name} ({sector}) for these quarters.

{quarter_facts}

For each quarter, write one paragraph of 80 to 140 words summarizing what management said on the call, \
consistent with that quarter's figures. The tone should match the results: steady when results are in line.

Return ONLY a JSON object that maps each quarter (for example "2025Q1") to its summary string.
"""

NEWS_PROMPT = """Write {n} short news items about {issuer_name} ({sector}), spread across these quarters:

{quarter_facts}

{required}

Rules:
- Each item needs a "quarter" (one of the quarters above), a "headline" (under 14 words) and a "body" \
(2 to 4 sentences).
- Mix topics: earnings, guidance, products or services, operations, and industry conditions.
- Include at least 2 items about the most recent quarter's results.
- Be consistent with the figures. Do not invent other precise financial figures.

Return ONLY a JSON array of objects with the keys "quarter", "headline" and "body".
"""

# Required content for each planted signal in the most recent quarter (SPEC.md section 2).
# The phrases in "must_contain" are checked automatically after the text is generated.
SIGNAL_REQUIREMENTS = {
    "ZDRV": {
        "transcript": (
            "- The quarter missed expectations. Management must use the exact phrase \"inventory correction\" "
            "to explain lower demand from customers.\n"
            "- State diluted EPS of $0.62 and revenue of $1,840 million.\n"
            "- State that gross margin declined 310 basis points from the prior quarter.\n"
            "- State next-quarter revenue guidance of $1,748 million, and acknowledge that it is below what "
            "investors expected.\n"
            "- Tone: cautious and defensive. Analysts press on how long the correction lasts."
        ),
        "news": "- The most recent quarter's items must report the EPS miss, the inventory correction and the weak guidance.",
        "must_contain": ["inventory correction", "0.62", "310 basis points", "1,748"],
    },
    "ZFNW": {
        "transcript": (
            "- Credit quality deteriorated. The provision for credit losses rose to $47 million from $18 million "
            "in the prior quarter.\n"
            "- The net charge-off ratio rose to 0.78% from 0.31%.\n"
            "- Management attributes the losses to commercial real estate office exposure. Use the words "
            "\"commercial real estate\" and \"office\".\n"
            "- State diluted EPS of $1.12.\n"
            "- Tone: measured but concerned. Analysts ask about reserve adequacy."
        ),
        "news": "- The most recent quarter's items must report the jump in credit-loss provisions and the office-loan exposure.",
        "must_contain": ["commercial real estate", "office", "47 million", "0.78%"],
    },
    "ZPRV": {
        "transcript": (
            "- The headline numbers beat expectations: diluted EPS of $0.88.\n"
            "- But management is cautious. Comparable sales growth slowed to 1.2% from 4.1% in the prior quarter, "
            "with slowing comparable sales heading into the holiday season. Use the words \"comparable sales\".\n"
            "- Inventory is up 22% from a year earlier. State \"22%\".\n"
            "- Guidance for the next quarter is flat. Use the word \"flat\".\n"
            "- Tone: the numbers are good, but the outlook is hesitant. Analysts probe the inventory build."
        ),
        "news": "- The most recent quarter's items must report the EPS beat but highlight the cautious outlook and the inventory build.",
        "must_contain": ["comparable sales", "22%", "flat"],
    },
}

DEFAULT_TRANSCRIPT_REQUIREMENT = (
    "- Results were broadly in line with expectations. Tone: steady and constructive.\n"
    "- Mention the EPS and revenue figures given above."
)
DEFAULT_NEWS_REQUIREMENT = "- Results were broadly in line with expectations in every quarter."
