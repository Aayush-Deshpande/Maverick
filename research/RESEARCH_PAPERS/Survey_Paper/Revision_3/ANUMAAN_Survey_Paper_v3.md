# Digital-Twin-Enabled AI for UAV Engine Health Monitoring: A Survey of Fault Detection, Diagnosis, Prognostics and Intelligent Maintenance

**Aayush Deshpande, Prasad Bhalerao, Krushna Bade and Suyash Deshmukh**  
Department of Computer Science and Business Systems  
JSPM’s Rajarshi Shahu College of Engineering, Tathawade, Pune, India

## Abstract

A small change in an engine reading can be the harmless effect of a climb, a failing sensor or the start of a fault that will end the flight. For an unmanned aerial vehicle (UAV), nobody on board can tell the difference. It has to be recognized from telemetry, by software and by an operator on the ground. Machine learning offers methods for every step of this task, but they are usually developed and tested in isolation. This survey follows an engine reading along its complete path. We review how telemetry is checked, how a digital twin supplies the expected value, how deviations are detected, how causes and remaining life are inferred, and how language models explain the result. At every stage we compare the data, the learning methods and the tests behind the reported results. Three findings emerge. Evidence from small aviation piston engines is scarce, and many conclusions rest on simulated turbofans or other machines. Performance usually falls when the test data are truly new. A sound model of normal behaviour, careful calibration and healthy data from the real engine often matter more than a larger network. Errors also pass from one stage to the next, which tests of single stages cannot reveal. We therefore close with a checklist of what each stage should report and hand over, as a step from isolated models towards monitoring systems that an operator can trust.

**Keywords:** anomaly detection; deep learning; digital twin; fault diagnosis; remaining useful life; unmanned aerial vehicle.

## 1. Introduction

### 1.1 A reading that needs an explanation

Consider a UAV that is climbing to its patrol altitude. The exhaust temperature of one cylinder begins to rise. It is still below the limit in the engine manual, so no warning appears, yet it is higher than the operator remembers from earlier flights. The rise may be harmless, because an engine works harder in a climb. It may come from a sensor that has started to drift. It may also be the first sign of a fault that will end the mission two hours later.

To decide what to do, the operator needs answers to a series of questions, and each depends on the one before it. Can the reading be trusted? What should the temperature be at this altitude and power? Is the difference large enough to matter? Which fault would explain it? How quickly will it get worse? Should the flight continue, and what should the maintenance crew look at first? A fixed limit answers none of these questions. It only reports that a value has been crossed, usually after the useful time for a decision has passed.

Machine learning has been applied to every one of these questions, and digital twins have been proposed as the framework that holds the answers together. Most papers, however, work on one question at a time. One group improves anomaly detectors, another predicts remaining life on benchmark data, and a third studies language models for maintenance. A reader who wants to build a complete monitoring system has to work out alone how the pieces fit. In this survey we ask how raw UAV engine telemetry can be transformed into reliable health information and useful maintenance support. We follow that question from the sensor to the operator.

### 1.2 Why one good algorithm is not enough

The stages of a monitoring system depend on each other. A detector compares a measurement with an expected value, so it can be no better than the model that supplies the expectation. A diagnosis starts from the deviations that the detector passes on. A life estimate assumes that the condition of the engine has been recognized correctly, and an explanation written by a language model repeats whatever the earlier stages have concluded. In our example, an undetected sensor drift could be reported as an anomaly, diagnosed as a combustion fault and turned into a short life estimate. The assistant would then explain this wrong result in convincing sentences.

A digital twin offers a way to organize this chain. We use the term for a computational model of one particular asset that is updated with observations from that asset and supports decisions about it. Kapteyn et al. [1] describe a loop in which observations update an estimate of the hidden state and the estimate guides the next action. Detection, diagnosis and prediction can then all work from the same state.

### 1.3 The application behind this survey

Our interest comes from ANUMAAN, a ground-side monitoring application that we are developing for aero piston engines. It receives engine readings from a simulator, a data bus or a recorded flight and compares them with a model of the healthy engine. From the differences it ranks possible faults and estimates how long limits will hold. The operator sees the result on a console with a three-dimensional engine view and can question an assistant about it. It has been exercised with simulated engines and recorded flights, but not yet with a physical UAV engine.

We use the application as a source of practical questions. Where a design problem in ANUMAAN helps to explain why a research topic matters, we say so. Its experimental results are left out, and all findings reported below come from the cited literature.

### 1.4 Existing surveys and the remaining gap

Several reviews cover parts of the path. Yang et al. [2] summarize deep learning for anomalies in UAV flight data. Wang et al. [3] do the same for general aviation and ask what further evidence would link an anomaly to real degradation. Hedayati et al. [4] review diagnosis and prognosis for satellites and UAVs, where the UAV part deals with actuators, rotors and sensors. Mehdipour et al. [5] connect digital twins, data management and artificial intelligence for aviation maintenance. Nie et al. [6] trace fault diagnosis from traditional machine learning to large language models, and Di Maggio [7] discusses what autonomous agents could take over in predictive maintenance. None of these reviews is organized around the path of a UAV engine reading to a maintenance decision, as Table I shows.

**Table I. Existing reviews and the part of the path they leave open**

|Review|Main subject|What remains open for our question|
|---|---|---|
|Yang et al. [2] (abstract)|Deep learning for UAV flight data|Engine faults and all later steps|
|Wang et al. [3]|Anomalies in general aviation flight data and their link to degradation|How a detected anomaly is passed on to diagnosis, life prediction and advice|
|Hedayati et al. [4]|Diagnosis and prognosis for satellites and UAVs|Piston engines, the quality of engine telemetry, language-model assistance|
|Mehdipour et al. [5] (abstract)|Digital twins, data and AI for aviation maintenance|Small piston engines, alarm quality, and how errors pass between stages|
|Nie et al. [6]|Fault diagnosis from machine learning to language models|UAV engines with few labelled faults, and forecasts for a mission|
|Di Maggio [7]|AI agents in predictive maintenance|The detection and prediction models that supply the agent with facts|

### 1.5 Research questions and contributions

We divide the central question into eight research questions, RQ1 to RQ8, which Figure 1 shows together with the stage to which they belong. They follow the order in which a reading is processed, and they also define the structure of the paper. The figure describes the research field, and no particular product. In a running system several of these functions work in parallel.

The paper offers three things that we did not find together in the existing reviews. The first is an evidence map that sorts every application study by its stage and by how close its data come to a real UAV engine. The second is a comparison of cases in which one approach was examined under an easier and a harder condition. The third is a checklist that states, for each stage, what should be reported and what must be handed over to the next stage.

![Figure 1](FIGURES/Fig1.png)

**Figure 1.** Research questions and taxonomy of this survey. Each stage answers a question that the previous stage leaves open. The last question concerns all stages.

The rest of the paper follows this order. Section 2 explains how the studies were chosen. Sections 3 to 7 take one stage after another and return each time to the operator and the rising temperature. Section 8 compares the studies across the stages, Section 9 names what is still missing, and Section 10 proposes how the gaps could be closed. Section 11 concludes the paper.

## 2. Review methodology

Before the first stage is discussed, this section explains where the studies come from, how much of each could be read, and how we judge what a study can show for a UAV engine.

### 2.1 Search and selection

This is a structured narrative survey. An initial collection was assembled during our project from OpenAlex searches and from the references of relevant papers. On 29 December 2026 we added a documented search. Eight queries, such as “UAV piston engine fault diagnosis”, “digital twin aircraft engine fault diagnosis” and “simulation to real transfer engine fault diagnosis”, were sent to OpenAlex and Crossref for articles published from 2020 on. The first 100 records of each query gave 1,600 records, of which 1,440 were unique. In 934 of them the title named a monitoring task, and we read the 111 titles that also combined a UAV, an aircraft or an engine with one of our topics. Many of these papers were already in the collection. Six were added, among them two studies on piston aero engines and two reviews.

We gave priority to studies of UAV and aircraft engines that have an identifiable learning task, a described data source and a test that can be examined. Studies from other fields were included when they isolate a question that the engine literature leaves open, for example the effect of waiting before an alarm is raised. Hardware design and combustion modelling were left out. The survey is not a systematic review. Only the first records of each query were screened, the selection was made by one team, and relevant papers may be missing.

### 2.2 Sources and access

The bibliography contains 64 sources. Forty-six are application studies, which means that they build or test a part of the path described above. They are the basis of our comparison. Six are the related reviews from Section 1.4. Another eleven introduce general methods or their background and are explained where they are first needed. The last one is a study on mission-abort decisions. For this study and for two of the reviews [2], [5] only the abstract was available, and we use them only to describe their aim.

The full text of all application studies was available, and we examined the sections on data, method, test and results. For Wei et al. [8] we worked with a manuscript version and for Heddoub et al. [9] with the version deposited by the authors, so details may differ from the published articles. Bibliographic data were checked against Crossref.

### 2.3 What was extracted and how it is used

For every application study we recorded where the data and the labels came from, which learning method was used and how training and test data were separated. We also noted the main result and the limitations. The origin of the evidence matters, because a method that works on a bearing has not been shown to work on a UAV engine. Figure 2 therefore sorts the studies by stage and colours them by the origin of their data. The colours run from small aviation piston engines on a test stand, through UAV flights, other aircraft and simulated turbofans, to machines of a different kind. Supplementary Table S1 describes every study in one row.

