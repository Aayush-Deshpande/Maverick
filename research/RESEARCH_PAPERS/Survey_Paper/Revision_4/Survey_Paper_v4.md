# Digital-Twin-Enabled AI for UAV Engine Health Monitoring: A Survey of Fault Detection, Diagnosis, Prognostics and Intelligent Maintenance

**Abstract:** An engine failure can cost a UAV its mission and the aircraft, yet conventional monitoring warns only after a reading has crossed a fixed limit. Artificial intelligence (AI) could detect faults earlier, name their cause and estimate the remaining time. The evidence is scattered over gas turbines, cars, ships and UAVs, and it is unclear how much of it holds for the piston engine of a UAV. To answer this question, this survey covers 103 sources and compares 81 application studies from 1973 to 2026 in a taxonomy with five branches: reference models and digital twins, anomaly detection, fault diagnosis, remaining useful life, and intelligent assistance. For each study we give the data, method, result and limitation. Three findings emerge. First, the evidence is far from the application: only six of the 81 studies use data from an aviation piston engine, and 18 of the 21 studies on remaining life rely on simulated turbofans. Second, results depend strongly on the test. In all nine studies that allow the comparison, a stricter test gave a weaker result, and one F1 score fell from 0.99 in simulation to 0.86 on real flights. Third, a good reference for healthy operation and healthy recordings of the real engine can matter more than a larger network. We found no study that follows an error through the complete chain from the sensor to the maintenance decision. We therefore propose a reporting checklist and recommend healthy flight recordings of real UAV engines as the first step.

## I. Introduction

Medium altitude, long endurance (MALE) UAVs carry out surveillance and reconnaissance missions that last many hours. Many of them are driven by piston engines, because these engines need little fuel. No pilot is on board to notice an unusual sound or vibration, so the condition of the engine must be judged from telemetry alone. An engine failure can end the mission and lead to the loss of the aircraft.

Conventional monitoring makes this judgment by comparing each reading with a fixed limit from the engine manual. The approach is simple and transparent, but it has three weaknesses. First, a fault can develop for a long time while every reading is still below its limit. Second, normal changes, for example the higher temperatures of a climb, can be mistaken for a fault. Third, a crossed limit says nothing about the cause or about the time that remains.

Research has worked on these weaknesses for more than 50 years. It began with thermodynamic models of gas turbines [1] and continued with Kalman filters [2] and neural networks. Today digital twins, deep learning and large language models are added. For a UAV piston engine, however, the results are difficult to use, because they are spread over several fields. Gas turbines, car engines, ship engines and UAVs are usually treated in separate publications, and most studies cover a single task such as detection or life prediction. This survey brings these results together and asks what they mean for a UAV piston engine.

### Related Surveys

Parts of this subject have been reviewed before, and Table I compares these surveys with the present one. The review by Jardine et al. [3] is a general reference for machinery diagnostics and prognostics. Reviews of gas turbines cover performance monitoring in depth [4], [5], [6], and Youssef et al. [7] review data-driven diagnosis of ship diesel engines. Newer surveys move from the engine to the vehicle or to a certain technology. They treat anomalies in UAV and general aviation flight data [8], [9], faults of UAVs and satellites [10], digital twins in aviation maintenance [11], and language models for diagnosis and maintenance [12], [13]. Each of them is useful for its own subject, but none combines piston engines, UAVs, digital twins and the complete path from the reading to the maintenance decision.

### Contributions

To close this gap, the survey makes four contributions:

- a taxonomy with five branches and 24 method groups, which covers the path from the sensor reading to the maintenance decision (Section IV);

- comparison tables that give data, method, result and limitation for each of the 81 application studies (Sections V to IX);

- an analysis of how close the evidence is to a UAV piston engine and of what happens when tests become stricter (Section X);

- a list of open problems with a reporting checklist for future studies (Section XI).

## II. Background

This section explains the terms that the later sections use: the monitoring tasks, the signals of a piston engine, and the development of the field.

### Monitoring Tasks

Engine health monitoring consists of consecutive tasks. State estimation provides the expected value of each reading. Anomaly detection decides whether a deviation is unusual. Diagnosis identifies the cause. Prognosis estimates the remaining useful life (RUL), and decision support turns these results into an action. Each task uses the result of the previous one, so an early error can affect all later results. For this reason the survey follows the same order.

### Engines and Signals

How well these tasks can be solved depends on the available signals. A piston engine is monitored through its cylinder head, exhaust gas, coolant and oil temperatures, the oil and manifold pressures, fuel flow, speed and vibration. Slow signals such as temperatures are typically sampled once per second, vibration thousands of times per second. In contrast to a gas turbine, combustion takes place separately in each cylinder. Faults such as a misfire therefore affect single cylinders and appear in the torque and vibration at certain crank angles. Methods that were developed for turbines cannot be transferred without considering this difference.

### Development of the Field

The methods for these signals developed in three phases, which Fig. 1 illustrates. The first phase was based on physical models. Urban [1] introduced gas path analysis in 1973, and observers and banks of Kalman filters followed for sensor and actuator faults [14], [2]. For car engines, emission rules in the 1990s made misfire detection a practical requirement [15]. The second phase began with public data. The C-MAPSS benchmark [16] made life prediction comparable, and recurrent networks were soon applied to it [17]. In parallel, Tuegel et al. [18] proposed the digital twin of an individual aircraft in 2011. The present phase builds on both lines and adds uncertainty estimates, graph networks, federated learning and language models. Fig. 2 shows that the number of publications per year has grown more than fourfold since 2020. With so many new studies, a transparent selection becomes important. The next section describes how it was made.

## III. Review Method

### Research Questions

The review is guided by four questions. Sections V to IX answer the first two, Section X the third and Section XI the fourth. RQ1: Which AI methods are used for each monitoring task? RQ2: On which data are they tested, and how close are these data to a UAV piston engine? RQ3: How do the results change under stricter tests? RQ4: Which problems remain open?

### Search

On 30 December 2026 we sent 16 queries to OpenAlex and Crossref, which index journals and conference papers of many publishers, including IEEE, Elsevier, Springer, MDPI, SAE and ASME. The queries combine an object (UAV, aircraft, aero engine, piston engine, internal combustion engine, turbofan) with a task (health monitoring, anomaly detection, fault diagnosis, digital twin, remaining useful life, predictive maintenance). No limit was set for the year. Up to 200 records were taken for each query and service. The queries and all records are available as supplementary material.

### Selection

Table II lists the rules, and Fig. 3 shows the number of records after each step. The first steps used fixed search terms in the title. The remaining 1,489 records were sorted into five topic groups and ranked by citations, except for UAV studies and reviews, which were all considered. We read 245 titles and selected 43 new sources with a verified bibliographic record. Another 60 sources come from a collection built earlier in this project. The new search found 30 of the 64 papers in that collection again. The others mostly treat general methods or other machines.

### Data Extraction and Reading Depth

To make the selected studies comparable, we recorded the same items for each application study: the origin of the data, the method, the test, the main result and the limitation. The full text was examined for the 44 application studies of the earlier collection. The 37 new application studies were evaluated from their abstracts and are marked with a dagger (†) in the tables. The new reviews were also read as abstracts, except for [3], of which only the bibliographic record was available. Abstracts were also used for [8], [11] and [19]. For [20] and [21] an author version was used. Values in the tables are quoted from the sources and were not reproduced.

### Limits of the Method

