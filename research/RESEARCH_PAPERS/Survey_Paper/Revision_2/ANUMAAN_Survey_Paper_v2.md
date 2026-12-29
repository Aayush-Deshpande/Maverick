# Digital-Twin-Enabled AI for UAV Engine Health Monitoring: A Survey of Fault Detection, Diagnosis, Prognostics and Intelligent Maintenance

**Aayush Deshpande, Prasad Bhalerao, Krushna Bade and Suyash Deshmukh**  
Department of Computer Science and Business Systems  
JSPM’s Rajarshi Shahu College of Engineering, Tathawade, Pune, India

## Abstract

A rise in exhaust temperature during a climb may reflect higher load, a faulty sensor or a developing engine problem. Each explanation calls for a different response. This structured narrative review examines how digital twins and artificial intelligence use telemetry from unmanned aerial vehicles (UAVs) to detect changes, identify causes, estimate remaining life and guide maintenance. We examined relevant sections of 29 core articles, the abstract of one policy study and nine supporting sources. We compared how researchers labelled faults, separated training and test data, and measured the cost of errors. In a UAV flight study, requiring an alarm to persist reduced false alerts but delayed warnings and left more failures undetected. A physical UAV engine test documented wear through the end of service, although its design left performance on new engines uncertain. In a bearing study, diagnostic rules could give the correct fault location even when the accompanying explanation contradicted the measurements. We propose a framework for evaluating the data, methods, safeguards and validation behind each decision. A reporting checklist helps readers trace a recommendation back to the observations and tests that support it.

**Keywords**  Digital twins, UAV engine health monitoring, anomaly detection, fault diagnosis, remaining useful life, agentic AI

## 1. Introduction

### 1.1 Background and motivation

During a climb, an operator may see exhaust gas temperature rise while the reading stays within its permitted range. Is the rise typical for this engine at this load? If the temperature continues to climb after the load settles, which sensor or component should a technician inspect first? How much time is available to investigate? A model of normal operation can answer the first question [1]. The others require evidence about fault signatures [2] and the course of deterioration [3].

For a medium-altitude, long-endurance UAV, a small error that recurs for hours can matter more to the operator than a conspicuous but isolated spike. Equally, a filter that removes brief alarms can remove the earliest useful warning. The choice depends on how observations are grouped into events and how long the underlying condition persists. Sezgin’s flight-level analysis makes both costs visible [4, Table 9].

### 1.2 Evolution of intelligent engine health monitoring

A fixed limit asks whether a measured quantity lies inside a specified range. A learned reference asks whether that quantity is plausible for the present operating condition. The distinction matters when a value remains within a permissible range but departs from a particular engine’s usual response. Conversely, an unfamiliar operating point can produce a large prediction error even when the engine is healthy. The held-out flights in Erdem et al. [1] illustrate this second problem. The reference itself needs testing before its errors are called health indicators.

### 1.3 Digital twins and AI for UAV engine monitoring

A useful working definition of a digital twin is a computational representation of a particular asset whose state changes in response to observations and whose outputs inform decisions. Kapteyn et al. [5] make this connection explicit by modelling uncertainty in the state and the effect of possible actions. Wu et al. [6] connect a life predictor to a virtual engine display. These examples support a distinction between estimating the state, presenting it and acting on it. Each function can fail while the others work as intended.

### 1.4 Challenges in existing approaches

The available label often determines what a study can demonstrate. A flight log can establish when a sensor trace changed. A technician can recognize a characteristic pattern in that trace. Confirming a failed component may require inspection, and establishing that an earlier warning would have helped requires a credible alternative decision. Treating each label as a confirmed engine fault obscures these differences. This is particularly important when comparing retrospective flight-log screening [2] with controlled faults on an instrumented engine [7].

### 1.5 Existing surveys and research gap

Wang et al. [8] ask when an anomaly in general aviation supports a conclusion about degradation. Hedayati et al. [9] discuss diagnosis and prognosis across satellites and UAVs. Their system boundaries differ from the industrial perspective of Qi et al. [10], whose abstract describes the transition from conventional classification to knowledge-supported and agentic diagnosis. Di Maggio [11] examines delegation and oversight across maintenance activities.

These reviews overlap most closely when an unusual reading prompts a maintenance decision (Table I). Wang et al. [8, pp. 14 and 31] found no formally calibrated anomaly decisions among the 13 empirical studies in their core sample. That finding matters beyond detection. An assistant can quote a detector’s score exactly and still mislead a technician by describing it as the probability of component failure. We examine what further evidence each step requires.

**Table I. Where existing reviews inform this survey**

|Review|Scope and method|Evidence needed for UAV maintenance|
|---|---|---|
|Wang et al. [8]|Flight records, degradation labels and uncertainty reporting|Link a deviation to inspection and subsequent maintenance|
|Hedayati et al. [9]|Fault diagnosis and prognosis across satellites and UAVs|Test transfer to propulsion data and new engines|
|Qi et al. [10]|Industrial classifiers, knowledge retrieval and agents (abstract)|Verify the selected tool, measurement and explanation|
|Di Maggio [11]|Predictive maintenance tasks, tool access and oversight|Measure whether assistance improves a technician’s decision|
|This survey|State updates, alarms, diagnosis, life prediction and advice|Trace errors across software interfaces and test decisions against outcomes|

### 1.6 Research objectives and contributions

We propose a trustworthiness framework for tracing a maintenance decision back through the software that produced it. We ask where the data came from, what the algorithm inferred, which checks could catch an error and how the result was validated. Figure 1 connects these questions to the monitoring tasks. The reporting checklist in Table X specifies what a study should record at each step. Both are proposals for evaluation and still require testing with maintainers. ANUMAAN motivated the questions. Its implementation and experimental results are outside this review.

![Figure 1](FIGURES/Fig1.png)

**Figure 1.** Proposed framework for assessing reliability from telemetry to maintenance. The arrows show information flow. A forecast may also use the state history directly, and an operator can inspect the evidence at any stage.

## 2. Review methodology

### 2.1 Research questions

Table II links each research question to the evidence used to answer it.

**Table II. Research questions and comparisons**

|Question|Evidence and section|What the comparison tests|
|---|---|---|
|RQ1. How is state updated?|Section 3 [5], [12], [6], [13]|Measured, reconstructed and simulated inputs|
|RQ2. When should an alarm fire?|Section 4 [1], [4], [14], [15]|Calibration, false events and warning time|
|RQ3. Which cause fits?|Section 5 [7], [16], [2]|Sensor error, physical fault or unknown cause|
|RQ4. What does life mean?|Section 6 [17], [18], [3]|Target, uncertainty and transfer to another engine|
|RQ5. Can advice be checked?|Section 7 [19], [20], [21]|Retrieval, tool use and support for claims|
|RQ6. What generalizes?|Section 8 [1], [4], [20], [3]|Independence of flights, assets and decisions|

### 2.2 Literature search strategy

This structured narrative survey uses a curated collection assembled through earlier project reading lists and targeted OpenAlex searches. Saved queries include “false alarm rate engine health monitoring flight data”, “LLM agent fault diagnosis” and “retrieval augmented generation maintenance”. The archived search scripts set January 2024 as the earliest publication date and requested up to 25 articles per query. LLM stands for large language model. Crossref supplied bibliographic metadata. Scopus source records helped check journal coverage. Coverage of a journal does not verify an individual article record.

