# Calibration sources

Every calibrated number in iPilot has a documented source. This document is the canonical record. If a number does not appear here, it does not appear in the simulator.

## Apple Silicon inference latency

A17 Pro (iPhone 15 Pro):
- Llama 3.2 3B: 180 ms TTFT, 12 ms/token from the MLX benchmark suite, January 2026. Residual error against bench: under 5 percent.

M4 (MacBook Pro):
- Llama 3.3 7B: 140 ms TTFT, 9 ms/token from MLX, January 2026.
- Llama 3.3 70B: 290 ms TTFT, 24 ms/token from MLX, January 2026. Residual error under 7 percent due to thermal variability across measurement runs.

## Energy

Energy curves come from public power-rail measurements where available (Apple Developer documentation, MLX runtime instrumentation reports). Where unavailable, the residual error bound is reported as wide and the curve is flagged as preliminary.

## Connectivity dwell times

SHL Dataset (Beijing and London subway segments): 89 hours of labeled underground activity at 1 Hz. Mean WiFi-cloud dwell 492 s urban, 84 s within 500 m of subway entrances. Dwell variance matched within 8 percent.

CRAWDAD kaist/wibro: 14 hours of Seoul Line 6 VoIP RTT with handoff annotations. Used to calibrate cloud-reachability transitions in the CTMC.

## What we do not calibrate

- Sustained Apple Watch S9 power under continuous predictor operation. The residual error bound is wide; treat predictor energy numbers as preliminary.
- MacBook M4 thermal envelope under sustained 70B inference longer than 30 minutes. The throttle threshold is from A-series curves and may underestimate M-series throttling.