Four of the 46 studies use a small aviation piston engine on a test stand, three for diagnosis and one for life prediction, and two of them name a UAV engine [10], [11]. The work on life prediction otherwise relies on simulated turbofans, and most of the work on assistance on other machines.

![Figure 2](FIGURES/Fig2.png)

**Figure 2.** Evidence map of the 46 application studies. Each tile is one study, placed at its main stage. The darker the tile, the closer its data come to a UAV piston engine.

This imbalance should be kept in mind while reading the next sections. They follow the path stage by stage and begin with the reading itself.

## 3. Telemetry engineering and software digital twins

The operator in our example first needs to know whether the temperature reading is real, and then what the temperature should have been. The first is a problem of data engineering. The second is the core task of a digital twin. We treat them together, because a twin that is updated with badly prepared data will drift away from the engine it represents. The section follows one reading from the sensor message, through the repair of gaps, to its comparison with an expected value. It ends with the question of where the data for learning come from.

### 3.1 From sensor messages to consistent data

Engine readings reach the ground through several interfaces and at different rates. Temperatures change slowly and may be sent once per second, while vibration is sampled thousands of times per second. Messages can arrive late, in the wrong order or not at all. Before any model is applied, each value needs a name, a unit, the time at which it was measured and a mark that says whether it is valid. The time of measurement is easily confused with the time of arrival. If a delayed temperature is combined with the latest throttle position, the pair describes a state that the engine was never in. In a climb this alone can look like an anomaly. A message may even be false on purpose. The data bus of many vehicles does not check who sent a message, and Jang et al. [12] showed that a small neural network on dedicated hardware can recognize injected messages within microseconds.

A common data format protects the later stages from such details. In ANUMAAN, for instance, a simulated engine, a bus connection and a recorded flight all deliver the same record. The format has no field for the fault that a simulator has injected. The monitoring software cannot read the answer by accident. Any study that trains on simulated faults should offer the same guarantee.

### 3.2 Missing and damaged readings

A common format does not help when a value never arrives. Two strategies for incomplete telemetry appear in the literature. The first repairs the signal. Reis and Reis [13] fit smooth spline curves through irregular UAV readings and evaluate the curves at regular intervals. A small on-board detector then always receives an input of fixed length. Tang [14] trains a generative network that fills in the channels of failed sensors before remaining life is predicted. A related idea is the virtual sensor. Hossain et al. [15] trained a network to estimate quantities in a nuclear plant at places where no sensor can be installed. The second strategy treats the gap as information. Phoulady and Phoulady [16] look for the traces that faulty sensors leave in piston engine logs, because the disturbance itself is what the maintenance crew should find.

The two strategies can work against each other. A repaired signal keeps a predictor running. It may also replace the sudden loss of a sensor with a plausible curve and so hide the very event that should be reported. Figure 3 shows a simple way to serve both purposes. The estimate goes to the functions that need a complete input. The gap and the age of the last real reading stay visible to the diagnosis and to the operator.

![Figure 3](FIGURES/Fig3.png)

**Figure 3.** Handling of a missing temperature reading. The estimate supports prediction, and the gap stays visible for diagnosis.

### 3.3 Simulator, digital twin and three-dimensional view

Once the data are in order, they can be compared with a model. Three terms are often mixed at this point. A simulator calculates how an engine of a given type behaves. A digital twin is tied to one individual engine and changes when new observations arrive. A three-dimensional view displays a state, whether or not a model stands behind it.

The reviewed studies place the emphasis differently. Kapteyn et al. [1] come closest to the full definition. They adjusted a structural model to an individual aircraft with physical measurements and then updated its state during a flight, although the damage in that flight was simulated. Wu et al. [17] concentrate on the connection between model and user. A deep network estimates the condition of a turbofan, and the result colours a three-dimensional model quickly enough for live use. Wei et al. [8] use the twin mainly as a source of data, since real fault recordings of light aircraft are scarce. Hartwell et al. [18] show what such a twin can look like in service. A small network on the monitoring computer of an aero engine predicts the signals together with an uncertainty, sends only the surprising data to the ground, and receives an updated model in return. It detected a known fault that had occurred in flight. All of these designs are useful, but only a state that is updated from measurements can tell our operator what this particular engine should be doing now.

### 3.4 Expected behaviour and residuals

The most important product of the twin is the expected value. Let y be a measured reading, ŷ the value expected for the present operating condition, and σ the normal scatter of their difference. The normalized residual is

r = (y − ŷ) / σ    (1)

For the climbing UAV, ŷ already contains the higher temperature that belongs to a climb. What remains in r is the part that the flight condition does not explain, which makes residuals a better input for learning than raw readings. The principle is well established. Simon and Rinehart [19] at NASA compared a running engine with its model and detected bleed-valve faults in real test data without false alarms. Recent work supports it for learned classifiers. Wei et al. [8] trained the same convolutional classifier on different inputs from simulated flights. They measured the result with the F1 score, which combines how many faults are found with how many alarms are correct, and averaged it over all fault classes (macro F1). A value of 1 is perfect. Residuals from a perfect healthy reference gave 0.961, residuals from a learned reference 0.955 and raw readings 0.914. A perfect reference exists only in a simulator, so the small loss of the learned one is the more useful result.

A learned reference has its own weakness. Erdem et al. [20] predicted the fuel flow and exhaust temperature of airliner engines with seven models, from linear regression to recurrent networks. One of them was a boosted-tree model, which combines many small decision trees. When the seconds of all flights were mixed at random, it reached a fuel-flow error of 48.0 kg/h. For a flight that was completely left out, which was also a different aircraft, the error rose to 115.1 kg/h [20, Table 8]. A residual of this size may say more about the reference than about the engine. The expected value therefore needs a statement of its uncertainty, and the reference must be tested on unseen flights before its residuals are called health indicators.

### 3.5 Where training data come from

The last two studies already show how much depends on the data. Reference models, detectors and classifiers all need them, and real engine faults are rare. Researchers have responded in three ways. Some damage or wear out a real engine under supervision. Li et al. [10] recorded the vibration of a UAV engine with deliberately created faults. He et al. [11] ran a small UAV engine for about 82 hours until severe cylinder and piston wear. Two further groups used small piston aero engines on a test bench, one with many ignition, fuel and mechanical faults [21], the other with a wrong ignition timing [22]. Such data are authentic but cover few conditions. Others simulate. The N-CMAPSS data set [23] feeds recorded flight conditions into a turbofan model and adds modelled wear until the end of life. The result is a set of complete histories, which operators rarely possess. A third group adds artificial disturbances to real recordings, as Reis and Reis [13] did with flight logs, and so keeps the natural noise while the fault itself remains synthetic.

None of these sources is sufficient alone. A model trained on simulated faults also learns the assumptions of the simulator, and a model trained on one real engine learns that engine. Both effects appear again in the following sections.

At this point the operator has a reading that can be trusted, an expected value and a residual. Someone, or something, still has to decide whether the residual is large enough to deserve attention.

## 4. AI-based anomaly detection and alarm reliability

A detector receives the residuals and must separate ordinary scatter from the beginning of a problem. It has to do so mostly without examples of faults. The usual solution is to learn what normal data look like and to measure how far a new observation departs from it. The methods differ in how they describe “normal”, and this difference decides which deviations they can see. We begin with the simplest descriptions, continue with deep networks and with a memory inspired by the fruit fly, and then ask how a score becomes an alarm that an operator will accept.

### 4.1 Statistical and classical machine learning methods

The simplest description uses the mean μ and the covariance Σ of healthy residual vectors. The squared Mahalanobis distance

D² = (r − μ)ᵀ Σ⁻¹ (r − μ)    (2)

becomes large when a combination of readings is unusual, even if each reading alone looks acceptable. In our example, a slightly high exhaust temperature together with a slightly low fuel flow may be more suspicious than either of them. Other classical methods pursue the same aim without assuming a particular distribution. An isolation forest measures how easily a sample can be separated from the rest, a one-class support vector machine draws a boundary around the healthy data, and nearest-neighbour methods look for a similar healthy example. They need little data, train quickly and can be explained to an operator.

These methods are also the right yardstick for deeper models. Grigore-Müler and Costea [24] compared an autoencoder, a small neural network that is explained in the next section, with an isolation forest and a one-class support vector machine on healthy flights of a simulated light aircraft. All three marked about one percent of the time steps as abnormal, so on this test the deep model had no advantage. Whether it would find faults earlier was left for future work.

### 4.2 Deep learning on time series

Classical detectors usually look at one moment at a time. Many engine problems, however, show themselves in the way that signals develop, and this is where deep learning has more to offer. Two principles dominate. Reconstruction models, such as autoencoders, compress a window of data and rebuild it, on the assumption that a network trained on healthy data will rebuild a faulty window badly. Forecasting models, often long short-term memory (LSTM) networks [25], predict the next values and treat the forecast error as the score. A reconstruction model may miss a fault that it has learned to copy, and a forecasting model may adapt once the fault has filled its input window.

