from pathlib import Path
import re
a=Path(__file__).parent
src=a.parents[1]/'Complete_Survey'/'audit'
def read(n):return (src/n).read_text(encoding='utf-8-sig')
def save(n,s):(a/n).write_text(s,encoding='utf8')
s=read('body.txt')
def rep(x,y):
 global s
 assert x in s,x
 s=s.replace(x,y)
def para(start,new):
 old=next(x for x in s.splitlines() if x.startswith(start))
 rep(old,new)
rom='I II III IV V VI VII VIII IX X'.split()
s=re.sub(r'(Table |@T )(VIII|VII|VI|IV|V|III|II)\b',lambda m:m[1]+rom[rom.index(m[2])+2],s)
rep('5?6','5 to 6')
rep('We examined relevant sections of 29 of the 30 selected journal articles and used additional studies to explain the methods.', 'We examined relevant sections of 29 core articles, the abstract of one policy study and nine supporting sources.')
rep('These findings suggest a practical way to assess a maintenance system. We propose a checklist that links each decision to the observations available at the time, the alternatives considered and the outcome used to judge it.', 'We propose a framework for evaluating the data, methods, safeguards and validation behind each decision. A reporting checklist helps readers trace a recommendation back to the observations and tests that support it.')
para('We compare studies that',"""We propose a trustworthiness framework for tracing a maintenance decision back through the software that produced it. We ask where the data came from, what the algorithm inferred, which checks could catch an error and how the result was validated. Figure 1 connects these questions to the monitoring tasks. The reporting checklist in Table X specifies what a study should record at each step. Both are proposals for evaluation and still require testing with maintainers. ANUMAAN motivated the questions. Its implementation and experimental results are outside this review.

@F 1|Proposed framework for assessing reliability from telemetry to maintenance. The arrows show information flow. A forecast may also use the state history directly, and an operator can inspect the evidence at any stage.""")
para('@F 1|How to read','')
para('Figure 1 shows how','For each claim we extracted the source of observations and labels, the method and its assumptions, the safeguard being evaluated and the unit held out for testing. For example, an engine test can provide physical measurements and still use a constructed target. He et al. [29, Section 3.1] illustrate why a label derived from the order of starts needs a different interpretation from elapsed operating time. We retained the original units and marked details we could not verify.')
para('The review asks six',"""Table II links each research question to the evidence used to answer it.

@T II|Research questions and comparisons
Question|Evidence and section|What the comparison tests
RQ1. How is state updated?|Section 3 [1], [3], [4], [15]|Measured, reconstructed and simulated inputs
RQ2. When should an alarm fire?|Section 4 [6], [8], [9], [11]|Calibration, false events and warning time
RQ3. Which cause fits?|Section 5 [12], [13], [16]|Sensor error, physical fault or unknown cause
RQ4. What does life mean?|Section 6 [25], [26], [29]|Target, uncertainty and transfer to another engine
RQ5. Can advice be checked?|Section 7 [18], [19], [20]|Retrieval, tool use and support for claims
RQ6. What generalizes?|Section 8 [6], [8], [19], [29]|Independence of flights, assets and decisions
@E""")
para('The project register contains',"""The project register lists 106 distinct records, including 30 selected journal articles with unique digital object identifiers (DOIs). These counts describe the register. Earlier retrieval dates and the full history of duplicate removal could not be reconstructed. A supplementary OpenAlex search on 28 December 2026 used “UAV aircraft engine anomaly detection flight false alarm calibration”. The revised publisher text of Wei et al. [15] takes precedence over the earlier local manuscript.

Table III separates membership from research purpose. For example, the novelty memory paper [11] supplies a foundational algorithm but counts only once, within the core. The accompanying register maps every title and identifier to its citation. Of the 39 references, 36 are journal articles and three are conference papers.

@T III|Source groups and permitted use in this review
Group|Access or role|Use
Core, 28 articles|Relevant sections of local manuscripts, with version checks|Compare methods and tests, including the reviews [17], [21]
Core, one article|Publisher text of He et al. [29]|Engine test and construction of the target
Core, one article|Mission policy [30], abstract only|Scope of the policy proposal only
Additional, five papers|Methods [31], [35], [36], [37], [38]|Sparse codes, attribution, sequence models, retrieval and tool use
Additional, four papers|Reviews [32], [34], statistical method [39] and comparison [33]|Review scope, calibration and persistence
@E""")
rep('Review|Organizing concern|Question carried forward','Review|Scope and method|Evidence needed for UAV maintenance')
rep('Flight anomalies and continuing airworthiness|When does an unusual flight imply degradation?', 'Flight records, degradation labels and uncertainty reporting|Link a deviation to inspection and subsequent maintenance')
rep('Diagnosis and prognosis across platforms|Which evidence transfers to a propulsion subsystem?', 'Fault diagnosis and prognosis across satellites and UAVs|Test transfer to propulsion data and new engines')
rep('Industrial diagnosis and agents, abstract scope|What changes when a classifier gains access to documents?', 'Industrial classifiers, knowledge retrieval and agents (abstract)|Verify the selected tool, measurement and explanation')
rep('Maintenance tasks and delegated authority|Which decisions require independent review?', 'Predictive maintenance tasks, tool access and oversight|Measure whether assistance improves a technician’s decision\nThis survey|State updates, alarms, diagnosis, life prediction and advice|Trace errors across software interfaces and test decisions against outcomes')
rep('### 3.2 Telemetry acquisition',"""Wu et al. [4] and Wei et al. [15] put the model at different points in the software. Wu et al. connect predictions to a display. Wei et al. use model outputs to supplement diagnostic training. A display can show an estimate without updating it, while a simulator can generate examples without receiving live observations. For an operational twin, the key test is whether incoming measurements update the state of the correct asset and whether later decisions use that state.

### 3.2 Telemetry acquisition""")
rep('### 3.5 Three-dimensional',"""Consider a late temperature packet during a climb. If the service joins it to the latest load value, the detector may compare measurements from different operating conditions. A practical design stores measurement and arrival times separately, aligns readings by measurement time and records the age of each input. The state estimator can then publish a versioned snapshot with an asset identifier, validity flags and uncertainty. The detector, life predictor and maintenance assistant should record which snapshot they used. Replaying the same packets in a different arrival order tests whether the service handles late data consistently.

### 3.5 Three-dimensional""")
rep('### 3.4 Real-time',"""When labelled engine faults are scarce, a simulator can supply controlled examples to the same processing software used for flight data. The simulator should send observable channels through the normal ingestion path and keep injected fault labels in a separate evaluation record. Otherwise a model may learn the experiment’s settings instead of a fault signature. Following the comparison in Wei et al. [15, Sections 7.7 to 7.9], a useful transfer test trains on simulated data, recorded data and their combination, then evaluates each model on the same unseen physical assets.

### 3.4 Real-time""")
rep('Test endpoint and remaining start cycles','Normalized life percentage from start order [29, Eq. (16)]')
rep('and expressed remaining life in engine-start cycles.',"""[29, Section 3.1]. The sampling interval describes the sensor stream. It does not define the life target.

For start record i among N ordered start records, He et al. [29, Equation (16)] assign the label 100 × (N − i)/(N − 1) percent. The first record receives 100% and the last receives 0%. The model predicts a position on this relative life scale. Converting its output to a count of future starts would require knowing the total number of starts over the engine’s life. That number is available retrospectively and is generally unknown during service. Two starts can also span very different operating durations.""")
rep('Random partitioning precedes window construction','The authors randomly split the same engine history equally between training and testing before constructing windows')
rep('A point prediction in cycles','A normalized life percentage')
rep('the start-cycle target','the normalized life label')
rep('There is also a difference between reaching',"""The abstract of the mission-abort study [30] connects a life forecast to a policy for revising a mission. The available text establishes the policy objective. It does not allow us to assess the evaluation protocol or infer a safe operating rule for a UAV. A forecast can be tested against later wear, a policy against alternative decisions under matched conditions, and operational use against independently reviewed outcomes. These tests answer different questions.

There is also a difference between reaching""")
rep('### 9.4 Checking',"""An open-set test would withhold a fault type during training, then present it alongside known faults and ordinary operation. The ranking model in [13] and the simulated faults in [14] motivate separate measures for unfamiliar faults assigned a known cause and familiar faults unnecessarily referred for review. The test should be repeated with a missing channel, since weaker evidence can make a familiar fault appear unfamiliar.

### 9.4 Checking""")
rep('### 10.3 Decision',"""A final replay should vary one input at a time, such as packet delay, a missing channel or a stale tool response. Record the first service whose output changes, the time to a confirmed warning and the technician’s next action. Compare each run with an unmodified replay of the same flight. To test the checklist itself, ask independent reviewers to reconstruct those decisions with and without the fields in Table X and compare their agreement with the replay log.

### 10.3 Decision""")
rep('Decision|Minimum information|Control or failure to expose','Decision|Minimum information|Control or failure to expose\nUpdate state|Asset, measurement time, arrival time, validity and model version|Replay delayed packets and missing channels')
rep('When exhaust temperature rises during a climb,','When exhaust temperature rises during a climb,')
save('body.txt',s)
save('evidence.txt',read('evidence.txt').replace('Random partition before windowing','Random 5:5 split of one engine history before windowing').replace('Distinguish start cycles from flight hours','Distinguish normalized life percentage from remaining starts and hours').replace('Section 3.1 and model comparison','Section 3.1, Equation (16) and model comparison').replace('Internal wear defined the endpoint.', 'Life percentage derived from chronological start index. Internal wear defined the endpoint.'))
for f in ['build.py','export.py','check.py','records.py']:
 t=read(f).replace('COMPLETE_SURVEY_PAPER','ANUMAAN_Survey_Paper_v2').replace('LITERATURE_EVIDENCE_MATRIX','ANUMAAN_Literature_Evidence_Matrix_v2').replace('set(M)-{30}','set(M)').replace('range(1,39)','range(1,40)').replace('==38','==39').replace('==35','==36').replace('doc.tables)==8','doc.tables)==10').replace("'VII','VIII'","'VII','VIII','IX','X'").replace("authors+', “'", "('Faizanbasha A., U. Rizwan' if i==30 else authors)+', “'").replace("status='Partial full text inspected' if i!=30 else 'Abstract and metadata inspected'","status='Relevant sections inspected' if i<29 else ('Publisher text partially inspected' if i==29 else 'Abstract and metadata only, full text unavailable')")
 save(f,t)
