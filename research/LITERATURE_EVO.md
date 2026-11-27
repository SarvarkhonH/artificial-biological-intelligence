# Prior-art check — evolution of learning rules and architectures for spiking agents

Done 2026-11-27, before any code or run (Part C of `PROTOCOL_EVO_FEASIBILITY.md`, a draft). Each row was
filled from the paper itself by a reader that fetched the source; rows that rest on an abstract or a search
snippet are marked. About 40 works were looked at. **An absence in this search is not proof of novelty.**
Confavreux et al. 2020, 2023 and 2025 were read as well: none has an agent, a reward or an environment.

## The five properties checked
(a) spiking neurons (LIF, Izhikevich), not rate units or gated recurrent units
(b) local plasticity with a global neuromodulator (three-factor, eligibility trace), no backprop inside life
(c) an evolutionary outer loop that sets the rule and/or the architecture; offspring do not inherit weights
(d) an embodied agent that forages or survives in a maze or grid world, closed loop
(e) the evolved brain learns in environments or tasks never used in evolution, against a frozen-plasticity control

## Closest works
| work | a | b | c | d | e | what is missing | source read |
|---|---|---|---|---|---|---|---|
| Pontes-Filho et al. 2022, NAGI (Frontiers Robotics and AI) | yes, LIF | partial: STDP, no neuromodulator | yes: NEAT, topology and per-neuron rule | partial: 1-sensor food task, cart-pole | partial: held-out gates and pole lengths, no frozen control | dopamine, spatial world, control | full text |
| Bertens & Lee 2020, evolvable neural units (Nature MI; arXiv 1912.07589) | **no**: gated recurrent units | partial: rule implicit in unit weights | yes: evolution strategy | yes: T-maze, food and poison, energy | no | spiking model, explicit rule, held-out, 6 neurons only | arXiv full text |
| Jordan, Schmidt, Senn, Petrovici 2021 (eLife 66273) | yes, LIF in NEST | yes | yes: genetic programming of the rule | **no**: one plastic neuron | same task family only | body, environment, network | full text |
| Lu, Hagenaars, de Croon 2022 (arXiv 2202.12322) | yes | yes | yes: rule form | no: XOR, cart-pole | no | maze, transfer | full text |
| Schmidgall & Hays 2022, Meta-SpikePropamine (arXiv 2206.12520) | yes | yes | **no**: backprop outer loop | partial: cue T-maze | yes | evolution, survival | full text |
| Confavreux et al. 2025 (PLOS CB 1012910) | yes, 10 000 LIF neurons | **no**: unsupervised rule, no reward | yes: CMA-ES | no | negative: complex rules generalised worse | reward, body, task | full text |
| Soltoggio et al. 2008 | no | yes, neuromodulated | yes, with topology | yes: T-maze | no | spiking, held-out | full text |
| Giannakakis et al. 2023 (arXiv 2303.06734) | no | yes | yes | yes: 2D foraging | no | spiking, held-out | full text |
| Yaman et al. 2021 (arXiv 1904.01709) | no: binary units | yes | yes: rule only | yes: grid foraging | no | spiking, held-out, hand-made reward table | full text |
| Polyworld, Yaeger 1994 and later | no in papers; a spiking model exists in the repository | Hebbian | yes: in-world reproduction | yes | no | spiking results, held-out | full text + repo |
| Di Paolo 2003 | yes | STDP | yes | yes: robot phototaxis | not verified | details not verified | abstract only |
| Sinapayen et al. 2020 | yes | STDP | **no evolution run**, conceptual | 1-D robot, prior work | no | everything empirical | full text |
| EvoPlaSNN 2026 (GECCO Companion) | yes | yes | yes | partial: RL maze | unknown; authors call results inconclusive | not verified | snippet only |

## Corrections to claims received before this check
- The eLife 2021 paper is by Jordan, Schmidt, Senn and Petrovici, not "Kaiser et al.".
- Bertens & Lee 2020 does not use spiking neurons and does not produce an explicit local learning rule. The units
  are gated recurrent networks; learning lives in their hidden states; the network has 6 neurons and 48 synapses.
- Sinapayen et al. 2020 contains no evolutionary run.
- Yaman et al. 2021 uses binary units, not spiking neurons.

## What is already done, what is theory only, what was not found
| part of our proposal | status |
|---|---|
| evolving local plasticity rules for spiking neurons | **done** (Jordan 2021, Lu 2022, Confavreux 2025), on single neurons or small networks without a body |
| evolved learning in an embodied T-maze or foraging agent | **done** with rate or gated units (Soltoggio 2008, Bertens & Lee 2020, Yaman 2021, Giannakakis 2023) |
| spiking + evolved rule + embodied | **partly done**, small and easy tasks (NAGI 2022: no neuromodulator, no spatial world; Di Paolo 2003 not verified) |
| genome encodes architecture as well as rule | **done** with rate neurons (Polyworld, Soltoggio 2008) and in NAGI |
| learning on tasks never met in evolution | named an **open problem** by the EPANN review (Soltoggio, Stanley, Risi 2018); shown only with a backprop outer loop (Meta-SpikePropamine) |
| all of (a)-(e) in one system | **not found** in this search |
| open-ended evolution, origin of virtual life | **not achieved by anyone** (Stepney 2025 overview) |

## Negative results that apply to us
- Confavreux et al. 2025: rules from larger search spaces generalised worse than simple ones, and the outer loop
  scaled badly in compute.
- Lu et al. 2022: plain reward-modulated STDP failed standard cart-pole; the task had to be simplified.
- Giannakakis et al. 2023: under noisy reward, evolution drove the learning rate to about zero (no learning).
- NAGI 2022: good solutions already in generation 1; the best food agent did not use its hidden nodes; no
  frozen-plasticity control, so it is unclear how much is learned in life.
- EPANN review 2018: evolved "learning" may be only a switch among a finite set of evolved behaviours.

## Verdict
Between B and C. Most building blocks exist. The conjunction of (a)+(b)+(c)+(d), tested by (e) against a frozen
twin, was not found. It is a narrow gap, an untested combination and not a new direction, and the negative
results above say it is hard. No existing code base can be reused directly: the Bertens & Lee code is not
spiking, and the Jordan et al. code is a single neuron in a 2020 NEST build.

Defensible question for a small experiment: does evolution of a three-factor rule (and later architecture) in
a spiking forager produce a brain that learns, within its life, in held-out mazes and on held-out tasks, better
than its own frozen twin? Part B of `PROTOCOL_EVO_FEASIBILITY.md` already has the frozen twin, the no-learning
control and held-out layouts. No novelty is claimed until a result exists and this table is re-checked.
