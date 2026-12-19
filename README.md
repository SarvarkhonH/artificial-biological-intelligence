# ABI — Artificial Biological Intelligence

**Not a next-token predictor.** ABI is an attempt to grow intelligence the way biology does: spiking neurons,
synapses that learn by local biological rules, needs (hunger, pain) that make learning necessary, and a body
that lives in a world. No datasets, no pretrained models, no backpropagation.

> ## ⚠️ Status (2026-11-29): this architecture is **archived**
>
> Spiking neurons, STDP and dopamine — including the maze track — are no longer being developed. The code and
> all results are kept. The wider research goal continues separately.
>
> - ABI learned a simple two-cue, two-action task and its reversal (10/10 seeds; 0/10 with plasticity off).
>   That reproduces a known effect.
> - **ABI was never shown to learn to find food in the maze.** The one confirmed maze result is narrow: fewer
>   wall bumps, mostly from moving forward less.
> - This does **not** prove that ABI cannot learn the maze. The cause was never found.
>
> **This branch (`main`) is the state before archiving. For the full record — every result, the mistakes, the raw
> data and its hashes — read the [`archive/open-record`](../../tree/archive/open-record) branch, starting with
> [OPEN_RECORD.md](../../blob/archive/open-record/research/OPEN_RECORD.md) and
> [why the maze track was archived](../../blob/archive/open-record/research/ARCHIVE_MAZE.md).**
>
> What is below is what had been measured by 2026-10 — nothing more. We do not claim human-level,
> ChatGPT-level or rat-level intelligence. Every claim in this repository is tied to a test or an experiment
> you can run yourself.

## Why
Large language models learn the *statistics of text* about the world. They have never touched it.
A brain learns the world itself, through its own senses and actions, continuously, for its whole life,
on ~20 W. ABI asks whether that recipe can be rebuilt in software — and measures every step against biology.

## Principles
1. **Biological substrate.** Izhikevich spiking neurons; synapses change only by local rules: spike-timing
   dependent plasticity (Bi & Poo 1998) and dopamine-gated three-factor learning (Izhikevich 2007).
2. **Energy is counted like a brain counts it**: spikes and synaptic events.
3. **Add, never overwrite.** New knowledge must not erase old knowledge.
4. **Needs, body, world.** Reward is never given by the world; hunger and pain are felt by the organism.
5. **Every component first reproduces a known biological result**, then it may be used.
6. **Honest science**: baselines, ablations, an omniscient "oracle" to prove a task is solvable, failures logged.

## What exists and is verified
| Component | Verified by |
|---|---|
| Spiking neurons (RS, IB, CH, FS, LTS cells) | spike counts within 8% of a 0.01 ms reference integration (`tests/test_abi.py`) |
| STDP | pre-before-post potentiates, post-before-pre depresses, fading with \|Δt\| (Bi & Poo 1998 shape) |
| **Distal reward** (Izhikevich 2007): dopamine arriving 1–3 s after one specific pre→post spike pairing finds that synapse among ~80 000 | 60 simulated min × 3 seeds: target synapse ends in the top 0.32% / 0.00% / 0.06% (one seed: the strongest synapse, at the maximum); same dopamine at random times: 60% / 11% / 30% (`python -m abi.distal_reward`) |
| Cortical sheet (800 excitatory + 200 inhibitory neurons, 100k synapses) | ~0.9 Hz spontaneous rates; runs ~14× faster than real time on one laptop core |
| 2D world (mazes, food, hazards, 32-ray egocentric vision, smell, touch, metabolism) | no privileged information leaks (translation/rotation tests), ~21k steps/s |
| 3D world in MuJoCo physics (wheeled rat-bot, eye camera, whiskers) | same contract and leak tests as 2D |
| Eight rat-cognition benchmarks + omniscient oracle + baselines | oracle passes every solvable test; random and smell-reflex agents fail |

## What we learned before ABI (the "Kalamush" phase)
See [`research/LESSONS_FROM_THE_RAT.md`](research/LESSONS_FROM_THE_RAT.md) — including the finding that an
apparent "learn → forget" oscillation was not forgetting at all, but an agent camping at one food source in a
world that rewarded camping.

## Run it
```bash
python -m pip install numpy numba matplotlib pillow pytest mujoco
python -m pytest -q
python -m abi.distal_reward --minutes 60 --seeds 0 1 2      # dopamine finds one synapse among ~80 000
```

## Roadmap
**Archived — no further steps are planned.** Kept for the record: see [`ROADMAP.md`](ROADMAP.md). The rule was
that each step must reproduce biology first, then solve a task, then be measured against baselines and its own
energy bill.

## License
MIT — see [LICENSE](LICENSE).