The method has limits that should be kept in mind when reading the results. This is a structured review and does not claim to be complete. Scopus and Web of Science were not searched directly. The ranking by citations favors older papers, and the selection was not repeated by an independent second group. Preprints and theses are missing unless they have a journal or conference version.

## IV. Taxonomy

The selected studies use very different methods. To order them, we propose the taxonomy in Fig. 4. Its five branches follow the monitoring tasks, and the groups below them follow the type of method. A study is assigned to the branch of its main task, although some studies contribute to several. Decision methods are placed under remaining life, because they use its result.

The taxonomy shows what has been tried, but not how relevant it is for a UAV piston engine. Fig. 5 therefore counts the 81 studies by branch and by the origin of their data. We distinguish six origins, which appear as the type of data in the tables: aviation piston engines (P), other combustion engines of cars, ships and power generation (C), gas turbines with real data (T), simulated gas turbines (S), UAVs or aircraft without data from a real piston engine (U), and other fields such as bearings or process plants (O). Studies from other fields were included only when they examine a question that engine studies leave open, for example the effect of a waiting time before an alarm.

The distribution is uneven, and this affects how much each of the following sections can conclude. Piston engines are well represented in diagnosis, with 13 of 21 studies, but rare in the other branches. Life prediction depends on simulated turbofans. Most studies on assistance come from other fields. The next five sections discuss the branches one after another. Each ends with a short discussion of what the studies have shown and what they leave open.

## V. Reference Models and Digital Twins

The first branch provides the basis for all others, because a deviation can only be recognized if the healthy behavior is known. The difference between a measured value y and the expected value ŷ is the residual. It is usually normalized with the standard deviation σ of healthy operation:

The methods in Table III differ in how they obtain the expected value ŷ: from physics, from a filter that combines physics and measurement, or from data.

### Physical Models and Kalman Filters

The oldest approach calculates ŷ from physical laws. Gas path analysis links changes in the readings to the condition of components and can separate several simultaneous faults [1]. The main difficulty is that the model is never exact. Patton and Chen [14] designed an observer that ignores typical modeling errors but still reacts to sensor faults.

Kalman filters deal with this inexactness in a different way. They combine the prediction of a model with the measurement and weigh both by their uncertainty. In a bank of filters, each filter assumes a different fault, and the filter with the correct assumption shows the smallest error [2]. The price is a separate filter for every fault. A further problem is wear, since an aging engine slowly departs from its model. The hybrid Kalman filter updates its healthy baseline as the engine ages, so that wear is not reported as a sensor fault [22]. Multiple-model approaches calculate a probability for each operating mode and can isolate concurrent faults [23]. In a comparison by Pourbabaee et al. [24], a hybrid filter reacted faster and raised fewer false alarms than linear, extended, unscented and cubature filters. For piston engines, Helm et al. [25] used two filters per cylinder, one for normal combustion and one for a misfire.

The strength of all these methods is that they are transparent and need no fault data. Their weakness is the evidence: except for [1], [26] and the test-bed study [25], they were evaluated in simulation.

### Digital Twins

The idea of adapting a model to an aging engine leads directly to the digital twin. A simulator describes a type of engine, whereas a digital twin represents one individual engine and is updated with its measurements. Tuegel et al. [18] described this idea for an aircraft with a known tail number. Li et al. [27] implemented it for a wing with a dynamic Bayesian network, which updates the state and predicts its development with the same model. Kapteyn et al. [28] generalized the approach and demonstrated it on a UAV, where the updated state also guides the next maneuver.

For engines, two directions can be distinguished. Hybrid twins combine a physical model with machine learning. Wang et al. [29] fused a component model with boosted trees and reported a diagnosis accuracy of 98.6 % on model data. Learned twins replace the physical model. Hartwell et al. [30] placed a small network ensemble on the engine computer. It predicts the signals with their uncertainty, sends only surprising data to the ground and found a known in-flight fault. Fleet concepts add a comparison between engines [31].

When these studies are compared, one should note that the term is not used uniformly. Several studies call a trained network or a three-dimensional view a digital twin, although the model is not updated with data from an individual machine.

### Signal Repair and Virtual Sensors

Every twin depends on complete measurements, but telemetry has gaps. Reis and Reis [32] repaired irregular UAV telemetry with splines on a small on-board computer. Virtual sensors go one step further and estimate quantities that cannot be measured [33]. In both cases a repaired value should remain marked, because the loss of a sensor is itself important information for the diagnosis.

### Discussion

Two results show how much depends on the reference. The first concerns its benefit: residuals improve later classification when the reference represents healthy operation well. Wei et al. [20] obtained an F1 score of 0.961 with an ideal reference, 0.955 with a learned reference and 0.914 with raw readings. The second result concerns its limits: a reference must be tested on unseen flights. In the study of Erdem et al. [34], the fuel flow error of one model was 48.0 kg/h with a random split and 115.1 kg/h for an unseen flight of another aircraft. A residual of this size says more about the reference than about the engine. How a detector decides whether a residual is unusual is the subject of the next section.

## VI. Anomaly Detection

A residual alone does not say whether something is wrong, since every healthy engine shows some scatter. Anomaly detectors learn this healthy scatter and measure the distance of new data from it. They need no fault labels, which makes them suitable for engines with few recorded faults. The methods in Table IV differ mainly in how they describe healthy operation.

### Classical Methods

The simplest description uses an average and its spread. The Mahalanobis distance measures how unusual a combination of residuals is:

Here μ and Σ are the mean and covariance of healthy residuals. Isolation forests and one-class support vector machines (SVMs) follow the same aim without assuming a distribution. These methods need little data, and they are important baselines for more complex ones. On healthy flights of a simulated light aircraft, an isolation forest, a one-class SVM and an autoencoder all marked about 1 % of the time steps [35]. For UAV engines, Fan et al. [36] applied particle filters, clustering and a small neural network to telemetry.

### Autoencoders

Where many healthy recordings exist, a network can learn the normal pattern itself. An autoencoder compresses data and reconstructs them. A network trained on healthy data reconstructs faulty data poorly. Fu et al. [37] grouped correlated parameters of real airline messages before a denoising autoencoder. Good scores mean little without a comparison with real failures. Basora et al. [38] made this comparison and found that high scores of an aircraft system agreed with failures in the maintenance log, in some cases several flights in advance. The quality can also differ between faults of the same engine. On a ship diesel engine, a stacked autoencoder found one fault almost always, while its balanced accuracy for another fault was only 75 % [39]. A single average score would hide this difference. Kim et al. [40] used SHAP values to show which sensor of a ship engine causes an anomaly.

### Forecasting and Graph Networks

Autoencoders usually judge one moment or a short window. Forecasting models use the development over time. They predict the next values and use the error as the score. Khattak et al. [41] predicted the temperatures of a six-cylinder piston aircraft engine 120 s ahead with a long short-term memory (LSTM) network [42]. The error for the cylinder head temperature was about one fifth of that of a decision tree. The critical event was defined by a temperature limit and was not a confirmed failure. Sezgin [43] trained an LSTM with federated learning, in which operators share model weights but no flight data. Jasra et al. [44] compared recurrent, convolutional and Transformer models on airline flights and preferred an LSTM with attention.

Neither group describes explicitly how the sensors influence each other. Graph networks add this information. The links come from engine physics [45] or from estimated causal relations [46]. The model of Yan et al. [45] was the best of nine in simulation and on airline data, but its F1 score fell from 0.994 to 0.855 between the two.

### Bio-Inspired Memory

