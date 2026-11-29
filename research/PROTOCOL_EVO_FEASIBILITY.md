# Protocol — is evolution of the ABI brain feasible and worth it? (speed test first)

Written 2026-11-27 and approved by the owner the same day for **Part A only** (see "Owner's decision" at the
end). It is committed before any speed-test code or run. Part B stays a proposal; no genome, mutation or
reproduction code is written under this approval.
Decision date for the whole ABI project stays **2027-01-05**.

## 0. Scope
- The maze diagnostic (C0-C7, `PROTOCOL_MAZE_SIGNAL.md`, other session) continues on its own. No new mechanism
  is added to the brain before its result.
- This protocol has three parts: A speed test, B minimal evolutionary design (proposal only), C literature check.
- No novelty is claimed anywhere in this file.

## 1. Question
Can a population of ABI brains (spiking, local rules only) be simulated fast enough, on hardware we have or can
rent within budget, to run a small evolution experiment before 2027-01-05? If yes, is it worth doing?

## 2. What is already known (read from existing logs; nothing new was run)
| item | value | source |
|---|---|---|
| maze brain | 648 sensory + 100 motor + 25 interneurons = 773 neurons | `abi/agent.py` Config |
| plastic synapses, maze brain | 648 x 100 = 64 800 | same |
| brain time per world step | 20 ms | `step_ms` |
| one logged maze life | 47-115 s on one core (`steps` = 20 000 per window) | `results/rung1_world/*/results.json` |
| implied speed today | about 170-850 organism-world-steps/s per core (see A0) | derived, not measured |
| bridge life, small brain | about 8 s | `PROTOCOL_FIX_F2A_BA.md` A1 |
| bridge life, 5 330 neurons | about 250 s | same |
| this laptop | Ryzen 7 4800H (8 cores / 16 threads), 16 GB RAM, GTX 1650 4 GB | system query |
| software | numpy, numba, torch CPU build; no CUDA torch, no jax | import check |

Unit used everywhere below: **organism-world-step (OWS)** = one organism advanced by one world step (20 ms of
brain time plus one world update).

## 3. Part A — speed test

### A0. Baseline, current code, no changes
Time the existing maze life (`benchmarks/rung1.py`, arm `ba_intero`) and the existing bridge life on tuning
seeds 100-101, one process, machine otherwise idle. Report OWS/s, the share of time in brain and in world, and
whether the logged `wall_s` covers one window or two. This fixes the reference all speed-ups are measured
against.

### A1. Implementations compared
| id | what | hardware |
|---|---|---|
| I0 | current code, one organism per process | CPU, 1 and 2 processes |
| I1 | batched: P organisms in one array program (numba) | CPU, 2 threads; 8 threads only with the owner's exception to rule 6 |
| I2 | batched, same program on GPU (torch CUDA) | local GTX 1650 first; a rented GPU only as a later, separate decision |

I1 and I2 are new code. They are written only after approval, and only for the brain step plus B+A, which is
the measured hot path. The world stays on CPU in this test; its share of time is reported from A0.

### A2. Workloads
- W-maze: the maze brain (773 neurons, 64 800 plastic synapses), input statistics replayed from a logged life
  (about 155 sensory neurons driven per step), dopamine events at the logged rate.
- W-bridge: the bridge brain without extra channels (about 120 neurons, about 3 200 plastic synapses).
- Populations P = 1, 10, 100, 1 000, 10 000, and 100 000 where memory allows.
- Each point: 2 000 world steps after a 200-step warm-up, 3 repetitions, median reported, min-max shown.

### A3. Measures
1. OWS/s, total and per organism.
2. Neuron updates/s and synaptic events/s, so brains of different size can be compared.
3. Peak RAM and peak GPU memory, and how they grow with P.
4. Real speed-up = OWS/s of the implementation / OWS/s of I0 with 2 processes, same workload.
5. Cost: rental price per hour x hours for the reference experiment in A5 (computed only; nothing is rented).

### A4. Correctness comes before speed
- I1 with P = 1 must reproduce I0 spike for spike on seeds 100-101 (float64). If not, it is a code bug to fix.
- I2 (float32) cannot be bit-identical. It must match I1 on the bridge base task: `correct` >= 0.80 on at
  least 9 of 10 tuning seeds, and mean `correct` within 0.03 of I1.
- A speed number from an implementation that fails this check is not reported as a result.

### A5. Predictions and thresholds, fixed now
Memory, dense float32 weights plus eligibility: about 0.52 MB per maze organism. Predicted: P = 1 000 needs
0.5 GB; P = 10 000 needs 5.2 GB (does not fit the 4 GB GTX 1650); P = 100 000 needs 52 GB (does not fit a
single 24 GB card). So P = 100 000 is expected to be reachable only with the bridge brain. This is a
prediction to check, not a result.