We also followed references to original methods and checked publisher descriptions of adjacent reviews. Earlier searches lack a complete dated history of all decisions. We therefore make no claim of exhaustive retrieval or independent duplicate screening. Search terms and the order of decisions that could be reconstructed are documented in the accompanying verification report.

### 2.3 Inclusion and exclusion criteria

Priority went to studies of aircraft or UAV engine monitoring with a discernible source of observations and an identifiable task. We retained studies from other domains when they isolate an important comparison, such as a detector with and without alarm persistence, or a reporting agent with and without fixed rules. Hardware security, combustion modelling and general computing infrastructure were outside the scope unless they directly affected an evaluated inference. Older studies supply original methods and dataset definitions. Reviews establish context and do not contribute additional experimental cases.

### 2.4 Paper screening and selection

The project register lists 106 distinct records, including 30 selected journal articles with unique digital object identifiers (DOIs). These counts describe the register. Earlier retrieval dates and the full history of duplicate removal could not be reconstructed. A supplementary OpenAlex search on 28 December 2026 used “UAV aircraft engine anomaly detection flight false alarm calibration”. The revised publisher text of Wei et al. [13] takes precedence over the earlier local manuscript.

Table III separates membership from research purpose. For example, the novelty memory paper [15] supplies a foundational algorithm but counts only once, within the core. The accompanying register maps every title and identifier to its citation. Of the 39 references, 36 are journal articles and three are conference papers.

**Table III. Source groups and permitted use in this review**

|Group|Access or role|Use|
|---|---|---|
|Core, 28 articles|Relevant sections of local manuscripts, with version checks|Compare methods and tests, including the reviews [8], [11]|
|Core, one article|Publisher text of He et al. [3]|Engine test and construction of the target|
|Core, one article|Mission policy [22], abstract only|Scope of the policy proposal only|
|Additional, five papers|Methods [23], [24], [25], [26], [27]|Sparse codes, attribution, sequence models, retrieval and tool use|
|Additional, four papers|Reviews [10], [9], statistical method [28] and comparison [29]|Review scope, calibration and persistence|

### 2.5 Literature classification

For each claim we extracted the source of observations and labels, the method and its assumptions, the safeguard being evaluated and the unit held out for testing. For example, an engine test can provide physical measurements and still use a constructed target. He et al. [3, Section 3.1] illustrate why a label derived from the order of starts needs a different interpretation from elapsed operating time. We retained the original units and marked details we could not verify.

## 3. Digital twins and telemetry infrastructure

### 3.1 Digital twin foundations

Let x denote an unobserved health state and y the measurements available at a given time. A twin uses a previous estimate of x, the operating command and the new y to revise its estimate. A predictive twin then asks how that estimate might evolve under a proposed action. In the UAV example of Kapteyn et al. [5], physical wing calibration and simulated damage progression play distinct roles. Evidence that the model represents a structure under load does not directly establish the probability of subsequent damage.

A similar distinction applies to an engine model. Current flow and temperature can agree with a reference for familiar conditions while its predictions under progressive faults remain uncertain. Wei et al. [13, Section 7.9] separate the direction of a sensor response from the distribution of its residuals and the value of simulated examples for classification. Agreement in direction is useful because it can rule out a reversed response. It leaves the size, variability and timing of that response unresolved.

Wu et al. [6] and Wei et al. [13] put the model at different points in the software. Wu et al. connect predictions to a display. Wei et al. use model outputs to supplement diagnostic training. A display can show an estimate without updating it, while a simulator can generate examples without receiving live observations. For an operational twin, the key test is whether incoming measurements update the state of the correct asset and whether later decisions use that state.

### 3.2 Telemetry acquisition and data processing

An engine control unit may provide channels at different rates. When a ground station decodes a Controller Area Network (CAN) message, it should preserve the mapping between the transmitted field and the physical quantity. The time a frame arrives may differ from the time of measurement. A software pipeline must preserve the channel identity, unit, timestamp and indication of validity through decoding and alignment. Reis and Reis [12, Section 6] address irregular UAV telemetry with spline reconstruction. Smoothing can make an input usable for a fixed-length model. It can also replace the sudden loss of a signal with a plausible curve. A reconstructed point should retain its origin so that a downstream model can distinguish interpolation from measurement.

The distinction is especially important when the purpose of monitoring includes sensor failure. A missing input can be predicted from adjacent channels for continuity while its absence is passed to a second diagnostic process. Tang [30] evaluates the prediction problem under incomplete inputs. Phoulady and Phoulady [2] study the patterns that may indicate faulty instrumentation. A single cleaned signal without a record of the repair would make these tasks difficult to reconcile.

### 3.3 Public, real, synthetic and semi-synthetic data

In the New Commercial Modular Aero-Propulsion System Simulation dataset (N-CMAPSS), recorded flight conditions drive a simulated turbofan whose degradation process provides life labels [31]. This preserves realistic variation in demand while allowing the analyst to observe a terminal state that is rarely available in service. A model can learn associations introduced by that degradation law. Holding out a simulated unit tests generalization within the generator. A new physical unit additionally tests the adequacy of the generator itself.

In contrast, Li et al. [7, Section 4] record vibration while physically changing the condition of a UAV engine. This design provides a known intervention but gives limited information about onset during normal use. Adding a deviation to a recorded signal, as in part of the evaluation by Reis and Reis [12], preserves the original noise background but may omit changes in other channels that a physical fault would cause. Table IV separates these sources of realism.

**Table IV. Origin of the inputs and the target used to judge a prediction**

|Study|Observed or prescribed input|What supplies the target|
|---|---|---|
|Reis and Reis [12]|PX4 flight logs|Recorded cases and added anomalies must be distinguished|
|Li et al. [7]|Measured UAV engine vibration|Preset engine condition|
|Phoulady and Phoulady [2]|Piston aircraft flight logs|Expert interpretation of trace intervals|
|Arias Chao et al. [31]|Recorded flight conditions|Modelled turbofan wear and terminal state|
|He et al. [3]|UAV engine life-cycle measurements|Normalized life percentage from start order [3, Eq. (16)]|

When labelled engine faults are scarce, a simulator can supply controlled examples to the same processing software used for flight data. The simulator should send observable channels through the normal ingestion path and keep injected fault labels in a separate evaluation record. Otherwise a model may learn the experiment’s settings instead of a fault signature. Following the comparison in Wei et al. [13, Sections 7.7 to 7.9], a useful transfer test trains on simulated data, recorded data and their combination, then evaluates each model on the same unseen physical assets.

### 3.4 Real-time data pipelines and communication

The relevant delay begins when a change becomes observable and ends when an operator can act on it. Packet arrival, buffering, reconstruction, feature calculation and confirmation all consume part of that time. On-device inference measurements [12] answer a narrower question than time from fault onset to a confirmed event [4]. A fast network can be coupled to a slow decision rule. Latency comparisons should therefore identify both the start of the clock and the amount of future data used.

For a ground station, a lost connection creates a further risk. Replaying the last valid value without its timestamp can look like a steady engine. A practical interface can display the last observation and its age together, carry a stale flag into inference and mark the interval during replay. The same rule should apply to an assistant retrieving the value later. Figure 2 shows where these checks enter the pipeline.

![Figure 2](FIGURES/Fig2.png)

**Figure 2.** Proposed handling of a missing temperature reading. The estimate can support prediction while the gap remains visible to the diagnostic service and the operator.