All methods so far have to be trained again when healthy operation changes. A memory that can simply be extended would avoid this. The fruit fly offers a model for it, because it recognizes new smells with a sparse random code. Dasgupta et al. described the code [47] and how the fly uses it to judge novelty [48]. The method needs no gradient training and little memory, so it could run on board. Its value for engines is still open, however. We found no published evaluation on engine data at a fixed false-alarm rate.

### From Score to Alarm

Whatever the method, its score needs a threshold before it becomes an alarm. Conformal methods derive it from n healthy calibration scores [49]:

The false-alarm rate is then controlled as long as operation resembles the calibration data. Mudasir et al. [50] showed the effect of a violation: the share of healthy windows with an alarm rose from 3.6 % to 34.3 % when unseen healthy operation was included. Besides the threshold, a waiting time can reduce false alarms. In the study of Sezgin [43], a waiting time of 0.5 s reduced false alarms from 66 to about 8 per hour but increased the median delay from less than one second to more than three seconds. Nogueira et al. [51] and Hundman et al. [52] found similar trade-offs in other fields, and Yang et al. [53] adapted the limit with reinforcement learning. The evaluation itself also needs care. A common scoring rule can make random scores look excellent [54].

### Discussion

Autoencoders and forecasting models dominate this branch, although simple detectors remain competitive in the few direct comparisons. In several studies the threshold and the waiting time changed the result strongly. Even so, most studies report only F1 scores, and a single flight study [43] gives false alarms per hour together with the delay. The public ALFA data [55], which several UAV studies use, contain sudden engine and control surface failures and no gradual wear. Even a perfect detector would leave one question open: it reports that something is unusual, but not why.

## VII. Fault Diagnosis

Diagnosis answers this question by identifying the cause of a deviation. It is harder than detection, because healthy data are easy to collect while recorded faults are rare. The studies in Table V can be read as different answers to this shortage: features chosen by experts, deep networks, knowledge from other machines, simulation, and probabilities.

### Features and Classical Learning

The first answer is to use expert knowledge about the signals. Misfire is the most frequently studied fault of combustion engines. The ionization current at the spark plug shows the combustion of each cylinder directly but needs additional hardware [15]. Vibration sensors avoid this. Ahmed et al. [56] classified several faults of a gasoline engine from vibration in the crank angle domain, and Jafarian et al. [57] compared neural networks, SVMs and nearest neighbors for misfire and valve clearance. Gu et al. [58] detected carbon deposits in a small piston engine with accuracies above 98 %. These methods work with little data, but each was trained for a few faults of one engine, and the features have to be designed again for the next one.

### Deep Networks

Deep networks avoid this manual step and learn the features from the signal. Qin et al. [59] combined denoising, convolution and an LSTM for diesel misfires and reached 97.6 % at strong noise, compared with 73.8 % for a random forest. Jiang et al. [60] added an attention mechanism that shows which part of the engine cycle is used. For gas turbines, a modular network with a physical trend monitor separated multiple faults with more than 96 % accuracy [61]. For piston aero engines, Yang et al. [62] recognized a wrong ignition timing from acoustic emission without error, for one fault type and 100 test samples.

These results come from test rigs or simulation. Real flight data are less clear. Phoulady and Phoulady [63] located sensor faults and sticking exhaust valves in real logs of piston aircraft. The F1 score was 0.933 when time points were counted and 0.689 when complete events were counted. The labels were not confirmed by repair records.

Noise is a further difficulty in flight. Aslan and Altinors [64] identified faults of quadcopter motors by sound. The F1 score of 0.94 fell to 0.07 at the strongest noise level.

### Transfer Learning

Deep networks need many examples, which a single engine rarely provides. Transfer learning therefore reuses knowledge from another task or machine. Li et al. [65] used a network that had been trained on photographs and reported 97.2 % accuracy for a UAV engine, although the test set contained only five samples per state. Zhang et al. [66] transferred a diesel engine model between fault types, machines and loads. Shen et al. [67] found for small piston aero engines that the transfer to another engine is harder than the transfer to another speed or sensor position. Xu et al. [68] combined a digital twin with domain adaptation for gas path faults.

### Learning from Simulation

If no fault has ever been recorded, even transfer learning has no starting point. In this case simulation can replace the missing data. Chen and Randall [69] trained neural networks only with simulated misfires and located real misfires on a test rig. Karhinen et al. [70] measured each step on a large gas engine. Without adaptation the network recognized 58 % of the cases, with normalization and added noise 92 %, and with healthy recordings of the real engine 100 %. Only one real fault was available. Kiakojouri and Wang [71] reached similar conclusions for bearings. The step-by-step comparison is valuable, because studies that train and test on the same generator [20], [72] cannot show this loss.

### Probabilistic Diagnosis and Unknown Faults

Most classifiers return a single label and hide how close the decision was. Bayes' rule instead ranks several causes h for the evidence e:

Yuan et al. [73] restricted a Bayesian network with engineering knowledge and ranked the true cause of written engine faults first in 82 % of cases. The rule assumes that the true cause is on the list. Heddoub et al. [21] rejected unknown faults of an industrial valve with conformal regions, but most rejections were ordinary samples because unknown faults are rare. We found no such test for an engine.

A ranked cause convinces a technician only if the reasons are visible. SHAP [74] is the most common tool to show them. Rudin [75] recommends models that can be read directly for decisions with high stakes.

### Discussion

Of all branches, diagnosis has the broadest base in real piston engines. High accuracies are common, but most tests use the same engine for training and testing. The most promising result for engines without recorded faults is the combination of simulated faults with healthy data of the real engine [69], [70]. A known cause still does not tell how much time is left for a reaction, which leads to the prediction of the remaining life.

## VIII. Remaining Useful Life

Prognosis extends the diagnosis into the future. The RUL is the time or number of flights until a defined end of life. This section first examines the data, because they determine what the studies in Table VI can show, and then turns to models, uncertainty and decisions.

### Data and Targets

Most studies use C-MAPSS [16] or its successor N-CMAPSS [76]. The end of life is a simulated health index of zero, so the target is known exactly. He et al. [77] provide the data that come closest to this subject. They ran a UAV piston engine for about 82 hours until severe wear of the cylinder and piston. The target was the relative position in this sequence. It can be converted into hours only after the end of life is known.

### Learning Models

The learning models resemble those used for detection, but wear develops slowly, so longer histories are needed. Early work on UAV engines predicted the engine speed with a particle filter [78]. Recurrent networks became the standard on turbofan data [17], [79]. Pre-training without labels reduced the need for complete life histories [80]. Graph networks include the structure of the engine [81], and Transformers compare all time steps [82]. The multi-branch LSTM of Wan et al. [83] assigns groups of sensors to separate branches and shows the result in a three-dimensional twin. Language models brought no advantage in a comparison on bearings, where an LSTM had the lowest average error [84].

It is tempting to rank these models by their reported errors. This would be misleading, because the subsets, windows and test procedures differ. Özcan [85] demonstrated the influence of the test. The error of a boosted-tree model was about 5 flights on the official split and about 85 flights when training and test data were separated in time. A constant guess would have been wrong by about 57.

### Uncertainty

If the error depends so strongly on the test, a single number is not enough for a decision, and the forecast needs a range. Chen et al. [86] derived prediction intervals from the errors of each health state. Diao et al. [87] found that intervals designed for 80 % coverage contained only 59 % of the true values after a change of conditions, and conformal calibration corrected this. Lang et al. [88] showed that average coverage can hide a failure. For a single engine, a standard method covered only 35 % instead of 80 %. A correct range also requires complete sensors. Without the repair of missing channels, the error was 39 % higher in the study of Tang [89].

