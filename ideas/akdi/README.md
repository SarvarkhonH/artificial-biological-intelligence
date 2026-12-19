# AKDI: a separate idea (paper research and one small test)

**AKDI** = Autonomous Knowledge-Developing Intelligence. This is a **separate idea**, not a part of the ABI brain.
It uses no spiking neurons, STDP or dopamine, and nothing in `abi/` depends on it. The documents are in Uzbek.

**Question:** with no goals or task list given and limited resources, how does a system decide which activity to
start, what to ignore and when to stop?

## Status (2026-11-30): no new mechanism found
- Ideas v1–v6 and sketches E1–E4 were each stopped. Novelty was not shown for any of them.
- One local test (AKDI-0) was run. Verdict under its pre-written rule: **useful advantage rejected**.
- This is not a proof that no such mechanism exists, and it is not a complete literature review.

| Idea | In one line | Why it stopped | File |
|---|---|---|---|
| v1–v3 | Support graph; "why?"; tools as knowledge | v1 and v2 overlap known work. v3's general parts are known; its narrow part was tested as AKDI-0 | `AKDI_GOYALAR_v1…`, `AKDI_GOYA_v2…`, `AKDI_GOYA_v3…`, `AKDI_0_DIZAYN…` |
| v4 | Learn what is costly for me but simple in other languages | A rival with the same language mixture always makes the same choice | `AKDI_GOYA_v4…` |
| v5 | Learn once the savings missed reach the learning cost | Known threshold rule (ski rental, online index tuning) | `AKDI_GOYA_v5…` |
| v6 | Choose what grows learning ability fastest | Known turnpike idea; can pick useless growth; a long-horizon planner chooses the same in the example | `AKDI_GOYA_v6…` |
| E1–E4 | Four short sketches | Failed the hand checks | `AKDI_KENG_ESKIZLAR…` |

Results: `AKDI_IZLANISH_NATIJASI…` (v4, v5) and `AKDI_KENG_IZLANISH_NATIJASI…` (v6, E1–E4). The rules for the last
search were written before it: `AKDI_KENG_IZLANISH_QOIDASI…`.

## AKDI-0 test (`akdi0/`)
20 seeds, 8 final goals, 1044 graphs with 7 vertices. Balanced accuracy: AKDI-0 77.74%, simple rivals R1 and R3 77.74%.

**Main limitation, a design mistake:** AKDI-0, R1, R3 and R6 picked the same 8 tools in every seed, because exactly
8 connected patterns have 3–4 vertices and K was set to 8. The main comparison therefore could not tell the methods
apart. The control N1 did pick different tools in 17 of 20 seeds; the difference was +0.05 points [−0.49, +0.63].

Full report: `akdi0/NATIJA.md`. Protocol, written before the code: `akdi0/PROTOKOL.md`. Deviations: `akdi0/OZGARISHLAR.md`.

```bash
cd ideas/akdi/akdi0
python -m pytest -q test_akdi0.py   # 26 pass; test_final_guard fails by design, because the final run already exists
```

## Notes on the files
- Files are stored byte for byte (`.gitattributes`), so the SHA-256 values in the reports can be checked.
- **One exception:** section 10 of `AKDI_0_DIZAYN_2026-11-30.md` (permission history, no scientific content) was removed
  from this copy. Its hash therefore differs from the `12f7daa4…` quoted in `akdi0/PROTOKOL.md`.
- Statements such as "no push" in the documents describe the permissions at the time of writing.
- How far each paper was read is stated in each report. Proofs were not independently checked.