Consider a late temperature packet during a climb. If the service joins it to the latest load value, the detector may compare measurements from different operating conditions. A practical design stores measurement and arrival times separately, aligns readings by measurement time and records the age of each input. The state estimator can then publish a versioned snapshot with an asset identifier, validity flags and uncertainty. The detector, life predictor and maintenance assistant should record which snapshot they used. Replaying the same packets in a different arrival order tests whether the service handles late data consistently.

### 3.5 Three-dimensional visualization and ground control systems

Wu et al. [6, Tables 7 and 8] report timing for modelling and system functions and illustrate engine alarms in a three-dimensional view. Such a view can locate the component the model flags. Its spatial precision can also suggest a degree of diagnostic certainty absent from the measurements. When candidate causes share a signal pattern, highlighting multiple candidates and showing the observation behind each would convey the ambiguity. A useful interface evaluation would measure whether maintainers select the appropriate next check and how often they mistake a suspect component for a confirmed fault.

## 4. AI-based anomaly detection and alarm reliability

### 4.1 Fundamentals of anomaly detection

A residual is the difference between a measurement and the value expected for the present operating state. The reference might be a lookup table, an empirical regressor or the output of a nominal twin. If the expected value ignores altitude or commanded power, a normal climb may produce a larger residual than a developing fault at cruise. Training the reference on measured data also raises a selection question. If maintenance records are absent, apparently normal data may already contain the beginning of a fault [1], [8].

### 4.2 Statistical and conventional machine learning methods

A channel can be standardized by subtracting its healthy mean and dividing by its healthy standard deviation. This makes measurements with different units comparable, but it ignores their dependence. For a residual vector r with reference mean μ and covariance Σ, squared Mahalanobis distance is

D² = (r − μ)ᵀ Σ⁻¹ (r − μ)    (1)

A combination of readings can have modest individual deviations yet a large joint distance if the combination is rare under normal operation. Strongly correlated channels can make the inverse unstable. A regularized covariance estimate and a nearest-neighbour distance provide useful contrasting controls. The first summarizes a global shape. The second asks whether a similar healthy example is nearby. Both require enough healthy observations in the operating regime of interest. Their practical value is as controls against which more elaborate learned scores can be judged [32], [1].

### 4.3 Deep learning for time-series anomaly detection

An autoencoder learns to reconstruct its inputs through a restricted representation. A forecasting model instead predicts an observation from earlier inputs. The first can give a small error on a persistent fault if the model also reconstructs abnormal signals well. The second can adapt to the fault once the abnormal pattern fills its history. Testing only the onset or only the later steady period can therefore favour a particular method.

Khattak et al. [33, Section 3.1 and Figure 4] use piston aircraft records to forecast cylinder head and oil temperatures 120 seconds ahead. Their comparison of whole flights and cruise segments exposes a choice about the prediction target. Cruise-only evaluation reduces the variation due to phase changes but says less about warnings during a climb. The authors relate flameout to temperature thresholds. Predicting those readings in advance is useful evidence about lead time. Establishing that a loss of combustion was imminent would additionally require an event label independent of the temperature rule.

Grigore-Müler and Costea [32] link reconstruction error to stateful decision logic. Yan et al. [34] encode relationships among sensors in a graph and apply temporal attention. On airline quick access recorder data, Yan et al. compare 1,335 healthy flights with 10 associated with rotor vibration anomalies [34, Section 5]. The imbalance makes the abnormal flights particularly valuable. Producing many windows from those flights increases the number of predictions without increasing the number of independent fault histories.

### 4.4 FlyHash and familiarity memory

Dasgupta and colleagues [23] show how a sparse random expansion followed by competition can preserve neighbourhood information. For an input vector x, let W be a fixed sparse projection matrix with more output rows than input coordinates. Form Wx and retain the indices of its k largest components. This set of active positions is the FlyHash code. Similar inputs can share positions, so memory can be updated and queried without storing every original vector. The Fly Bloom filter [15] relates the familiarity of a stimulus to overlap with previously active representations.

A simple frequency memory stores how often each position was selected during nominal operation. If A is the active set and fᵢ a bounded familiarity value, an illustrative novelty score is one minus the mean fᵢ over A. The choice of decay, update schedule and reference population changes what counts as familiar. Updating memory during a developing fault could make the fault progressively less surprising.

A useful control follows directly from the projection. For a positive scalar c, W(cx) equals cWx. With a fixed linear projection and unchanged tie handling, the winning indices are identical. This property helps recognize a pattern at different magnitudes but can hide an increase in severity. A simple check is to compare the sparse code with the magnitude of the residual vector at the same false-alarm rate. If the code stays familiar while the magnitude grows, a detector based only on the winning indices may miss the change.

### 4.5 Threshold calibration and conformal methods

An alarm threshold determines how often a healthy observation triggers a warning. Let s be the new score and sᵢ the scores of n nominal calibration observations. When higher scores indicate more unusual observations, the conformal p-value is [28]

p(s) = (1 + number of calibration scores ≥ s) / (n + 1)    (2)

Under exchangeability of nominal calibration and test scores, comparing this quantity with a selected risk level controls the marginal probability of flagging an individual nominal observation. The smallest attainable probability depends on the calibration sample size. Adjacent windows from the same flight may share most of their data. Their count alone gives little assurance that the calibration sample represents tomorrow’s flights.

Mudasir et al. [14, Section 4.4 and Table 4] show how the evaluation stream affects the result. With the conservative rule, the F1 score is 0.9226 in the post-onset evaluation and 0.8772 in mixed streams. F1 combines precision and recall. Adding nominal time exposes false positives that a fault-heavy test has little opportunity to reveal. The change also alters class prevalence, so the difference cannot be attributed solely to deteriorating model behaviour.

### 4.6 False-alarm reduction and persistence

A persistence rule delays an alarm until the signal has remained abnormal for a specified time. It can suppress isolated spikes and miss short faults. Nogueira et al. [29] examine this trade-off in wind turbines. To compare their approach with UAV monitoring, the duration of the rule matters because the same number of samples can span very different times.

Sezgin [4, Table 9] tested alarm rules on UAV flight telemetry that included flight-control failures. Figure 3 shows what happened when the detector waited half a second before confirming an alarm. At the same threshold, false events fell from 66.00 to 8.17 per hour, but the share of failed flights detected fell from 87.2% to 82.8%. Median delay rose from 0.72 to 3.38 seconds. A brief excursion can end before confirmation, so the detector may have to wait for another excursion. The reported rates describe this flight dataset. They do not estimate how often a piston engine will trigger a warning.

![Figure 3](FIGURES/Fig3.png)

**Figure 3.** Three global alarm settings from Sezgin [4, Table 9]. Only the first two rows isolate persistence. The last row also raises the threshold. Each column has its own scale.

### 4.7 Evaluation, generalization and simulation-to-reality challenges

A random split can put similar observations on both sides of the test. Holding out a whole flight removes that overlap within the flight. Erdem et al. [1, Section 2.6 and Table 11] went further by using a different aircraft for each flight. They selected calibration flights according to the recorder layout. On flight F4, only 56.7% of exhaust gas temperature readings fell within the nominal 90% LightGBM prediction interval. Even a model trained to describe ordinary operation can underestimate the variation it will encounter on another aircraft.

The way flights are grouped can change the conclusion. At the same alarm setting, median delay rose from 3.38 seconds with separate flights to 8.10 seconds when entire session-based groups were held out. Detection fell from 82.78% to 71.11% [4, Table 10]. A test on new sessions therefore reveals variation that a flight split alone can miss. The pooled analysis repeats 47 flights across five random seeds [4, Table 9 and accompanying text]. These repeats measure variation across runs without adding independent flights.