### Maintenance Decisions

A forecast with a range can be used for planning. De Pater et al. [90] scheduled the maintenance of a simulated fleet with alarms based on imperfect forecasts. Lee and Mitici [91] used the full distribution of the RUL with reinforcement learning and reported 29.3 % lower cost than replacement at the mean predicted life. Xue et al. [92] and He et al. [93] optimized thresholds and intervals for maintenance. A further study connects life prediction with mission abort [19], but only its abstract was available. All these calculations use assumed costs.

### Discussion

The methods in this branch are advanced, but their basis is narrow. Eighteen of 21 studies use simulated turbofans, and progress on this benchmark does not prove that the life of a piston engine can be predicted. The single UAV piston engine study used one engine, and a second engine was not tested.

## IX. Intelligent Assistance

The previous branches produce alarms, causes and forecasts, which a person has to understand and act on. Large language models (LLMs) can support this last step by explaining results and finding information in manuals. The studies in Table VII give them more and more freedom, from searching documents to calling tools.

### Retrieval-Augmented Generation

LLMs produce fluent text even when they lack the facts. Retrieval-augmented generation (RAG) reduces this problem. It searches documents and gives the relevant passages to the model [95]. Xie et al. [96] combined vector, keyword and graph search for UAV fault records and reduced unsupported content from 35 % to 17 %. Zhu et al. [97] first decide whether a question concerns the machine or the manual. For questions that need both, the right passage was found first in 60 % of cases.

### Tools and Agents

Documents describe engines in general. For the state of one particular engine, the model needs access to live data and analysis functions. An agent alternates between reasoning and calling functions [98]. Di Maggio [99] offered vibration analyses to an LLM in this way and stored each step. Maione et al. [100] kept the monitoring of ship generators separate from the LLM, so that it continues if the LLM fails. Papacharalampopoulos et al. [101] found the same control quality with and without the LLM.

### Verification

Separating the LLM from the monitoring protects the diagnosis, but not the explanation. Fahim et al. [102] compared LLM agents with fixed rules for bearing diagnosis. The accuracy was 67.3 % with agents and 66.4 % with the rules alone. In 100 reports almost all numbers were correct, but 79 reports contained at least one false statement. Checking numbers is therefore not sufficient. Galitsky and Rybalov [103] search for rival explanations to detect weak claims.

### Discussion

The studies suggest a limited but useful role. LLMs are suited for access to documents and for reports. The reviewed evidence does not show that they improve the diagnosis. None of the studies measured whether a technician finds a fault faster with an assistant.

## X. Comparative Analysis

The previous sections treated each branch separately. This section compares them and returns to the research questions: which methods suit which situation, how close the evidence is to a UAV piston engine, and what happens under stricter tests.

### Methods and Their Suitability

Table VIII summarizes the method groups. No group is best for all tasks, and the choice depends mainly on the available data. Physical models and Kalman filters need engine knowledge but no fault data. Classical machine learning is a strong baseline for small data sets. Deep networks are useful when the development over time or the shape of a signal matters, and they need more data and a careful test. For a UAV piston engine with few recorded faults, the literature supports a combination: a physical or hybrid reference, a simple detector, and a diagnosis trained with simulated faults and healthy data of the real engine.

### Closeness to a UAV Piston Engine

Whether this combination works on a real UAV engine cannot be answered from the present evidence. Eighteen studies use a piston engine and six of these an aviation piston engine. Two of the six name a UAV engine [65], [77]. The studies on car, ship and gas engines cover the same basic faults, for example misfire, valve faults and cooling problems, but they do not include altitude, changing air density or long flights at constant power.

### Effect of Stricter Tests

The second concern is the test itself. Nine of the studies read in full report an easier and a stricter test of the same approach. In all of them the stricter test gave the weaker result. The changes are of different kinds, as Fig. 6 shows for the seven studies with scores between zero and one: new sessions, speeds or faults, unseen healthy operation, real instead of simulated data, added noise, and a stricter way of counting. The other two report errors, which grew from 48.0 to 115.1 kg/h [34] and from 5 to 85 flights [85]. The size of the effect cannot be compared across these kinds, and the nine studies were not selected at random. Nevertheless, they show that a single score has little meaning without a description of the test.

### Role of the Input

If new data are the real difficulty, one would like to know which design decisions help. In the comparison by Wei et al. [20], the step from raw readings to residuals changed the result more than the choice among several networks. In the study of Karhinen et al. [70], normalization and healthy data improved the same type of network from 58 % to 100 %. Both results suggest that work on the reference model and the healthy data should come before the choice of a larger network.

## XI. Open Problems and Future Directions

The analysis leads to six open problems. The first five concern single stages, and the last one concerns the connection between them.

### Data from UAV Piston Engines

We found no public data set with several UAV piston engines, natural faults and confirmed repairs. Healthy recordings are easier to collect and useful for every task. A shared set of healthy flights from several engines would be a realistic first step.

### A Common Measure for False Alarms

Even with better data, detectors could not be compared at present, because studies count time steps, windows, flights or events. We recommend false alarms per hour of healthy operation together with the detection delay. Both can be calculated from existing data.

### Unknown Faults

After an alarm, most classifiers assume that the fault is one of those seen in training. In service, the unknown fault is the more dangerous case. Future studies should leave out at least one fault during training and report how often it is recognized as unknown.

### Life Prediction for Individual Engines

Benchmarks reward a small average error over many engines, whereas a mission needs a statement about one. Complete engines should therefore be held out, a constant guess should be reported as a baseline, and the interval should be checked for single engines. The result should be given in hours under the planned load.

### Benefit for the Operator

A technically correct result is only useful if it helps a person. Displays and assistants should therefore be tested with technicians on the same cases with and without support.

### Tests of the Complete Chain

The problems above have much in common: each stage is usually developed and tested on its own. In the texts and abstracts available to us, none of the 81 studies follows an error from the sensor to the maintenance decision. A suitable experiment introduces a defined error, such as a drifting sensor or a delayed message, and records how each stage reacts. Table IX lists what each stage should report so that results can be compared and combined.

## XII. Conclusion

This survey asked how much of the research on AI for engine health monitoring holds for the piston engine of a UAV. The comparison of 81 application studies gives a mixed answer: a method exists for every step from the sensor to the maintenance decision, but very little of it has been tested on such an engine.

The methods themselves are well developed. Physical models, Kalman filters and digital twins provide the expected value of a reading. Autoencoders and forecasting networks detect deviations without fault labels. Diagnosis can use features, deep networks, simulated faults or probabilities, and recurrent networks and Transformers predict the remaining life. Language models make manuals and results easier to access, but the reviewed studies do not show that they improve the diagnosis.

The evidence is weaker than the reported scores suggest. Only six studies use data from an aviation piston engine, and the prediction of remaining life depends almost completely on simulated turbofans. When a study reported both an easier and a stricter test, the stricter one always gave the weaker result. A high score therefore means little without a description of the test. Two studies that examined the input also showed that a good healthy reference and healthy data of the real engine changed the result more than the choice of the network.

For a practical system this suggests an order of work. Healthy flights of the real engine should be recorded first, because every later step depends on them. A reference model tested on unseen flights and a simple detector with a stated number of false alarms per hour come next. The diagnosis should be allowed to answer "unknown", and a life estimate should carry a calibrated range.

These conclusions are limited by the search in two services and by the 37 studies that were read as abstracts. The main gap is nevertheless visible: we found no study that tests the complete chain on an engine it has not seen before. Closing this gap does not require a new algorithm as much as shared healthy recordings, a common way of reporting, and tests that connect the stages. The checklist in Table IX is a proposal for this step.

