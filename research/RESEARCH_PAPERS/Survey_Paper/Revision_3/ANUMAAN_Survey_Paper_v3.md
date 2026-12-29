# Digital-Twin-Enabled AI for UAV Engine Health Monitoring: A Survey of Fault Detection, Diagnosis, Prognostics and Intelligent Maintenance

**Aayush Deshpande, Prasad Bhalerao, Krushna Bade and Suyash Deshmukh**  
Department of Computer Science and Business Systems  
JSPM’s Rajarshi Shahu College of Engineering, Tathawade, Pune, India

## Abstract

Engines on unmanned aerial vehicles (UAVs) produce sensor data every second, and machine learning is increasingly used to turn that data into warnings, diagnoses and life estimates. This survey reviews how researchers built these systems. We follow the path of the data from a digital twin and its telemetry, through anomaly detection, fault diagnosis and remaining useful life prediction, to language models that explain the result. For each study we describe the idea, the pipeline, the training data and the test. The review covers 30 core papers, one of them available only as an abstract, and nine supporting sources. Autoencoders, recurrent networks, Transformers, graph networks, tree ensembles, Bayesian models and a fly-inspired memory all appear. Two patterns stand out. First, scores often fall when the test becomes harder. A graph network reached an F1 score of 0.994 on simulated engines and 0.855 on airline recordings. A boosted-tree life predictor did worse than a constant guess once the test respected time order. Second, the input features and the test design often mattered more than the choice of network. We close with research gaps and a checklist for fair evaluation.

**Keywords**  Machine learning, deep learning, digital twin, anomaly detection, fault diagnosis, remaining useful life

## 1. Introduction

### 1.1 Background and motivation

A UAV engine reports its speed, temperatures, pressures and vibration many times a minute. The traditional way to use these numbers is a fixed limit. If the oil temperature passes a certain value, a light comes on. This is easy to understand, but it reacts late, and it ignores what is normal for the present flight condition. A temperature that is fine during a climb may be strange during a steady cruise.

Machine learning offers another way. A model can learn what normal data looks like and point out what does not fit. A second model can suggest which fault is behind the change. A third can estimate how much life is left. More recently, language models have been added at the end of the chain to answer questions in plain words. Each step is a different learning problem, with its own data, its own models and its own way of going wrong.

This survey is written from the side of computer science. The engine is the application. What interests us is the software around it: how the data is prepared, which models were tried, how they were trained, and whether the reported score would survive on a machine the model has never seen.

### 1.2 From fixed limits to learned models

The studies we read form a rough progression. Early statistical methods describe normal data with a mean and a spread. Classical machine learning methods, such as isolation forests, support vector machines and boosted trees, learn a boundary or a mapping from features that a person designed. Deep networks learn the features as well. Long short-term memory (LSTM) networks [1] read a sequence step by step. Transformers compare all steps of a window with each other. Graph networks add the relations between sensors. Large language models (LLMs) work on text and can call other programs as tools.

It is tempting to read this as a ladder on which every step is better than the last. The results do not support that. In several of the studies below a simple model matches a complex one, and in one case it wins on the real data after losing on the simulated data [2, Table 9].

### 1.3 Where the digital twin fits

A digital twin is a computer model of one particular machine that is kept up to date with data from that machine. Kapteyn et al. [3] describe it as a loop. Observations update an estimate of the hidden state, and the estimate supports a decision. For a machine learning engineer the twin has two practical uses. It supplies an expected value to compare each measurement with, and it can generate labelled examples of faults that are too rare or too dangerous to record.

### 1.4 Why the task is difficult for machine learning

Three properties of the data cause most of the trouble. Faults are rare, so a data set may hold a thousand healthy flights and ten faulty ones [2, Section 5]. Neighbouring samples are almost identical, so a random split puts near copies of the training data into the test set [4]. Labels are uncertain, because a fault is often inferred from the same signals that the model later reads [5]. A model can reach an excellent score by profiting from any of the three.

### 1.5 Existing surveys and what is missing

Wang et al. [6] reviewed anomaly detection in general aviation flight data and asked what evidence links an anomaly to real degradation. Among the 13 empirical studies in their core set, none reported formally calibrated uncertainty [6, p. 3]. Hedayati et al. [7] covered diagnosis and prognosis for satellites and UAVs. Qi et al. [8] followed industrial fault diagnosis from classical models to language models and agents. Di Maggio [9] looked at AI agents in predictive maintenance. Table I compares their scope with ours.

**Table I. Existing surveys and the focus of this one**

|Survey|What it covers|What we add|
|---|---|---|
|Wang et al. [6]|Anomaly detection in general aviation flight data|The learning methods themselves, and the steps after detection|
|Hedayati et al. [7]|Diagnosis and prognosis for satellites and UAVs|Recent deep learning, language models and agents|
|Qi et al. [8], abstract|Industrial diagnosis from classical models to agents|A UAV engine setting and a comparison of test designs|
|Di Maggio [9]|AI agents in predictive maintenance|The machine learning models that feed the agent|
|This survey|Detection, diagnosis, life prediction and explanation|One comparison of pipelines, and of how scores change under harder tests|

### 1.6 Objective and contributions

We ask one question of every paper. What did the authors build, and what does their test really show? The survey makes three contributions. It describes the pipelines of the core studies in the same plain format, so that a reader can compare them. It collects the cases in which one study reports both an easier and a harder test, and shows what happened to the score. It turns the lessons into a checklist for future work. Figure 1 shows the path that the survey follows. Our own project, ANUMAAN, motivated the topic. Its results are not part of this review.

![Figure 1](FIGURES/Fig1.png)

**Figure 1.** The pipeline followed in this survey. Each block is a separate learning problem. The lower lines name methods found in the reviewed studies.

## 2. How the papers were chosen

This is a structured narrative survey. We started from reading lists collected during the project and from saved OpenAlex searches with phrases such as “false alarm rate engine health monitoring flight data” and “LLM agent fault diagnosis”. The project register holds 106 records. From these we selected 30 core journal papers. Nine more sources supply original methods or related reviews. Bibliographic details were checked against Crossref, and journal coverage against Scopus source records.

A paper was preferred when it had an identifiable learning task, a clear source of data and a test that could be examined. Studies of UAVs and aircraft engines came first. We also kept studies on bearings, ships, wind turbines and chemical plants when they answer a question that the engine papers leave open. Older papers were kept when they introduced a method that is still in use.

For every core paper we noted five things: the problem, the idea, the pipeline, the result and the test. We read the relevant sections of 29 core papers. For the mission-abort study [10] and the related survey by Qi et al. [8] only the abstract was available. For Wei et al. [11] we used the manuscript version available to us, and its numbers may differ from the published article. The search was targeted, the early search history is incomplete, and one team made the selection, so we do not claim to have found every relevant paper.

