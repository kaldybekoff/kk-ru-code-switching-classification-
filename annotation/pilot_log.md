> Current update (2 December 2026): reviewed_v3 uses 11,000 reviewed decisions, 10,980 usable rows, 10,735 training rows and the preserved 245-row independent manual holdout. The original 1,000 decisions and 10,000 model-assisted human-reviewed decisions retain separate provenance. See the root README and PROJECT_CONTEXT.md for current results. Earlier procedures and generation records below describe their original versions. Human-human agreement remains unmeasured.

# Pilot Annotation Log

One entry per pilot round. The point of the pilot is to break the guideline on 100
comments instead of on 2,000.

**Solo mode:** agreement here is *intra*-annotator — the same person, two passes, at
least a day apart. That is test-retest reliability, not inter-annotator kappa. Label it
as such wherever it is reported.

**Targets:** sentiment kappa ≥ 0.60, density kappa ≥ 0.70.
Below target → fix the guideline, bump the version, run a **fresh** batch.

---

## Week 10 evidence

The historical 100-comment pilot contains six first-pass sentiment labels and an
empty second pass. A separate 100-row retest of the main sample has two completed
pairs. The main sample has 24 filled first-pass labels including one skip.
The dated pilot fields below are a blank template. The completed 100-row AI review
and its agreement statistics are recorded in the [AI audit](../PROJECT_CONTEXT.md#source-reports-sprint3-silver-audit-md).

## Round 1 — <date>

- Guideline version: v0.1
- Batch: `pilot_100_pass1.csv` / `pilot_100_pass2.csv` (seed 42)
- Passes: pass1 <date> / pass2 <date>
- Time spent: <...>

### Results

| Axis | Compared | Agreed | Cohen's kappa (intra) | Target met? |
|------|----------|--------|---------------|-------------|
| sentiment | | | | |
| density | | | | |

### Most common confusions

| Pair | Count | Root cause | Guideline fix |
|------|-------|-----------|---------------|
| | | | |

### Observations from the raw data

- Share of comments marked `skip`: <...>  → tells us the pull-to-label ratio for Sprint 2
- Rough label distribution: pos <...> / neg <...> / neu <...>
- Rough density distribution: mono <...> / low <...> / med <...> / high <...>
- **Share of non-`mono` comments: <...>** → if this is low, the current channel mix will
  not produce enough medium/high examples and the source list needs rebalancing toward
  the priority-1 informal channels **before** the main pull.

### Decisions

- [ ] Guideline changes made:
- [ ] New version number:
- [ ] Another round needed? yes / no

---

## Round 2 — <date>

(copy the block above)
