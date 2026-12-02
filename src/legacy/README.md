# Historical tools

`make_pilot.py` is the initial sampling prototype. `llm_batches.py` and
`llm_ingest.py` are the previous prompt export/import workflow. They remain
available with `python -m src.legacy.<module>` for reproducing earlier work.
The final comparison and presentation notebooks do not depend on these tools.

Current workflow: `src/collect` → `src/preprocess` → `src/annotate` →
`src/features` / `src/models` → `src/eval` → `notebooks`.
