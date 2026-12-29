# Three more papers we used

These are on the slide **We Also Used**. One or two sentences each are enough in the talk.

## 6. Karkadakattil 2026: which sensor led to the decision?

**Physics-Informed Telemetry Simulation and SHAP-Based Explainable Machine Learning for Multi-Sensor UAV Fault Diagnosis.** 2026.

**What it is.** A simulator produces UAV telemetry (acceleration, rotation, motor speed, battery, GPS) with faults such as a weak motor, battery problems or sensor drift. The signals are cut into windows, 60 statistical features are calculated, and a **random forest** names the fault. **SHAP** shows how much each feature pushed the decision.

**The number:** 99.3 % accuracy, but only in simulation. Do not present it as real performance.

**What we took.** An alarm needs a reason. For every possible fault our app shows the readings that speak for it and against it.

**Difference:** we do not need SHAP. In our Bayesian ranking the contribution of each reading can be calculated directly.

**Say it:** "They detect UAV faults with a random forest and use SHAP to show which sensor led to the decision. We also show the evidence, for and against."

## 7. Yuan et al. 2026: a Bayesian network for root causes

**Improved Bayesian network with graph attention and prior algorithm for aircraft engine fault root cause analysis.** 2026.

**What it is.** A Bayesian network (nodes = faults and symptoms, edges = causes) learns from **634 real fault records** of aircraft engines. Two problems: little data, and rare but dangerous causes disappear behind frequent ones. Their solution: rules from the whole data set give a good prior, and a graph attention network gives important nodes more weight. In about 82 % of the cases the right cause was on place one.

**What we took.** Rank the causes by probability and use a prior for how common a fault is. Our prior comes from an FMECA table and not from repair records, because we have none.

**Say it:** "A Bayesian network finds the root cause in real engine records, in 82 percent of the cases on place one. We also rank every possible fault with a probability."

## 8. Shen et al. 2024: can fault knowledge move to another engine?

**Measuring Domain Shift in Vibration Signals to Improve Cross-Domain Diagnosis of Piston Aero Engine Faults.** 2024.

**What it is.** Transfer learning does not always work. The authors build a **metric that predicts before the training** if a transfer will succeed. It measures how different the features are (with sparse PCA) and how different the fault classes are. Tested on small piston aircraft engines with four kinds of transfer. The jump to another engine was the hardest.

**What we took.** Do not simply copy a model from one engine to another. Each of our engines has its own calibration, its own fault patterns and its own life model.

**Say it:** "They measure how well fault knowledge moves between piston aircraft engines. Moving to another engine was the hardest case. That is why each of our engines is calibrated separately."
