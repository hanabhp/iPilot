# iPilot

**Autopilot for LLM inference across a personal Apple device mesh.**

iPilot is a research-grade simulator and reference controller for evaluating predictive LLM inference orchestration across a personal mesh of iPhone, MacBook, and Apple Watch. The simulator replays real subway and cellular traces against pluggable scheduling policies, models Apple Silicon inference latency and energy, and is calibrated against MLX benchmarks.

The name captures what the system does. A pilot anticipates conditions ahead and routes the aircraft accordingly; iPilot's wrist-side predictor anticipates dead-zone entry 20 seconds ahead from Apple Watch sensor streams, and the phone-side controller routes each inference query to the right device tier before the upper tier becomes infeasible.

## What this is, and what it is not

iPilot is the evaluation harness and reference policy behind a MobiHoc 2026 submission on connectivity-triggered LLM inference offloading. The simulator exists because evaluating a four-pressure routing policy across four workload scenarios and five seeds on physical hardware is prohibitively slow. A 2-hour trace with 250 query arrivals runs in 4.3 seconds on a single CPU core, which makes the design loop tractable.

This is a research artifact, not a production library. It is suitable for studying routing and migration policies on the personal device mesh, generating headline numbers for papers, and prototyping new pressures or new device classes. It is not a substitute for measuring real silicon, which is why hardware integration is the headline item on the roadmap below.

## Design choices that matter for reviewers

Two design decisions worth defending up front.

**Calibrated, not simulated from first principles.** Apple Silicon inference latency comes from MLX-published benchmark tables, not from analytical scaling laws. Energy curves come from public power-rail measurements where available, and from MLX runtime instrumentation where not. The simulator reports calibration source and residual error for every model used. Where calibration was infeasible (sustained Apple Watch S9 power, prolonged MacBook M4 thermal envelope under inference load), the residual error bound is reported in the docs.

**Trace replay over synthetic generation.** Connectivity dynamics come from the SHL Dataset (89 hours of labeled subway activity at 1 Hz with barometric, accelerometer, GPS, and WiFi-RSSI) and from CRAWDAD Seoul Line 6 (14 hours of VoIP RTT with explicit handoff annotations). A four-state continuous-time Markov chain exists for sensitivity studies, but the headline numbers in the paper come from trace replay.

## Quick start

```
git clone https://github.com/hpasandi/ipilot.git
cd ipilot
pip install -r requirements.txt
python run_experiment.py --scenario subway_morning --seeds 5 --policy ipilot
python analyze_results.py --input results/ --plot all
```

This reproduces Figure 3 of the paper (voice SLO violations under a 200 millisecond budget) in approximately six minutes on a 2023-class laptop.

## Repository layout

```
ipilot/
  src/
    connectivity_ctmc.py        four-state continuous-time Markov chain
    watch_predictor.py          formal-gate plus logistic classifier
    quota_model.py              rolling-window per-provider quota tracker
    query_difficulty.py         MixInstruct difficulty replay
    cost_model.py               per-token cost tables for major LLM APIs
    quality_model.py            BART-1 quality computation
    device_profile.py           Apple Silicon latency, energy, thermal
    four_pressure_policy.py     Lyapunov drift-plus-penalty controller
  policies/
    ipilot.py                   full two-tier predictive controller
    reactive.py                 cloud-first, on-device fallback
    oracle.py                   offline-optimal clairvoyant baseline
    ondevice.py                 iPhone-only baseline
    cloudonly.py                cloud-only, no fallback
  data/traces/
    shl_subway/                 SHL-derived 89-hour subway traces
    crawdad_kaist/              14-hour Seoul Line 6 VoIP RTT
    mixinstruct/                three-tier BART scores per query
  experiments/                  scenario configs and run driver
  tests/                        per-module unit tests
  docs/                         design notes and extension guides
```

## What each module does