[1] L. A. Urban, “Gas path analysis applied to turbine engine condition monitoring,” *J. Aircr.*, vol. 10, no. 7, pp. 400–406, 1973, doi: 10.2514/3.60240.

[2] T. Kobayashi and D. L. Simon, “Application of a bank of Kalman filters for aircraft engine fault diagnostics,” in *Proc. ASME Turbo Expo*, 2003, Paper GT2003-38550, pp. 461–470, doi: 10.1115/gt2003-38550.

[3] A. K. S. Jardine, D. Lin, and D. Banjevic, “A review on machinery diagnostics and prognostics implementing condition-based maintenance,” *Mech. Syst. Signal Process.*, vol. 20, no. 7, pp. 1483–1510, 2006, doi: 10.1016/j.ymssp.2005.09.012.

[4] I. Tumer and A. Bajwa, “A survey of aircraft engine health monitoring systems,” in *Proc. 35th Joint Propulsion Conf. Exhibit*, 1999, Paper AIAA-99-2528, doi: 10.2514/6.1999-2528.

[5] M. Tahan, E. Tsoutsanis, M. Muhammad, and Z. A. Abdul Karim, “Performance-based health monitoring, diagnostics and prognostics for condition-based maintenance of gas turbines: A review,” *Appl. Energy*, vol. 198, pp. 122–144, 2017, doi: 10.1016/j.apenergy.2017.04.048.

[6] A. D. Fentaye, A. T. Baheta, S. I. Gilani, and K. G. Kyprianidis, “A review on gas turbine gas-path diagnostics: State-of-the-art methods, challenges and opportunities,” *Aerospace*, vol. 6, no. 7, Art. no. 83, 2019, doi: 10.3390/aerospace6070083.

[7] A. Youssef, H. Noura, A. El Amrani, E. El Adel, and M. Ouladsine, “A survey on data-driven fault diagnostic techniques for marine diesel engines,” *IFAC-PapersOnLine*, vol. 58, no. 4, pp. 55–60, 2024, doi: 10.1016/j.ifacol.2024.07.193.

[8] L. Yang, S. Li, Y. Zhang, C. Zhu, and Z. Liao, “Deep learning-assisted unmanned aerial vehicle flight data anomaly detection: A review,” *IEEE Sensors J.*, vol. 24, no. 20, pp. 31681–31695, 2024, doi: 10.1109/jsen.2024.3451648.

[9] Y. Wang, R. He, F. Wang, T. Liu, Y. Zhang, and Z. Wei, “Flight data anomaly detection for general aviation: Evidence requirements for performance degradation assessment and continuing airworthiness: A review,” *Electronics*, vol. 15, no. 23, Art. no. 5502, 2026, doi: 10.3390/electronics15235502.

[10] M. Hedayati, A. Barzegar, and A. Rahimi, “Fault diagnosis and prognosis of satellites and unmanned aerial vehicles: A review,” *Appl. Sci.*, vol. 14, no. 20, Art. no. 9487, 2024, doi: 10.3390/app14209487.

[11] S. Mehdipour et al., “Integrating digital twins, data management and artificial intelligence for predictive maintenance in aviation: A comprehensive review,” *Digit. Twins Appl.*, vol. 3, no. 1, Art. no. e70029, 2026, doi: 10.1049/dgt2.70029.

[12] Q. Nie, J. Geng, and C. Liu, “A review of fault diagnosis methods: From traditional machine learning to large language model fusion paradigm,” *Sensors*, vol. 26, no. 2, Art. no. 702, 2026, doi: 10.3390/s26020702.

[13] L. G. Di Maggio, “Toward autonomous LLM-based AI agents for predictive maintenance: State of the art, challenges, and future perspectives,” *Appl. Sci.*, vol. 15, no. 21, Art. no. 11515, 2025, doi: 10.3390/app152111515.

[14] R. J. Patton and J. Chen, “Robust fault detection of jet engine sensor systems using eigenstructure assignment,” *J. Guid., Control, Dyn.*, vol. 15, no. 6, pp. 1491–1497, 1992, doi: 10.2514/3.11413.

[15] A. Lee and J. S. Pyko, “Engine misfire detection by ionization current monitoring,” *SAE Tech. Paper 950003*, 1995, doi: 10.4271/950003.

[16] A. Saxena, K. Goebel, D. Simon, and N. Eklund, “Damage propagation modeling for aircraft engine run-to-failure simulation,” in *Proc. Int. Conf. Prognostics Health Manage. (PHM)*, 2008, pp. 1–9, doi: 10.1109/phm.2008.4711414.

[17] M. Yuan, Y. Wu, and L. Lin, “Fault diagnosis and remaining useful life estimation of aero engine using LSTM neural network,” in *Proc. IEEE Int. Conf. Aircraft Utility Syst. (AUS)*, 2016, pp. 135–140, doi: 10.1109/aus.2016.7748035.

[18] E. J. Tuegel, A. R. Ingraffea, T. G. Eason, and S. M. Spottswood, “Reengineering aircraft structural life prediction using a digital twin,” *Int. J. Aerosp. Eng.*, vol. 2011, pp. 1–14, 2011, doi: 10.1155/2011/154798.

[19] Faizanbasha A. and U. Rizwan, “Deep learning-stochastic ensemble for RUL prediction and predictive maintenance with dynamic mission abort policies,” *Rel. Eng. Syst. Saf.*, vol. 259, Art. no. 110919, 2025, doi: 10.1016/j.ress.2025.110919.

[20] Z. Wei, Y. Hu, X. Chen, Y. Zhang, J. Liu, and W. Wang, “An intelligent fault diagnosis method for general aviation aircraft based on multi-fidelity digital twin with LLM-driven multi-agent calibration and hybrid-provenance failure-mode knowledge injection,” *Chin. J. Aeronaut.*, Art. no. 104600, 2026, doi: 10.1016/j.cja.2026.104600.

[21] A. Heddoub, L. Homri, and A. Siadat, “Class-conditional conformal prediction with discriminant-analysis backbones for reliable open-set fault diagnosis in safety-critical industrial systems,” *J. Process Control*, vol. 161, Art. no. 103701, 2026, doi: 10.1016/j.jprocont.2026.103701.

[22] T. Kobayashi and D. L. Simon, “Hybrid Kalman filter approach for aircraft engine in-flight diagnostics: Sensor fault detection case,” *J. Eng. Gas Turbines Power*, vol. 129, no. 3, pp. 746–754, 2007, doi: 10.1115/1.2718572.

[23] N. Meskin, E. Naderi, and K. Khorasani, “A multiple model-based approach for fault diagnosis of jet engines,” *IEEE Trans. Control Syst. Technol.*, vol. 21, no. 1, pp. 254–262, 2013, doi: 10.1109/tcst.2011.2177981.

[24] B. Pourbabaee, N. Meskin, and K. Khorasani, “Sensor fault detection, isolation, and identification using multiple-model-based hybrid Kalman filter for gas turbine engines,” *IEEE Trans. Control Syst. Technol.*, vol. 24, no. 4, pp. 1184–1200, 2016, doi: 10.1109/tcst.2015.2480003.

[25] S. Helm, M. Kozek, and S. Jakubek, “Combustion torque estimation and misfire detection for calibration of combustion engines by parametric Kalman filtering,” *IEEE Trans. Ind. Electron.*, vol. 59, no. 11, pp. 4326–4337, 2012, doi: 10.1109/tie.2012.2193855.

