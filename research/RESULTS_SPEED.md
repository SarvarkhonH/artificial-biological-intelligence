# Results — speed test (Part A of the evolution feasibility protocol)

Protocol: `research/PROTOCOL_EVO_FEASIBILITY.md` (commit `9b0687f`, section 8 = the owner's conditions).
Code: `benchmarks/speed.py`, tests `tests/test_speed.py`. Measured 2026-11-27 on the owner's laptop: Ryzen 7
4800H (8 cores / 16 threads), 16 GB RAM, GTX 1650 4 GB (driver 457.49).
No learning result is drawn from these runs. No genome, mutation or reproduction code exists.

**The main tables were taken on a shared machine**: the maze diagnostic C0-C7 was using 2 cores the whole
time. The reference points were repeated on the idle machine on 2026-11-28; see "Idle-machine repeat" below.
The GO-LOCAL outcome did not change, but see the correction.

**Correction (2026-11-29). UNVERIFIED, not to be used as evidence for a hardware decision** until they are
measured again under checked conditions:
- the two-process "idle" rates, **712** (maze) and **5 700** (bridge) OWS/s;
- what is computed from them: the **5.4x** and **5.3x** GPU ratios, the **16-day** estimate, and the +11% and 0% changes.

Why: just before those two runs, the process check used `tasklist`, which Git Bash does not have. Its "0" was the
error, not a count. The runs may have been on an idle machine, but nothing shows it. Nothing was measured again
for this correction. Details are in "Idle-machine repeat".

Unit: **OWS** = organism-world-step = one organism advanced by one world step (20 ms of brain time).
Every point: 3 repetitions after a warm-up; median, with [min-max].

## Run registry
| what | command | output |
|---|---|---|
| correctness | `python -m benchmarks.speed check` (both environments) | printed, see below |
| A0 baseline | `python -m benchmarks.speed a0 --steps 5000 --reps 3` | `results/abi_speed/a0_shared.json` |
| CPU sweep | `python -m benchmarks.speed sweep --tag cpu-shared` | `results/abi_speed/20261127-204450-cpu-shared` |
| remaining CPU points | `python -m benchmarks.speed point ...` one by one | `results/abi_speed/extra_cpu_shared.log` |
| GPU points | same, `--device cuda`, CUDA environment | `results/abi_speed/gpu_shared.log`, `gpu_maze_*.log`, `gpu_bridge_30000.log` |
| two CPU processes at once | two `point --impl ref` started together | `results/abi_speed/ref2_*.log` |

Software: current code = numba 0.68.1 on Python 3.11. Batched program = torch 2.7.1+cu118 for GPU and for
the CPU points compared with it (same build), in a separate environment `Desktop\abi-gpu-env`; the project
environment and the GPU driver were not changed. The CPU sweep used the project's torch 2.15.0+cpu.

## Correctness first (A4)
- Batched program, float64, 1 organism, against the current code on identical inputs: the same action and the
  same motor spike counts in 1 000 of 1 000 world steps (maze brain) and 200 of 200 (bridge brain); largest
  weight difference 1.6e-15. Passed.
- float32, CPU and GPU, against the current code: the same action in 300 of 300 steps, 7 050 motor spikes in
  both, weight correlation 1.000, largest weight difference 0.006.
- Deviation from A4: the registered float32 check (bridge base task, `correct` >= 0.80) was not run, because
  the batched program has no task loop. The check above replaced it. It is stricter on spikes, but it says
  nothing about a full learning curve in float32.

## A0 — the real lives, code unchanged
| life | measured | rate |
|---|---|---|
| maze, `ba_intero`, seed 100, 2 x 5 000 steps | 3 runs | 299, 394, 392 OWS/s (the first includes one-off compilation) |
| bridge `base`, seed 100, 2 000 trials | 5.5-5.8 s | about 350 trials/s |

Where the time goes in a maze life (profiler, 2 x 500 steps): brain simulation 55%; the rest of the agent's
step (the B and A steps and input handling, in Python) about 35%; the world 8%.

## Current code: scaling with brain size and with organisms (1 process)
| brain | neurons | plastic synapses | OWS/s, 1 organism | synaptic events per OWS |
|---|---|---|---|---|
| bridge | 130 | 3 200 | 3 850 [3 800-4 043] | 1 686 |
| quarter | 192 | 4 050 | 3 087 [3 065-3 139] | 1 952 |
| maze | 773 | 64 800 | 335 [327-340] | 32 032 |
| x4 | 3 092 | 1 036 800 | 21 [21-21] | 530 247 |

- Cost follows synapses, not neurons: 16x the synapses costs 9-16x the time.
- Organisms: maze brain 395 OWS/s at 10 organisms and 403 at 100; bridge brain 3 616 and 3 545. The cost per
  organism does not change with their number.
- Two processes at once: maze 321 + 319 = **640 OWS/s**; bridge 2 936 + 2 779 = **5 715 OWS/s**. This is the
  reference "I0 with 2 processes".
- Memory: about 4.7 MB of RAM per maze organism (568 MB for 100).

## Batched program: CPU (2 threads) against GPU, float32, the same build
| brain | organisms | CPU OWS/s | GPU OWS/s | GPU memory |
|---|---|---|---|---|
| maze | 1 | 42 | 8 | 9 MB |
| maze | 10 | 215 | 80 | 19 MB |
| maze | 100 | 364-434 | 806 [787-868] | 115 MB |
| maze | 1 000 | 327 | 4 025 [4 023-4 025] | 1 084 MB |
| maze | 2 000 | not run | **4 150** [4 148-4 150] | 2 151 MB |
| maze | 2 500 and more | not run | out of memory | |
| bridge | 1 000 | 3 416-4 201 | 8 829 | 71 MB |
| bridge | 10 000 | 2 531 | 30 675 | 633 MB |
| bridge | 30 000 | not run | **31 588** [31 583-31 599] | 1 874 MB |
| bridge | 100 000 | not run | out of memory | |
| quarter | 1 000 | 3 122 | 8 690 | 93 MB |
| quarter | 10 000 | not run | 21 505 | 834 MB |
| x4 | 10 | 32-50 | 86 | 171 MB |
| x4 | 100 | 52 [42-58] | **510** | 1 625 MB |

(Where two CPU values are given, the first is torch 2.7.1 and the second torch 2.15.0.)

- **CPU batching does not help.** Its best rate for the maze brain (434) is no better than one process of the
  current code (335-403). The current code only touches synapses that see a spike; the batched one is dense.
- **GPU**: below about 100 organisms it is slower than the CPU, because each world step has a fixed cost of
  about 0.12 s (200 small operations). It pays off only with large populations and saturates at about 4 150
  OWS/s for the maze brain.
- **Real speed-up of the GPU over the current code with 2 processes**: maze 4 150 / 640 = **6.5x**; bridge
  31 588 / 5 715 = **5.5x**; x4 brain 510 / about 42 = about 12x (the x4 two-process figure is 2 x 21, not
  measured).
- **Memory limits on this 4 GB card**: about 1.08 MB per maze organism, so at most about 2 000 maze organisms;
  about 0.06 MB per bridge organism, so at most about 30 000; about 16 MB per x4 organism, so about 100-200.
  The prediction "10 000 maze organisms do not fit" held; the prediction of 0.52 MB per organism was too low
  by a factor of 2 (temporary arrays). 100 000 organisms were not reached at any size.
- **Bottlenecks in the batched program** (maze brain): at 1 000 organisms on GPU, neuron integration 61%,
  current propagation 18%, plasticity 17%, B and A 4%. At 100 organisms on CPU: 42%, 31%, 21%, 5%.

## Time for 1 million, 100 million and 1 billion organism-world-steps (from the measured rates)
| brain | setup | OWS/s | 1 million | 100 million | 1 billion |
|---|---|---|---|---|---|
| maze | current code, 1 process | 392 | 43 min | 2.9 days | 30 days |
| maze | current code, 2 processes | 640 | 26 min | 1.8 days | 18 days |
| maze | GPU, 2 000 organisms | 4 150 | 4 min | 6.7 hours | 2.8 days |
| bridge | current code, 1 process | 3 850 | 4.3 min | 7.2 hours | 3.0 days |
| bridge | current code, 2 processes | 5 715 | 2.9 min | 4.9 hours | 2.0 days |
| bridge | GPU, 30 000 organisms | 31 588 | 32 s | 53 min | 8.8 hours |
| x4 | current code, 1 process | 21 | 13 hours | 55 days | 1.5 years |
| x4 | GPU, 100 organisms | 510 | 33 min | 2.3 days | 23 days |

For scale: one maze life is 40 000 steps, so 1 billion OWS is 25 000 maze lives. The shared machine is an
extra uncertainty that the min-max ranges do not include. (Corrected 2026-11-29: this used to say that the repetitions
differed by under 5% at every point. They did not. For example, the maze GPU point at 100 organisms gave 787-868, and
the x4 CPU point at 100 gave 42-58.)

## Idle-machine repeat (2026-11-28, after the diagnostic ended)
**What was checked (corrected 2026-11-29):**
- Rows without (U): the waiter started them after 10 checks in a row, one minute apart, found no process named
  `python`. It did not check during the runs, and it did not check other programs, temperature or clock speed.
- Rows marked **(U)**: there was no valid check at all. They ran about a minute after the others ended (files written
  06:44:52 and 06:45:14). The heading used to say "no other python process" for all rows. That was not shown.

Output: `results/abi_speed/idle_repeat.log`, `idle_ref2_{maze,bridge}_{a,b}.log`. Same commands as above.

| point | shared | idle | change |
|---|---|---|---|
| A0 maze life, OWS/s (3 runs) | 299, 394, 392 | 462, 485, 483 | +23% |
| A0 bridge life, 2 000 trials | 5.5-5.8 s | 5.3 s | about +5% |
| current code, maze, 10 organisms, 1 process | 395 | 489 [488-491] | +24% |
| current code, bridge, 10 organisms, 1 process | 3 616 | 3 988 [3 951-3 989] | +10% |
| **(U)** current code, maze, 2 processes at once | 321 + 319 = 640 | 356 + 356 = **712** | +11% |
| **(U)** current code, bridge, 2 processes at once | 5 715 | 2 853 + 2 847 = **5 700** | 0% |
| batched CPU (torch 2.7.1), maze, 100 organisms | 364 | 393 [391-398] | +8% |
| GPU, maze, 2 000 organisms | 4 150 | **3 878** [3 877-3 879] | -7% |
| GPU, bridge, 30 000 organisms | 31 588 | **30 408** [30 407-30 411] | -4% |

- The CPU numbers were pessimistic on the shared machine, as expected. The GPU numbers were not: on the idle
  machine they are 4-7% lower. The cause was not investigated (temperature and clock state are candidates,
  not measured). The two GPU sessions differ by more than the spread inside each one, so the honest range for
  the maze brain is **3 900-4 150 OWS/s**.
- **(U)** In this run, each of the two maze processes ran at 356, against 489 for one process alone. Because the two-process
  run has no valid check, this does not show that running two at once is what slowed them.
- **(U)** GPU against the two-process current code: maze 3 878 / 712 = **5.4x**; bridge
  30 408 / 5 700 = **5.3x**. They were called the fairer figures. **That is withdrawn**:
  they do not replace the shared-machine 6.5x and 5.5x. Those are not a clean comparison either, because the
  diagnostic was using the CPU.
- Time for 1 billion OWS with the idle rates: maze, 1 process (483) 24 days; 2 processes (712) 16 days **(U)**; GPU
  (3 878) 3.0 days. Bridge GPU (30 408) 9.1 hours.
- Not repeated on the idle machine: the full sweep, the x4 and quarter brains, the phase profile.

## Outcome against the thresholds fixed in the protocol (A5)
- Threshold 2 000 OWS/s for the maze brain: **reached on the laptop's GPU (4 150 shared, 3 878 idle)**, not reached by
  the current code with 2 processes in the runs made (640 shared; 712 is unverified). Outcome: **GO-LOCAL**. It needs
  only the GPU rate, so this correction does not change it.
- "GPU not worth it" (< 5x the two-process current code): **undetermined (corrected 2026-11-29).** The shared-machine
  ratios are 6.5x (maze) and 5.5x (bridge), but the diagnostic was using the CPU. The later 5.4x and 5.3x are
  unverified. None of these settles a 5x line.
- Nothing was rented or bought, and nothing in these numbers requires it.

## What these numbers do not show
- Inputs were synthetic (the same share of active sensory neurons and the same motor noise as in the maze, a
  fixed dopamine rate). The current code's speed depends on firing rates; the batched one's does not.
- The world is not in the batched program. From the profile, a world step costs about 0.1 ms on one core, so
  one core can serve roughly 9 000 world steps/s. At GPU speeds the world becomes the next bottleneck.
- The batched program needs every organism to have the same brain shape. A genome that changes the
  architecture (level G2 of Part B) cannot use it as it is.
- The batched program is a first version. Its fixed cost per step suggests room for improvement; none was
  tried, and no speed is claimed beyond what was measured.
- A faster or larger GPU was not measured. No estimate for one is given here.
- More than 2 CPU processes were not measured (rule 6).

## Decision that follows (the owner's rule of 2026-11-27)
- Hardware is enough for the individual-learning stage: one maze life takes about 100 s on one core, and that
  stage needs tens of lives, not millions. It continues on the current code.
- Corrected 2026-11-29: for the maze brain, the GPU rate was much higher than the one-process rate only for large
  populations (1 000 or more) of one brain shape. How much faster it is than two CPU processes is undetermined. The
  evolutionary stage, which would need such populations, is not started.
- No money for a GPU is justified by these results.