The studies closest to our application use forecasting. Khattak et al. [26] predicted the cylinder head and oil temperatures of a six-cylinder piston aircraft engine 120 seconds ahead. For the cylinder head temperature, an LSTM reduced the error to about a fifth of that of a decision tree [26, Table 2]. The history of the signal clearly carries information. The critical event was itself defined by temperature limits. The study therefore shows that a temperature can be forecast early, while a confirmed engine failure was not part of the test. Sezgin [27] trained an LSTM forecaster on flights of a small fixed-wing UAV in which engine power or control surfaces were made to fail on purpose. The training was federated. Each client kept its flights and shared only model weights, with almost no loss compared with central training. The aircraft and its failures are far from a wearing piston engine. We still return to this study below, because its evaluation of alarms is among the most complete.

Both studies look at the course of the signals. Neither considers explicitly how the sensors influence each other. Yan et al. [28] addressed this with a graph network in which every sensor is a node. The links come partly from engine physics and partly from correlations in healthy data. The model was the best of nine on simulated turbofan engines and also on real airline recordings. Its F1 score, however, fell from 0.994 to 0.855 between the two [28, Tables 6 and 9], and the order of the simpler models changed. A Transformer-based autoencoder that was clearly better than a plain autoencoder in simulation was slightly worse on the airline data.

Which architecture is best for flight data is therefore an empirical question. Jasra et al. [29] compared recurrent, convolutional and Transformer models on airline flights against the judgement of experts and preferred an LSTM with attention. Very large models are not automatically better either. In the comparison by Yassine et al. [30], compact forecasting models found anomalies more reliably than general language models and at a much lower cost.

The airline data show how much a real recording can change the picture, and tests on working piston engines are rarer still. Upadrashta and Wijaya [31] monitored a turbocharged diesel engine on a cargo vessel and induced faults of different severity. A stacked autoencoder recognized a clogged turbocharger nozzle almost perfectly, while its balanced accuracy for a clogged intercooler was only 75% [31, Table 3]. A detector can thus look excellent on one fault and miss another on the same engine, which a single average score would conceal.

### 4.3 Unfamiliar patterns and fly-inspired memory

The methods so far compress normal behaviour into the parameters of a model, and they must be trained again when the engine enters conditions they have not seen. An alternative is to remember what has been seen. Such a memory is attractive for engine monitoring because it can be extended with new healthy data at any time, without training a network again.

An efficient form of such a memory comes from the fruit fly, an animal whose nervous system has become a model for computer scientists as well as biologists. Researchers at Janelia and Google DeepMind, for example, have built a physics-based virtual fly whose neural controllers learn to walk and to fly [32]. That work concerns movement. For monitoring, an earlier finding about the sense of smell is more useful. Dasgupta et al. [33] showed that the fly spreads a small input over many neurons through sparse random connections and keeps only the few most active ones. The resulting code, known as FlyHash, preserves similarity, since similar inputs activate many of the same neurons. In later work, Dasgupta et al. [34] described how the fly judges novelty with this code. The connections of neurons that have been active before are weakened, so a familiar smell produces a weak signal and an unknown one a strong signal. The authors related the mechanism to the Bloom filter of computer science, and we call the resulting detector a fly Bloom filter, or FlyBloom.

Figure 4 transfers the principle to engine residuals. A vector r is multiplied by a fixed sparse random matrix W, and the k largest results are kept. Their positions are then compared with the positions used during healthy operation. No gradient-based training is needed, and the memory is small enough for an on-board computer.

![Figure 4](FIGURES/Fig4.png)

**Figure 4.** Novelty detection with a fly-inspired memory, drawn after the ideas in [33] and [34]. Only the memory changes during learning, while the random projection stays fixed.

The principle has a consequence for health monitoring. If all residuals double, W(2r) equals 2Wr and the same positions win. The code describes the pattern of a deviation and ignores its size, so a fault that grows without changing its pattern would remain equally familiar. We met this problem in our own detector, where the magnitude of the residual has to be supplied as additional information. The original studies [33], [34] did not deal with engines, and we found no published comparison with equation (2) on engine data at an equal false-alarm rate. The idea is promising, but for engines it is still untested in the literature.

A neighbouring study shows why such a test matters. Aslan and Altinors [35] listened to the electric motors of a quadcopter with a network of spiking neurons, another idea borrowed from biology, and let a genetic algorithm choose the parameters of the neurons. On clean recordings the macro F1 score was 0.94. With added noise it fell to 0.84 and, at a higher level, to 0.07. A biological model does not make a detector robust by itself.

### 4.4 From a score to an alarm

Whichever way “normal” is described, by a covariance, a network or a memory, the detector produces a score, and a threshold must turn it into a decision. Setting this threshold by trial on one data set is a common source of disappointment. Conformal methods offer a more principled way. Given the scores of n healthy calibration samples, the p-value of a new score s is [36]

p(s) = (1 + number of calibration scores ≥ s) / (n + 1)    (3)

If calibration and operation follow the same distribution, an alarm at p(s) ≤ 0.05 affects on average no more than five percent of healthy samples, whatever the detector behind the score. The condition is essential. Mudasir et al. [37] applied conformal thresholds to a simulated chemical plant. When only data recorded after a fault were evaluated, 3.6% of the healthy windows raised an alarm. When complete recordings were used, including the healthy period before the fault, the share rose to 34.3% [37, Section 4.4]. The detector had not changed. It had met a kind of healthy operation that its calibration did not cover. A detector calibrated only in cruise could face the same problem when the aircraft begins to climb.

A second instrument is persistence, which means that an alarm is raised only after the score has remained high for some time. Nogueira et al. [38] compared four detectors on wind turbine data and found the same trade-off in all of them. A moderate waiting time removes many false alarms, and a long one hides weak faults. Sezgin [27] quantified the effect for the UAV flights. Waiting for half a second reduced false alarms from 66 to about 8 per hour. In return, fewer failures were found and the typical delay grew from less than one second to more than three, as Figure 5 shows. The available healthy flight time was short, so the hourly rates should be read as rough values. Other rules can serve the same purpose. Hundman et al. [39] forecast spacecraft telemetry with an LSTM and discarded weak error peaks. The share of correct alarms rose from 49% to 88%, at the cost of a few missed anomalies. In the light aircraft simulation of Grigore-Müler and Costea [24], a rule layer behind the detectors removed the remaining false reports on healthy flights.

![Figure 5](FIGURES/Fig5.png)

**Figure 5.** The cost of fewer false alarms, after Sezgin [27, Table 9]. The first two rows differ only in the waiting time. The last row also uses a higher threshold. Each column has its own scale.

The best setting depends on the user. An operator who controls several aircraft may accept a few seconds of delay in exchange for silence, while a sudden loss of oil pressure allows no waiting. A study should therefore report two values together, the false alarms per hour of healthy operation and the delay after the start of a fault. Among the engine and flight studies in our collection, only Sezgin [27] gives both. How alarms are counted also matters. Kim et al. [40] showed that a common scoring rule, which counts a whole event as found when a single point is hit, can make even random scores look excellent.

### 4.5 What detection leaves open

Taken together, these studies show that deviations in engine data can be found automatically and that sequence models help when the development over time matters. They also show that calibration decides how often the operator is disturbed for nothing. What they do not show is that a detector trained on one aircraft can be used on the next without adjustment. When Sezgin held out complete groups of flights instead of single flights, detection fell from 82.8% to 71.1% of the failures at the same alarm setting [27, Table 10].

There is also something no detector can say. The alarm tells our operator that the exhaust temperature does not fit the climb. Whether the thermocouple, the fuel injector or the ignition is responsible remains open, and each would require a different action.

## 5. Intelligent fault diagnosis and explainable AI

Diagnosis asks for the cause of a deviation. It is harder than detection in one important respect. Normal behaviour can be learned from many hours of ordinary flight. A classifier of faults needs examples of each fault, and for a UAV engine there may be none. Researchers have tried to get around this shortage by extracting labels from old recordings, by borrowing knowledge from other data, by simulating faults and by adding expert knowledge. This section takes up these ways in turn, after a question that comes before all of them.

### 5.1 Is it the engine or the sensor?

Before a fault is named, it must be clear whether the engine has changed at all. A drifting thermocouple and an overheating cylinder can produce the same curve in a single channel. They differ in what the other channels show. If a cylinder really runs hotter, its cylinder head temperature should follow, and the engine may lose some power. If only one reading moves while everything connected with it stays as expected, the sensor is the more likely cause. Sensor validation is therefore a form of diagnosis and needs the relations between channels, which the twin already provides.

Phoulady and Phoulady [16] studied this distinction on real piston aircraft data. From more than 30,000 flight logs, simple rules selected suspicious flights. An annotator trained by maintenance experts then marked the intervals that looked like a sensor fault or a sticking exhaust valve. Neural networks then learned to find these intervals. Measured time point by time point, the best model reached a macro F1 score of 0.933. Measured by complete events, the same model reached 0.689, because it often broke one event into several pieces [16, pp. 10 to 11]. The authors point out that the labels describe visual patterns and were not confirmed by repair records, and that no separate test set was reserved. The study thus shows that such signatures can be located in real logs. It cannot show how often the marked cause was the true one.

### 5.2 Learning from few or simulated faults

