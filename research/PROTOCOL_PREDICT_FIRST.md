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

## FINAL version of step 1 (2026-12-23), written after development on debugging seeds 900-902 only and before any
## run on seeds 700-709. Owner: "Hammasini hoziroq o'zing aniqla". This replaces the draft's step 1 where they differ.

**What step 0 and development changed (all found on seeds 900-902, with the world's truth used only as answer key):**
- One look is ambiguous (step 0), and a faint moves the animal to a random cell. So the creature needs path
  integration plus a way to re-find itself: a look-around (12 headings) compared with stored look-arounds.
- A look-around from a spot 0.2 cells away matches a wrong place about half the time; from the exact same spot it is
  reliable. A step is 0.4 cells, so two lives share a lattice only if their starting cells are an even number of
  cells apart. The creature therefore keeps up to 4 separate maps (one per lattice) and joins pieces only on an
  exact match (TAU = 1e-6) that survives a checking walk ("if I am where I think, there I should see X").
  Truth check on seed 900: 98-99% of the largest map's places within 0.45 cells of the truth.
- Constants fixed now: TAU 1e-6, HUNGRY 0.7 (seeks food below this energy), look-arounds at lattice cell centres
  and their 4 neighbours. Code: `abi/mapper.py`, `benchmarks/tolman0.py`.

**Schedule:** phase A 20 000 steps, no food (checked: `python -m benchmarks.tolman0 check`: 0 eaten, none seen;
with food on, an oracle eats 3 of 3). Then the animal is put at a random cell and told it was carried; food
appears. Phase B 5 000 steps. Score = food eaten in phase B.

**Arms** (seeds 700-709, each once): `map_A` (lived phase A); `map_noA` (a new creature with empty memory in an
identical copy of the world at the start of phase B); `lin_A` (linear Sarsa(lambda), R-abi, no faint flag, learning
through A and B); `random`. The draft's oracle arm is not run (reported as not done).

**Pass (latent learning), unchanged from the draft:** `map_A` eats more than `map_noA` on >= 8/10 seeds with the
paired 95% CI above 0, **and** more than `lin_A` on >= 8/10 seeds.

**Stated limits:** the creature is a designed program at the level of places and links, not spiking neurons and not
a learned predictor of raw senses; its path integration is exact because this world has no motor noise; the rules
for exploring and for seeking food are written by hand. Seeds 700-702 were used in step 0 for a random-walk
measurement only; no creature was developed or tuned on 700-709. Debugging seeds 900/901 gave map_A 17/16,
map_noA 13/12, lin_A 0/0, random 1/3 (not evidence).

## Step 2 (2026-12-23): Tolman-0 with ONE map at cell level. Written before any run on seeds 720-729.
Owner: "Keyingi qadamga o't ... agentlar ishlat". Step 1 failed its rule (7/10); post-hoc reading: four separate
lattice maps, incomplete after 20 000 steps. Two fixes were developed in parallel by two agents on debugging seeds
900-909 only (world truth used only in diagnostics):
- A, registering the lattice maps to each other (branch `agent/registration`, 1c76f26): registrations 149 correct,
  0 wrong, 17 uncheckable, but map_A > map_noA on 6/10 dev seeds (7/10 before). **Not taken forward.**
- B, places are whole cells, so every life shares one grid (branch `agent/cellmap`, 2697301, `abi/cellmap.py`):
  map_A > map_noA on 10/10 dev seeds (means 16.3 vs 13.5; five wins by a single food); 723 joins, 2 wrong;
  phase-A floor coverage 0.90 on average, but 0.42 and 0.68 on two seeds. **Taken forward, unchanged.**
I re-ran B on seeds 900 and 905 and got the agent's numbers (18/15 and 17/11).

**Registered test:** `python -m benchmarks.tolman0 run --agent cell --seeds 720 ... 729`, each seed once. Same
schedule, arms and rule as step 1: `map_A` beats `map_noA` on >= 8/10 seeds with the paired 95% CI above 0, and
beats `lin_A` on >= 8/10. Constants are those in 2697301 (K_PANO2 12, K_PANO 24, K_TOPO 48, RIVAL 0.5, TAU, HUNGRY);
they were fitted on seeds 900-909, which is why the test uses seeds never run before.

**Limits stated now:** as step 1, plus: the creature assumes walls are whole cells on a unit grid and reads the
distance to the wall ahead to mark a row of open cells (designed-in knowledge of this world); a wrong join cannot be
undone; dev wins were small, so a pass on 720-729 is not expected with confidence.