## 5. Intelligent fault diagnosis and explainable AI

### 5.1 Fault detection versus fault diagnosis

An anomaly score orders observations by how unusual they appear. A diagnosis orders explanations for the observations. If an exhaust temperature channel changes alone, the evidence may fit either a localized process change or an instrument error. A decision rule that always selects the nearest known fault must give an answer even when none of its candidates fits well. A useful evaluation therefore includes normal operation, unfamiliar faults and cases with insufficient evidence alongside the known classes [16], [2], [20].

### 5.2 Bayesian and probabilistic diagnosis

Let H be a set of mutually exclusive hypotheses that covers the possible causes under consideration. For evidence e and a candidate h in H, Bayes’ rule gives

P(h | e) = P(e | h) P(h) / [Σⱼ P(e | hⱼ) P(hⱼ)]    (3)

The prior expresses relative plausibility before observing e. The likelihood asks how compatible the measurements are with each candidate. Normalization distributes probability among the candidates supplied. If the true cause is absent, a large posterior can still result. Correlated evidence treated as independent can also concentrate the distribution too strongly.

Yuan et al. [16, Table 3 and experimental protocol] use 634 screened aircraft engine records to learn fault relationships, combining graph attention with prior information in a Bayesian network. An important distinction is whether a method ranks a relevant root cause highly or assigns reliable probabilities. To test the latter, group predictions by stated confidence and compare each group with observed correctness on held-out units. A ranking can survive a change in operating conditions while its probability estimates become unreliable.

### 5.3 Small-sample and multi-sensor diagnosis

Li et al. [7, Sections 4 and 5] record vibration at 20 kHz under preset UAV engine faults and transform signals into time-frequency images. Their random sample split within each fault state supports comparison of representations under similar conditions. The stronger transfer test would reserve an entire acquisition run before making images. Otherwise two examples can share operating conditions, mounting characteristics and the same physical intervention.

Karkadakattil [35] takes the opposite route, constructing synchronized UAV telemetry and introducing motor, battery, inertial and positioning anomalies. This permits controlled combinations that would be difficult to collect in flight. A classifier can also learn the regularity of the injection procedure. Changing onset, severity and sensor noise independently in the test generator would help identify which signatures survive beyond the chosen injection design.

### 5.4 Fault isolation and sensor fault identification

Phoulady and Phoulady [2, pp. 5 to 6 and Table 15] screened piston aircraft logs and manually annotated intervals in 379 selected flights. They separated files for training and validation. A prediction had to identify both the affected channel and the relevant period. To judge the whole process, a reviewer would also need to examine flights that the initial screen discarded. Even perfect localization in the selected flights would leave those missed events uncounted.

A drifting sensor can stay within its permitted range while disagreeing with related measurements. A technician might compare the suspect channel with other cylinders under a similar load. If the other channels are missing, the same trace may be consistent with either a sensor bias or a local temperature rise. The diagnosis should then identify which measurement would help separate the two explanations.

### 5.5 Explainable AI and diagnostic evidence

Shapley additive explanations (SHAP) allocate a prediction’s difference from a reference value among features [24]. In a model using several summaries of the same signal, the features can share information. A high contribution from one summary explains how the model used the available representation. It does not show that changing the corresponding physical component will remove the fault.

The distinction can be tested. Karkadakattil [35] allows examination of attribution against a known injection. Wei et al. [13, Table 6] compare expected sensor directions with real maintenance categories. A further test would withhold the dominant channel and ask which alternative evidence still supports the explanation. When the answer changes, a maintenance assistant should disclose that dependence rather than restate the original cause with unchanged confidence.

## 6. Remaining useful life and predictive maintenance

### 6.1 Prognostics and degradation modelling

Remaining useful life (RUL) is the interval from observation to a defined endpoint under an assumed future use. The endpoint might be a simulated degradation threshold, an inability to operate normally or a preventive replacement. These events are different. The time until an inspection or a replacement may depend on scheduling and parts availability as much as on wear. A training label should identify the event and the clock used to measure it [31], [3].

### 6.2 Machine-learning-based RUL prediction

A long short-term memory network uses gates to retain or update information over a sequence [25]. Its value for prognosis depends on whether the recorded history contains evidence of degradation beyond elapsed time. A useful baseline is a predictor limited to age and operating regime. A stronger comparison adds engineered trends and a tree ensemble before testing whether a recurrent or attention-based model extracts additional information.

Özcan [17, Table 10] tested LightGBM on FD001, a simulated turbofan subset of the Commercial Modular Aero-Propulsion System Simulation (C-MAPSS) benchmark. The mean absolute error rose from 5.0370 cycles on the official split to 85.0832 cycles on a time-ordered split that excluded nearby observations (embargo E = 10). The two tests expose the predictor to different histories. Choosing a split therefore requires a clear account of which records would be available when an engineer requests a forecast.

### 6.3 Multi-sensor fusion for UAV engine prognostics

He et al. [3, Section 3.1 and Table 2] followed a Limbach DL275E engine through 81.7 hours of operation. The team repaired peripheral faults and continued the test until severe cylinder and piston wear prevented normal operation. The endpoint matters for maintenance. A model trained on this record estimates progress towards internal wear even though an earlier peripheral fault may already have required service. The authors collected 294,107 readings at one-second intervals [3, Section 3.1]. The sampling interval describes the sensor stream. It does not define the life target.

For start record i among N ordered start records, He et al. [3, Equation (16)] assign the label 100 × (N − i)/(N − 1) percent. The first record receives 100% and the last receives 0%. The model predicts a position on this relative life scale. Converting its output to a count of future starts would require knowing the total number of starts over the engine’s life. That number is available retrospectively and is generally unknown during service. Two starts can also span very different operating durations.

The model combines multiscale residual convolution with an attention-based sequence model. Short filters can respond to local changes while longer context can distinguish a recurring start transient from a changing trajectory. The authors randomly split the same engine history equally between training and testing before constructing windows [3, Section 3.1]. This prevents windows in different partitions from sharing individual samples. Both partitions can still describe adjacent stages of the same wear process. The authors nevertheless identify prospective validation on additional engines as outstanding. New starts from the same life history are a different test from the first observations of a new engine.

### 6.4 Prediction intervals and uncertainty estimation

A point estimate cannot show how uncertain the lower tail is. Lang et al. [18] combine predictors at different smoothing scales and adjust the interval using disagreement among ensemble members. Independent adjustment of the two ends allows asymmetry. An interval can achieve high coverage simply by being too wide to guide maintenance. Report width and the frequency with which life falls below the lower bound, as well as overall coverage.

Window weighting matters. A long trajectory can supply many well-predicted windows while a short, rapidly deteriorating engine contributes only a few misses. The pooled rate may look satisfactory even when most predictions for that engine fail. Lang et al. [18, limitations discussion] explicitly distinguish marginal coverage over windows from a guarantee for an individual engine. A second summary that weights each engine equally would expose this difference.

### 6.5 Sensor failure and robust prognostics

Tang [30] reconstructs missing inputs before estimating life with a recurrent model. A reconstructed signal can look smooth precisely because the generator has replaced a rare departure with an expected value. A fair test should compare a model given the available channels alone, the same model given a missingness indicator and the reconstruction pipeline. The evaluation should remove channels near degradation onset as well as in stable periods. An intact input with a plausible bias is a separate fault case that a missing-value test cannot resolve.