Reference experiment for the threshold (the minimal design of Part B): 6 runs x 10 000 lives x 20 000 steps
= 1.2e9 OWS. To finish in 7 days of wall time it needs **2 000 OWS/s sustained**.

| outcome | condition | consequence |
|---|---|---|
| GO-LOCAL | >= 2 000 OWS/s on this laptop (W-maze), correctness passed | Part B may be proposed for approval on local hardware |
| GO-RENT | local < 2 000, but measured scaling gives >= 2 000 on a rented GPU for <= 100 USD in total | renting is put to the owner as a separate decision |
| GPU NOT WORTH IT | best I2 < 5x the 2-process I0 | stay on CPU; no GPU port is maintained |
| NO-GO | none of the above | no evolution on the maze brain before 2027-01-05; fallback below |

Fallback if NO-GO: the same design on bridge tasks only (life about 8 s), reported as a weaker test, or stop.

Honest prior from the numbers in section 2: two CPU processes give roughly 350-1 700 OWS/s today, so the
threshold may be reachable without any GPU. The test is there to replace this estimate with a measurement.

### A6. Limits of the speed test
- At most 4 hours of machine time in total, run when the diagnostic of the other session is not running
  (a shared CPU distorts timings).
- No tuning of brain constants. No learning result is drawn from these runs.
- Installing CUDA torch (about 2.5 GB download) needs the owner's explicit yes.

## 4. Part B — minimal evolutionary design (proposal; not started; needs its own approval after Part A)

### B1. Principle
Evolution is the outer loop and only writes the genome. Inside a life the brain learns with local rules only,
as now. Offspring inherit the genome, never the learned weights (no Lamarckian shortcut).

### B2. Genome, in three levels, introduced one at a time
| level | genes | examples | when |
|---|---|---|---|
| G1 parameters | about 12 real numbers | `tau_c`, `tau_d`, `a_plus`, `a_minus`, `da_food`, `da_pain`, `baseline_tau`, A's sum target k, `w_max`, `motor_bias`, `motor_sigma`, `w_inh` | first |
| G2 architecture | about 8 numbers | neurons per channel, per motor pool, per inhibitory pool; hidden layer size and fan-in; direct pathway on/off; connection density per pathway; which senses reach which pool | only if G1 evolves anything |
| G3 rule form | about 10 coefficients | weights of a fixed family of local terms: pre trace, post trace, pre x post, each with or without dopamine gating, plus a heterosynaptic term | only if G2 is done and time remains |

Every G3 term uses only quantities available at the synapse plus one global neuromodulator. Backprop cannot be
expressed in this family, by construction. Each gene has a range fixed before the run; positive quantities
mutate in log space.

### B3. Life, death, reproduction, selection
- Life: one maze window of 20 000 steps in a layout drawn from the training set.
- Death and fitness: the organism's own energy decides. Fitness = steps survived before the energy store is
  empty, with faints as the tie-breaker. No task-specific score is added.
- Reproduction: the top 20% each leave 5 mutated offspring; no crossover in the first version.
- Mutation: each gene with probability 0.2, Gaussian step of 10% of its range.
- Population 200, 50 generations = 10 000 lives per run. 3 independent runs.
- This is generational selection in a single-agent world. Organisms sharing one world (competition, births
  inside the world) needs a multi-agent world and is out of scope before 2027-01-05.

### B4. Controls, 3 runs
- No learning: the same loop with plasticity off during life. Shows whether evolution used learning or only
  inborn reflexes. This is the control included in the 6 runs of A5.
- Drift (parents chosen at random) shows what selection adds. It is run only if time remains after the six
  runs, and is reported as extra.

### B5. Generalisation, so that evolution cannot only fit one task
- Training layouts: maze seeds 1000-1099. Held-out layouts 2000-2019 are never used in selection.
- Held-out conditions: smell off; a larger maze (21 x 21).
- Transfer: the evolved genome on bridge tasks never used in selection (base, F2a j = 2, F3 n = 8).
- Evaluation seeds 0-9 stay untouched until one final run of the final genome.

### B6. Criteria, fixed now
Evolution WORKS when, for the best genome of at least 2 of 3 runs:
1. on held-out layouts, the learning brain has fewer faints than its own frozen twin on >= 8 of 10 seeds;
2. its last-quarter faint rate is below its first-quarter rate on >= 8 of 10 seeds (it learns within a life);
3. it beats the best genome of the no-learning control on held-out layouts on >= 8 of 10 seeds.
Reported, not deciding: transfer to bridge tasks, genome diversity over generations, which genes moved.

### B7. Stop criteria
- Part A gives NO-GO and the fallback is declined: stop, write the negative result.
- After 20 generations no run is better than generation 0 on training layouts: stop that level, add no genes.
- Criteria B6 not met by 2027-01-05: reported as not met. The project is not extended to rescue it.

## 5. Part C — literature check (before any claim; planned, not done)
Question: what is already shown about evolving learning rules or architectures for neural agents, and where
exactly would this work differ, if anywhere?

