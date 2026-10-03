# ABI — rules for every agent session
1. Read README.md, ROADMAP.md, research/LESSONS_FROM_THE_RAT.md first.
2. Biology first: a new component must reproduce a known biological result (with a test) before it is used.
3. Learning rules are local and biological (STDP, dopamine three-factor, homeostatic, structural). No backprop.
4. Every claim = a command + its output; ≥ 3 seeds; baseline + ablation; energy bill (spikes, synaptic events).
5. Environments are checked with an oracle and a "camper" before brains are tested in them.
6. RAM is limited (16 GB shared): at most 2 worker processes per agent; check free memory before launching.
7. Never say "done": say what was verified and what was not. Log failures as carefully as successes.
8. Public repository: no secrets, no personal data, no claims beyond measured results.