Labels from old recordings are one answer to the shortage of examples. Another is to borrow experience from a different task. Li et al. [10] converted the vibration of a UAV engine into time-frequency images and classified them with ResNet-18, an image network trained beforehand on everyday photographs. Only its last layer was trained on engine data. The reported accuracy for five engine states is 97.2%. The result is encouraging because it was obtained on a real UAV engine. The test set, however, is described as five samples per state, drawn at random from the same recordings as the training data. The reported accuracy cannot result from a single pass over so few samples. We read the study as evidence that the transfer idea works in principle. A second study on a piston aero engine has a similar shape. Yang et al. [22] recognized a wrong ignition timing from acoustic emission without a single error, but for one type of fault and with 100 test samples. The larger comparison by Shen et al. [21] is a warning. Knowledge learned on one small engine was much harder to transfer to another engine than to another speed or sensor position of the same engine.

If no recordings of a fault exist at all, the fault can be simulated. Karkadakattil [41] generated UAV telemetry with injected faults in motor, battery and sensors, and a random forest classified it with an accuracy of more than 99%. Wei et al. [8] simulated 19 engine faults of a light aircraft. In their comparison of 24 combinations, the type of input had a considerably larger effect than the type of classifier. With the best input, four different deep networks were almost equal, while two classical classifiers followed at some distance. Both studies test on data from the generator that produced the training data, so the loss on a real engine remains unknown.

There are reasons for hope. A controller trained entirely in simulation has steered the plasma of a real fusion reactor [42], and a network trained on simulated bearings recognized most faults on a laboratory test rig [43]. For an engine, Karhinen et al. [44] measured the loss directly. They trained a convolutional network on simulated torsional vibration of a large gas engine and tested it on the real one. Transferred without any adaptation, the network recognized the presence of a fault in 58% of cases, which is close to guessing. Normalization and added noise raised the value to 92%. When healthy recordings of the real engine were included in training, it reached 100%, as Figure 6 shows. Only one real fault, a misfire in one cylinder, was available for the test, so the last value should not be generalized. The practical lesson is still valuable. Normalization costs nothing, healthy data can be collected on any working engine, and in this test the two together removed the gap that the simulated faults had left.

![Figure 6](FIGURES/Fig6.png)

**Figure 6.** From simulated faults to a real engine, after Karhinen et al. [44, Table 6]. Accuracy of recognizing a fault on the real engine. Guessing would give 50%.

### 5.3 Reasoning with probabilities

All classifiers so far output a single label and hide how close the decision was. Probabilistic methods keep several candidates and rank them, which suits our operator better, because a ranked list shows what to check first and what else is possible. For evidence e and possible causes h, Bayes’ rule gives

P(h | e) = P(e | h) P(h) / Σⱼ P(e | hⱼ) P(hⱼ)    (4)

The prior P(h) allows experience to enter. A frequent fault is preferred over a rare one until the evidence speaks against it. This is also the point at which data are most often missing. Yuan et al. [45] worked with 634 written records of aircraft engine faults and wanted to trace visible symptoms back to their deeper causes, for which few examples exist. They restricted the possible links in a Bayesian network with engineering knowledge and used graph attention to estimate the prior importance of each cause. The true cause was ranked first in about 82% of cases, compared with 71% for a simpler graph network. Since the records were divided at random, the result applies to records of the same kind.

Equation (4) contains a trap. The probabilities are distributed among the causes on the list, and if the true cause is missing, one of the others can still receive a high probability. A diagnostic system needs a way to say that none of the known faults fits. Heddoub et al. [9] built this into the method. For each known fault they calibrated a conformal acceptance region, and a sample that fits none of the regions is reported as unknown. On an industrial valve benchmark, every sample of an unseen fault was rejected, while about 6% of ordinary samples were rejected as well. Because unknown faults are rare, only about one in three rejections was a truly unknown fault [9, Table 6]. The method works, and the numbers also show why an “unknown” message needs a follow-up check before anyone acts on it.

The fly-inspired memory of Section 4.3 could serve the same purpose, since an unfamiliar pattern is a reason to distrust the ranking. ANUMAAN uses such a memory as a second opinion beside a Bayesian ranking, without letting it change the decision. For UAV engines, we found no published test of unknown faults.

### 5.4 Showing the evidence

A ranked cause convinces a technician only if the reasons can be inspected. SHAP values [46] are the most common tool for this in the reviewed studies. They divide a prediction among the input features. Karkadakattil [41] used them to show which sensor statistics drive the classification, and Özcan [47] applied them to life prediction. SHAP explains the model, and Rudin [48] argues that for decisions with high stakes one should rather use a model that can be read directly. When two sensors carry similar information, the credit may move from one to the other although nothing has changed in the engine.

A more demanding check removes the most important channel and observes whether the diagnosis survives. If the suspected injector fault disappears as soon as one thermocouple is ignored, the operator should know that the whole diagnosis rests on that sensor. Residuals help here as well, because they can be shown directly: the exhaust temperature is higher than expected, the fuel flow is lower, and the other cylinders are normal.

Causes can thus be ranked and explained when the faults are known and similar data are available. How the condition will develop is a separate matter. An injector that is slightly blocked may allow the mission to be completed, or it may fail within the hour. To plan with a diagnosis, the operator needs a view of the future.

## 6. Remaining useful life and predictive maintenance

Prognostics extends the diagnosis in time. The central quantity is the remaining useful life (RUL), the time or number of flights until a defined end. We first clarify what this number means, because very different quantities are given the same name. We then compare the models that predict it, ask how certain their forecasts are, and finally look at the step from a forecast to a decision.

### 6.1 What the target means

Most studies use C-MAPSS, a public set of simulated turbofan engines, or its successor N-CMAPSS. On these benchmarks, life is counted in flights until a simulated health index reaches zero [23]. The data are complete, and the target is exact because it was calculated. For a real engine, the end must be observed. He et al. [11] ran a UAV engine until severe wear of cylinder and piston. Smaller faults were repaired on the way and did not count as the end of life. They then labelled each engine start by its position in the sequence, from 100% for the first start to 0% for the last. This is a sensible target for learning, but it is a relative position. It can be turned into hours only when the total number of starts is known, which is the case after the engine has worn out.

The difference is important for our operator. A statement that 40% of life remains does not say whether the next flight of six hours can be completed. We return to this point in Section 6.4.

### 6.2 Models for life prediction

The models are relatives of those used for detection, but wear develops slowly, so the length of the history matters more. The studies differ mainly in how they read this history. In the simplest case a person chooses the features. Özcan [47] summarized the sensor history in this way and passed it to boosted trees. Deep models learn the features from the sequence itself. Recurrent networks read it step by step, while a Transformer compares all steps with each other. Wu et al. [17] improved a Transformer by letting it learn the position of each time step, and its average error on C-MAPSS was lower than that of recurrent and convolutional networks. Comparing all steps becomes expensive for long histories. Lang et al. [49] therefore used Mamba, a sequence model whose cost grows only in proportion to the length of the input.

Language models have been tried as well. In a careful comparison on bearings by Wang et al. [50], a plain LSTM had the lowest average error, and the language model needed more than ten seconds for each prediction.

Most of these results come from simulated turbofans, and this is easy to overlook. Jiang et al. [51], for example, name the UAV engine in the title of their work on health grading, but their experiments use the same turbofan benchmark. The study that comes closest to our application is that of He et al. [11], who joined convolutions of several sizes with a Transformer and reported a very small error on data from a real UAV engine.

Which of these models is best? Ranking them by their reported errors would be misleading, since the subsets, window lengths and test procedures differ. Özcan [47] demonstrated how strongly the procedure can influence the result. On the official split of one subset, a boosted-tree model had a mean absolute error of about 5 flights. When training and test data were separated in time with a gap between them, the error rose to about 85 flights. A constant guess, the average life of the training engines, would have been wrong by about 57, as Figure 7 shows. The author concludes that the model does not yet beat this simple reference under the stricter test.

![Figure 7](FIGURES/Fig7.png)

**Figure 7.** One model and two tests, after Özcan [47, Table 10]. Mean absolute error of the predicted life on subset FD001. The dashed line marks a constant guess in the stricter test.

The same caution applies to the UAV engine. He et al. [11] divided the starts of the engine at random into two halves, so that a test start usually has training starts close before and after it. They avoided overlapping windows and state openly that a test on further engines is missing. Their study shows that wear leaves a readable trace in the sensors of a UAV engine. Whether the life of a second engine can be predicted remains to be tested.

### 6.3 Uncertainty and failing sensors

If the error depends so strongly on the test, a single number is not enough. A forecast that will influence a mission must include its own uncertainty. Diao et al. [52] let a network predict an interval that should contain 80% of the true values. When the operating conditions changed, it contained only 59%, and conformal calibration restored the promise. Lang et al. [49] trained an ensemble, that is, many versions of the same model. Where its members disagreed they widened the prediction interval, and they corrected the lower and upper ends separately with conformal calibration. In almost all benchmark settings, the corrected intervals contained the true value as often as promised. For a single test engine, however, a standard conformal method with a target of 80% covered only 35% of the true values [49, p. 13]. The separate correction was needed to restore the promise. An average over many engines can hide a failure on one of them, while an operator is responsible for exactly one.

