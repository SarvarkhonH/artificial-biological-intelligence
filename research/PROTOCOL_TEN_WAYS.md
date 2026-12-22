# Protocol: ten ways to a creature without an LLM, one common test

Written 2026-12-23 before the code and before any run. Owner: "LLM siz AI uchun 10 yo'llarni o'ylab top va sinab ko'r".

**Question.** Which of ten different non-LLM approaches lets a creature live better in the same world, learning
only from its own life?

**Test (the same for all).** One life of 25 000 steps in the C0 maze with food present from the start (3 sites,
regrowing after 300 steps). No resets except the world's own faint rule. The creature gets only the observation
vector. Reward-driven learners get ABI's own internal signal (R-abi: energy gain and pain), never the world's flags.
Score = **food eaten in the last 5 000 steps** (what the creature has become), with faints in the same window.
Seeds **740-744**, each once, never used before.

**The ten (constants fixed here; nothing is tuned on 740-744):**
1. `reflex` innate smell reflex (baselines/smell_reflex.py, defaults). No learning.
2. `evolved` an evolved fixed reflex: linear policy on the recoded observation, OpenAI-ES (population 16, 40
   generations, 1 500-step lives in a copy of the same maze, sigma 0.1, lr 0.05, fitness food - 0.2 x faints).
   Learning across generations only; the test life itself is unlearned.
3. `lin` linear Sarsa(lambda), reward only (alpha 0.03, the committed S20 setting).
4. `curious` the same learner plus a novelty bonus 0.1 / sqrt(count) on a 12-bit random-projection hash of the view.
5. `dqn` deep Q-network with replay (baselines DQN, committed S20 setting).
6. `episodic` episodic control: remembers, for a 14-bit hash of the view and each action, the best 50-step
   discounted return ever seen (gamma 0.97), acts greedily on it (epsilon schedule as `lin`).
7. `spiking` ABI's spiking brain, STDP x dopamine (arm exd_intero, as archived).
8. `spiking_td` the same brain with dopamine = learned TD error (benchmarks/td_q3.make "td_intero").
9. `map` path integration + lattice map + food memory (abi/mapper.py, as in Tolman-0 step 1).
10. `cellmap` one map at cell level (abi/cellmap.py, as in Tolman-0 step 2).
Reference: `random`.

**Reading, fixed now.** An approach "works here" if it eats more than `random` on 5/5 seeds. Approaches are ranked
by mean food; a difference between two approaches is called real only if one is ahead on 5/5 seeds.

**Limits.** One small world and one life length: a ranking here says nothing about other worlds or longer lives
(the linear learner needed 500 000 steps in RESULTS_TD_CRITIC.md). 7-8 are shown at 25 000 steps only. 9-10 are
hand-written programs; 1 is an innate rule; 2 was optimised on the test maze itself. Five seeds is a small sample.