Works to read first. This list is from memory and each entry must be verified against the source:
- Artificial life with learning agents: Polyworld (Yaeger 1994), Geb (Channon), Tierra (Ray 1991), Avida
  (Lenski et al. 2003), "Computational Life" (Aguera y Arcas et al. 2024).
- Evolved plasticity: Floreano & Urzelai 2000; Niv et al. 2002; Soltoggio et al. 2008; the review "Born to
  learn" (Soltoggio, Stanley, Risi 2018); Najarro & Risi 2020.
- Spiking networks specifically: Di Paolo 2003; Jordan et al. 2021 (evolving interpretable plasticity rules
  for spiking networks); Schmidgall 2020; Confavreux et al. 2020.
- Open-endedness: Stanley, Lehman, Soros; POET.

Prior expectation, stated honestly: evolving plasticity rules for spiking networks has already been done
(Jordan et al., Schmidgall). "Evolved local rules in a spiking brain" is therefore NOT expected to be new as
such. Any difference would be narrower, for example the combination with survival in a maze and held-out
transfer, and it may not exist.

Method: at most 3 hours. Every row of the table is filled from the paper itself, with a link. Comparison
axes: spiking or rate neurons; rule local or not; neuromodulated or not; embodied survival or supervised task;
what the genome encodes; held-out generalisation tested or not; scale. Output: `research/LITERATURE_EVO.md`,
closing with one paragraph: "difference found" or "no difference found".

## 6. Order and dates
| step | needs | latest end |
|---|---|---|
| C literature check | approval of this file | 2026-12-01 |
| A0 baseline timing | approval | 2026-12-01 |
| A1-A5 batched CPU and local GPU | approval; CUDA install yes/no | 2026-12-06 |
| decision GO / NO-GO | results of A, C and the maze diagnostic | 2026-12-07 |
| B, level G1 only | separate approval | 2026-12-28 |
| held-out runs, seeds 0-9, write-up | | 2027-01-04 |

By 2027-01-05 the project is judged on: learning in the maze shown or not; technical feasibility of the
evolutionary prototype measured; results checked on independent seeds. If these are not met, the project is
not widened.

## 7. Decisions needed from the owner
1. Approve this protocol, or change it.
2. Rule 6 (at most 2 processes): allow up to 8 threads for the short timing runs of A1 only? Default: no.
3. Install CUDA torch on this laptop for I2? Default: no; I2 is then skipped and reported as not measured.
4. Nothing is rented or bought under this protocol.

## 8. Owner's decision, 2026-11-27 (recorded before any speed-test code or run)
Approved: continue; run the speed test first. Part C is done (`research/LITERATURE_EVO.md`). The owner's
conditions, which override the text above where they differ:
1. Baseline measured on the current ABI code, unchanged.
2. CPU and the existing GPU (GTX 1650) compared as fairly as possible: the same batched program, the same
   precision, the same library build, on both devices.
3. Scaling measured over neurons, synapses and organisms.
4. Recorded: steps per second, memory, bottlenecks.
5. Time for 1 million, 100 million and 1 billion organism-world-steps computed from measured rates only.
6. Every point repeated (3 repetitions), with min-max shown.
7. No genome, mutation, reproduction or long-simulation code now. First one organism must be shown to learn.
8. The maze diagnostic C0-C7 is not disturbed and its results are kept.
After the test: hardware enough -> continue the individual-learning stage; hardware limited -> optimise the
model and simulator; GPU gives no gain -> no money for GPU.

Changes to Part A made now, before any code, and why:
- **A2 workload.** Inputs are synthetic instead of replayed from a logged life: each world step 155 of the 648
  sensory neurons (same proportion at other sizes) get the agent's sensory current, motor neurons get the
  agent's noise current, and dopamine pulses arrive at a fixed rate. Reason: one input generator can serve all
  sizes and both implementations; replay exists only for one size.
- **A1 implementations.** I1 and I2 are one batched program (torch), run on CPU and on GPU. I0 is the current
  numba code. Reason: condition 2 above. The batched program covers the sensory -> motor brain with
  interneurons, dopamine-gated eligibility, and the B and A steps.
- **A1 threads.** CPU runs use 2 threads (rule 6). No exception is taken.
- **GPU software.** CUDA torch is installed into a separate virtual environment outside the repository, in a
  build that works with the installed driver (457.49). The driver and the project environment are not changed.
- **Scaling over size.** Brain sizes 0.25x, 1x and 4x the maze brain in neurons (16x steps in synapses), plus
  the bridge-size brain.
- **A6 shared machine.** The diagnostic C0-C7 occupies 2 of 8 cores until about 05:00 on 2026-11-28. A first
  pass is run beside it and marked "shared machine"; the reference points are repeated on the idle machine
  and both are reported.
- **A4 unchanged.** Correctness is checked before any speed number is reported.