**ConnectivityCTMC.** Four-state continuous-time Markov chain with Gillespie sampling over WiFi-plus-cloud, cellular, peer-to-peer-only, and isolated. The generator matrix is calibrated to match SHL dwell distributions within 8 percent.

**WatchPredictor.** Two-stage architecture. The first stage is a formal safety gate: a polygon-intersection test against a public transit-infrastructure prior, plus barometric descent rate and step cadence band predicates. The second stage is a 32-feature logistic regressor over a 30-second window of barometric, GPS, motion, and BLE-RSSI features. The gate is provably sound up to prior coverage, with a closed-form false-positive bound below 4 percent on SHL.

**QuotaModel.** Tracks Claude Pro 5-hour rolling quotas, Claude Max 5x and 20x, ChatGPT Plus, and Apple Private Compute Cloud daily caps. Parameter values reflect public documentation as of January 2026.

**QueryDifficultyClassifier.** JSONL replay of pre-computed MixInstruct difficulty scores including expected BART-1 quality per inference tier. A Beta(2, 5) synthetic scorer, calibrated to MixInstruct's empirical CDF, serves as a fallback.

**DeviceProfile.** Inference latency and energy curves for Apple Silicon. A17 Pro running a 3-billion-parameter Llama model represents the iPhone tier; M4 running 7- and 70-billion-parameter Llama variants represents the MacBook tier. A simple thermal-throttle model based on A-series throttling curves caps sustained throughput once junction temperature crosses 92 degrees Celsius.

**FourPressurePolicy.** The Tier-2 drift-plus-penalty controller. Maintains four virtual queues (one per pressure) and selects the action minimizing a V-weighted Lyapunov bound at every query arrival. Closed-form argmin via NumPy vectorization.

## Reproducing paper results

```
make voice          Figure 3, Table 2
make writing_tools  Figure 4
make quota          Figure 5, Section 5.4
make sensitivity    Figure 6 (V-sensitivity)
make ablation       Table 3
make all            full sweep, about 25 minutes
```

All targets emit per-figure PDFs to `results/figures/` and structured CSVs to `results/tables/`. The CSVs are the canonical numbers in the paper; the figures are generated from them via matplotlib with the paper's style file applied.

## Extensions that would matter to Apple

The four extensions below are listed in order of research-impact-per-effort. Each is a self-contained piece of work suitable for a follow-on paper, a master's thesis, or a focused engineering sprint. All four are explicitly shaped around directions Apple's research and product teams already invest in.

### 1. MLX backend for end-to-end inference on real Apple Silicon

iPilot currently models inference latency from MLX benchmark tables. The natural next step is to replace the model with an MLX backend that performs actual inference on a paired iPhone and MacBook, validating the simulated thermal and energy curves against measured power-rail telemetry and letting the predictor and controller decisions feed into a real Apple Intelligence-style inference path.

The engineering pieces are an MLX inference adapter (`mlx-lm` for the laptop tier and `mlx-swift` for the phone tier), a power-rail logger using `powermetrics` on macOS and the equivalent IOReport surface on iOS, and a residual-fit step that tightens simulator-to-silicon error below 5 percent. The output is a hybrid harness where the policy decisions remain in the simulator but the inference itself runs on the device, which is the right substrate for studying the controller's behavior under real thermal noise.

### 2. HealthKit and Apple Watch sensor fusion for non-transit dead zones

The current Watch predictor assumes public transit-infrastructure data is available. Extending coverage to elevators, parking garages, stadiums, and rural-highway tunnels requires falling back on a learned trajectory prior. The interesting angle is that HealthKit already exposes barometric altitude, step cadence, and heart-rate variability at high resolution on Apple Watch Series 9 and later, and these signals correlate with the physical descents that precede most dead zones.