Forecasts also depend on the sensors that remain. Tang [14] let a generative adversarial network reconstruct missing channels before the prediction and showed on benchmark data that the error grows by more than a third without this step. The method assumes that the system knows which sensor has failed. A sensor that continues to deliver plausible but wrong values would pass unnoticed. The forecast thus depends on the sensor diagnosis of Section 5.1.

### 6.4 From a forecast to a decision

With an uncertainty attached, a life estimate can enter a plan. At this point four quantities are often confused, although each answers a different question. Table II separates them.

**Table II. Four quantities that should not be confused in mission and maintenance planning**

|Quantity|Question it answers|Typical basis|
|---|---|---|
|Remaining useful life|How long until the engine or a part is worn out?|Degradation model trained on complete life histories|
|Time to a limit|When will a reading reach its permitted limit if the present trend continues?|Trend of the residual in the present flight|
|Mission outlook|How likely is it that no limit is reached before the planned landing?|Time to a limit combined with the remaining flight profile|
|Statistical reliability|How often do engines of this type lose power in service?|Failure rate of a fleet, without knowledge of this engine|

For the climbing UAV, the time to a limit and the mission outlook matter during the flight, while remaining useful life matters for the workshop. A fleet failure rate describes an average healthy engine and says nothing about the one with the rising temperature. Figure 8 shows the step that is easily forgotten. A relative life percentage must be converted into time under the planned load before it can be compared with a mission.

![Figure 8](FIGURES/Fig8.png)

**Figure 8.** From a forecast to a planning question. The example uses the relative life label of He et al. [11, Section 3.1].

Few of the reviewed studies carry the forecast as far as a decision. Özcan [47] schedules maintenance when the predicted life falls below a fixed number of flights. Xue et al. [53] calculated what such a threshold costs. If it is too low, forecast errors lead to failures in operation. If it is too high, useful life is thrown away. The best threshold depends on the error of the model and on the assumed costs. He et al. [54] went one step further and chose the time and the extent of maintenance from the whole predicted interval. Both calculations used the turbofan benchmark. The mission-abort study [55], of which we could read only the abstract, aims to connect a life forecast with a policy for ending a mission. We found no study that tests a decision rule on a UAV piston engine.

At the end of this stage the system can offer a recommendation together with its uncertainty. It still has to reach a person who understands it and trusts it no more than it deserves.

## 7. Ground-control interfaces and intelligent maintenance assistance

By now several models have produced residuals, alarms, ranked causes, forecasts and intervals. The operator of our example has little time and wants to know what is happening and what should be done. The last stage is a matter of communication, and it can introduce new errors even if every earlier stage was correct. We start with the display, move on to assistants that search documents and use tools, and then examine how far their statements can be trusted.

### 7.1 Showing the state of the engine

A graphical interface can connect a result with a place. In the system of Wu et al. [17], the predicted condition changes the colour of a three-dimensional engine model. The modules respond in less than a tenth of a second. A highlighted cylinder is understood faster than a table of numbers. The same clarity can mislead, because a coloured part looks certain. If two causes are almost equally probable, the display should show both. The effect of such displays on the decisions of operators was not measured in any of the reviewed studies.

### 7.2 Language models that look things up

A display shows what the system has concluded, but it cannot answer a follow-up question. Large language models (LLMs) can, and this explains the interest in them. Their weakness is equally well known. They produce fluent text even when they lack the facts. Most maintenance studies therefore restrict the model to a role in which it retrieves facts and explains them, while detection and diagnosis remain with other software.

Retrieval-augmented generation (RAG) is the first building block. The system searches a document collection and gives the relevant passages to the model together with the question [56]. Xie et al. [57] applied it to UAV troubleshooting and extended the usual search by meaning with a keyword search and a graph of faults and causes. The answers agreed better with reference answers, and the share of unsupported content fell from 35% to 17% [57, Table 1]. Zhu et al. [58] observed that some questions concern the condition of a machine and others the content of a manual. Their system first decides which source is needed, and this decision was almost always right. For questions that need both sources, the correct passage was found in first place in only 60% of cases [58, Table 10]. An assistant may thus know where to look and still quote the wrong page. For an aircraft engine this includes the danger of quoting a correct procedure for a different engine variant.

### 7.3 Assistants that use tools

Documents describe engines in general. For the state of this engine, an assistant needs access to live data, and the second building block, the use of tools, provides it. In the ReAct scheme, the model alternates between reasoning and calling a function whose result it then reads [59]. Applied to our example, an assistant could request the temperature history, compare the cylinders and then open the matching chapter of the manual. Di Maggio [60] offered vibration analyses to a language model in this way and stored every step, so that an engineer can repeat the calculation without the assistant. Maione et al. [61] combined the idea with continuous monitoring on a ship. A Transformer autoencoder watches the generators permanently, and a locally installed language model is consulted only when an operator asks or an anomaly has been confirmed. Papacharalampopoulos et al. [62] separated the two functions in a control system and found the same control performance with and without the language model. Its contribution was the written record.

These designs agree on a principle that we also follow in ANUMAAN. The assistant can read the state of the monitoring system, but the alarm, the diagnosis and the forecast do not depend on it. If the language model fails, monitoring continues.

### 7.4 When correct numbers support a wrong statement

Separating the functions protects the diagnosis but not the explanation. Fahim et al. [63] examined this carefully with bearing data. Their agents used analysis tools, and fixed rules checked the location of the fault. With the agents, 67.3% of the locations were correct, and with the rules alone 66.4%, so the language models hardly improved the diagnosis. The authors then compared the text of 100 reports with the tool results. Almost all quoted numbers were correct, yet 79 reports contained at least one statement that the tools contradicted [63, Section 5.2]. A typical error was to claim that a frequency matched a fault when it did not.

Checking whether a number exists in the data does not catch such errors. Figure 9 shows the checks that a simple claim requires. The value must belong to the right engine, the right sensor and the right moment, the limit must apply to this engine, and the comparison itself must be true. Even then, the cause remains open. Galitsky and Rybalov [64] go one step further and search for a rival explanation that fits the evidence better. On constructed process-control cases, this detected unsupported explanations more reliably than simpler logic, although many still passed.

![Figure 9](FIGURES/Fig9.png)

**Figure 9.** Checks for a claim made by an assistant. A supported statement about a limit is not yet a diagnosis.

### 7.5 The role of the person

A frequently proposed safeguard is to involve a human when the system is uncertain. Fahim et al. [63] show the limit of this idea. Their system asked for review when its sources disagreed. When all sources were misled by the same signal, they agreed, and the error passed without review. Di Maggio [7] adds that supervision becomes more difficult as agents take over more tasks. An assistant helps a technician most when it names the missing observation, for example the cylinder head temperature that would separate a sensor drift from real overheating.

The evidence for this stage comes mostly from bearings, ships and simulated processes. It supports principles of design. A benefit for UAV operators has not been shown, and none of the studies compared technicians working on the same engine case with and without an assistant.

With this stage the reading has reached the operator. Each section has judged its own stage. Whether the stages also hold together is the subject of the next section.

## 8. Integrated comparative analysis

We now look across the path and ask what the evidence says about the chain as a whole. Three observations stand out. Performance depends on how new the test data are, the quality of the input often outweighs the size of the model, and errors travel along the chain. A table at the end of the section condenses the result for each stage.

### 8.1 Performance depends on how new the test data are

In the previous sections, good results repeatedly became weaker when the test became stricter. Nine studies report both an easier and a harder condition for the same approach. Figure 10 shows the seven that use scores between zero and one. The other two report errors, which grew from 48.0 to 115.1 kg/h for the reference model of Section 3.4 and from about 5 to 85 flights for the life model of Section 6.2. In every case the harder condition gave the weaker result, but for different reasons. In the study of Erdem et al. [20], a random split had placed close neighbours of the training data in the test set. Özcan [47] likewise attributes the loss to the control of leakage over time. For Yan et al. [28], reality replaced the simulation. Mudasir et al. [37] included a type of healthy operation that was absent before. Aslan and Altinors [35] added noise. For Phoulady and Phoulady [16], the predictions stayed the same and only the counting changed from time points to events.

We included these studies because they report both conditions. The comparison shows what can happen, not how often. Still, a single high score means little until one knows what the test data had in common with the training data.

![Figure 10](FIGURES/Fig10.png)

**Figure 10.** Results of the same approach under an easier and a harder condition, for the seven studies with scores between zero and one. The scores measure different things and should be compared only within a row.

### 8.2 The quality of the input often outweighs the size of the model

If new data are the real test, one would like to know which design choices help to pass it. A larger network is the obvious candidate. Deep learning brought a clear gain where the development over time is the essential information, as in the temperature forecasts of Khattak et al. [26] and the life prediction of Wu et al. [17]. In detection the picture is mixed. Classical detectors matched an autoencoder on healthy flights [24], a plain autoencoder kept up with a Transformer-based one on airline data [28], and with four flights no difference between seven models was statistically significant [20]. The input had a clearer effect. For Wei et al. [8], the step from raw readings to residuals had more influence than the choice among several networks. For Karhinen et al. [44], normalization and healthy recordings lifted the same type of network from near guessing to a full score on one real fault. For a research group with limited resources, this suggests an order of work. Build a reliable reference model and an honest test, try a simple detector, and add a deeper network where it shows a benefit.

### 8.3 Errors travel along the chain