## 3. Data and digital twins for learning

### 3.1 The twin as a source of state and data

Kapteyn et al. [3] wanted a twin that could be built the same way for a whole fleet. Their idea was to write the twin as a probabilistic graphical model, a chain in which each step holds the hidden state, the observation, the action and the reward. They tested it on a UAV wing. Real measurements first adjusted the structural model to the individual aircraft. A simulated flight then showed damage being estimated from strain readings and used to choose gentler manoeuvres. The calibration used a physical aircraft, while the damage during flight was synthetic.

Wu et al. [12] connected a twin directly to a deep network. Sensor data feeds an improved Transformer that estimates remaining life, and the estimate colours a three-dimensional engine model. They timed the main software modules and found average responses below 90 ms [12, Table 8]. That shows the display can keep up with the data. Whether operators decide better with it was not tested.

Wei et al. [11] used the twin as a data factory. Real fault recordings for light aircraft are scarce, so they simulated flights with 19 types of engine fault and trained a classifier on the result. We return to this study in Section 5, because its comparison of input features is one of the most useful results in the collection.

### 3.2 Preparing the telemetry

Real telemetry is irregular. Channels arrive at different rates, packets are lost and clocks drift. Reis and Reis [13] addressed this before any learning takes place. Their pipeline fits smooth B-spline curves to the uneven samples, reads the curves at regular times, extracts features and then runs a small detector. Everything runs on board. A five-second window took about 42 ms on a Jetson Nano and 60 ms on a Raspberry Pi 4 [13, p. 9]. The weakness of any reconstruction is that a smooth curve can hide the sudden loss of a signal, which may itself be the fault. A reconstructed value should therefore carry a flag that marks it as estimated.

### 3.3 Real, simulated and mixed data

The source of the data decides what a good score means. Arias Chao et al. [14] built N-CMAPSS, a widely used benchmark, by feeding recorded flight conditions into a turbofan simulator and adding modelled wear until the engine reaches the end of its life. The set contains 128 simulated engines. It gives complete life histories, which airlines rarely have. A model trained on it also learns the assumptions of the wear model.

Li et al. [15] went the other way. They ran a real UAV engine on the ground, created faults on purpose and recorded vibration at 20 kHz. The faults are real and their causes are known, but each was recorded under a single operating condition. He et al. [16] ran one small UAV engine for 81.7 hours until severe cylinder and piston wear, which is rare and valuable data. Table II sets these sources side by side.

**Table II. Where the training and test data come from**

|Study|Source of the inputs|Source of the labels|
|---|---|---|
|Arias Chao et al. [14]|Recorded flight conditions driving a simulator|Modelled wear until end of life|
|Yan et al. [2]|N-CMAPSS, and airline flight recordings|Simulated health state, and 10 flights with rotor vibration|
|Li et al. [15]|Vibration of a real UAV engine on the ground|Faults created on purpose|
|He et al. [16]|One real UAV engine run for 81.7 hours|Position in the sequence of engine starts|
|Phoulady and Phoulady [5]|Logs of piston aircraft|Intervals marked by one trained annotator|
|Reis and Reis [13]|UAV flight logs|Recorded cases and added synthetic faults|
|Karkadakattil [17]|Simulated UAV telemetry|Faults injected by the simulator|

## 4. Machine learning for anomaly detection

### 4.1 The basic idea

An anomaly detector learns what healthy data looks like and gives every new sample a score. A high score means that the sample does not fit. Two families dominate. A reconstruction model, such as an autoencoder, compresses the input and tries to rebuild it. A forecasting model predicts the next value from the past. In both cases the error becomes the score. No fault examples are needed for training, which suits a field in which faults are rare. A threshold then turns the score into an alarm, and that last step causes as many problems as the network itself.

### 4.2 Classical methods as a baseline

The simplest useful detector describes healthy data by its mean μ and covariance Σ. For a new vector r the squared Mahalanobis distance is

D² = (r − μ)ᵀ Σ⁻¹ (r − μ)    (1)

It measures how unusual a combination of readings is, even when each reading looks harmless alone. Isolation forests, one-class support vector machines and nearest-neighbour distances serve the same purpose without assuming a bell-shaped distribution. They train in seconds and are easy to explain, so a deep model should have to beat them.

Often it does not beat them by much. Grigore-Müler and Costea [18] built a full monitoring chain for a simulated Cessna 172S. An autoencoder raises an anomaly score, an LSTM forecasts remaining life, and a rule-based state machine decides whether to report. On four healthy test flights the autoencoder raised false flags on 0.97% of the time steps, an isolation forest on 1.02% and a one-class support vector machine on 0.92% [18, p. 63]. The three are practically equal. It was the rule layer after them that removed the false reports. The comparison covered healthy flights only, and the authors leave a comparison of the detectors on faulty flights to future work.

### 4.3 Learning normal behaviour with regression

Erdem et al. [4] asked how well a model can predict the fuel flow and exhaust temperature of a healthy engine. A good prediction would turn the gap between expected and measured values into a health indicator. They trained seven models, from linear regression to LightGBM, a multilayer perceptron and an LSTM, on recordings of four Boeing 747-400F flights. Each flight came from a different aircraft and was held out in turn.

The perceptron was best for fuel flow and the LSTM for temperature, but no difference between two models was statistically significant with only four flights. The more important result concerns the test. With a random split LightGBM reached a fuel-flow error of 48.0 kg/h. On an unseen flight the same model reached 115.1 kg/h [4, Table 8]. The random split had made it look more than twice as good, because neighbouring seconds of one flight are almost copies of each other.

Khattak et al. [19] worked closer to our topic, with recordings from an aircraft with a six-cylinder piston engine. They wanted a warning two minutes before a critical temperature. Their pipeline smooths 15 channels, cuts them into 120-second windows and feeds an LSTM with separate branches, which predicts cylinder head and oil temperature 120 seconds ahead. In their first case study the root mean square error for cylinder head temperature was 22.02 for a decision tree, 15.91 for a small feed-forward network and 4.11 for a standard LSTM [19, Table 2]. Their own regularized version improved on that. Here memory of the past clearly helps. The study defines the event itself by temperature limits, so it shows that temperatures can be forecast. It does not show that the engine was about to stop.

### 4.4 Deep networks for sequences and sensor graphs

Yan et al. [2] started from the observation that most detectors look at time and forget that sensors influence each other. Their model treats each sensor as a node in a graph. Some links come from engine physics and others from correlations in healthy data. Attention layers then weigh the links and the time steps, and the reconstruction error is the anomaly score. They compared it with eight other detectors, first on simulated N-CMAPSS engines and then, after training again, on recordings from an airline.