### 6.6 Maintenance scheduling and mission-aware decision-making

Suppose a planner needs a duration d plus a reserve b. If T is time to a specified endpoint, the relevant quantity is the probability that T exceeds d + b under the intended load and current evidence. A normalized life percentage cannot be compared directly with a mission duration in hours. A prediction interval alone does not supply the entire conditional distribution either. The conversion requires a duty-cycle model and a defensible account of future use [17], [18], [3].

The abstract of the mission-abort study [22] connects a life forecast to a policy for revising a mission. The available text establishes the policy objective. It does not allow us to assess the evaluation protocol or infer a safe operating rule for a UAV. A forecast can be tested against later wear, a policy against alternative decisions under matched conditions, and operational use against independently reviewed outcomes. These tests answer different questions.

There is also a difference between reaching an advisory limit and losing propulsion. A conservative alert can prompt inspection without implying an imminent loss of power. Conversely, an abrupt failure may have no detectable wear trajectory. Figure 4 sets out the information needed before using prognosis in a decision. A policy comparison should report unnecessary interruptions and missed deteriorations under the same profiles. No mission continuation rule is validated by this survey.

![Figure 4](FIGURES/Fig4.png)

**Figure 4.** Can a forecast answer a planning question? The example uses the normalized life label in He et al. [3, Section 3.1]. The assessment of future load and reserve is a proposed check.

## 7. LLMs and agentic AI for intelligent maintenance

### 7.1 Large language models in technical systems

A predictive model might estimate the next temperature, rank candidate causes or estimate time to a limit. A large language model (LLM) generates a response conditioned on its inputs. The response may contain each of those quantities even when no corresponding calculation has taken place. The maintenance problem is therefore partly one of attribution. Which statement came from a measured channel, which from a predictive service and which is an interpretation supplied by the language model [20], [11]?

In a useful division of work, a monitoring service can continue to detect events while an assistant is unavailable. Papacharalampopoulos et al. [36, Table 1] compare supervision with and without generated records. Maione et al. [37] separate continuous detection from the invocation of a model to answer questions. These designs make a failure of the conversational layer distinguishable from a failure of the detector.

### 7.2 Retrieval-augmented generation

Retrieval-augmented generation (RAG) conditions a generated answer on passages selected from an external collection [26]. In maintenance, retrieval must establish applicability as well as relevance. A passage describing the correct symptom on another engine variant can be semantically similar to a query yet prescribe an inapplicable check. The document identifier, revision and applicable configuration should accompany a returned passage.

Xie et al. [21, Table 1] combine keyword and vector retrieval with graph relationships for UAV troubleshooting. Answer F1 increases from 76.59% for vector retrieval to 84.83% for the hybrid method. The score compares tokens in generated and reference answers. The new-case experiment in their Table 2 asks whether records contain the specific case. It cannot by itself demonstrate successful diagnosis from a new aircraft’s sensor stream.

Zhu et al. [19, Tables 4, 7 and 10] separate questions that need a bearing’s recorded state from those requiring a handbook or both. Their hybrid router achieves 0.979 accuracy across 140 questions. On the subset requiring both sources, the best reported first-position retrieval hit rate is 0.600 under a supplied route. A correct choice of sources can still leave the assistant with the wrong passage. The two scores have different denominators.

### 7.3 Reasoning and tool-using agents

In ReAct, an observation returned by an action can affect which action the model selects next [27]. In a maintenance dialogue the assistant might first ask for a channel history, then retrieve a relevant procedure if the signal changed. The strength of this pattern is conditional evidence gathering. It also creates new failure modes. A tool can receive an ambiguous channel identifier, return a stale observation or fail after earlier calls succeeded.

Di Maggio [38, Sections 5 and 6] exposes deterministic vibration tools through the Model Context Protocol and preserves parameters and plots. An engineer can reproduce a spectrum independently of the final prose. To establish a diagnostic gain, the comparison would have to hold the signals and tools constant and measure how often the agent selects a useful calculation or changes the conclusion correctly.

### 7.4 LLM-assisted fault diagnosis

Fahim et al. [20, Section 5.1 and Table 5] compared a system of agents with the diagnostic rules it used. Across the 220 cases in their primary comparison, a rule-verified multi-agent system achieved fault location accuracy of 0.673 against 0.664 for the rules alone. The authors did not establish a statistically significant gain. Those values belong to the stated subset. They should not be applied to every test condition in the broader experiment.

The report audit answers a separate question. Of 100 sampled reports, 79 contained at least one statement contradicted by tool outputs [20, Section 5.2 and Table 7]. In 78 of 115 statements asserting a frequency match, the listed evidence did not supply a match. A correct value can participate in a false comparison. The final location can nevertheless remain correct because a rule controls it. Testing only final labels would miss both the error in the argument and the contribution of the rule.

### 7.5 Grounded and verified maintenance assistance

Galitsky and Rybalov [39, Section 8.1 and Table 9] evaluate a different check. They ask whether evidence or rival explanations undermine a proposed cause. Their approach obtains an F1 of 0.72 for hallucination detection on a set of 500 synthetic process-control scenarios. The test concerns constructed explanations. It leaves open whether the same logic would recognize a wrong channel or an outdated observation in a dialogue.

Consider the claim that oil temperature exceeded its limit (Figure 5). A reviewer needs the oil temperature for the correct engine and time, the applicable limit in matching units and the result of the comparison. A coolant reading with the same numerical value would pass a simple number check. Even a verified temperature exceedance leaves the cause open. The assistant should identify the evidence needed to distinguish the remaining possibilities.

![Figure 5](FIGURES/Fig5.png)

**Figure 5.** Proposed checks for a temperature claim. A failed check identifies what to request. A supported comparison still requires a separate diagnosis.

### 7.6 Human oversight and safety considerations

A referral is useful when it tells the maintainer which observation is missing or which candidate explanations remain indistinguishable. A generic warning appended to a confident diagnosis provides little help. Di Maggio [11] identifies oversight as a condition of delegation. Fahim et al. [20, Section 5.3] show why review triggered by disagreement can miss shared errors. If the model and rule depend on the same misleading peak, their agreement supplies little independent reassurance.

A fair operator study would compare the same records with direct tool output, a templated summary and an interactive assistant. It would measure the next diagnostic action, time required, unsupported recommendations accepted and appropriate requests for additional evidence. A system that declines more often should be compared at similar answer coverage. Otherwise a reduction in visible errors may simply reflect fewer opportunities to make one.

## 8. Comparative analysis

### 8.1 Overall study comparison

Table V groups the literature by the decision tested. A paper can inform more than one discussion, but its experimental population should be counted once. The strongest comparisons change one decision while retaining a common source of observations. For example, a change in persistence can be evaluated on the same flight histories, whereas comparing a wind turbine detector directly with a UAV detector would change the equipment, signal and label together.

**Table V. Selected studies organized by what the evaluation can support**

|Question|Representative studies|Strongest supported comparison|
|---|---|---|
|What is expected?|[5], [36], [6], [1]|State updates, condition-specific prediction and display|
|When to alert?|[12], [32], [33], [4], [14], [34], [15], [29]|Score, threshold, episode and warning horizon|
|Which cause fits?|[7], [16], [35], [13], [2]|Preset condition, ranked cause and annotated interval|
|How long remains?|[17], [18], [30], [31], [3]|Life target, prediction bands and missing inputs|
|What can be stated?|[19], [20], [21], [38], [37], [39]|Source selection, tool execution and claim validity|
|What remains untested?|[8], [11], [10], [9]|Differences in review scope and evidence requirements|