The first two observations concern single stages. The third concerns what one stage does to the next, which individual studies rarely examine. A reconstructed sensor value that is not marked as such can suppress an alarm. A reference model that does not know the climb creates false alarms, and these reach the diagnosis as evidence. A ranking without an “unknown” option turns an unfamiliar fault into a familiar one with high confidence. A life estimate inherits the wrong diagnosis, and the assistant describes it in confident language. Good design can also stop an error. The rule layer in [24] removed the remaining false flags of the detectors, and the separation in [61] keeps monitoring independent of the language model. No reviewed study follows an error through all stages, so their results cannot be combined into an estimate for a complete system.

Table III condenses the evidence stage by stage. Read from left to right, each row leads from what has been tried to what has been shown and to what is still missing. The last column is the subject of the next section.

**Table III. What the reviewed studies establish at each stage, and what they leave open for UAV engines**

|Stage|Typical data and methods|What the studies establish|What remains open|
|---|---|---|---|
|Telemetry and twin|UAV logs, engine tests, simulators. Splines, generative repair, graphical models|Gaps can be repaired on board. Residuals are a better input than raw readings|Marking of repaired values. Reference models tested on unseen engines|
|Anomaly detection|UAV and airline flights, simulations. Classical detectors, autoencoders, LSTM, graph networks|Deviations are found without fault labels. Waiting and calibration control false alarms|Alarms per hour on piston engines. Behaviour in unfamiliar conditions|
|Fault diagnosis|Four engine test stands, flight logs, simulators. Image networks, trees, Bayesian networks|Known faults can be ranked. Healthy real data narrow the gap to simulation|Unknown faults. Transfer to another engine. Confirmed repairs|
|Life prediction|Mostly simulated turbofans. Boosted trees, Transformer, Mamba, conformal intervals|Wear is visible in the sensors. Intervals can be calibrated|Complete engines held out. Life in hours under a planned load|
|Assistance|Manuals, bearings, ships. Retrieval, tool use, rule checks|Facts can be fetched and steps repeated. Monitoring can run without the assistant|False statements with correct numbers. Benefit for technicians|

## 9. Research gaps and challenges

The comparison leads to five gaps. They follow the path from the data to the advice, and each of them limits what can be claimed for a UAV engine today.

### 9.1 Few independent engine histories

Four studies in Figure 2 use a small aviation piston engine on a test stand [10], [11], [21], [22]. Two of them describe a single engine, and the most systematic one found that transfer between two engines is the hardest case. The flight data in [27] come from a small UAV whose failures were switched on suddenly and did not develop through wear. The piston aircraft logs in [26] and [16] are real, but their fault labels rest on temperature limits or on visual patterns. We found no shared data set with several UAV piston engines, natural faults and confirmed repairs. Without one, claims about transfer to a new engine remain open. The result of Karhinen et al. [44] suggests a realistic first step, namely to collect healthy recordings from several engines and to combine them with simulated faults.

### 9.2 Alarms without a common measure

Even with better data, detectors could not be compared as long as their alarms are counted differently. Studies count time steps, windows, flights or events, and few report the hours of healthy operation behind a false-alarm rate. Two detectors with the same F1 score can mean very different workloads for an operator. The missing measure is simple to calculate, and reviewers could ask for it today.

### 9.3 Causes that are not on the list

After an alarm, most diagnostic models assume that the fault is one of those seen in training. In service, the unfamiliar case is the dangerous one. Heddoub et al. [9] show that rejection is possible and that rare faults make most rejections false. How this balance looks for engines, where a needless warning can end a mission, has not been studied.

### 9.4 Forecasts for one engine and one mission

The next gap concerns the forecast. Benchmarks reward small average errors over many simulated engines. A mission needs a statement about one engine, in units of time, under the planned load, with an uncertainty that holds for this engine. The distance between these two tasks is visible in the coverage problem found by Lang et al. [49] and in the relative life label of He et al. [11].

### 9.5 Advice without measured benefit

The last gap lies with the person at the end of the path. Assistants based on language models can retrieve manuals and explain results, but the evaluations measure text agreement, source selection or consistency with tools. Whether a technician finds the cause sooner, or is misled less often, is unknown. In Figure 2 the row for assistance contains one study with UAV records and none with an engine.

The five gaps have a common root. Each stage is studied with its own data and its own measure, and nobody has to show that the result is useful for the next stage. The research directions below start from this point.

## 10. Future research directions

We propose two kinds of work. The first are experiments that connect the stages. The second is a common way of reporting, so that the results of different groups can be combined.

### 10.1 Experiments that connect the stages

Several of the gaps can be approached with present means. For alarms, the same held-out flights could be replayed through several detectors, among them equation (2), a sequence model and a fly-inspired memory with magnitude information. All of them would be set to the same number of false alarms per hour. The remaining differences in delay would show the real value of each representation. For diagnosis, the comparison of Karhinen et al. [44] could be repeated on a UAV piston engine, with simulated faults, healthy recordings and at least two real faults in the test. For life prediction, complete engines should be held out and a constant guess reported beside every model.

For the assistant, pairs of questions are informative. The same snapshot of the engine can be used to ask first for the exhaust temperature and then for the coolant temperature. Both numbers are present, but only one answers each question, and a system that merely checks for existing numbers would accept either. ANUMAAN in its present form has this limitation, which makes it a suitable object for such a test.

The most informative experiment would follow an error through the whole chain. A delayed packet, a drifting sensor or an unknown fault can be introduced at the beginning. One then records the first stage that changes its output, together with the final advice. The components for such a test exist, and the result would show how much of the performance reported for single stages survives in a complete system.

### 10.2 A reporting checklist

Such experiments are only comparable if they report the same things. Table IV states what a study should report at each stage and which control belongs to it. Its last column goes further than a reporting guideline. It lists what a stage has to hand over so that the next stage can recognize the limits of what it receives. A detector that passes on only an alarm, for example, leaves the diagnosis unaware that one of the readings was reconstructed. The checklist is a proposal and should itself be tested, for instance by letting independent readers reconstruct a decision with and without the listed information. If it proves useful, a study of a single stage could be placed directly into a complete system, which is where the operator of our example needs it.

**Table IV. Proposed checklist: what each stage reports, how it is controlled and what it hands over**

|Stage|Report|Control|Hand over to the next stage|
|---|---|---|---|
|Telemetry and state|Asset, time of measurement and arrival, model version|Delayed packets, missing channels|Values marked as measured, estimated or missing, with their age|
|Expected value|Conditions covered, error on unseen flights|Flight or engine held out|Residual with its uncertainty|
|Alarm|Calibration data, waiting time, false alarms per healthy hour, delay|Simple detector at the same alarm rate|Time of onset, channels involved, readings that were estimated|
|Diagnosis|List of causes, origin of labels, confidence|Unknown faults, removal of the strongest channel|Ranked causes including “unknown”, observation that would separate them|
|Life estimate|End point, unit, future load, interval|Constant guess, result for each engine|Time under the planned load, lower bound|
|Advice|Source passage, tool results, refused answers|Outdated data, wrong sensor, answer without a language model|Statement linked to engine, sensor and time|
|Use|Task of the operator, permitted actions|Same case without assistance|Inspection result as feedback for all stages|

## 11. Conclusion

We began with an operator, a climbing UAV and one temperature that was higher than expected. The question was how such a reading can become information on which a person can act. The literature offers a method for every step. Telemetry can be checked and repaired, a digital twin can state what the reading should be, detectors can judge the difference, probabilistic models can rank its causes, and prognostic models can estimate how the condition will develop. Language models can put the result into words and find the right page of the manual.

The value of these methods depends less on their novelty than on the conditions under which they were tested. Three findings run through all stages. First, direct evidence is thin. Only four of the 46 application studies worked with a small aviation piston engine on a test stand, and much of the rest rests on turbofan simulations or other machines. Second, success on familiar data says little about the next aircraft. In all nine studies that allowed the comparison, a harder test gave a weaker result, and one life model fell behind a constant guess. Third, the largest gains often came from modest means: a good reference for normal behaviour, honest calibration, and healthy recordings of the real engine.

For anyone who builds such a system, this suggests where to begin. Healthy flights should be collected first, because they cost little and support every later stage. A reference model and a simple detector come next, tuned to a stated number of false alarms per hour. The diagnosis should be allowed to answer “unknown”, the forecast should carry an interval in units of the mission, and the assistant should quote only what it can trace to a sensor, a time and a source. Each stage should tell the next what it does not know. The checklist in Table IV turns these points into a form that can be reported and compared.

The survey has limits. The search covered the first records of eight queries, three sources were available only as abstracts, and the studies that report both an easy and a hard test may not be typical. These limits do not change the main message. The parts of a reliable monitoring system exist, but none of the reviewed studies shows that they hold together on an engine they have never seen. That experiment is within reach. Until it is done, an operator who sees the temperature rise will have many good models to ask, and no proven answer to the question that matters most: can this aircraft safely continue its flight?

## Data availability

No new experimental data were created for this survey. The search queries, the list of records and Supplementary Table S1 are provided as supplementary material.

## References

[1] M. G. Kapteyn, J. V. R. Pretorius, K. E. Willcox, “A probabilistic graphical model foundation for enabling predictive digital twins at scale”, Nature Computational Science, vol. 1, no. 5, pp. 337-347, 2021. https://doi.org/10.1038/s43588-021-00069-0