t=read('figures.py')
t=t[:t.index('for i,(q,r)')]+"""for j,(title,detail,check) in enumerate([('Twin state','Align telemetry','Input validity'),('Detection','Score residuals','False alarms'),('Diagnosis','Rank causes','Unknown faults'),('Prognostics','Estimate life','Uncertainty'),('AI assistant','Check claims','Source match')]):
 x=244*j
 box(x,66,224,142,title,[detail,check],green if j%2 else pale,teal if j%2 else blue)
 if j<4:line(f'M{x+224} 135 h18')
rect(0,0,1200,52,navy);label(600,36,'Data and evidence    /    Flight records, sensor quality, estimates and simulated cases',1190,'white',True,25)
rect(0,228,1200,64,green);label(600,269,'Human review    /    Inspect the evidence, request a check or choose an action',1190,teal,True,27)
rect(0,304,1200,60,pale);label(600,344,'Validation    /    Replay the flight, hold out engines and compare operator decisions',1190,navy,True,26)
save(1,368)
"""+t[t.index('box(0,79'):];t=t.replace('Engine starts remaining until','Relative life percentage based on').replace('wear prevents normal operation','the order of engine starts').replace('Can starts be related to operating time under the expected load?', 'Can the percentage be related to time under the expected load?')
save('figures.py',t)

