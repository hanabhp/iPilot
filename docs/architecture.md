# Architecture

This document describes the dataflow through iPilot. Read this before extending the simulator.

## Top-level dataflow

```
        +----------------------+
        |  scenarios.yaml      |
        +----------+-----------+
                   |
                   v
        +----------+-----------+         +-----------------------+
        |  run_experiment.py   +-------->+  ConnectivityCTMC     |
        +----------+-----------+         +-----------------------+
                   |                                 |
                   v                                 v
        +----------+-----------+         +-----------------------+
        |  Policy.select_action+<--------+  MeshState updater    |
        +----------+-----------+         +-----------------------+
                   |
                   v
        +----------+-----------+
        |  per-query records   | --> results/*.csv
        +----------------------+
```

## Why two tiers

The wrist-side predictor (Tier 1) operates on sensor streams the phone cannot see. The phone-side controller (Tier 2) makes the routing decision but consumes the Tier-1 signal as an additional input.

This split mirrors how Apple's existing on-device pipelines work: the wrist runs lightweight inference on signals only it has access to, and the phone integrates that signal into a higher-level decision.

## The four virtual queues

Each pressure backs one virtual queue. The queue grows when the pressure is violated and drains when slack returns. The Lyapunov drift-plus-penalty argument bounds the time-average violation rate by `B / (V * epsilon)`.

```
   Queue           Grows when                    Drains when
   -----           ----------                    -----------
   SLO deficit     latency > budget              latency <= budget
   Cost overrun    cumulative spend > rate       spend rate falls
   Quota deficit   provider quota at risk        quota window slides
   Quality deficit expected BART < target        higher-quality tier used
```

## Migration strategies

Three strategies trade off migration cost against quality loss.

- `COLD_RESTART` re-prefills from scratch. Lowest migration cost; loses conversational context.
- `PARTIAL_KV` transfers anchor layers (about 30 percent of KV cache). Bounded loss of recent context.
- `FULL_KV` transfers complete state. Highest migration cost; lossless.

The controller chooses among these based on remaining SLO slack `lambda - W_q - T_TTFT`.