[26] D. L. Simon and A. W. Rinehart, “A model-based anomaly detection approach for analyzing streaming aircraft engine measurement data,” in *Proc. ASME Turbo Expo*, 2014, Paper GT2014-27172, doi: 10.1115/gt2014-27172.

[27] C. Li, S. Mahadevan, Y. Ling, S. Choze, and L. Wang, “Dynamic Bayesian network for aircraft wing health monitoring digital twin,” *AIAA J.*, vol. 55, no. 3, pp. 930–941, 2017, doi: 10.2514/1.j055201.

[28] M. G. Kapteyn, J. V. R. Pretorius, and K. E. Willcox, “A probabilistic graphical model foundation for enabling predictive digital twins at scale,” *Nat. Comput. Sci.*, vol. 1, no. 5, pp. 337–347, 2021, doi: 10.1038/s43588-021-00069-0.

[29] Z. Wang, Y. Wang, X. Wang, K. Yang, and Y. Zhao, “A novel digital twin framework for aeroengine performance diagnosis,” *Aerospace*, vol. 10, no. 9, Art. no. 789, 2023, doi: 10.3390/aerospace10090789.

[30] A. Hartwell, F. Montana, W. Jacobs, V. Kadirkamanathan, N. Ameri, and A. R. Mills, “Distributed digital twins for health monitoring: Resource constrained aero-engine fleet management,” *Aeronaut. J.*, vol. 128, no. 1325, pp. 1556–1575, 2024, doi: 10.1017/aer.2024.23.

[31] V. Zaccaria, M. Stenfelt, I. Aslanidou, and K. G. Kyprianidis, “Fleet monitoring and diagnostics framework based on digital twin of aero-engines,” in *Proc. ASME Turbo Expo*, 2018, Paper GT2018-76414, doi: 10.1115/gt2018-76414.

[32] M. J. C. S. Reis and A. J. D. Reis, “Edge-based real-time fault detection in UAV systems via B-spline telemetry reconstruction and lightweight hybrid AI,” *Sensors*, vol. 25, no. 16, Art. no. 4944, 2025, doi: 10.3390/s25164944.

[33] R. Hossain, F. Ahmed, K. Kobayashi, S. Koric, D. Abueidda, and S. B. Alam, “Virtual sensing-enabled digital twin framework for real-time monitoring of nuclear systems leveraging deep neural operators,” *npj Mater. Degrad.*, vol. 9, no. 1, Art. no. 21, 2025, doi: 10.1038/s41529-025-00557-y.

[34] B. Erdem, S. A. Hatipoğlu, M. Konar, K. El Haloui, and E. C. Ozkat, “Machine learning baselines of engine fuel flow and exhaust gas temperature validated on unseen Boeing 747-400F flights,” *Aerospace*, vol. 13, no. 12, Art. no. 1156, 2026, doi: 10.3390/aerospace13121156.

[35] O. Grigore-Müler and Ș. A. Costea, “Hybrid deep learning and decision-logic framework for predictive health monitoring of general aviation aircraft,” *Technologies*, vol. 14, no. 12, Art. no. 794, 2026, doi: 10.3390/technologies14120794.

[36] H. Fan, H. Fang, Y. Dong, H. Shi, and S. Ren, “UAV engine fault and diagnosis with parameter models based on telemetry data,” in *Proc. Prognostics Syst. Health Manage. Conf. (PHM-Harbin)*, 2017, pp. 1–6, doi: 10.1109/phm.2017.8079278.

[37] X. Fu, H. Luo, S. Zhong, and L. Lin, “Aircraft engine fault detection based on grouped convolutional denoising autoencoders,” *Chin. J. Aeronaut.*, vol. 32, no. 2, pp. 296–307, 2019, doi: 10.1016/j.cja.2018.12.011.

[38] L. Basora, P. Bry, X. Olive, and F. Freeman, “Aircraft fleet health monitoring with anomaly detection techniques,” *Aerospace*, vol. 8, no. 4, Art. no. 103, 2021, doi: 10.3390/aerospace8040103.

[39] D. Upadrashta and T. Wijaya, “AI/ML based anomaly detection and fault diagnosis of turbocharged marine diesel engines: Experimental study on engine of an operational vessel,” *Information*, vol. 17, no. 1, Art. no. 16, 2025, doi: 10.3390/info17010016.

[40] D. Kim, G. Antariksa, M. P. Handayani, S. Lee, and J. Lee, “Explainable anomaly detection framework for maritime main engine sensor data,” *Sensors*, vol. 21, no. 15, Art. no. 5200, 2021, doi: 10.3390/s21155200.

[41] W. R. Khattak, A. Salman, S. Ghafoor, and S. Latif, “Multi-modal LSTM network for anomaly prediction in piston engine aircraft,” *Heliyon*, vol. 10, no. 3, Art. no. e25120, 2024, doi: 10.1016/j.heliyon.2024.e25120.

[42] S. Hochreiter and J. Schmidhuber, “Long short-term memory,” *Neural Comput.*, vol. 9, no. 8, pp. 1735–1780, 1997, doi: 10.1162/neco.1997.9.8.1735.

[43] A. Sezgin, “Federated flight anomaly detection with self-supervised forecasting: A flight-disjoint evaluation,” *Sensors*, vol. 26, no. 20, Art. no. 6376, 2026, doi: 10.3390/s26206376.

[44] S. K. Jasra, G. Valentino, A. Muscat, and R. Camilleri, “A comparative study of unsupervised deep learning methods for anomaly detection in flight data,” *Aerospace*, vol. 12, no. 7, Art. no. 645, 2025, doi: 10.3390/aerospace12070645.

[45] S. Yan, Y. Zhang, and X. Gong, “A physics-guided spatio-temporal attention graph network for unsupervised aircraft engine anomaly detection,” *Mathematics*, vol. 14, no. 18, Art. no. 3413, 2026, doi: 10.3390/math14183413.

[46] C. Feng, J. Fan, Z. Liu, G. Jin, and S. Chen, “Unmanned aerial vehicle anomaly detection based on causality-enhanced graph neural networks,” *Drones*, vol. 9, no. 6, Art. no. 408, 2025, doi: 10.3390/drones9060408.

[47] S. Dasgupta, C. F. Stevens, and S. Navlakha, “A neural algorithm for a fundamental computing problem,” *Science*, vol. 358, no. 6364, pp. 793–796, 2017, doi: 10.1126/science.aam9868.

[48] S. Dasgupta, T. C. Sheehan, C. F. Stevens, and S. Navlakha, “A neural data structure for novelty detection,” *Proc. Nat. Acad. Sci. USA*, vol. 115, no. 51, pp. 13093–13098, 2018, doi: 10.1073/pnas.1814448115.

[49] S. Bates, E. Candès, L. Lei, Y. Romano, and M. Sesia, “Testing for outliers with conformal p-values,” *Ann. Statist.*, vol. 51, no. 1, pp. 149–178, 2023, doi: 10.1214/22-aos2244.

[50] M. Mudasir et al., “RBC-AD: Conformal anomaly detection with explicit false-alarm control for the Tennessee Eastman process,” *Connect. Sci.*, vol. 38, no. 1, Art. no. 2707826, 2026, doi: 10.1080/09540091.2026.2707826.

[51] W. F. Nogueira, M. A. d. C. Michalski, A. H. d. A. Melani, L. D. R. d. S. Custodio, D. C. Zachariadis, and G. F. M. d. Souza, “Anomaly detection in wind turbines: Persistence-based alarm confirmation for false-alarm mitigation and detection-latency trade-offs,” *Sensors*, vol. 26, no. 12, Art. no. 3896, 2026, doi: 10.3390/s26123896.

