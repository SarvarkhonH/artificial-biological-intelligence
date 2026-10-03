# World wishes (from the Evaluator, 2026-10-03)

The Evaluator never edits `world/`. These are interventions or fixes the benchmarks would like. Until the
World Builder decides, each benchmark uses the workaround listed. None of them blocks a benchmark today.

| # | Wish | Why | Workaround in `benchmarks/scenarios.py` now |
|---|---|---|---|
| W1 | `feed(amount)` / home-cage feeding intervention | #4 latent learning needs long unrewarded maze sessions. Real rats (Tolman & Honzik) are fed in the home cage after each run. Without feeding, the agent faints during exploration. | `home_cage()`: `swap_layout` to a 5x5 box with 3 visible food items for 100 steps between sessions. This costs agent time and depends on the agent eating there. |
| W2 | `set_smell(on)` as a logged World intervention | D02 asks for every benchmark with and without smell. Today the switch is a config field. | `set_smell()` writes `cfg.senses.smell_enabled` and appends a `set_smell` event to `world.events` itself. |
| W3 | Smell saturates (report, not a request) | Measured in the default 15x15 world, 3 food sources, smell-reflex agent, 5000 steps: smell median 0.47, 90th percentile 0.99, often clipped at 1.0. Its gradient carries little information near food. The smell-reflex baseline gains little from smell (2.79 vs 2.99 faints/1k, 5 seeds × 20k steps). | None needed for measuring. The World Builder should decide whether `smell_gain`/clipping is intended (D02). |
| W4 | Optional "food under the feet" contact bit | Hidden food (Morris #2, T-maze #6, detour #3) can only be found by the EAT action, never felt. A rat feels the platform. | None. Agents must learn to try EAT. This is noted as a difference from the rat protocol. |
| W5 | `place_agent` that does not log, or a `hand_moved` flag readable only by the harness | Harmless. The oracle detects the experimenter's hand by reading `world.events`, which is privileged and acceptable. | — |