A privacy-preserving on-device clustering step, built on Apple's existing differential-privacy and federated-evaluation primitives, would let the predictor self-tune per user without any data leaving the watch. The result is a predictor that holds the formal soundness bound where transit-line data exists and falls back gracefully to a learned per-user prior elsewhere, with the bound replaced by a measured-precision metric over the user's first two weeks of logged motion.

### 3. Vision Pro as a fourth mesh tier

A spatial computing device with M-series silicon, a substantial battery, and a UWB radio for proximity discovery is structurally a fourth member of the mesh, and a particularly capable one when the user is stationary. The simulator's `DeviceProfile` interface is parametric over the device set; the four-pressure controller is parametric over the queue set. Adding Vision Pro as a tier requires a profile entry calibrated against M2 silicon, a UWB-based proximity model that toggles tier feasibility when the device is within a few meters, and a presence-detection signal (head pose, eye open or closed) so the controller knows when the device is actually wearable.

The research payoff is that the mesh becomes activity-dependent rather than carry-dependent. Different subsets of the four devices are reachable in different contexts (desk, commute, sofa, gym), and the controller's action set changes accordingly. This is a substantially more honest model of what a personal Apple device mesh looks like in 2026 and beyond.

### 4. Multi-provider cloud routing with cost and quota arbitration

iPilot currently treats the cloud as a single endpoint. Production users carry subscriptions across multiple providers, and per-provider pricing varies by two orders of magnitude on equivalent-quality queries. Integrating a preference-trained provider abstraction (RouteLLM-style) or a cascaded-fallback abstraction (FrugalGPT-style) into the cloud-tier action set would close the loop on the cost pressure the controller already tracks.

The Apple-specific angle is that Apple Intelligence already operates over Private Cloud Compute plus a partner cloud (currently OpenAI, with more partners planned). The same routing primitives that arbitrate between Claude, ChatGPT, and Gemini in a third-party stack also generalize to arbitrate between PCC and a growing set of partner clouds, which is a control-plane question Apple's intelligence stack will need to answer as the partner list grows.

## A short tour of the controller

For readers who want the technical kernel without reading the paper: iPilot models migration as a constrained Markov decision process. The state combines connectivity, per-device battery and thermal headroom, quota balances, and queue length. The action selects a tier and a migration strategy (cold restart, partial KV transfer, full KV transfer). The cost is dollars; the constraints are SLO compliance, quota feasibility, quality floor, and energy budget.

The Tier-1 wrist-side predictor fires at the 20-second horizon and emits a binary imminent-dead-zone signal. The Tier-2 phone-side controller uses Lyapunov drift-plus-penalty: it maintains a virtual queue per constraint, and at every query arrival it picks the action that minimizes drift plus V times penalty. The parameter V trades off cost optimality against constraint satisfaction; setting V proportional to the square root of the trace length gives sublinear regret against the offline optimum.

The headline result is voice SLO violations of 0.2 percent against 10.4 percent for cloud-only routing on 89 hours of real subway traces, 0.901 BART quality on writing workloads against 0.660 for the on-device 3B fallback, and \$9 of monthly Claude Pro quota value recovered for a typical commuter.

## Citation

If you build on this work, please cite:

```
@inproceedings{ipilot2026,
  title     = {iPilot: Predictive Inference Routing for LLM Workloads Across the Personal Apple Device Mesh},
  author    = {Anonymous Authors},
  booktitle = {Proceedings of the 27th International Symposium on Theory, Algorithmic Foundations, and Protocol Design for Mobile Networks and Mobile Computing (MobiHoc)},
  year      = {2026},
  publisher = {ACM},
  note      = {Under review}
}
```

## License

iPilot is released under the MIT License. See `LICENSE` for terms.

## Acknowledgments

We acknowledge the SHL Dataset and the CRAWDAD project for the connectivity traces that anchor the calibration, and the LLM-Blender authors for the MixInstruct difficulty annotations. Apple Silicon inference latency and energy numbers reference the MLX benchmark suite. Llama checkpoints come from the public release on Hugging Face.