[52] K. Hundman, V. Constantinou, C. Laporte, I. Colwell, and T. Soderstrom, “Detecting spacecraft anomalies using LSTMs and nonparametric dynamic thresholding,” in *Proc. 24th ACM SIGKDD Int. Conf. Knowl. Discovery Data Mining*, 2018, pp. 387–395, doi: 10.1145/3219819.3219845.

[53] J. Yang, Y. Zhang, and Q. Miao, “Probabilistic adaptive reinforcement learning network for UAV flight data anomaly detection,” *IEEE Trans. Ind. Informat.*, pp. 1–12, 2026, doi: 10.1109/tii.2026.3758264.

[54] S. Kim, K. Choi, H.-S. Choi, B. Lee, and S. Yoon, “Towards a rigorous evaluation of time-series anomaly detection,” in *Proc. AAAI Conf. Artif. Intell.*, vol. 36, no. 7, 2022, pp. 7194–7201, doi: 10.1609/aaai.v36i7.20680.

[55] A. Keipour, M. Mousaei, and S. Scherer, “ALFA: A dataset for UAV fault and anomaly detection,” *Int. J. Robot. Res.*, vol. 40, no. 2–3, pp. 515–520, 2021, doi: 10.1177/0278364920966642.

[56] R. Ahmed, M. El Sayed, S. A. Gadsden, J. Tjong, and S. Habibi, “Automotive internal-combustion-engine fault detection and classification using artificial neural network techniques,” *IEEE Trans. Veh. Technol.*, vol. 64, no. 1, pp. 21–33, 2015, doi: 10.1109/tvt.2014.2317736.

[57] K. Jafarian, M. Mobin, R. Jafari-Marandi, and E. Rabiei, “Misfire and valve clearance faults detection in the combustion engines based on a multi-sensor vibration signal monitoring,” *Measurement*, vol. 128, pp. 527–536, 2018, doi: 10.1016/j.measurement.2018.04.062.

[58] J. Gu, F. Zhao, and Y. Zhang, “Carbon deposition fault diagnosis of small piston engine based on optimized VMD,” *J. Vibroeng.*, vol. 24, no. 6, pp. 1056–1071, 2022, doi: 10.21595/jve.2022.22479.

[59] C. Qin et al., “Anti-noise diesel engine misfire diagnosis using a multi-scale CNN-LSTM neural network with denoising module,” *CAAI Trans. Intell. Technol.*, vol. 8, no. 3, pp. 963–986, 2023, doi: 10.1049/cit2.12170.

[60] J. Jiang et al., “A digital twin auxiliary approach based on adaptive sparse attention network for diesel engine fault diagnosis,” *Sci. Rep.*, vol. 12, no. 1, Art. no. 675, 2022, doi: 10.1038/s41598-021-04545-5.

[61] A. D. Fentaye, V. Zaccaria, and K. Kyprianidis, “Aircraft engine performance monitoring and diagnostics based on deep convolutional neural networks,” *Machines*, vol. 9, no. 12, Art. no. 337, 2021, doi: 10.3390/machines9120337.

[62] Y. Yang et al., “Acoustic emission-based intelligent identification of piston aero-engine ignition advance angle anomalies,” *Sci. Rep.*, vol. 13, no. 1, Art. no. 17980, 2023, doi: 10.1038/s41598-023-44755-7.

[63] H. A. Phoulady and A. Phoulady, “Retrospective detection and temporal localization of sensor-fault and valve-sticking signatures in piston aircraft flight logs,” *IEEE Access*, vol. 14, pp. 111554–111570, 2026, doi: 10.1109/access.2026.3715214.

[64] N. Aslan and A. Altinors, “Acoustic fault diagnosis in UAV propulsion systems using GA-optimized bio-inspired liquid neural networks,” *Biomimetics*, vol. 11, no. 11, Art. no. 838, 2026, doi: 10.3390/biomimetics11110838.

[65] S. Li et al., “Research on a small-sample fault diagnosis method for UAV engines based on an MSSST and ACS-BPNN optimized deep convolutional network,” *Processes*, vol. 12, no. 2, Art. no. 367, 2024, doi: 10.3390/pr12020367.

[66] J. Zhang et al., “Diesel engine fault diagnosis for multiple industrial scenarios based on transfer learning,” *Measurement*, vol. 228, Art. no. 114338, 2024, doi: 10.1016/j.measurement.2024.114338.

[67] P. Shen, F. Bi, X. Bi, and Y. Lu, “Measuring domain shift in vibration signals to improve cross-domain diagnosis of piston aero engine faults,” *Processes*, vol. 12, no. 9, Art. no. 1902, 2024, doi: 10.3390/pr12091902.

[68] C. Xu, X. Gui, and Y. Zhao, “Digital twin-assisted multiview reconstruction enhanced domain adaptation graph networks for aero-engine gas path fault diagnosis,” *IEEE Sensors J.*, vol. 24, no. 13, pp. 21694–21705, 2024, doi: 10.1109/jsen.2024.3400249.

[69] J. Chen and R. B. Randall, “Improved automated diagnosis of misfire in internal combustion engines based on simulation models,” *Mech. Syst. Signal Process.*, vol. 64–65, pp. 58–83, 2015, doi: 10.1016/j.ymssp.2015.02.027.

[70] A. Karhinen, A. Hämäläinen, C. Palestini, V. Kyrki, and R. Viitala, “Data-driven torsional vibration-based fault diagnosis of large internal combustion engines without real fault data,” *Eng. Appl. Artif. Intell.*, vol. 164, Art. no. 113342, 2026, doi: 10.1016/j.engappai.2025.113342.

[71] A. Kiakojouri and L. Wang, “A generalized convolutional neural network model trained on simulated data for fault diagnosis in a wide range of bearing designs,” *Sensors*, vol. 25, no. 8, Art. no. 2378, 2025, doi: 10.3390/s25082378.

[72] A. Karkadakattil, “Physics-informed telemetry simulation and SHAP-based explainable machine learning for multi-sensor UAV fault diagnosis,” *Trans. Aerosp. Res.*, vol. 2026, no. 2, pp. 1–37, 2026, doi: 10.2478/tar-2026-0007.

[73] L. Yuan, G. Han, and P. Dong, “Improved Bayesian network with graph attention and prior algorithm for aircraft engine fault root cause analysis,” *Sci. Rep.*, vol. 16, no. 1, Art. no. 5924, 2026, doi: 10.1038/s41598-026-36883-7.

[74] S. M. Lundberg and S.-I. Lee, “A unified approach to interpreting model predictions,” in *Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 30, 2017, pp. 4765–4774.

[75] C. Rudin, “Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead,” *Nat. Mach. Intell.*, vol. 1, no. 5, pp. 206–215, 2019, doi: 10.1038/s42256-019-0048-x.

[76] M. Arias Chao, C. Kulkarni, K. Goebel, and O. Fink, “Aircraft engine run-to-failure dataset under real flight conditions for prognostics and diagnostics,” *Data*, vol. 6, no. 1, Art. no. 5, 2021, doi: 10.3390/data6010005.

[77] P. He, W. Yu, S. Deng, H. Dong, and Z. Huang, “A multi-sensor fusion-based remaining useful life prediction model for UAV engines,” *Drones*, vol. 10, no. 9, Art. no. 705, 2026, doi: 10.3390/drones10090705.