[2] L. Yang, S. Li, Y. Zhang, C. Zhu, Z. Liao, “Deep Learning-Assisted Unmanned Aerial Vehicle Flight Data Anomaly Detection: A Review”, IEEE Sensors Journal, vol. 24, no. 20, pp. 31681-31695, 2024. https://doi.org/10.1109/jsen.2024.3451648

[3] Y. Wang, R. He, F. Wang, T. Liu, Y. Zhang, Z. Wei, “Flight Data Anomaly Detection for General Aviation: Evidence Requirements for Performance Degradation Assessment and Continuing Airworthiness-A Review”, Electronics, vol. 15, no. 23, Art. 5502, 2026. https://doi.org/10.3390/electronics15235502

[4] M. Hedayati, A. Barzegar, A. Rahimi, “Fault Diagnosis and Prognosis of Satellites and Unmanned Aerial Vehicles: A Review”, Applied Sciences, vol. 14, no. 20, Art. 9487, 2024. https://doi.org/10.3390/app14209487

[5] S. Mehdipour et al., “Integrating Digital Twins, Data Management and Artificial Intelligence for Predictive Maintenance in Aviation: A Comprehensive Review”, Digital Twins and Applications, vol. 3, no. 1, Art. e70029, 2026. https://doi.org/10.1049/dgt2.70029

[6] Q. Nie, J. Geng, C. Liu, “A Review of Fault Diagnosis Methods: From Traditional Machine Learning to Large Language Model Fusion Paradigm”, Sensors, vol. 26, no. 2, Art. 702, 2026. https://doi.org/10.3390/s26020702

[7] L. G. Di Maggio, “Toward Autonomous LLM-Based AI Agents for Predictive Maintenance: State of the Art, Challenges, and Future Perspectives”, Applied Sciences, vol. 15, no. 21, Art. 11515, 2025. https://doi.org/10.3390/app152111515

[8] Z. Wei, Y. Hu, X. Chen, Y. Zhang, J. Liu, W. Wang, “An intelligent fault diagnosis method for general aviation aircraft based on multi-fidelity digital twin with LLM-driven multi-agent calibration and hybrid-provenance failure-mode knowledge injection”, Chinese Journal of Aeronautics, Art. 104600, 2026. https://doi.org/10.1016/j.cja.2026.104600

[9] A. Heddoub, L. Homri, A. Siadat, “Class-conditional conformal prediction with discriminant-analysis backbones for reliable open-set fault diagnosis in safety-critical industrial systems”, Journal of Process Control, vol. 161, Art. 103701, 2026. https://doi.org/10.1016/j.jprocont.2026.103701

[10] S. Li et al., “Research on a Small-Sample Fault Diagnosis Method for UAV Engines Based on an MSSST and ACS-BPNN Optimized Deep Convolutional Network”, Processes, vol. 12, no. 2, Art. 367, 2024. https://doi.org/10.3390/pr12020367

[11] P. He, W. Yu, S. Deng, H. Dong, Z. Huang, “A Multi-Sensor Fusion-Based Remaining Useful Life Prediction Model for UAV Engines”, Drones, vol. 10, no. 9, Art. 705, 2026. https://doi.org/10.3390/drones10090705

[12] Y. Jang, H. Im, J. Kim, S. Kim, E. Kim, S. Lee, “Hardware–Software Co-Optimized Lightweight Real-Time CAN Intrusion Detection and Prevention System for ECUs”, Electronics, vol. 15, no. 10, Art. 2108, 2026. https://doi.org/10.3390/electronics15102108

[13] M. J. C. S. Reis, A. J. D. Reis, “Edge-Based Real-Time Fault Detection in UAV Systems via B-Spline Telemetry Reconstruction and Lightweight Hybrid AI”, Sensors, vol. 25, no. 16, Art. 4944, 2025. https://doi.org/10.3390/s25164944

[14] D. Tang, “A deep learning framework for remaining useful life prediction of turbofan engines with partial sensor failure”, PLOS One, vol. 21, no. 4, Art. e0347312, 2026. https://doi.org/10.1371/journal.pone.0347312

[15] R. Hossain, F. Ahmed, K. Kobayashi, S. Koric, D. Abueidda, S. B. Alam, “Virtual sensing-enabled digital twin framework for real-time monitoring of nuclear systems leveraging deep neural operators”, npj Materials Degradation, vol. 9, no. 1, Art. 21, 2025. https://doi.org/10.1038/s41529-025-00557-y

[16] H. A. Phoulady, A. Phoulady, “Retrospective Detection and Temporal Localization of Sensor-Fault and Valve-Sticking Signatures in Piston Aircraft Flight Logs”, IEEE Access, vol. 14, pp. 111554-111570, 2026. https://doi.org/10.1109/access.2026.3715214

[17] M. Wu, H. Zhou, R. Yao, S. Ren, “Life prediction and health assessment of aero-engine gas path using digital twin and deep learning”, Complex & Intelligent Systems, vol. 11, no. 9, Art. 399, 2025. https://doi.org/10.1007/s40747-025-02027-z

[18] A. Hartwell, F. Montana, W. Jacobs, V. Kadirkamanathan, N. Ameri, A. R. Mills, “Distributed digital twins for health monitoring: resource constrained aero-engine fleet management”, The Aeronautical Journal, vol. 128, no. 1325, pp. 1556-1575, 2024. https://doi.org/10.1017/aer.2024.23

[19] D. L. Simon, A. W. Rinehart, “A Model-Based Anomaly Detection Approach for Analyzing Streaming Aircraft Engine Measurement Data”, Proceedings of ASME Turbo Expo 2014, Paper GT2014-27172, 2014. https://doi.org/10.1115/gt2014-27172

[20] B. Erdem, S. A. Hatipoğlu, M. Konar, K. El Haloui, E. C. Ozkat, “Machine Learning Baselines of Engine Fuel Flow and Exhaust Gas Temperature Validated on Unseen Boeing 747-400F Flights”, Aerospace, vol. 13, no. 12, Art. 1156, 2026. https://doi.org/10.3390/aerospace13121156

[21] P. Shen, F. Bi, X. Bi, Y. Lu, “Measuring Domain Shift in Vibration Signals to Improve Cross-Domain Diagnosis of Piston Aero Engine Faults”, Processes, vol. 12, no. 9, Art. 1902, 2024. https://doi.org/10.3390/pr12091902

[22] Y. Yang et al., “Acoustic emission-based intelligent identification of piston aero-engine ignition advance angle anomalies”, Scientific Reports, vol. 13, no. 1, Art. 17980, 2023. https://doi.org/10.1038/s41598-023-44755-7

[23] M. Arias Chao, C. Kulkarni, K. Goebel, O. Fink, “Aircraft Engine Run-to-Failure Dataset under Real Flight Conditions for Prognostics and Diagnostics”, Data, vol. 6, no. 1, Art. 5, 2021. https://doi.org/10.3390/data6010005

[24] O. Grigore-Müler, Ș. A. Costea, “Hybrid Deep Learning and Decision-Logic Framework for Predictive Health Monitoring of General Aviation Aircraft”, Technologies, vol. 14, no. 12, Art. 794, 2026. https://doi.org/10.3390/technologies14120794

[25] S. Hochreiter, J. Schmidhuber, “Long Short-Term Memory”, Neural Computation, vol. 9, no. 8, pp. 1735-1780, 1997. https://doi.org/10.1162/neco.1997.9.8.1735

[26] W. R. Khattak, A. Salman, S. Ghafoor, S. Latif, “Multi-modal LSTM network for anomaly prediction in piston engine aircraft”, Heliyon, vol. 10, no. 3, Art. e25120, 2024. https://doi.org/10.1016/j.heliyon.2024.e25120

[27] A. Sezgin, “Federated Flight Anomaly Detection with Self-Supervised Forecasting: A Flight-Disjoint Evaluation”, Sensors, vol. 26, no. 20, Art. 6376, 2026. https://doi.org/10.3390/s26206376

[28] S. Yan, Y. Zhang, X. Gong, “A Physics-Guided Spatio-Temporal Attention Graph Network for Unsupervised Aircraft Engine Anomaly Detection”, Mathematics, vol. 14, no. 18, Art. 3413, 2026. https://doi.org/10.3390/math14183413

[29] S. K. Jasra, G. Valentino, A. Muscat, R. Camilleri, “A Comparative Study of Unsupervised Deep Learning Methods for Anomaly Detection in Flight Data”, Aerospace, vol. 12, no. 7, Art. 645, 2025. https://doi.org/10.3390/aerospace12070645

[30] A. Yassine, L. Cagliero, L. Vassio, “On Cost-Effectiveness of Language Models for Time Series Anomaly Detection”, Information, vol. 17, no. 1, Art. 72, 2026. https://doi.org/10.3390/info17010072

[31] D. Upadrashta, T. Wijaya, “AI/ML Based Anomaly Detection and Fault Diagnosis of Turbocharged Marine Diesel Engines: Experimental Study on Engine of an Operational Vessel”, Information, vol. 17, no. 1, Art. 16, 2025. https://doi.org/10.3390/info17010016