### 8.2 Dataset and evidence comparison

The value of a dataset depends on the question. Disconnecting an injector during an engine test [7] gives the researcher a known cause. A pattern found later in a flight log [2] may have several explanations, but it shows how the signal appears alongside ordinary changes in flight. The first design helps train a classifier to recognize the imposed condition. The second tests whether an event can be located in a working aircraft’s records.

A long engine test can describe the progression of wear in detail [3]. By comparison, Erdem et al. [1, data description] used one flight from each of four airframes on the same route. Their design tests a new flight and airframe together, so it cannot separate the effects of the flight from those of the installation. Resampling more windows from each flight cannot resolve that uncertainty.

### 8.3 Anomaly detection and calibration comparison

Table VI compares operating points within studies. In the simulated aircraft example, competing detectors generate similar proportions of flagged time steps. They might still produce very different numbers of episodes if one clusters its errors. The UAV example measures episodes directly and shows that a lower event count accompanies increased delay. Neither result implies that its threshold would transfer to another aircraft.

**Table VI. Alarm results with their original units and comparators**

|Source and test|Reported result|Interpretation|
|---|---|---|
|[32], p. 63, nominal flights|0.97% autoencoder, 1.02% isolation forest, 0.92% one-class support vector machine|Flagged steps before state filtering|
|[4], Table 9, global quantile 0.990|66.00 to 8.17 false events/h, delay 0.72 to 3.38 s|Adding 0.5 s persistence also lowers detection from 87.2% to 82.8%|
|[14], Table 4, conservative rule|F1 0.9226 after onset and 0.8772 in mixed runs|Changing exposure changes the test|
|[1], Table 11, exhaust temperature|Coverage 0.567 on flight F4 for the layout rule|Prediction coverage, no measured alarm rate|

### 8.4 Fault diagnosis and explainability comparison

A top-ranked cause, a highlighted feature and a localized trace interval answer different maintenance questions. Table VII identifies a practical control for each. Consider a model that attributes a prediction to a single thermocouple. Removing the channel tests dependence on that sensor. It cannot establish whether the thermocouple itself failed. A paired comparison with a physically induced process fault and a separate measurement fault would test the more demanding distinction.

**Table VII. Diagnostic evidence and the next discriminating test**

|Approach|What the study makes observable|Additional control proposed here|
|---|---|---|
|Vibration images [7]|Recognition of preset conditions|Reserve complete runs before extracting images|
|Bayesian ranking [16]|Position of the recorded root cause|Check confidence against correctness on new assets|
|Feature attribution [35]|Influence on simulated classifications|Change the generator and withhold dominant channels|
|Twin augmentation [13]|Utility of simulated examples alongside real data|Separate simulator-only, real-only and combined training|
|Interval detection [2]|Time and channel of an annotated signature|Review unselected flights and link to repairs|

### 8.5 Prognostics and RUL comparison

Table VIII highlights three distinct reasons why a life estimate may be unreliable. The deployment population may differ from the training population, the estimate may depend on a sensor that is no longer available, or the label may describe another kind of endpoint. Improving regression error on a fixed benchmark addresses only part of this problem. A planner also needs to know whether errors are concentrated near the maintenance threshold.

**Table VIII. Prognostic comparisons and limits of interpretation**

|Source|Design choice|What remains uncertain|
|---|---|---|
|Özcan [17], Table 10|Compare benchmark and time-ordered tests|Future performance under the intended split|
|Lang et al. [18]|Adapt interval width to ensemble disagreement|Coverage on a particular engine|
|Tang [30]|Reconstruct missing inputs before regression|Behaviour under a plausible but biased sensor|
|Arias Chao et al. [31]|Drive simulated damage with real conditions|Transfer of damage laws to field histories|
|He et al. [3], Section 3.1|Random split of physical life-cycle data|Prospective performance on a new engine|

### 8.6 LLM and agentic system comparison

Table IX asks what can go wrong even when the preceding step succeeds. A retrieved passage may apply to a different engine variant. An assistant can misinterpret a correct calculation or overlook a better explanation. Testing these errors requires different comparisons.

**Table IX. Evaluation boundaries for language-assisted maintenance**

|Study|Evidence tested|Open question|
|---|---|---|
|Zhu et al. [19]|Routing and manual retrieval scored separately|Does an incorrect route change the final advice?|
|Fahim et al. [20]|Rules-only comparison and statement audit|Can a reviewer catch errors shared by the tools?|
|Xie et al. [21]|Text overlap on troubleshooting questions|Does the next maintenance action improve?|
|Di Maggio [38]|Replayable bearing calculations|Do technicians interpret results more accurately?|
|Maione et al. [37]|Injected changes and time to threshold|Would the crew act earlier or more appropriately?|
|Galitsky and Rybalov [39]|Competing explanations in process cases|Can the checker handle stale or misassigned readings?|

### 8.7 Validation and trustworthiness comparison

Three comparisons show why the unit of evaluation matters. Changing persistence on the same flights reveals the cost of suppressing alarms [4]. Changing the time split alters which histories a life predictor can use [17]. Removing the agents while retaining the rules helps isolate their contribution to diagnosis [20]. For transfer to a new aircraft, the test set must exclude that aircraft from training and calibration. For transfer to a different operator or site, even that separation may be insufficient.

## 9. Research gaps and challenges

### 9.1 Independent evidence for transfer

Of the four prediction studies in Table VIII, only He et al. [3] report a physical UAV engine life test. Their results leave open how the predictor would perform on another engine. The turbofan studies help isolate modelling choices, but the reviewed evidence lacks independent piston-engine histories with comparable wear endpoints.

### 9.2 From a detector output to a useful warning

Table VI shows why pointwise accuracy tells an operator little about workload. Several false flags may form one alert or interrupt the operator repeatedly. Only Sezgin [4] reports both false events per hour and median delay in these comparisons. A useful evaluation would also record time spent in alarm, how the alarm resets and which events went undetected. Otherwise the median delay can improve simply because the slowest detections disappear from the calculation.

### 9.3 From a trace to a confirmed cause

A retrospective label and a known intervention supply complementary information. The annotated logs in [2] locate candidate abnormalities, while the preset conditions in [7] identify causes under controlled operation. Neither alone measures the probability that acting on a particular in-flight signature will uncover the nominated fault. That inference requires follow-up observations, including inspections that rule out the suspected cause. Recording only successful repairs would bias the sample toward convincing diagnoses.

An open-set test would withhold a fault type during training, then present it alongside known faults and ordinary operation. The ranking model in [16] and the simulated faults in [35] motivate separate measures for unfamiliar faults assigned a known cause and familiar faults unnecessarily referred for review. The test should be repeated with a missing channel, since weaker evidence can make a familiar fault appear unfamiliar.

### 9.4 Checking whether advice improves a decision

The six evaluations in Table IX provide examples of retrieval, reproducibility, signal monitoring and claim checking. None compares technicians working from the same piston-engine flight records with and without an assistant. A technically correct report might still omit the observation that would change the next action. A shorter answer that asks for that observation may be more useful. The literature examined here gives no basis for ranking those responses by operational benefit.

## 10. Future research directions

### 10.1 A reporting checklist for comparable evaluations

