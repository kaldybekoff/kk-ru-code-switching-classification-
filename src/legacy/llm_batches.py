"""Build paste-ready LLM annotation prompts from the batch CSVs.

    python -m src.legacy.llm_batches
    python -m src.legacy.llm_batches --per-prompt 40 --only enriched_01

Writes data/interim/llm/prompt_XX.txt - each one a complete, self-contained
prompt: the sentiment rules from annotation/guideline.md, then N comments, then
a strict JSON output contract. Paste one into the model, paste the JSON reply
into data/interim/llm/reply_XX.json, then run:

    python -m src.legacy.llm_ingest

## What the model is and is not asked for

Asked: `sentiment`, `base_lang`, a `confidence` flag and a short `note`.

**Not asked: `density`.** That label is produced by a deterministic algorithm
(src/preprocess/density.py), not by a language model, and the reason is not
procedural. H2 tests whether a multilingual transformer degrades as mixing
rises. A large multilingual LLM shares that architecture's blind spots, so the
comments it fails to recognise as mixed are disproportionately the ones XLM-R
also mishandles. Letting it set the density buckets would make the
stratification variable correlate with the very effect being measured, and no
amount of spot-checking afterwards could separate them.

`confidence: low` is what drives the audit queue required by the sprint plan -
those rows are surfaced for human review rather than trusted.
"""

import argparse
import csv
import glob
import json
import textwrap
from pathlib import Path

from src.preprocess.textnorm import utf8_stdout

ROOT = Path(__file__).resolve().parents[2]
BATCHES = ROOT / "data" / "interim" / "batches"
OUTDIR = ROOT / "data" / "interim" / "llm"

INSTRUCTIONS = """\
You are labeling YouTube comment sentiment for a research corpus of
Kazakh–Russian code-switching (Academic Beta Career 2026).

Comments mix Kazakh and Russian, often within one sentence, with informal spelling
and omitted Kazakh-specific letters (ә ғ қ ң ө ұ ү һ і). Label MEANING, not language.

## Label 1 — sentiment

  pos   praise, thanks, admiration, support, affection
  neg   criticism, anger, mockery, insult, disappointment, disgust
  neu   questions, factual statements, remarks without an evaluative stance
  skip  spam/self-promotion, bare link, unintelligible text, a single character,
        text in neither Kazakh nor Russian, timestamp only

Rules:
1. Judge the comment's OWN sentiment rather than the topic. A flat mention of a
   difficult topic is neu, not neg.
2. The target does not matter: negativity toward the host, guest, another commenter
   or country is still neg.
3. Emoji count alongside text: "Керемет 🔥🔥🔥" = pos, "Ведущий 🤡" = neg.
4. Label sarcasm by its INTENDED meaning. If the irony cannot be recovered confidently, use neu.
5. For mixed sentiment, use the dominant part; if balanced, use neu.
6. Religious formulas ("Аллаға шүкір", "Иншалла") are pos when supporting the content, otherwise neu.
7. Sympathy without an evaluation is neu.
8. When torn between two labels, prefer neu as the default.

## Label 2 — base_lang

The language supplying the MAJORITY of meaningful tokens: kk (Kazakh) or ru (Russian).
Do not count proper names or borrowings shared by both languages (интернет, видео,
телефон). For skip, leave the empty string "".

## Label 3 — confidence

  high  the rule applies unambiguously
  low   uncertainty, ambiguous wording, unclear sarcasm or meaning

Report low confidence honestly. These rows are flagged for audit.

## Label 4 — note

For confidence = low, explain the reason in 3–8 English words. Otherwise use "".

## Response format

Return ONLY a valid JSON array, without Markdown or explanation.
Return exactly one object per input comment in the same order:

[
  {"id": "<id>", "sentiment": "pos", "base_lang": "kk", "confidence": "high", "note": ""},
  {"id": "<id>", "sentiment": "neu", "base_lang": "ru", "confidence": "low", "note": "unclear sarcasm"}
]

No other fields. Do not omit or merge rows.
"""


def read_batch(path):
    with open(path, encoding="utf-8-sig") as f:
        return [r for r in csv.DictReader(f) if (r.get("comment_id") or "").strip()]


def main():
    utf8_stdout()
    p = argparse.ArgumentParser()
    p.add_argument("--per-prompt", type=int, default=40,
                   help="comments per prompt; keep it small enough that the "
                        "model's reply is not truncated mid-array")
    p.add_argument("--only", nargs="*", default=[],
                   help="restrict to these batch names, e.g. enriched_01")
    p.add_argument("--include-annotated", action="store_true",
                   help="also send rows that already carry a sentiment")
    args = p.parse_args()

    files = sorted(glob.glob(str(BATCHES / "*.csv")))
    files = [f for f in files if "manifest" not in Path(f).name]
    if args.only:
        files = [f for f in files if Path(f).stem in args.only]
    if not files:
        raise SystemExit("No batch CSVs found. Run make_batches first.")

    todo = []
    for f in files:
        for r in read_batch(f):
            if not args.include_annotated and (r.get("sentiment") or "").strip():
                continue
            todo.append({"id": r["comment_id"], "text": r["text"],
                         "batch": Path(f).stem})

    if not todo:
        raise SystemExit("Every row already has a sentiment. Nothing to send.")

    OUTDIR.mkdir(parents=True, exist_ok=True)
    for old in OUTDIR.glob("prompt_*.txt"):
        old.unlink()

    n_prompts = 0
    index = []
    for i in range(0, len(todo), args.per_prompt):
        chunk = todo[i:i + args.per_prompt]
        n_prompts += 1
        name = "prompt_{:02d}".format(n_prompts)

        body = ["", "## Comments ({} items)".format(len(chunk)), ""]
        for c in chunk:
            # One line per comment; newlines inside a comment would break the
            # visual boundary between items when pasted.
            flat = " ".join(c["text"].split())
            body.append('{{"id": "{}", "text": {}}}'.format(
                c["id"], json.dumps(flat, ensure_ascii=False)))
        body += ["", "Return a JSON array with exactly {} objects.".format(len(chunk))]

        (OUTDIR / (name + ".txt")).write_text(
            INSTRUCTIONS + "\n".join(body) + "\n", encoding="utf-8")
        index.append({"prompt": name, "n": len(chunk),
                      "ids": [c["id"] for c in chunk]})

    (OUTDIR / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")

    print("{} comments awaiting annotation -> {} prompts of up to {}".format(
        len(todo), n_prompts, args.per_prompt))
    print("\n-> {}".format(OUTDIR))
    print(textwrap.dedent("""
        Loop, one prompt at a time:
          1. open data/interim/llm/prompt_01.txt, copy all of it
          2. paste into the model, let it answer
          3. save the JSON reply as data/interim/llm/reply_01.json
          4. repeat for prompt_02, prompt_03, ...

        Then:
          python -m src.legacy.llm_ingest

        Density is NOT asked for here and must not be added by hand from the
        model - it is computed by src/preprocess/density.py. See this module's
        docstring for why that separation is load-bearing.
        """))


if __name__ == "__main__":
    main()