On the simulated engines the graph model reached an F1 score of 0.994. On the airline data it reached 0.855, and every other model dropped as well [2, Tables 6 and 9]. The order of the models also changed. A Transformer autoencoder beat a plain autoencoder in simulation, with 0.968 against 0.923. On the airline data the plain autoencoder was slightly ahead, with 0.804 against 0.797, and a one-class support vector machine was ahead of an LSTM autoencoder. The test set contained only five abnormal flights, cut into 57,366 windows, so the real evidence is smaller than the number of windows suggests.

Reis and Reis [13] combined two weak views instead of building one strong network. After the spline step described above, an LSTM autoencoder checks the shape of the signal over time and an isolation forest checks the statistics of the window. They report 93.6% accuracy on PX4 flight logs with added synthetic faults. The choice of small models was deliberate, since the pipeline has to share the flight computer with other tasks.

### 4.5 Learning across flights without sharing the data

Sezgin [20] looked at a practical obstacle. Flight data often cannot leave the operator, so a model cannot be trained in one place. The study trains an LSTM forecaster with federated learning. Each client trains on its own flights and sends only model weights, which are averaged. The data set, ALFA, contains 47 flights of a real UAV. Of the 36 flights with a failure, 23 are engine failures and the rest concern control surfaces, which makes it one of the few public UAV sets with real engine failures.

Federated training came close to training on all data together. It detected 83.3% of the failed flights against 84.4%, with an area under the curve of 0.908 against 0.904. The clients were created by splitting one data set, so the study shows that the method works on uneven data. It does not cover the practical side of separate operators.

### 4.6 A fly-inspired detector

Not every idea in this field comes from larger networks. Dasgupta et al. [21] studied how the fruit fly recognizes smells. The fly spreads a small input over a much larger set of neurons through sparse random connections and then keeps only the most active few. The authors turned this into a hashing method, now called FlyHash, in which similar inputs share many active positions. In a second study Dasgupta et al. [22] showed that the fly also stores what it has smelled before. Each time a smell appears, the connections of its active neurons become weaker, so a familiar smell gives a weak response and a new one a strong response. They translated this into a data structure related to a Bloom filter.

For engine data the recipe is short, as Figure 2 shows. Take a vector of sensor deviations x, multiply it by a fixed sparse random matrix W, keep the k largest outputs, and look up how familiar those positions are. There is nothing to train by gradient descent, the memory is small, and new healthy data can be added at any time. This makes the idea attractive for a small on-board computer.

![Figure 2](FIGURES/Fig2.png)

**Figure 2.** FlyHash used as a novelty detector, drawn after the ideas in [21] and [22]. Only the memory changes during learning. The random projection stays fixed.

There is one trap. If every deviation doubles, W(2x) is simply 2Wx, the same positions win and the code does not change. The method recognizes the pattern of a deviation but not its size. A growing fault with a constant pattern would look equally familiar all the time. Any use in health monitoring therefore needs an extra input for the magnitude, and a comparison with equation (1) at the same false-alarm rate. We found no engine study among our core papers that has made this comparison.

### 4.7 Turning scores into alarms

A score needs a threshold. Conformal prediction gives a principled one. Collect the scores of n healthy calibration samples and compare the new score s with them [23]:

p(s) = (1 + number of calibration scores ≥ s) / (n + 1)    (2)

If the calibration data and the new healthy data come from the same distribution, raising an alarm when p(s) is below 0.05 gives false alarms on at most 5% of healthy samples on average. No assumption about the shape of the distribution is needed. The condition that both come from the same distribution is the weak point.

Mudasir et al. [24] show what happens when it fails. They trained a temporal convolutional network with attention to forecast a simulated chemical plant and combined the forecast error with a frequency score. On sampled windows the F1 score was 0.9998. On complete recordings that start with healthy operation and later become faulty, it was 0.8772. The share of healthy windows that raised a false alarm went from 3.6% in the evaluation limited to data after the fault to 34.3% on the complete recordings [24, Section 4.4]. The model still caught the same share of faults. It had never been calibrated for the healthy stretch at the start of a faulty run.

A second tool is persistence, which means waiting until the score has stayed high for a while. Nogueira et al. [25] compared four detectors on simulated and real wind turbine data and found the same behaviour in all of them. A little persistence removes many false alarms, and too much delays the warning and hides weak faults. Sezgin [20, Table 9] gives numbers for a UAV. Waiting for half a second cut false alarms from 66.00 to 8.17 per hour. Detection fell from 87.2% to 82.8% of the failed flights, and the median delay grew from 0.72 to 3.38 seconds, as Figure 3 shows. These rates rest on about 3.18 hours of healthy flight, added up over five repeated runs, so they are rough estimates.

![Figure 3](FIGURES/Fig3.png)

**Figure 3.** The price of fewer false alarms, from Sezgin [20, Table 9]. The first two rows differ only in the waiting time. The last row also uses a higher threshold. Each column has its own scale.

Table III summarizes the detection studies.

**Table III. Anomaly detection studies**

|Study|Idea and model|Data|Result|Weak point|
|---|---|---|---|---|
|Grigore-Müler and Costea [18]|Autoencoder, LSTM and rules in one chain|Simulated Cessna 172S|0.97% false flags, similar to two classical models|Detectors compared on healthy flights only|
|Erdem et al. [4]|Predict normal values with seven models|4 airline flights|Error 48.0 kg/h random, 115.1 on unseen flight|Four flights, one route|
|Khattak et al. [19]|Multi-branch LSTM, 120 s ahead|Recorded piston aircraft flights|LSTM error 4.11, decision tree 22.02|Event defined by a temperature limit|
|Yan et al. [2]|Graph of sensors with attention|Simulated engines and airline flights|F1 0.994 simulated, 0.855 real|Five abnormal test flights|
|Reis and Reis [13]|Spline, LSTM autoencoder, isolation forest|UAV logs with added faults|93.6% accuracy, runs on board|Synthetic faults|
|Sezgin [20]|Federated LSTM forecaster|47 UAV flights|83.3% of failed flights found|Little healthy flight time|
|Mudasir et al. [24]|Convolutional forecaster, conformal threshold|Simulated chemical plant|F1 0.9998 sampled, 0.8772 full runs|Healthy start of faulty runs causes alarms|

## 5. Machine learning for fault diagnosis

### 5.1 From “something is wrong” to “this is wrong”

Detection answers yes or no. Diagnosis has to choose between causes, and it usually needs labelled examples of each. This is where the shortage of data hurts most. The studies below use four ways around it: borrowing a network trained on ordinary images, simulating the faults, adding expert knowledge, and labelling old recordings by hand.

### 5.2 Borrowing a vision network