Table X lists the information needed to interpret each type of result. A temperature study can stop at prediction error. A claim that the same model improves repair decisions needs follow-up after inspection. The checklist helps readers identify where the evidence ends.

**Table X. Proposed reporting checklist for telemetry-to-maintenance studies**

|Decision|Minimum information|Control or failure to expose|
|---|---|---|
|Update state|Asset, measurement time, arrival time, validity and model version|Replay delayed packets and missing channels|
|Select data|Asset, regime, exposure, sampling, label source and exclusions|Separate units before generating windows|
|Raise an alert|Score, calibration set, persistence, reset and delay origin|Healthy hours, missed events and time in alarm|
|Name a cause|Candidate set, confidence, missing channels and label authority|Unknown faults and independent inspection|
|Estimate life|Endpoint, clock, censoring, future load and interval width|Age baseline and lower-tail misses by asset|
|Generate advice|Snapshot time, applicable passage, tool trace and refusal|Template baseline, stale data and contradictory evidence|
|Evaluate use|Operator task, permitted actions and follow-up|Matched cases without the assistant|

### 10.2 Paired trials across the software pipeline

A practical first experiment would replay a fixed set of independently held-out flights through several detectors. Each detector would use a threshold chosen solely from earlier nominal flights. Matching false-event budgets before comparing delay would expose whether a more complex representation adds warning time. A second experiment would keep the resulting events fixed and vary which corroborating sensors the diagnostician receives. This separates a failure to detect an event from a failure to explain one already found.

For the assistant, one can retain a recorded snapshot and ask about different channels with the same unit. Both numerical values are legitimate, but only one answers the question. A second pair can ask for a current observation after the history has changed. Direct lookup, retrieved text, an agent with tools and the same agent with claim checks should receive equivalent evidence. Incorrect answers, blocked correct answers and appropriate refusals should be reported separately. Cases with no relevant change are needed to detect needless revisions.

A final replay should vary one input at a time, such as packet delay, a missing channel or a stale tool response. Record the first service whose output changes, the time to a confirmed warning and the technician’s next action. Compare each run with an unmodified replay of the same flight. To test the checklist itself, ask independent reviewers to reconstruct those decisions with and without the fields in Table X and compare their agreement with the replay log.

### 10.3 Decision outcomes and limits of the review

Longer-term studies should follow alerts through inspection and record which observations led an operator to change a decision. Independent adjudication would help distinguish a correct refusal from an unhelpful one. In life prediction, prospective follow-up should retain units removed for preventive work and explain how their incomplete histories were handled. Otherwise a policy that prevents late failures can remove precisely the cases needed to learn about them.

The present review is constrained by targeted selection, unequal access and the small number of directly comparable piston-engine studies. Industrial examples were chosen for the questions they isolate. Their empirical rates cannot be transferred to UAV service. The proposed comparisons are intended to make such transfer testable rather than to assign a maturity score to the field.

## 11. Conclusion

When exhaust temperature rises during a climb, a twin can compare the reading with what the engine normally does at that load. The operator also needs to know whether the sensor supplied the reading or a model filled a gap. Waiting for a persistent deviation may reduce interruptions, but it can delay the warning or miss a brief event. A technician then needs independent evidence to distinguish an instrument error from a change in the engine.

The same caution applies to forecasts and maintenance advice. The engine test in He et al. [3] links measurements to physical wear, yet it cannot tell us how accurately the model will predict the life of another engine. Fahim et al. [20] show that a correct diagnosis can accompany an explanation that contradicts the data. In both cases, judging the final output alone hides a limitation that matters to a maintainer.

The most useful next test would follow an alert from the original flight record through inspection. Researchers could compare decisions made with and without assistance, record which evidence changed the technician’s choice and check the result against the inspection. That would show whether earlier warnings and more detailed explanations actually improve maintenance.

## References

[1] B. Erdem, S. A. Hatipoğlu, M. Konar, K. El Haloui, E. C. Ozkat, “Machine Learning Baselines of Engine Fuel Flow and Exhaust Gas Temperature Validated on Unseen Boeing 747-400F Flights”, Aerospace, vol. 13, no. 12, Art. 1156, 2026. doi: 10.3390/aerospace13121156.

[2] H. A. Phoulady, A. Phoulady, “Retrospective Detection and Temporal Localization of Sensor-Fault and Valve-Sticking Signatures in Piston Aircraft Flight Logs”, IEEE Access, vol. 14, pp. 111554-111570, 2026. doi: 10.1109/access.2026.3715214.

[3] P. He, W. Yu, S. Deng, H. Dong, Z. Huang, “A Multi-Sensor Fusion-Based Remaining Useful Life Prediction Model for UAV Engines”, Drones, vol. 10, no. 9, Art. 705, 2026. doi: 10.3390/drones10090705.

[4] A. Sezgin, “Federated Flight Anomaly Detection with Self-Supervised Forecasting: A Flight-Disjoint Evaluation”, Sensors, vol. 26, no. 20, Art. 6376, 2026. doi: 10.3390/s26206376.

[5] M. G. Kapteyn, J. V. R. Pretorius, K. E. Willcox, “A probabilistic graphical model foundation for enabling predictive digital twins at scale”, Nature Computational Science, vol. 1, no. 5, pp. 337-347, 2021. doi: 10.1038/s43588-021-00069-0.

[6] M. Wu, H. Zhou, R. Yao, S. Ren, “Life prediction and health assessment of aero-engine gas path using digital twin and deep learning”, Complex & Intelligent Systems, vol. 11, no. 9, Art. 399, 2025. doi: 10.1007/s40747-025-02027-z.

[7] S. Li et al., “Research on a Small-Sample Fault Diagnosis Method for UAV Engines Based on an MSSST and ACS-BPNN Optimized Deep Convolutional Network”, Processes, vol. 12, no. 2, Art. 367, 2024. doi: 10.3390/pr12020367.

[8] Y. Wang, R. He, F. Wang, T. Liu, Y. Zhang, Z. Wei, “Flight Data Anomaly Detection for General Aviation: Evidence Requirements for Performance Degradation Assessment and Continuing Airworthiness-A Review”, Electronics, vol. 15, no. 23, Art. 5502, 2026. doi: 10.3390/electronics15235502.

[9] M. Hedayati, A. Barzegar, A. Rahimi, “Fault Diagnosis and Prognosis of Satellites and Unmanned Aerial Vehicles: A Review”, Applied Sciences, vol. 14, no. 20, Art. 9487, 2024. doi: 10.3390/app14209487.

[10] Z. Qi, J. Ren, W. Gan, P. S. Yu, “Industrial Fault Diagnosis: A Survey on Evolution Toward LLMs and Agentic Systems”, IEEE Internet of Things Journal, vol. 13, no. 24, pp. 62130-62154, 2026. doi: 10.1109/jiot.2026.3739695.

[11] L. G. Di Maggio, “Toward Autonomous LLM-Based AI Agents for Predictive Maintenance: State of the Art, Challenges, and Future Perspectives”, Applied Sciences, vol. 15, no. 21, Art. 11515, 2025. doi: 10.3390/app152111515.

[12] M. J. C. S. Reis, A. J. D. Reis, “Edge-Based Real-Time Fault Detection in UAV Systems via B-Spline Telemetry Reconstruction and Lightweight Hybrid AI”, Sensors, vol. 25, no. 16, Art. 4944, 2025. doi: 10.3390/s25164944.

