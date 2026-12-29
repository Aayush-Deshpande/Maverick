# Three more papers we used

These are on the slide **We Also Used**. One or two sentences each are enough in the talk.

## 6. Vaxenburg et al. 2025: a complete fruit fly in a simulator

**Whole-body physics simulation of fruit fly locomotion.** *Nature*, vol. 643, 2025. Janelia Research Campus and Google DeepMind.

**What it is.** The authors built the complete body of a fruit fly in the physics engine MuJoCo: legs, wings, joints, air forces and sticky feet. Neural networks learn with reinforcement learning to control this body. The simulated fly walks and flies along given paths like a real one, and with simulated eyes it can fly through a scene.

**What we took.** The motivation to look at the fly. A very small brain controls complex movements. We use one small part of it, the smell memory (paper 5).

**Say it:** "This one is a complete fruit fly in a physics simulator, controlled by neural networks. It gave us the idea to look at what a very small brain can do."

**Careful:** we do **not** use this simulation or its networks.

## 7. Reis and Reis 2025: fault detection on a Raspberry Pi

**Edge-Based Real-Time Fault Detection in UAV Systems via B-Spline Telemetry Reconstruction and Lightweight Hybrid AI.** 2025.

**What it is.** UAV telemetry often comes with gaps, delays and uneven time steps. They rebuild a smooth signal with **B-splines** (piecewise polynomials that fit together without jumps). Then an LSTM autoencoder and an isolation forest look for anomalies. Everything runs on a Raspberry Pi 4 or a Jetson Nano in under 50 milliseconds. 93.6 % of the cases were detected correctly, with real flight logs and faults that were added artificially.

**What we took.** Missing readings are normal, so the system has to live with them. We also use estimated values, but only for failed temperature sensors, and the app marks them. For all others we leave the gap and count it as "no evidence".

**Isolation forest in one sentence:** random splits separate an outlier from the rest much faster than a normal point, so a short path in the tree means anomaly.

**Say it:** "They repair gaps in UAV data and detect faults on a Raspberry Pi. We also estimate missing readings, but we mark them as estimates."

## 8. Wu et al. 2025: a digital twin with a 3D engine

**Life prediction and health assessment of aero-engine gas path using digital twin and deep learning.** 2025.

**What it is.** A digital twin of a jet engine with three parts: the physical engine, a health model and a 3D view. The remaining life is predicted by an improved Transformer (NASA C-MAPSS data). The 3D engine shows the result: parts change their colour with their health.

**What we took.** The idea of the 3D view. In our app the part that causes the problem lights up. The colour comes from the diagnosis, not from the started fault.

**Say it:** "Here a 3D engine shows the health in colours. Our 3D view works in the same way: the part that causes the problem lights up."