Li et al. [15] had only a small set of recordings from a real UAV engine. Their idea was to turn a vibration problem into an image problem. The pipeline converts each vibration segment into a colour picture that shows which frequencies are active at which time. The pictures go into ResNet-18, a network already trained on millions of everyday photographs. Its early layers stay frozen and only the last layer learns the engine faults. A search algorithm sets the learning parameters.

The best version reached 97.18% on five engine states [15, Table 4]. The approach is clever and easy to reproduce. The test deserves a closer look. The paper describes 50 samples per state, of which five are for testing. That makes 25 test pictures, and one mistake would change the accuracy by four points, so the reported value cannot come from one pass over 25 pictures. The samples were also drawn at random from the same recordings, so a test picture can be a close neighbour of a training picture. A stronger test would keep one complete engine run aside.

### 5.3 Learning from simulated faults

Karkadakattil [17] simulated everything. A generator produces accelerometer, gyroscope, motor speed, battery and position signals of a UAV and injects faults such as battery sag and gyroscope drift. Overlapping windows are cut from the signals, 60 simple statistics are computed for each window, and a random forest classifies them. The accuracy is 99.33%. Such a value is expected when the training and test windows overlap and come from the same generator. The strength of the study is that the whole pipeline is open to inspection, since the true cause is known for every sample.

Wei et al. [11] took simulation further. They knew that a classifier sees a fault more clearly when normal behaviour has been subtracted. Their twin therefore flies every simulated flight twice, once with the fault and once without, and gives the difference to the classifier. Such a perfect mirror does not exist in a real aircraft, so they also trained a recurrent network to predict the healthy flight and used the difference from that prediction.

They then ran the comparison that is missing in most papers. With the same convolutional network, the mirrored difference gave a macro F1 of 0.961, the predicted difference 0.955, the raw signals 0.914 and simple differences between time steps 0.726. With the same mirrored input, a ResNet, an LSTM, a Transformer and a plain convolutional network all landed between 0.962 and 0.967. The choice of network mattered more on raw signals, where a Transformer reached 0.951, and the two classical classifiers on the mirrored input stayed behind at 0.944 and 0.919. Taken over all 24 combinations, the authors estimate that the quality of the input matters about five times as much as the choice of classifier. All of this was measured on simulated flights in the manuscript we read.

### 5.4 Adding expert knowledge

Yuan et al. [26] worked with 634 written fault records of aircraft engines. Their goal was to trace a visible symptom, such as loss of thrust, back to a deep cause, such as a crack. Bayes’ rule gives the probability of a cause h after evidence e:

P(h | e) = P(e | h) P(h) / [Σⱼ P(e | hⱼ) P(hⱼ)]    (3)

A Bayesian network applies this rule along a chain of causes. Its weakness is that rare causes have too few records to estimate the probabilities. The authors filled the gap in two ways. Engineers’ knowledge fixes which level of the engine can influence which other level, and a graph attention network learns how critical each cause is and uses that as a starting probability. The correct cause was ranked first in 82% of cases, against 71% for a graph network that treats all neighbours equally [26, p. 15]. The records were split at random, so how the method performs on a new engine type remains open.

### 5.5 Labelling old recordings

Phoulady and Phoulady [5] had the opposite problem. They had 30,318 flight logs of piston aircraft and no labels. They first used simple rules to find 501 suspicious flights. One annotator, trained by maintenance experts, then marked in 379 of them when and in which channel a sensor fault or a sticking valve seemed to appear. An expert checked a small random sample. Three model families learned to reproduce the marks: XGBoost, a temporal convolutional network and U-Net, which was first made for medical images.

Point by point the best model reached a macro F1 of 0.9325. When the authors counted complete events of the two fault types, the same model reached 0.6888 [5, pp. 10 to 11]. The networks found the right region but broke one event into several pieces. For a technician who receives alerts, the second number is closer to daily work. The study had no separate test set beyond the validation flights, and no repair records to confirm the marks.

### 5.6 Explaining the prediction

SHAP is the most common explanation method in these papers. It divides a prediction fairly among the input features [27]. Karkadakattil [17] used it to show that gyroscope drift and battery voltage drove the random forest. Özcan [28] used it for remaining life. The method explains the model and not the machine. If two sensors carry the same information, the credit can move from one to the other without any change in the engine. A useful extra test is to remove the most important channel and see whether the diagnosis still holds. Table IV lists the diagnosis studies.

**Table IV. Fault diagnosis studies**

|Study|Idea and model|Data|Result|Weak point|
|---|---|---|---|---|
|Li et al. [15]|Vibration as pictures, pre-trained ResNet-18|Real UAV engine, five states|97.18% accuracy|Very small test, same recordings|
|Karkadakattil [17]|60 statistics, random forest, SHAP|Simulated UAV telemetry|99.33% accuracy|Overlapping windows, one generator|
|Wei et al. [11]|Difference from a healthy twin, several networks|Simulated light aircraft, 19 faults|Macro F1 0.961, raw signals 0.914|Simulated flights in the version read|
|Yuan et al. [26]|Bayesian network with graph attention|634 written fault records|Right cause first in 82%|Random split of records|
|Phoulady and Phoulady [5]|XGBoost, convolutional network, U-Net|379 labelled piston flights|F1 0.9325 by point, 0.6888 by event|One annotator, no separate test set|

## 6. Machine learning for remaining useful life

### 6.1 What the model predicts

Remaining useful life (RUL) is the time or number of flights left before a defined end. It is a regression problem on sequences, and it needs recordings that run until the end. Almost all studies therefore use the simulated C-MAPSS turbofan data. Results on this benchmark should not be ranked across papers without care, because the window length, the cap on the target and the split differ.

### 6.2 Tree ensembles

Özcan [28] argued that maintenance teams need a model they can inspect. The pipeline builds features from the sensor history, trains several boosted-tree models, combines the best ones and explains them with SHAP. A scheduling step then plans maintenance when the predicted life drops below 15 cycles. On the official split of the FD001 subset, the combination of LightGBM and CatBoost reached a root mean square error of 6.62 cycles.

The author then repeated the test under stricter rules, which few papers do. The new split respects time order and leaves a gap between training and test data. For LightGBM the mean absolute error rose from 5.04 to 85.08 cycles. A null model that always predicts the average life of the training set scored 57.42 [28, Table 10]. Once the leak through neighbouring samples was closed, the model was worse than a constant guess. The author states this openly and concludes that better temporal features or sequence models are needed.

### 6.3 Recurrent networks, Transformers and Mamba