[13] Z. Wei, Y. Hu, X. Chen, Y. Zhang, J. Liu, W. Wang, “An intelligent fault diagnosis method for general aviation aircraft based on multi-fidelity digital twin with LLM-driven multi-agent calibration and hybrid-provenance failure-mode knowledge injection”, Chinese Journal of Aeronautics, Art. 104600, 2026. doi: 10.1016/j.cja.2026.104600.

[14] M. Mudasir et al., “RBC-AD: conformal anomaly detection with explicit false-alarm control for the Tennessee Eastman Process”, Connection Science, vol. 38, no. 1, Art. 2707826, 2026. doi: 10.1080/09540091.2026.2707826.

[15] S. Dasgupta, T. C. Sheehan, C. F. Stevens, S. Navlakha, “A neural data structure for novelty detection”, Proceedings of the National Academy of Sciences, vol. 115, no. 51, pp. 13093-13098, 2018. doi: 10.1073/pnas.1814448115.

[16] L. Yuan, G. Han, P. Dong, “Improved bayesian network with graph attention and prior algorithm for aircraft engine fault root cause analysis”, Scientific Reports, vol. 16, no. 1, Art. 5924, 2026. doi: 10.1038/s41598-026-36883-7.

[17] H. Özcan, “Interpretable ensemble remaining useful life prediction enables dynamic maintenance scheduling for aircraft engines”, Scientific Reports, vol. 15, no. 1, Art. 39795, 2025. doi: 10.1038/s41598-025-23473-2.

[18] L. Lang, Z. Wei, K. Zhang, Z. Qiu, “Multi-Sensor Ensembles With Uncertainty-Adaptive Conformal Calibration for Aero-Engine Remaining Useful Life Prediction”, IEEE Access, vol. 14, pp. 176872-176888, 2026. doi: 10.1109/access.2026.3751338.

[19] B. Zhu, H. Huang, Z. Chen, “A Digital-Twin-Based and RAG-Based LLM Agent Framework for Intelligent Bearing Diagnosis and Maintenance”, Applied Sciences, vol. 16, no. 18, Art. 9247, 2026. doi: 10.3390/app16189247.

[20] M. M. U. Fahim, M. A. Siddique, S. M. Pol, A. J. Lopes, “Bearing Fault Diagnosis with Tool-Augmented LLM Agents: A Rule-Verified Multi-Agent System for Collaborative Manufacturing”, Information, vol. 17, no. 12, Art. 1197, 2026. doi: 10.3390/info17121197.

[21] X. Xie, X. Tang, S. Gu, L. Cui, “An intelligent guided troubleshooting method for aircraft based on HybirdRAG”, Scientific Reports, vol. 15, no. 1, Art. 17752, 2025. doi: 10.1038/s41598-025-02643-2.

[22] Faizanbasha A., U. Rizwan, “Deep learning-stochastic ensemble for RUL prediction and predictive maintenance with dynamic mission abort policies”, Reliability Engineering & System Safety, vol. 259, Art. 110919, 2025. doi: 10.1016/j.ress.2025.110919.

[23] S. Dasgupta, C. F. Stevens, S. Navlakha, “A neural algorithm for a fundamental computing problem”, Science, vol. 358, no. 6364, pp. 793-796, 2017. doi: 10.1126/science.aam9868.

[24] S. M. Lundberg, S. Lee, “A Unified Approach to Interpreting Model Predictions”, Advances in Neural Information Processing Systems 30, 2017. https://proceedings.neurips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html

[25] S. Hochreiter, J. Schmidhuber, “Long Short-Term Memory”, Neural Computation, vol. 9, no. 8, pp. 1735-1780, 1997. doi: 10.1162/neco.1997.9.8.1735.

[26] P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks”, Advances in Neural Information Processing Systems 33, 2020. https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html

[27] S. Yao et al., “ReAct: Synergizing Reasoning and Acting in Language Models”, International Conference on Learning Representations, 2023. https://arxiv.org/abs/2210.03629

[28] S. Bates, E. Candès, L. Lei, Y. Romano, M. Sesia, “Testing for outliers with conformal p-values”, The Annals of Statistics, vol. 51, no. 1, pp. 149-178, 2023. doi: 10.1214/22-aos2244.

[29] W. F. Nogueira, M. A. d. C. Michalski, A. H. d. A. Melani, L. D. R. d. S. Custodio, D. C. Zachariadis, G. F. M. d. Souza, “Anomaly Detection in Wind Turbines: Persistence-Based Alarm Confirmation for False-Alarm Mitigation and Detection-Latency Trade-Offs”, Sensors, vol. 26, no. 12, Art. 3896, 2026. doi: 10.3390/s26123896.

[30] D. Tang, “A deep learning framework for remaining useful life prediction of turbofan engines with partial sensor failure”, PLOS One, vol. 21, no. 4, Art. e0347312, 2026. doi: 10.1371/journal.pone.0347312.

[31] M. Arias Chao, C. Kulkarni, K. Goebel, O. Fink, “Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions for Prognostics and Diagnostics”, Data, vol. 6, no. 1, Art. 5, 2021. doi: 10.3390/data6010005.

[32] O. Grigore-Müler, Ș. A. Costea, “Hybrid Deep Learning and Decision-Logic Framework for Predictive Health Monitoring of General Aviation Aircraft”, Technologies, vol. 14, no. 12, Art. 794, 2026. doi: 10.3390/technologies14120794.

[33] W. R. Khattak, A. Salman, S. Ghafoor, S. Latif, “Multi-modal LSTM network for anomaly prediction in piston engine aircraft”, Heliyon, vol. 10, no. 3, Art. e25120, 2024. doi: 10.1016/j.heliyon.2024.e25120.

[34] S. Yan, Y. Zhang, X. Gong, “A Physics-Guided Spatio-Temporal Attention Graph Network for Unsupervised Aircraft Engine Anomaly Detection”, Mathematics, vol. 14, no. 18, Art. 3413, 2026. doi: 10.3390/math14183413.

[35] A. Karkadakattil, “Physics-Informed Telemetry Simulation and Shap-Based Explainable Machine Learning for Multi-Sensor UAV Fault Diagnosis”, Transactions on Aerospace Research, vol. 2026, no. 2, pp. 1-37, 2026. doi: 10.2478/tar-2026-0007.

[36] A. Papacharalampopoulos, O. M. Karagianni, P. Stavropoulos, “Cognitive Supervisory Control with LLM Reasoning Agent for Fault-Tolerant Process Systems: A Digital Twin Perspective”, Processes, vol. 14, no. 14, Art. 2298, 2026. doi: 10.3390/pr14142298.

[37] F. Maione, S. S. Arici, A. Hasan, M. Sukarevicius, E. Akyuz, A. Karlsen, “Agentic AI for autonomous condition monitoring and predictive maintenance of marine vessels”, Ocean Engineering, vol. 364, Art. 127078, 2026. doi: 10.1016/j.oceaneng.2026.127078.

[38] L. G. Di Maggio, “Predictive Maintenance MCP: An Open-Source Framework for Bridging Large Language Models and Industrial Condition Monitoring via the Model Context Protocol”, Applied Sciences, vol. 16, no. 6, Art. 2812, 2026. doi: 10.3390/app16062812.

[39] B. Galitsky, A. Rybalov, “Neuro-Symbolic Verification for Preventing LLM Hallucinations in Process Control”, Processes, vol. 14, no. 2, Art. 322, 2026. doi: 10.3390/pr14020322.