[32] R. Vaxenburg et al., “Whole-body physics simulation of fruit fly locomotion”, Nature, vol. 643, no. 8074, pp. 1312-1320, 2025. https://doi.org/10.1038/s41586-025-09029-4

[33] S. Dasgupta, C. F. Stevens, S. Navlakha, “A neural algorithm for a fundamental computing problem”, Science, vol. 358, no. 6364, pp. 793-796, 2017. https://doi.org/10.1126/science.aam9868

[34] S. Dasgupta, T. C. Sheehan, C. F. Stevens, S. Navlakha, “A neural data structure for novelty detection”, Proceedings of the National Academy of Sciences, vol. 115, no. 51, pp. 13093-13098, 2018. https://doi.org/10.1073/pnas.1814448115

[35] N. Aslan, A. Altinors, “Acoustic Fault Diagnosis in UAV Propulsion Systems Using GA-Optimized Bio-Inspired Liquid Neural Networks”, Biomimetics, vol. 11, no. 11, Art. 838, 2026. https://doi.org/10.3390/biomimetics11110838

[36] S. Bates, E. Candès, L. Lei, Y. Romano, M. Sesia, “Testing for outliers with conformal p-values”, The Annals of Statistics, vol. 51, no. 1, pp. 149-178, 2023. https://doi.org/10.1214/22-aos2244

[37] M. Mudasir et al., “RBC-AD: conformal anomaly detection with explicit false-alarm control for the Tennessee Eastman Process”, Connection Science, vol. 38, no. 1, Art. 2707826, 2026. https://doi.org/10.1080/09540091.2026.2707826

[38] W. F. Nogueira, M. A. d. C. Michalski, A. H. d. A. Melani, L. D. R. d. S. Custodio, D. C. Zachariadis, G. F. M. d. Souza, “Anomaly Detection in Wind Turbines: Persistence-Based Alarm Confirmation for False-Alarm Mitigation and Detection-Latency Trade-Offs”, Sensors, vol. 26, no. 12, Art. 3896, 2026. https://doi.org/10.3390/s26123896

[39] K. Hundman, V. Constantinou, C. Laporte, I. Colwell, T. Soderstrom, “Detecting Spacecraft Anomalies Using LSTMs and Nonparametric Dynamic Thresholding”, Proceedings of the 24th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, pp. 387-395, 2018. https://doi.org/10.1145/3219819.3219845

[40] S. Kim, K. Choi, H.-S. Choi, B. Lee, S. Yoon, “Towards a Rigorous Evaluation of Time-Series Anomaly Detection”, Proceedings of the AAAI Conference on Artificial Intelligence, vol. 36, no. 7, pp. 7194-7201, 2022. https://doi.org/10.1609/aaai.v36i7.20680

[41] A. Karkadakattil, “Physics-Informed Telemetry Simulation and Shap-Based Explainable Machine Learning for Multi-Sensor UAV Fault Diagnosis”, Transactions on Aerospace Research, vol. 2026, no. 2, pp. 1-37, 2026. https://doi.org/10.2478/tar-2026-0007

[42] J. Degrave et al., “Magnetic control of tokamak plasmas through deep reinforcement learning”, Nature, vol. 602, no. 7897, pp. 414-419, 2022. https://doi.org/10.1038/s41586-021-04301-9

[43] A. Kiakojouri, L. Wang, “A Generalized Convolutional Neural Network Model Trained on Simulated Data for Fault Diagnosis in a Wide Range of Bearing Designs”, Sensors, vol. 25, no. 8, Art. 2378, 2025. https://doi.org/10.3390/s25082378

[44] A. Karhinen, A. Hämäläinen, C. Palestini, V. Kyrki, R. Viitala, “Data-driven torsional vibration-based fault diagnosis of large internal combustion engines without real fault data”, Engineering Applications of Artificial Intelligence, vol. 164, Art. 113342, 2026. https://doi.org/10.1016/j.engappai.2025.113342

[45] L. Yuan, G. Han, P. Dong, “Improved bayesian network with graph attention and prior algorithm for aircraft engine fault root cause analysis”, Scientific Reports, vol. 16, no. 1, Art. 5924, 2026. https://doi.org/10.1038/s41598-026-36883-7

[46] S. M. Lundberg, S.-I. Lee, “A Unified Approach to Interpreting Model Predictions”, Advances in Neural Information Processing Systems 30, 2017. https://proceedings.neurips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html

[47] H. Özcan, “Interpretable ensemble remaining useful life prediction enables dynamic maintenance scheduling for aircraft engines”, Scientific Reports, vol. 15, no. 1, Art. 39795, 2025. https://doi.org/10.1038/s41598-025-23473-2

[48] C. Rudin, “Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead”, Nature Machine Intelligence, vol. 1, no. 5, pp. 206-215, 2019. https://doi.org/10.1038/s42256-019-0048-x

[49] L. Lang, Z. Wei, K. Zhang, Z. Qiu, “Multi-Sensor Ensembles With Uncertainty-Adaptive Conformal Calibration for Aero-Engine Remaining Useful Life Prediction”, IEEE Access, vol. 14, pp. 176872-176888, 2026. https://doi.org/10.1109/access.2026.3751338

[50] K. Wang, M. Yan, D. Yu, G. Xu, Y. Sun, “Bearing Remaining Useful Life Prediction and Maintenance Decision Support Using a Large Language Model”, Applied Sciences, vol. 16, no. 21, Art. 10864, 2026. https://doi.org/10.3390/app162110864

[51] K. Jiang et al., “Health Status Assessment of Unmanned Aerial Vehicle Engine Based on AHP Enhancement and Multimodal Fusion”, Computers, Materials & Continua, vol. 87, no. 3, Art. 44, 2026. https://doi.org/10.32604/cmc.2026.077392

[52] R. Diao, M. Zhou, G. Meng, S. Wang, “Turbofan Engine Remaining Useful Life Prediction with Reliable Prediction Intervals via LSTM-Based Quantile Regression and Conformal Calibration”, Sensors, vol. 26, no. 7, Art. 2249, 2026. https://doi.org/10.3390/s26072249

[53] F. Xue, G. Jin, L. Tan, C. Zhang, Y. Yu, “Predictive maintenance programs for aircraft engines based on remaining useful life prediction”, Scientific Reports, vol. 15, no. 1, Art. 41756, 2025. https://doi.org/10.1038/s41598-025-19957-w

[54] X. He, C. Su, Y. Zhang, J. Tang, “Optimal Imperfect Predictive Maintenance Based on Interval Remaining Useful Life Prediction”, Eksploatacja i Niezawodność – Maintenance and Reliability, vol. 27, no. 4, Art. 203458, 2025. https://doi.org/10.17531/ein/203458

[55] Faizanbasha A., U. Rizwan, “Deep learning-stochastic ensemble for RUL prediction and predictive maintenance with dynamic mission abort policies”, Reliability Engineering & System Safety, vol. 259, Art. 110919, 2025. https://doi.org/10.1016/j.ress.2025.110919

[56] P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks”, Advances in Neural Information Processing Systems 33, 2020. https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html

[57] X. Xie, X. Tang, S. Gu, L. Cui, “An intelligent guided troubleshooting method for aircraft based on HybirdRAG”, Scientific Reports, vol. 15, no. 1, Art. 17752, 2025. https://doi.org/10.1038/s41598-025-02643-2

[58] B. Zhu, H. Huang, Z. Chen, “A Digital-Twin-Based and RAG-Based LLM Agent Framework for Intelligent Bearing Diagnosis and Maintenance”, Applied Sciences, vol. 16, no. 18, Art. 9247, 2026. https://doi.org/10.3390/app16189247

[59] S. Yao et al., “ReAct: Synergizing Reasoning and Acting in Language Models”, International Conference on Learning Representations, 2023. https://arxiv.org/abs/2210.03629

[60] L. G. Di Maggio, “Predictive Maintenance MCP: An Open-Source Framework for Bridging Large Language Models and Industrial Condition Monitoring via the Model Context Protocol”, Applied Sciences, vol. 16, no. 6, Art. 2812, 2026. https://doi.org/10.3390/app16062812

[61] F. Maione, S. S. Arici, A. Hasan, M. Sukarevicius, E. Akyuz, A. Karlsen, “Agentic AI for autonomous condition monitoring and predictive maintenance of marine vessels”, Ocean Engineering, vol. 364, Art. 127078, 2026. https://doi.org/10.1016/j.oceaneng.2026.127078

[62] A. Papacharalampopoulos, O. M. Karagianni, P. Stavropoulos, “Cognitive Supervisory Control with LLM Reasoning Agent for Fault-Tolerant Process Systems: A Digital Twin Perspective”, Processes, vol. 14, no. 14, Art. 2298, 2026. https://doi.org/10.3390/pr14142298

[63] M. M. U. Fahim, M. A. Siddique, S. M. Pol, A. J. Lopes, “Bearing Fault Diagnosis with Tool-Augmented LLM Agents: A Rule-Verified Multi-Agent System for Collaborative Manufacturing”, Information, vol. 17, no. 12, Art. 1197, 2026. https://doi.org/10.3390/info17121197

[64] B. Galitsky, A. Rybalov, “Neuro-Symbolic Verification for Preventing LLM Hallucinations in Process Control”, Processes, vol. 14, no. 2, Art. 322, 2026. https://doi.org/10.3390/pr14020322
