# Protocol: twenty mazes — can the learners be told apart at all?

Written 2026-12-23 before the run. RESULTS_DREAM.md could not separate dqn, dqn_replay and dream with five seeds.
Same arms, same code (78e618b), same life (25 000 steps, score = food in the last 5 000), on **seeds 760-779**,
each once: `python -m benchmarks.dream run20`. Runs on the owner's linked computer (4 cores, 4 GB; 2 workers).

**Registered readings** (paired over the 20 mazes, bootstrap 10 000 resamples of mazes, seed 0, 95% interval of the
mean difference; "A ahead of B" only if the interval excludes 0):
1. dqn vs random, dream vs random, dqn_replay vs random.
2. dream vs dqn, dream vs dqn_replay, dqn_replay vs dqn.
3. map vs each learner.
Also reported: per-arm mean, standard deviation, and the number of mazes with food <= random's food on that maze.
No constant is changed; no seed is run twice. Different hardware may change floating-point results slightly; the
numbers are reported as measured there.

**Withdrawn 2026-12-23, before any run.** No seed 760-779 was run. Reasons: (1) the owner's linked computer could not
receive the private repository's code, so the run could not happen there; (2) three new candidates (tab, topo,
recurrent) superseded the dream line, and PROTOCOL_LEARNED_MAPS.md measures dqn on twenty fresh mazes anyway.