Wu et al. [12] improved a Transformer for this task. A standard Transformer adds fixed position codes to the sequence. They let the network learn the codes, applied two attention layers in a row and changed the final layers. Across the four C-MAPSS subsets the average error was 11.65, against 13.25 for an earlier Transformer, 20.55 for an LSTM variant and 24.42 for a convolutional network [12, Table 4]. They also removed one part at a time. Without the learned position codes the error grew by 21.8%, the largest loss of the three. This kind of ablation tells the reader which idea did the work.

He et al. [16] moved to a real UAV engine. Convolutions of several sizes pick up short patterns, an attention block weighs the channels, and a small Transformer follows the longer trend. The reported root mean square error is 1.29 on a scale from 0 to 100, with an R² of 0.986. The label is the position of each engine start in the whole sequence, from 100% for the first to 0% for the last. The recording of this one engine was divided at random into two halves [16, Section 3.1]. The model therefore saw starts from just before and just after every test start. The authors took care to cut windows after the split and state that a test on further engines is still missing. The result shows that wear leaves a readable trace in the sensors. It does not yet show that the life of a second engine can be predicted.

Lang et al. [29] replaced the Transformer by Mamba, a sequence model whose cost grows only linearly with the length of the input. They trained many copies on data smoothed to different degrees and combined them. Their main interest, however, was the uncertainty of the answer.

### 6.4 How sure is the prediction?

A single number such as “40 flights left” is risky to act on. Lang et al. [29] let their ensemble output a range and corrected its width with conformal prediction. Where the members disagree, the range becomes wider, and the lower and upper ends are corrected separately. On C-MAPSS the ranges reached the promised coverage in 22 of 24 settings and were clearly narrower than those of standard methods.

The most instructive part is the test on single engines of N-CMAPSS. The target was that 80% of true values lie inside the range. For one engine the standard conformal method covered only 34.8% [29, p. 13]. Their separate correction raised this to 84.1%. An average over all windows can look fine while one engine is badly served. The authors say clearly that conformal prediction promises coverage on average and not for each engine.

### 6.5 When sensors fail

Tang [30] asked what happens to a life predictor when some sensors stop working. The pipeline first lets a generative adversarial network fill in the missing channels. One network invents plausible values and a second tries to tell them from real ones. A predictor with convolutional and LSTM layers then estimates life from the repaired data. With the generator the error was 12.15, and without it 16.89 [30, Table 5]. A Transformer without repair scored 13.52. The method treats sensors that are silent. A sensor that keeps sending believable but wrong values is a different problem, and the evaluation we read does not cover it.

### 6.6 From a number to a plan

A life estimate is useful only when it changes a plan. Özcan [28] used a fixed threshold. The mission-abort study [10], known to us only from its abstract, combines a deep learning forecast with a stochastic model to decide when to stop a mission. Both need a forecast in the unit of the plan, such as hours or flights. A percentage like the one in [16] cannot be converted without knowing the full life in advance. Table V summarizes the prediction studies.

**Table V. Remaining useful life studies**

|Study|Idea and model|Data|Result|Weak point|
|---|---|---|---|---|
|Özcan [28]|LightGBM, CatBoost, SHAP, scheduling|Simulated turbofans|Error 5.04 official, 85.08 time-ordered|Worse than the null model at 57.42|
|Wu et al. [12]|Transformer with learned positions|Simulated turbofans|Average error 11.65, LSTM variant 20.55|Benchmark only|
|He et al. [16]|Multi-scale convolution and Transformer|One real UAV engine|Error 1.29 on a scale of 100|Random split of one engine|
|Lang et al. [29]|Mamba ensemble with conformal range|Simulated turbofans|Coverage of one engine 34.8% to 84.1%|No promise for each engine|
|Tang [30]|Generative repair of missing sensors|Simulated turbofans|Error 12.15, without repair 16.89|Silent sensors only|

## 7. Generative AI for explanation and maintenance support

### 7.1 Why a language model is added

The models above return numbers. A technician wants to know what the number means and what to do next. Language models can bridge this gap, but they can also state something false in a confident tone. The studies in this section share one design rule. The language model should not calculate or guess. It should fetch results from other programs and put them into words.

### 7.2 Looking things up first

Retrieval-augmented generation (RAG) searches a document collection and gives the best passages to the model together with the question [31]. Xie et al. [32] applied it to UAV troubleshooting. They argued that a plain text search misses how faults are connected. So they built a graph of faults and causes from maintenance records and combined three searches: by keyword, by meaning and along the graph. An open language model with 72 billion parameters wrote the answer. Against search by meaning alone, the F1 score rose from 76.59% to 84.83%, and the hallucination rate fell from 35.43% to 16.67% [32, Table 1]. For new faults the F1 score was 81.50%. The score counts words shared with a reference answer, and another language model judged the hallucinations, so neither shows that a repair would succeed.

Zhu et al. [33] noticed that questions need different sources. A question about the state of one bearing needs the database of the twin. A question about mounting a seal needs the manual. Some questions need both. Their system first sends each question down one of four paths. The routing was right for 97.9% of 140 questions. For questions that need both sources, the best search placed the right passage first in only 60% of cases [33, Table 10]. Choosing the right source is easier than finding the right page.

### 7.3 Models that use tools

ReAct introduced a simple loop in which the model thinks, calls a tool, reads the result and thinks again [34]. Di Maggio [35] built an open-source server that offers vibration analysis tools to a language model through a standard protocol. The model chooses a tool and its settings, the tool calculates, and every step is stored, so an engineer can repeat the analysis. It is a proof of concept without an accuracy test.

Maione et al. [36] combined both worlds on ship data. A Transformer autoencoder watches the generators all the time. A small language model that runs on board is called only when an operator asks something or an anomaly has been confirmed. It has six fixed tools, for example to read a sensor or fetch a trend. All four artificial faults were found, although a slow drift took 1,206 minutes to be noticed [36, Table 4]. The separation is good engineering, because detection goes on even when the language model is switched off. Papacharalampopoulos et al. [37] measured the same principle for a controlled process. With and without the language model the control performance was identical [37, Table 1]. The model only wrote the explanation.

### 7.4 Can the explanation be trusted?

Fahim et al. [38] ran the most careful test in this group. Several language model agents examined bearing vibrations with tools, while fixed rules checked their claims. On 220 cases the agents located the fault correctly in 67.3% of cases, and the rules alone in 66.4%. The language models added almost nothing to the diagnosis. The authors then checked the text. Of 100 reports, 79 contained at least one statement that contradicted the tools, although nearly all quoted numbers were correct [38, Section 5.2]. The models copied the values correctly and drew the wrong conclusion from them.

Galitsky and Rybalov [39] tried to catch such errors with logic. Their checker looks for a rival explanation that fits the evidence better and rejects the answer if it finds one. On 500 made-up process scenarios the F1 score for finding hallucinations rose from 0.57 with plain logic to 0.72 with the full method [39, Table 9]. This helps, and it still leaves many errors. Table VI compares these systems.

