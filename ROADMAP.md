# ABI roadmap

> **Archived on 2026-11-29, along with this architecture.** The roadmap is kept as a record. Its "next" and
> "planned" steps are no longer active.

Each rung: (1) reproduce a known biological result, (2) solve a task in the world, (3) beat baselines and
ablations, (4) report the energy bill (spikes, synaptic events, wall-clock).

| # | Rung | Biological result to reproduce first | Task | Status |
|---|---|---|---|---|
| 0 | Substrate: spiking neurons + STDP + dopamine | Izhikevich 2003 firing types; Bi & Poo 1998 STDP window; Izhikevich 2007 distal reward | — | built + validated (distal reward: top ≤ 0.32% in 3/3 seeds vs random-dopamine control) |
| 1 | First animal: sensory → motor spiking circuit with dopamine from hunger | Pavlovian conditioning (acquisition, extinction, faster re-acquisition) | approach food, avoid hazards | in progress: acquisition + extinction reproduced (3/3 seeds, 4 controls); **savings NOT reproduced**; learned dopamine pause failed (logged). Operant task learned (10/10). **World task: foraging not shown, maze track archived 2026-11-29** ([record](research/OPEN_RECORD.md)) |
| 2 | Vision cortex | STDP learns oriented / feature-selective cells from natural input (Masquelier & Thorpe 2007) | recognise food, walls, landmarks | next |
| 3 | Hippocampus | place cells from spiking activity + replay of paths at rest | return to remembered food | planned |
| 4 | Basal ganglia action selection | dopamine dips/bursts = reward prediction error (Schultz 1997) | choose between competing actions | planned |
| 5 | Sleep | replay-dependent consolidation; disrupting replay impairs memory (Girardeau 2009) | remember across many worlds without forgetting | planned |
| 6 | Development | brain starts small and grows neurons/synapses where needed | the 8 rat benchmarks | planned |
| 7 | Communication | sequence learning in spiking networks; a first symbol system between two organisms | cooperative foraging | planned |
| 8 | Phone | the whole organism on a phone; energy measured in joules | — | planned |