[78] B. Li, Z. Liu, and X. Li, “Research of UAV engine fault prediction based on particle filter,” in *Proc. 9th Int. Conf. Electron. Meas. Instrum. (ICEMI)*, 2009, pp. 4-813–4-817, doi: 10.1109/icemi.2009.5274711.

[79] K. Hu, Y. Cheng, J. Wu, H. Zhu, and X. Shao, “Deep bidirectional recurrent neural networks ensemble for remaining useful life prediction of aircraft engine,” *IEEE Trans. Cybern.*, vol. 53, no. 4, pp. 2531–2543, 2023, doi: 10.1109/tcyb.2021.3124838.

[80] A. Listou Ellefsen, E. Bjørlykhaug, V. Æsøy, S. Ushakov, and H. Zhang, “Remaining useful life predictions for turbofan engine degradation using semi-supervised deep architecture,” *Rel. Eng. Syst. Saf.*, vol. 183, pp. 240–251, 2019, doi: 10.1016/j.ress.2018.11.027.

[81] H. Wang, Z. Zhang, X. Li, X. Deng, and W. Jiang, “Comprehensive dynamic structure graph neural network for aero-engine remaining useful life prediction,” *IEEE Trans. Instrum. Meas.*, vol. 72, pp. 1–16, 2023, doi: 10.1109/tim.2023.3322481.

[82] M. Wu, H. Zhou, R. Yao, and S. Ren, “Life prediction and health assessment of aero-engine gas path using digital twin and deep learning,” *Complex Intell. Syst.*, vol. 11, no. 9, Art. no. 399, 2025, doi: 10.1007/s40747-025-02027-z.

[83] A. Wan et al., “Digital twin framework for interpretable aero-engine RUL prediction via multibranch LSTM and Unity visualization,” *IEEE Trans. Rel.*, vol. 75, pp. 1709–1719, 2026, doi: 10.1109/tr.2026.3686412.

[84] K. Wang, M. Yan, D. Yu, G. Xu, and Y. Sun, “Bearing remaining useful life prediction and maintenance decision support using a large language model,” *Appl. Sci.*, vol. 16, no. 21, Art. no. 10864, 2026, doi: 10.3390/app162110864.

[85] H. Özcan, “Interpretable ensemble remaining useful life prediction enables dynamic maintenance scheduling for aircraft engines,” *Sci. Rep.*, vol. 15, no. 1, Art. no. 39795, 2025, doi: 10.1038/s41598-025-23473-2.

[86] C. Chen, N. Lu, B. Jiang, Y. Xing, and Z. H. Zhu, “Prediction interval estimation of aeroengine remaining useful life based on bidirectional long short-term memory network,” *IEEE Trans. Instrum. Meas.*, vol. 70, pp. 1–13, 2021, doi: 10.1109/tim.2021.3126006.

[87] R. Diao, M. Zhou, G. Meng, and S. Wang, “Turbofan engine remaining useful life prediction with reliable prediction intervals via LSTM-based quantile regression and conformal calibration,” *Sensors*, vol. 26, no. 7, Art. no. 2249, 2026, doi: 10.3390/s26072249.

[88] L. Lang, Z. Wei, K. Zhang, and Z. Qiu, “Multi-sensor ensembles with uncertainty-adaptive conformal calibration for aero-engine remaining useful life prediction,” *IEEE Access*, vol. 14, pp. 176872–176888, 2026, doi: 10.1109/access.2026.3751338.

[89] D. Tang, “A deep learning framework for remaining useful life prediction of turbofan engines with partial sensor failure,” *PLoS One*, vol. 21, no. 4, Art. no. e0347312, 2026, doi: 10.1371/journal.pone.0347312.

[90] I. de Pater, A. Reijns, and M. Mitici, “Alarm-based predictive maintenance scheduling for aircraft engines with imperfect remaining useful life prognostics,” *Rel. Eng. Syst. Saf.*, vol. 221, Art. no. 108341, 2022, doi: 10.1016/j.ress.2022.108341.

[91] J. Lee and M. Mitici, “Deep reinforcement learning for predictive aircraft maintenance using probabilistic remaining-useful-life prognostics,” *Rel. Eng. Syst. Saf.*, vol. 230, Art. no. 108908, 2023, doi: 10.1016/j.ress.2022.108908.

[92] F. Xue, G. Jin, L. Tan, C. Zhang, and Y. Yu, “Predictive maintenance programs for aircraft engines based on remaining useful life prediction,” *Sci. Rep.*, vol. 15, no. 1, Art. no. 41756, 2025, doi: 10.1038/s41598-025-19957-w.

[93] X. He, C. Su, Y. Zhang, and J. Tang, “Optimal imperfect predictive maintenance based on interval remaining useful life prediction,” *Eksploat. Niezawodn.*, vol. 27, no. 4, Art. no. 203458, 2025, doi: 10.17531/ein/203458.

[94] K. Jiang et al., “Health status assessment of unmanned aerial vehicle engine based on AHP enhancement and multimodal fusion,” *Comput., Mater. Continua*, vol. 87, no. 3, Art. no. 44, 2026, doi: 10.32604/cmc.2026.077392.

[95] P. Lewis et al., “Retrieval-augmented generation for knowledge-intensive NLP tasks,” in *Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 33, 2020, pp. 9459–9474.

[96] X. Xie, X. Tang, S. Gu, and L. Cui, “An intelligent guided troubleshooting method for aircraft based on HybirdRAG,” *Sci. Rep.*, vol. 15, no. 1, Art. no. 17752, 2025, doi: 10.1038/s41598-025-02643-2.

[97] B. Zhu, H. Huang, and Z. Chen, “A digital-twin-based and RAG-based LLM agent framework for intelligent bearing diagnosis and maintenance,” *Appl. Sci.*, vol. 16, no. 18, Art. no. 9247, 2026, doi: 10.3390/app16189247.

[98] S. Yao et al., “ReAct: Synergizing reasoning and acting in language models,” in *Proc. Int. Conf. Learn. Represent. (ICLR)*, 2023, arXiv:2210.03629.

[99] L. G. Di Maggio, “Predictive maintenance MCP: An open-source framework for bridging large language models and industrial condition monitoring via the Model Context Protocol,” *Appl. Sci.*, vol. 16, no. 6, Art. no. 2812, 2026, doi: 10.3390/app16062812.

[100] F. Maione, S. S. Arici, A. Hasan, M. Sukarevicius, E. Akyuz, and A. Karlsen, “Agentic AI for autonomous condition monitoring and predictive maintenance of marine vessels,” *Ocean Eng.*, vol. 364, Art. no. 127078, 2026, doi: 10.1016/j.oceaneng.2026.127078.

[101] A. Papacharalampopoulos, O. M. Karagianni, and P. Stavropoulos, “Cognitive supervisory control with LLM reasoning agent for fault-tolerant process systems: A digital twin perspective,” *Processes*, vol. 14, no. 14, Art. no. 2298, 2026, doi: 10.3390/pr14142298.

[102] M. M. U. Fahim, M. A. Siddique, S. M. Pol, and A. J. Lopes, “Bearing fault diagnosis with tool-augmented LLM agents: A rule-verified multi-agent system for collaborative manufacturing,” *Information*, vol. 17, no. 12, Art. no. 1197, 2026, doi: 10.3390/info17121197.

[103] B. Galitsky and A. Rybalov, “Neuro-symbolic verification for preventing LLM hallucinations in process control,” *Processes*, vol. 14, no. 2, Art. no. 322, 2026, doi: 10.3390/pr14020322.