**Table VI. Generative AI studies**

|Study|Idea and model|Data|Result|Weak point|
|---|---|---|---|---|
|Xie et al. [32]|Keyword, meaning and graph search with an LLM|UAV fault records and manuals|F1 76.59% to 84.83%|Word overlap, not repair success|
|Zhu et al. [33]|Router between twin database and manual|140 bearing questions|Routing 97.9%, right passage first 60%|Questions made for the study|
|Di Maggio [35]|Analysis tools offered to an LLM|Demonstration bearing data|Every step can be repeated|No accuracy test|
|Maione et al. [36]|Transformer autoencoder and LLM with six tools|Ship data with added faults|Four of four faults found|Slow drift found after 1,206 min|
|Papacharalampopoulos et al. [37]|LLM writes the log of a controller|Simulated processes|Same control with and without LLM|Quality of text not scored|
|Fahim et al. [38]|LLM agents checked by rules|Two bearing data sets|67.3%, rules alone 66.4%|79 of 100 reports contain a false statement|
|Galitsky and Rybalov [39]|Logic searches for rival explanations|500 made-up scenarios|F1 0.57 to 0.72|Constructed cases|

## 8. Comparative analysis

### 8.1 Scores under easier and harder tests

Several studies report two results for the same or a retrained model, one under a friendly test and one under a demanding test. We collected them in Table VII because they answer the question that matters most for practice. What happens to the score when conditions become more realistic?

**Table VII. The same method under an easier and a harder test**

|Study|Easier test|Harder test|Change|
|---|---|---|---|
|Erdem et al. [4, Table 8]|Random split|Unseen flight and aircraft|Fuel-flow error 48.0 to 115.1 kg/h|
|Yan et al. [2]|Simulated engines|Airline recordings, trained again|F1 0.994 to 0.855|
|Sezgin [20, Table 10]|Unseen flights|Unseen flight sessions|Detection 82.8% to 71.1%|
|Mudasir et al. [24]|Data after the fault|Complete recordings|F1 0.923 to 0.877|
|Phoulady and Phoulady [5]|Each time point|Complete events|F1 0.933 to 0.689|
|Özcan [28, Table 10]|Official split|Time order with a gap|Error 5.04 to 85.08 cycles|
|Fahim et al. [38]|Known speeds and real damage|Unseen speed|Accuracy 67.3% to 43.3%|
|Xie et al. [32]|All questions|New faults|F1 84.8% to 81.5%|

In all eight studies the harder condition gave the weaker result, as Figure 4 shows for six of them. The size of the drop differs widely, and the reasons differ too. For Erdem and Özcan the easier test let neighbouring samples leak into the test set. For Yan the data itself changed from simulation to reality. For Phoulady the predictions stayed the same and only the counting changed. We chose these studies because they report both sides, so the table shows what can happen and not how often it happens. Sezgin also gives a useful warning. In the harder test the area under the curve rose slightly, from 0.912 to 0.928, while detection fell. A good ranking score does not guarantee good alarms. The single engine with 34.8% coverage in [29] tells the same story for uncertainty: an average can hide the case that matters.

![Figure 4](FIGURES/Fig4.png)

**Figure 4.** Results of the same method under an easier and a harder test, from the sources in Table VII. The scores measure different things and should be compared only within a row.

### 8.2 Does the more complex model win?

The second pattern concerns the choice of model. Table VIII lists the studies that compared a simple and a complex option under equal conditions.

**Table VIII. Simple and complex models under equal conditions**

|Study|Comparison|Outcome|
|---|---|---|
|Grigore-Müler and Costea [18]|Autoencoder against two classical detectors|Practically equal on healthy flights|
|Erdem et al. [4]|Seven models from linear to LSTM|No significant difference between pairs|
|Yan et al. [2], airline data|Plain autoencoder against Transformer autoencoder|0.804 against 0.797, the simple one slightly ahead|
|Wei et al. [11]|Four networks on the same input, four inputs for the same network|Networks within 0.005, inputs up to 0.24 apart|
|Fahim et al. [38]|LLM agents against fixed rules|67.3% against 66.4%|
|Khattak et al. [19]|LSTM against trees and a small network|LSTM clearly better|
|Wu et al. [12]|Transformer against LSTM and convolution|Transformer better on the benchmark|

Deep sequence models did help when the task was to forecast or to follow a long trend, as in [19] and [12]. For detection on healthy or real data the advantage was small or absent. In the study that varied both, better input features brought more than a different network, although the network still mattered on raw signals. For a team with limited time, this suggests an order of work. Build a sound reference for normal behaviour first, test a simple model honestly, and add depth only where it pays.

### 8.3 What the pipelines have in common

Read together, the studies share a structure even though the authors come from different fields. Data is cleaned and cut into windows. A model of normal behaviour produces an expected value. The difference becomes a score, and a rule turns the score into an action. The parts around the network do much of the work. Rules removed the false reports in [18], persistence reduced the false alarms in [20] and [25], and rules carried the diagnosis in [38]. These parts are rarely named in the title of a paper, and they decide whether the system can be used.

## 9. Research gaps and challenges

### 9.1 Few real engine failures

Only a handful of the core studies use recordings of real engine faults. ALFA has 23 flights with engine failures [20], Li et al. created faults on one engine [15], and He et al. followed one engine to its end [16]. Most of the others rely on simulation or on related machines. A model for UAV piston engines still lacks a shared public data set with several engines.

### 9.2 Tests that are too friendly

Random splits remain common, even for windows cut from one recording. Table VII shows how much this can hide. A study that reports only the easier result leaves the reader unable to judge it.

### 9.3 No agreed unit for false alarms

Some papers count time steps, some windows and some events. Among the detection studies in Table III, only Sezgin [20] reports false alarms per hour together with the delay. Without a common unit, detectors cannot be compared.

### 9.4 Unknown faults

Most classifiers must choose one of the faults they were trained on. In service the next fault may be a new one. A method that can answer “unknown” is needed, and novelty memories such as [22] are a candidate that has hardly been tested on engines.

### 9.5 Uncertainty for the single machine

Conformal methods give a promise on average. The operator of one aircraft needs to know how good the promise is for that aircraft. The failure for one engine in [29] shows that the gap is real.

### 9.6 Explanations that sound right

Correct numbers in a sentence do not make the sentence true [38]. Checks that compare a claim with its source, including the right sensor and the right moment, are at an early stage.

## 10. Future scope

### 10.1 Directions for research

