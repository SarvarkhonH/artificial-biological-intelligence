# Protocol (DRAFT, not yet approved): prediction first, reward second

Drafted 2026-12-21 after the owner's instruction to rethink the whole approach. Branch `predict-first`, from
`reopen/td-critic` (f9296bb). **Nothing here is run until the owner approves the criteria below.**

## Why the old path is judged wrong (from our own measurements, not opinion)
- Every ABI brain so far learned from **reward only** (dopamine x STDP). In the C0 maze food arrives on ~0.06% of
  steps. A linear TD learner fed the same signals needs ~500 000 steps (RESULTS_TD_CRITIC.md, Q2: 10/10 at 500k,
  5/10 at 20k). The learning signal is starved: one scalar, almost always zero.
- Every step also delivers a full observation (~70 channels). None of the brains used it as a teaching signal.
- A rat does: it learns the layout with no reward at all, then uses it at once when food appears (Tolman & Honzik
  1930, latent learning). A reward-only learner cannot show this by construction.

## Hypothesis
A brain whose main learning is **predicting its next sensation** (local rules, no reward, no backprop), with reward
only marking what is good and replay spreading that mark over the learned map, learns the maze from far fewer
rewarded steps than a reward-only learner.

## Step 0 (measurement only, no agent): is the map learnable from the senses?
With the world's true state as oracle: count distinct observations vs distinct (cell, heading) states in C0, seeds
700-702. Report the aliasing ratio. If most states share observations, the agent needs sequence context
(clone-style states, George et al. 2021); the design below changes before any run.

## Step 1: Tolman-0 (latent learning)
- Phase A, 20 000 steps, **no food in the world** (switch to be added; checked with oracle and camper first).
- Phase B: food appears; 5 000 steps, learning on.
- Agent `map`: (1) sparse state code from the observation; (2) transition memory: Hebbian link code(t) -> code(t+1)
  per action (pre trace x post x own action: three-factor, local); (3) on food, replay spreads value backwards over
  the stored links during pauses; (4) action = the one whose predicted next code has the highest value, plus noise.
- Arms, seeds 700-709, each once: `map` with phase A; `map` without phase A (empty map at food onset); LIN
  Sarsa(lambda) reward-only with phase A; random; oracle (upper bound).
- **Pass (latent learning):** in phase B, `map` with phase A collects more food than `map` without it on >= 8/10
  seeds, paired 95% CI excluding 0, **and** more than LIN on >= 8/10 seeds.
- Energy bill and failures reported as in CLAUDE.md. No constant changed after a run; no seed run twice.

## Stated limits
- This is one rat result out of many; passing it is not "real AI". Failing it is informative: it says the
  bottleneck is state aliasing or the map rule, and which.
- Q3 of PROTOCOL_TD_CRITIC.md stays pending as the reward-only baseline; it is not cancelled by this draft.
