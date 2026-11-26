# Protocol — sparse random expansion layer (mushroom-body / Kenyon-cell style)
(pre-registered 2026-11-26, before the code exists and before any run)

## Why
- `RESULTS_FIX_F3_PAIRS.md`: B+A learns the bridge task with up to 128 noise channels (10/10), but FAILS the base
  task with no built extra channels (learn 0.50, 0.63 on seeds 100-101): mechanism A holds each motor neuron's
  input sum at its birth value (80 inputs x 0.05 = 4), so one cue can only reach a mean weight of 0.10.
- `RESULTS_RUNG1_WORLD.md` D3: in the maze B+A keeps weights selective but nothing steers (sum 32 per motor neuron,
  648 sensory neurons, ~155 lit per step, 2 neurons per vision channel; action shares 0.195-0.203).
- Insects learn odour -> action through a sparse random expansion with fixed input weights and plastic output
  synapses only: Sanda, Skorheim & Bazhenov 2017 (PLoS Comput Biol; 7x7 view -> 784 cells, 9 random inputs each,
  rewarded STDP on hidden -> output only, normalisation on both sides, learning collapses below fan-in 4);
  Ardin et al. 2016 (ant: 360 -> 20 000, fan-in 10, ~1% active); Dasgupta et al. 2017 (fly: 40x, ~6 inputs,
  top 5% active).

## Hypothesis
A large layer H of conjunction cells, each active for a few % of inputs, (1) gives mechanism A a reservoir (many
H -> motor synapses per motor neuron, most silent on any one input), and (2) gives each input pattern its own small
set of cells, so the reward can be credited to a pattern instead of to all lit channels.

## What is built (`abi/expand.py`; all neurons Izhikevich from `abi/net.py`; local rules only, no backprop)
- Sensory neurons and motor pools (+ the fixed lateral inhibition between pools) exactly as the bridge brain
  (`abi/bridge.py`, frozen operant `Config`) or the maze agent (`abi/agent.py` with the D3 config of `abi/agent_ba.py`).
- H: `n_h` RS neurons. Each draws `f` distinct sensory NEURONS at random (seeded stream `expand.wiring`) and gets a
  FIXED excitatory synapse of weight `w_in` from each. (Neurons, not channels: the base task has only 2 channels, so
  "f distinct channels" is impossible there; in the maze this weights scalar channels by their 8 neurons.)
  `w_in` (and, if needed, a fixed FS inhibitory pool driven by H that inhibits H) set so a cell fires only when most
  of its f inputs are on. Target: 2-5% of H spike in a trial / step. The actual fraction is measured and reported.
- Plastic: H -> motor only, all-to-all, initial weights i.i.d. U(0, `w_h_init`) in ONE call (no reflex). No
  sensory -> motor synapses. Dopamine-gated STDP as in the parent brain, plus mechanism B (eligibility onto
  non-chosen pools set to 0 after the choice window) and mechanism A (per-motor-neuron input-sum normalisation to
  the birth sum), each exactly as in `abi/fix_f3.py`. Optional (only if needed while debugging, reported):
  output-side normalisation after Sanda (a cell's rewarded increments divided by its outgoing total / initial).
- Free constants (n_h, f, w_in, inhibition, w_h_init, output-side norm on/off) are chosen on seeds 100-101 only,
  then frozen in code and committed BEFORE the reported runs.

## Conditions and order (stop at the first step that clearly fails)
1. Bridge base task, NO built extra channels (where B+A fails): arm `external` and arm `off` (plasticity off).
2. Bridge F3, n = 128 noise channels (128 built, all active): arm `external`.
3. Only if 1 and 2 pass: the maze (`benchmarks/rung1.py` life, 20 000 steps per window), arm `ex_intero` vs its
   frozen copy `ex_frozen` (plasticity off), paired by seed.

## Seeds — these are TUNING seeds; nothing here is an evaluation
Debugging on seeds 100-101 (and 102 if needed). Reported runs: seeds 100-109, constants frozen, `--workers 1`.
Evaluation seeds 0-9 are NOT run in this protocol. A pass here licenses a separate evaluation protocol, nothing more.

## Criteria (fixed now)
- Bridge step passes: `correct` (last 100 choices of `learn`) >= 0.80 on >= 8 of 10 seeds. `off` must stay at
  chance: mean `correct` <= 0.60 and no seed >= 0.80. `reversal` reported, does not decide.
- Maze step passes: `ex_intero` has fewer faints / 1k (smell on) than `ex_frozen` on >= 7/10 seeds AND a negative
  mean paired difference. Also reported: food / 1k, winner share, action shares, motor spikes / step, H active
  fraction, energy bill.

## How the result will be read (written before seeing it)
- Step 1 passes: the reservoir limit of A is removed by the expansion. Step 1 fails: expansion is not enough for a
  two-cue task; report why (active fraction, weights) and stop.
- Step 2 passes too: the expansion keeps B+A's noise robustness. Fails: report the cue-cell fraction of H.
- Maze passes on tuning seeds: write an evaluation protocol (seeds 0-9, one run). Maze fails: the bottleneck is not
  input crowding/reservoir (left candidates: rare and delayed reward, credit over a chain of actions).