The gaps suggest concrete next steps. For detection, several detectors, among them a fly-inspired memory and a plain Mahalanobis distance, should be compared on the same unseen flights at the same number of false alarms per hour. For diagnosis, networks should be trained on simulated faults, on real faults and on both, and then tested on the same real engine, so that the value of the simulator becomes visible. For life prediction, whole engines should be held out, and every result should be shown next to a constant guess. For language models, the interesting measure is how often a false statement reaches the user, and how many correct answers are lost when a checker becomes stricter. Federated learning is a natural way to combine the data of several operators, and it still needs a test with operators that are really separate.

### 10.2 A checklist for fair evaluation

Table IX condenses the lessons into questions that an author can answer in a few lines, and that a reader can use to judge a paper.

**Table IX. Checklist for machine learning studies in engine health monitoring**

|Step|Report|Compare with|
|---|---|---|
|Data|Source, number of machines and flights, who made the labels|The number of independent recordings, not only windows|
|Split|What is held out: sample, flight, engine or site|A random split, to show the difference|
|Detection|False alarms per hour, delay and missed events|A simple statistical detector at the same alarm rate|
|Diagnosis|Known causes, unknown cases and confidence|The same model without its strongest channel|
|Life prediction|Unit, end point and range of the estimate|A constant guess and an age-only model|
|Language model|Share of false statements and refused answers|Direct tool output without a language model|
|Deployment|Computer, time for each window and memory|The same pipeline on the target hardware|

## 11. Conclusion

We followed sensor data from the engine to the explanation and looked at how each step has been solved with machine learning. Researchers have tried almost every family of models, from distance measures and tree ensembles to Transformers, graph networks, Mamba and language model agents. Many of the ideas are good, and several can be reused directly: compare with a twin before classifying, borrow a trained vision network when data is scarce, learn across operators without moving the data, and keep the language model away from the calculation.

The numbers need more care than the ideas. In the eight studies that allowed a comparison, a harder test always gave a weaker result, and in one case the model fell behind a constant guess. More complex networks helped in forecasting but often made little difference in detection. For UAV engines we therefore see the largest benefit in better data, honest splits and good features, followed by careful calibration, and only then in larger models.

This survey has limits. The papers were selected by hand, one core paper was available only as an abstract, one was read in a manuscript version, and the comparisons in Table VII come from studies that chose to report both sides. Within these limits the message is clear. A model for engine health should be judged on a machine it has never seen.

## References

[1] S. Hochreiter, J. Schmidhuber, “Long Short-Term Memory”, Neural Computation, vol. 9, no. 8, pp. 1735-1780, 1997. doi: 10.1162/neco.1997.9.8.1735.

[2] S. Yan, Y. Zhang, X. Gong, “A Physics-Guided Spatio-Temporal Attention Graph Network for Unsupervised Aircraft Engine Anomaly Detection”, Mathematics, vol. 14, no. 18, Art. 3413, 2026. doi: 10.3390/math14183413.

[3] M. G. Kapteyn, J. V. R. Pretorius, K. E. Willcox, “A probabilistic graphical model foundation for enabling predictive digital twins at scale”, Nature Computational Science, vol. 1, no. 5, pp. 337-347, 2021. doi: 10.1038/s43588-021-00069-0.

[4] B. Erdem, S. A. Hatipoğlu, M. Konar, K. El Haloui, E. C. Ozkat, “Machine Learning Baselines of Engine Fuel Flow and Exhaust Gas Temperature Validated on Unseen Boeing 747-400F Flights”, Aerospace, vol. 13, no. 12, Art. 1156, 2026. doi: 10.3390/aerospace13121156.

[5] H. A. Phoulady, A. Phoulady, “Retrospective Detection and Temporal Localization of Sensor-Fault and Valve-Sticking Signatures in Piston Aircraft Flight Logs”, IEEE Access, vol. 14, pp. 111554-111570, 2026. doi: 10.1109/access.2026.3715214.

[6] Y. Wang, R. He, F. Wang, T. Liu, Y. Zhang, Z. Wei, “Flight Data Anomaly Detection for General Aviation: Evidence Requirements for Performance Degradation Assessment and Continuing Airworthiness-A Review”, Electronics, vol. 15, no. 23, Art. 5502, 2026. doi: 10.3390/electronics15235502.

[7] M. Hedayati, A. Barzegar, A. Rahimi, “Fault Diagnosis and Prognosis of Satellites and Unmanned Aerial Vehicles: A Review”, Applied Sciences, vol. 14, no. 20, Art. 9487, 2024. doi: 10.3390/app14209487.

[8] Z. Qi, J. Ren, W. Gan, P. S. Yu, “Industrial Fault Diagnosis: A Survey on Evolution Toward LLMs and Agentic Systems”, IEEE Internet of Things Journal, vol. 13, no. 24, pp. 62130-62154, 2026. doi: 10.1109/jiot.2026.3739695.

[9] L. G. Di Maggio, “Toward Autonomous LLM-Based AI Agents for Predictive Maintenance: State of the Art, Challenges, and Future Perspectives”, Applied Sciences, vol. 15, no. 21, Art. 11515, 2025. doi: 10.3390/app152111515.

[10] Faizanbasha A., U. Rizwan, “Deep learning-stochastic ensemble for RUL prediction and predictive maintenance with dynamic mission abort policies”, Reliability Engineering & System Safety, vol. 259, Art. 110919, 2025. doi: 10.1016/j.ress.2025.110919.

[11] Z. Wei, Y. Hu, X. Chen, Y. Zhang, J. Liu, W. Wang, “An intelligent fault diagnosis method for general aviation aircraft based on multi-fidelity digital twin with LLM-driven multi-agent calibration and hybrid-provenance failure-mode knowledge injection”, Chinese Journal of Aeronautics, Art. 104600, 2026. doi: 10.1016/j.cja.2026.104600.

[12] M. Wu, H. Zhou, R. Yao, S. Ren, “Life prediction and health assessment of aero-engine gas path using digital twin and deep learning”, Complex & Intelligent Systems, vol. 11, no. 9, Art. 399, 2025. doi: 10.1007/s40747-025-02027-z.

[13] M. J. C. S. Reis, A. J. D. Reis, “Edge-Based Real-Time Fault Detection in UAV Systems via B-Spline Telemetry Reconstruction and Lightweight Hybrid AI”, Sensors, vol. 25, no. 16, Art. 4944, 2025. doi: 10.3390/s25164944.

[14] M. Arias Chao, C. Kulkarni, K. Goebel, O. Fink, “Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions for Prognostics and Diagnostics”, Data, vol. 6, no. 1, Art. 5, 2021. doi: 10.3390/data6010005.

[15] S. Li et al., “Research on a Small-Sample Fault Diagnosis Method for UAV Engines Based on an MSSST and ACS-BPNN Optimized Deep Convolutional Network”, Processes, vol. 12, no. 2, Art. 367, 2024. doi: 10.3390/pr12020367.

