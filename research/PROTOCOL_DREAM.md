# Protocol: a creature that learns its own model of the world and practises in it ("dream")

Written 2026-12-23 before the code and before any run. Owner approved in chat ("Ha"). This drops ABI's rule 3
(no backprop) for this line of work: the ten-ways test (RESULTS_TEN_WAYS.md) found no local-rule learner above
random, and the owner was told so. The goal is unchanged: no LLM, learning only from the creature's own life.

**Idea.** In the ten-ways test the hand-written map led (16.0) and DQN was the only general learner that worked
(10.4). `dream` = DQN plus a world model it learns itself: a network that predicts the next sensation from the
present sensation and an action. Between real steps the creature takes remembered moments, imagines trying OTHER
actions there, and learns from the imagined outcome (Dyna, Sutton 1991; replay in the hippocampus is the analogy).
The reward in imagination is the creature's own internal signal (energy gain, pain) read off the imagined sensation.

**Arms** (one 25 000-step life in the C0 maze with food, as in ten-ways; seeds **750-754**, each once):
- `dqn` baselines DQN, 1 learning update per step (as in ten-ways).
- `dqn_replay` the same with 4 updates per step: the control for "just more replay".
- `dream` 1 real update + 3 imagined updates per step; model = MLP 256-256 predicting the change of the recoded
  observation, trained 1 batch per step, imagination starts at step 3 000; imagined transitions are 1 step long
  with a uniformly random action. Everything else as `dqn`.
- references: `map`, `random`.
Constants are fixed here. Debugging seeds 900-902 are used for crash and sanity checks only.

**Score** food eaten in the last 5 000 steps (and faints), as in ten-ways.

**Registered readings.**
- "The learned model helps": `dream` ahead of `dqn_replay` on 5/5 seeds.
- "Dreaming beats plain DQN": `dream` ahead of `dqn` on 5/5 seeds.
- Anything less is reported as not shown. No constant is changed after a run; no seed is run twice.

**Limits.** One world, five seeds, one life length. A learned one-step model of 297 numbers is crude; if `dream`
fails, that says this simple version fails, not that learned models cannot work.