[16] P. He, W. Yu, S. Deng, H. Dong, Z. Huang, “A Multi-Sensor Fusion-Based Remaining Useful Life Prediction Model for UAV Engines”, Drones, vol. 10, no. 9, Art. 705, 2026. doi: 10.3390/drones10090705.

[17] A. Karkadakattil, “Physics-Informed Telemetry Simulation and Shap-Based Explainable Machine Learning for Multi-Sensor UAV Fault Diagnosis”, Transactions on Aerospace Research, vol. 2026, no. 2, pp. 1-37, 2026. doi: 10.2478/tar-2026-0007.

[18] O. Grigore-Müler, Ș. A. Costea, “Hybrid Deep Learning and Decision-Logic Framework for Predictive Health Monitoring of General Aviation Aircraft”, Technologies, vol. 14, no. 12, Art. 794, 2026. doi: 10.3390/technologies14120794.

[19] W. R. Khattak, A. Salman, S. Ghafoor, S. Latif, “Multi-modal LSTM network for anomaly prediction in piston engine aircraft”, Heliyon, vol. 10, no. 3, Art. e25120, 2024. doi: 10.1016/j.heliyon.2024.e25120.

[20] A. Sezgin, “Federated Flight Anomaly Detection with Self-Supervised Forecasting: A Flight-Disjoint Evaluation”, Sensors, vol. 26, no. 20, Art. 6376, 2026. doi: 10.3390/s26206376.

[21] S. Dasgupta, C. F. Stevens, S. Navlakha, “A neural algorithm for a fundamental computing problem”, Science, vol. 358, no. 6364, pp. 793-796, 2017. doi: 10.1126/science.aam9868.

[22] S. Dasgupta, T. C. Sheehan, C. F. Stevens, S. Navlakha, “A neural data structure for novelty detection”, Proceedings of the National Academy of Sciences, vol. 115, no. 51, pp. 13093-13098, 2018. doi: 10.1073/pnas.1814448115.

[23] S. Bates, E. Candès, L. Lei, Y. Romano, M. Sesia, “Testing for outliers with conformal p-values”, The Annals of Statistics, vol. 51, no. 1, pp. 149-178, 2023. doi: 10.1214/22-aos2244.

[24] M. Mudasir et al., “RBC-AD: conformal anomaly detection with explicit false-alarm control for the Tennessee Eastman Process”, Connection Science, vol. 38, no. 1, Art. 2707826, 2026. doi: 10.1080/09540091.2026.2707826.

[25] W. F. Nogueira, M. A. d. C. Michalski, A. H. d. A. Melani, L. D. R. d. S. Custodio, D. C. Zachariadis, G. F. M. d. Souza, “Anomaly Detection in Wind Turbines: Persistence-Based Alarm Confirmation for False-Alarm Mitigation and Detection-Latency Trade-Offs”, Sensors, vol. 26, no. 12, Art. 3896, 2026. doi: 10.3390/s26123896.

[26] L. Yuan, G. Han, P. Dong, “Improved bayesian network with graph attention and prior algorithm for aircraft engine fault root cause analysis”, Scientific Reports, vol. 16, no. 1, Art. 5924, 2026. doi: 10.1038/s41598-026-36883-7.

[27] S. M. Lundberg, S. Lee, “A Unified Approach to Interpreting Model Predictions”, Advances in Neural Information Processing Systems 30, 2017. https://proceedings.neurips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html

[28] H. Özcan, “Interpretable ensemble remaining useful life prediction enables dynamic maintenance scheduling for aircraft engines”, Scientific Reports, vol. 15, no. 1, Art. 39795, 2025. doi: 10.1038/s41598-025-23473-2.

[29] L. Lang, Z. Wei, K. Zhang, Z. Qiu, “Multi-Sensor Ensembles With Uncertainty-Adaptive Conformal Calibration for Aero-Engine Remaining Useful Life Prediction”, IEEE Access, vol. 14, pp. 176872-176888, 2026. doi: 10.1109/access.2026.3751338.

[30] D. Tang, “A deep learning framework for remaining useful life prediction of turbofan engines with partial sensor failure”, PLOS One, vol. 21, no. 4, Art. e0347312, 2026. doi: 10.1371/journal.pone.0347312.

[31] P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks”, Advances in Neural Information Processing Systems 33, 2020. https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html

[32] X. Xie, X. Tang, S. Gu, L. Cui, “An intelligent guided troubleshooting method for aircraft based on HybirdRAG”, Scientific Reports, vol. 15, no. 1, Art. 17752, 2025. doi: 10.1038/s41598-025-02643-2.

[33] B. Zhu, H. Huang, Z. Chen, “A Digital-Twin-Based and RAG-Based LLM Agent Framework for Intelligent Bearing Diagnosis and Maintenance”, Applied Sciences, vol. 16, no. 18, Art. 9247, 2026. doi: 10.3390/app16189247.

[34] S. Yao et al., “ReAct: Synergizing Reasoning and Acting in Language Models”, International Conference on Learning Representations, 2023. https://arxiv.org/abs/2210.03629

[35] L. G. Di Maggio, “Predictive Maintenance MCP: An Open-Source Framework for Bridging Large Language Models and Industrial Condition Monitoring via the Model Context Protocol”, Applied Sciences, vol. 16, no. 6, Art. 2812, 2026. doi: 10.3390/app16062812.

[36] F. Maione, S. S. Arici, A. Hasan, M. Sukarevicius, E. Akyuz, A. Karlsen, “Agentic AI for autonomous condition monitoring and predictive maintenance of marine vessels”, Ocean Engineering, vol. 364, Art. 127078, 2026. doi: 10.1016/j.oceaneng.2026.127078.

[37] A. Papacharalampopoulos, O. M. Karagianni, P. Stavropoulos, “Cognitive Supervisory Control with LLM Reasoning Agent for Fault-Tolerant Process Systems: A Digital Twin Perspective”, Processes, vol. 14, no. 14, Art. 2298, 2026. doi: 10.3390/pr14142298.

[38] M. M. U. Fahim, M. A. Siddique, S. M. Pol, A. J. Lopes, “Bearing Fault Diagnosis with Tool-Augmented LLM Agents: A Rule-Verified Multi-Agent System for Collaborative Manufacturing”, Information, vol. 17, no. 12, Art. 1197, 2026. doi: 10.3390/info17121197.

[39] B. Galitsky, A. Rybalov, “Neuro-Symbolic Verification for Preventing LLM Hallucinations in Process Control”, Processes, vol. 14, no. 2, Art. 322, 2026. doi: 10.3390/pr14020322.
