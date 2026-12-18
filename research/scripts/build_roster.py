"""Build research/papers/ROSTER.md (Checkpoint 2 table) from research/papers/_verification.json.

Bibliographic fields come from Crossref (written by the verification step); CiteScores were read on
https://www.scopus.com/sources on 18 Dec 2026 (screenshots in research/verification/Journal_Scopus_ISSN/).
The annotations below are our own reading of each abstract and PDF.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PAPERS = os.path.join(HERE, "..", "papers")

CITESCORE = {
    "Processes": "5.7", "Sensors": "9.4", "npj Materials Degradation": "11.8", "Electronics": "7.0",
    "IEEE Access": "9.3", "Applied Sciences": "6.1", "Frontiers in Artificial Intelligence": "8.0",
    "Aerospace": "4.8", "Journal of Intelligent & Robotic Systems": "7.8",
    "International Journal of Prognostics and Health Management": "2.6", "Scientific Reports": "6.4",
    "Connection Science": "11.1", "Information": "8.2", "Mathematics": "5.4", "Technologies": "6.7",
    "Transactions on Aerospace Research": "1.5", "Computers": "9.1", "Complex & Intelligent Systems": "11.6",
    "Eksploatacja i Niezawodność – Maintenance and Reliability": "6.0", "PLOS One": "4.8", "Heliyon": "7.8",
    "Computers, Materials & Continua": "6.6",
}

# doi: (pick, type, what it is, ANUMAAN part it explains, SIH-26054 item)
NOTES = {
    "10.3390/pr14142298": ("★", "Method + system", "Lightweight digital twin (synchronised nominal model) drives residual anomaly detection; an LLM reasoning agent turns alarms into operator-readable records", "Whole ANUMAAN loop: twin, residual detection, explained advisory", "A. DT core; D. AI/ML; F. advisory"),
    "10.3390/s25092945": ("★", "System", "Kafka stream pipeline plus ML for real-time IoT predictive maintenance, measured end to end", "Frame stream, runtime, WebSocket pipeline", "A. real-time data ingestion"),
    "10.3390/s25164944": ("★", "Method + system", "Edge-deployed UAV fault detection on irregular telemetry (B-spline reconstruction plus lightweight hybrid AI)", "Telemetry cleaning and quality flags, edge-friendly processing", "Edge computing; lightweight onboard analytics"),
    "10.1038/s41529-025-00557-y": ("★", "Method + system", "ML virtual sensors (deep neural operators) inside a real-time digital twin", "Virtual sensors: values no physical sensor measures", "A. DT synchronised with live data"),
    "10.3390/electronics15102108": ("★", "Method + system", "Lightweight real-time CAN intrusion detection and prevention for ECUs", "CAN link and intrusion detector", "CAN bus acquisition; secure telemetry"),
    "10.1109/access.2025.3585956": ("backup", "Method + hardware", "Random-forest CAN intrusion detection and prevention in an ASIC", "CAN intrusion detector", "Secure telemetry; ECU interfaces"),
    "10.3390/app15063166": ("backup (review)", "Review", "How generative AI is used inside AI digital twins for fault diagnosis and predictive maintenance", "Overall twin plus AI positioning", "DT plus AI/ML"),
    "10.3389/frai.2025.1655470": ("backup", "System (partial)", "Design of an AI-enabled digital twin with generative and predictive AI modules", "Twin platform architecture", "DT core; AI/ML layer"),
    "10.3390/aerospace12070588": ("backup (physics-heavy)", "Method", "Real-time aero-engine gas-path diagnosis with state tracking on a thermodynamic engine model", "Kalman-style state tracking (UKF)", "Physics-informed modelling"),
    "10.1007/s10846-025-02312-6": ("candidate", "System", "Open-source ground control station software for multi-UAV missions", "Operator console and GCS integration", "F. dashboard; GCS deployment"),
    "10.36001/ijphm.2026.v17i2.5076": ("candidate", "System", "Integrated digital twin framework for online monitoring and anomaly detection (nuclear plant)", "Twin platform with online detection", "A. DT core; anomaly detection"),
    "10.1038/s41598-026-82459-w": ("★", "Method", "Detects anomalies in UAV flight data and locates which parameter is abnormal", "Detector plus 'which channels moved' evidence", "C. abnormal conditions (UAV)"),
    "10.3390/aerospace12070645": ("★", "Comparative study", "LSTM vs GRU vs CNN vs Transformer for unsupervised anomaly detection on real flight data", "Unsupervised scorers trained on healthy data", "D. anomaly detection algorithms"),
    "10.1080/09540091.2026.2707826": ("★", "Method", "Conformal anomaly detection with an explicit false-alarm budget", "Split-conformal alarm thresholds", "C. beyond fixed thresholds"),
    "10.3390/s26123896": ("★", "Method + study", "Persistence-based alarm confirmation: false alarms vs detection latency", "3-of-5 persistence gate", "B. monitoring without nuisance alarms"),
    "10.1109/access.2026.3681073": ("★", "Method", "Change-point based two-stage fault detection for aircraft engines", "CUSUM slow-drift channel", "C. degradation and overheating trends"),
    "10.1038/s41598-025-05322-4": ("backup", "Method", "UAV flight-data anomaly detection and recovery with little data (knowledge transfer)", "Detection with scarce data", "C/D. anomaly detection (UAV)"),
    "10.3390/info17010072": ("backup (GenAI)", "Comparative study", "Are LLMs worth it for time-series anomaly detection? Cost vs accuracy", "Why detection uses light scorers, not an LLM", "D. AI/ML; edge efficiency"),
    "10.3390/math14183413": ("backup", "Method", "Physics-guided graph network for unsupervised aircraft-engine anomaly detection", "Coupled channels move together", "Physics-informed AI"),
    "10.3390/technologies14120794": ("★ candidate", "Method + system", "Autoencoder anomaly detection plus LSTM for real-time health monitoring of general-aviation (piston) aircraft", "Detection on small piston aircraft", "B/C. piston aircraft monitoring"),
    "10.3390/aerospace13121156": ("★ candidate", "Benchmark study", "ML baselines of engine fuel flow and EGT, validated on unseen real flights", "The 'expected value' model behind every residual", "B. EGT and fuel-flow monitoring"),
    "10.3390/pr12020367": ("★ (2024, UAV engine)", "Method", "Small-sample transfer-learning fault diagnosis for UAV engines (injector and spark-plug faults)", "Diagnosis without much fault data", "C. misfire and injector faults"),
    "10.2478/tar-2026-0007": ("★ (low CiteScore)", "Method", "Simulated UAV telemetry plus SHAP-explained ML fault diagnosis inside a digital twin", "Simulator-trained diagnosis with explanation", "Explainable AI for diagnosis"),
    "10.1038/s41598-026-36883-7": ("★", "Method", "Bayesian network plus graph attention for aircraft-engine fault root cause", "Bayesian fault isolation", "C. predictive diagnostics; XAI"),
    "10.3390/app16189247": ("★ (GenAI)", "Method + system", "Digital twin plus RAG LLM agent answering diagnosis and maintenance questions from asset state and documents", "Copilot over live state and real manuals", "Autonomous maintenance advisory"),
    "10.3390/app16062812": ("★ (GenAI)", "System (PoC)", "LLM constrained to deterministic diagnostic tools via the Model Context Protocol", "Copilot that never makes the decision itself", "Maintenance advisory; XAI"),
    "10.3390/s26020702": ("backup (review)", "Review", "Fault diagnosis from classic ML to LLM fusion", "Positioning of diagnosis methods", "C/D. diagnostics"),
    "10.3390/app152111515": ("backup (review)", "Review", "LLM-based AI agents for predictive maintenance: state of the art", "Copilot positioning", "Maintenance advisory"),
    "10.3390/computers14080329": ("backup (no evaluation)", "Concept", "AI-agent predictive maintenance framework (conceptual)", "Copilot architecture", "Maintenance advisory"),
    "10.3390/s25061924": ("candidate", "Method", "Weighted-transfer domain adaptation for UAV fault diagnosis", "Diagnosis across operating conditions", "C. diagnostics (UAV)"),
    "10.1007/s40747-025-02027-z": ("★", "Method + system", "Digital twin plus improved Transformer for aero-engine gas-path health and RUL", "RUL inside a twin", "D. RUL estimation"),
    "10.3390/s26072249": ("★", "Method", "LSTM quantile regression plus conformal calibration: RUL with reliable intervals (C-MAPSS)", "Conformal RUL interval", "D. RUL with uncertainty"),
    "10.1038/s41598-025-23473-2": ("★", "Method", "Tree ensembles (LightGBM, CatBoost, GB) for RUL plus cost-aware maintenance scheduling", "Gradient-boosted RUL to maintenance advice", "D. RUL; maintenance recommendations"),
    "10.3390/app162110864": ("★ (GenAI)", "Method", "LLM-assisted pipeline from degradation evidence to RUL and maintenance rules", "RUL to maintenance decision explained in words", "D. maintenance recommendations"),
    "10.17531/ein/203458": ("backup", "Method", "Interval RUL prediction driving imperfect predictive maintenance decisions", "Trust the low end of the RUL range", "Mission reliability; maintenance planning"),
    "10.1371/journal.pone.0347312": ("backup", "Method", "RUL when some engine sensors fail", "RUL robust to sensor faults", "D. RUL; sensor failure"),
    "10.1038/s41598-025-19957-w": ("candidate", "Method", "Aero-engine predictive maintenance planning built on RUL prediction", "RUL to maintenance plan", "Maintenance recommendations"),
    "10.1109/access.2026.3751338": ("★ candidate", "Method", "Multi-sensor ensembles with uncertainty-adaptive conformal calibration for aero-engine RUL", "Conformal RUL calibration", "D. RUL with uncertainty"),
    "10.32604/cmc.2026.077392": ("★ candidate", "Method", "Health-status assessment of a UAV engine: AHP-weighted indicators fused across sensor modalities", "Engine health index and status grading", "B. health indices; UAV engine"),
    "10.1038/s41598-025-30410-w": ("candidate", "Method", "CatBoost predicts before take-off whether a UAV mission is feasible, at risk or infeasible", "Mission reliability / go-no-go before the sortie", "Mission reliability enhancement"),
    "10.3390/electronics14152938": ("", "Method + system", "Real-time 3D visualisation of live sensor data for digital twins", "React Three Fiber 3D twin with live readings", "F. visualization dashboard"),
    "10.3390/electronics14071265": ("", "Method (GenAI)", "Pre-trained GPT model adapted to predict remaining useful life", "RUL model choice (GenAI alternative)", "D. RUL estimation"),
    "10.3390/s25082378": ("", "Method", "CNN trained only on simulated fault data, then used on real machines", "Fault signatures learned from our simulator", "C. diagnostics with simulated data"),
    "10.1016/j.heliyon.2024.e25120": ("", "Method", "Multi-modal LSTM predicts anomalies in a piston-engine aircraft from engine sensor data (2024)", "Anomaly prediction on piston-engine data", "B/C. piston engine health monitoring"),
    "10.3390/pr14162627": ("", "Method + system", "Multivariate anomaly detection with a slow and a fast detector plus root-cause ranking", "Per-frame detector + CUSUM drift channel + top channels", "C. abnormal conditions and trends"),
}

MEMBERS = [
    ("Aayush_Deshpande", "M1 Aayush Deshpande (RBT24CB045): digital twin platform and real-time data pipeline"),
    ("Prasad_Bhalerao", "M2 Prasad Bhalerao (RBT24CB026): AI anomaly detection"),
    ("Krushna_Bade", "M3 Krushna Bade (RBT24CB002): fault diagnosis, explainable AI, maintenance copilot"),
    ("Suyash_Deshmukh", "M4 Suyash Deshmukh (RBT24CB022): RUL, maintenance decisions, mission reliability"),
]


def main():
    rows = json.load(open(os.path.join(PAPERS, "_verification.json"), encoding="utf-8"))
    out = [
        "# Paper roster for approval (Checkpoint 2)", "",
        "Every paper below passed: (1) the PDF's title and first author match Crossref; (2) the DOI resolves on Crossref and is not retracted; (3) the journal was found on https://www.scopus.com/sources (screenshots in research/verification/Journal_Scopus_ISSN/). All are 2025-2026 unless marked. Check (4), every number traced to the PDF, happens in the study notes after approval.", "",
        "Files 01-05 in each folder are the recommended five, in order; 06 onwards are alternatives in order of relevance. Click a title to open the PDF.", "",
    ]
    for folder, head in MEMBERS:
        out += [f"## {head}", "",
                "| # | Pick | Paper | Journal (CiteScore 2025) | Type | What it is | ANUMAAN part it explains | SIH-26054 item | DOI |",
                "|---|---|---|---|---|---|---|---|---|"]
        mine = sorted((r for r in rows if r["file"].startswith(folder)), key=lambda r: r["file"])
        for r in mine:
            _, kind, what, part, ps = NOTES[r["doi"]]
            num = os.path.basename(r["file"])[:2]
            pick = "★ recommended" if int(num) <= 5 else "alternative"
            first = r["authors"][0][1] + (" et al." if len(r["authors"]) > 1 else "")
            j = r["journal"]
            out.append(f'| {num} | {pick} | [{r["title"]}]({r["file"]}) ({first}, {r["year"]}) | {j} ({CITESCORE.get(j, "?")}) | {kind} | {what} | {part} | {ps} | {r["doi"]} |')
        out.append("")
    out += [
        "## Not downloaded (needs your browser or library access)", "",
        "- Paywalled but relevant (only with library access): Fixed-Wing UAV Rotary Engine Anomaly Detection via Online Digital Twin Methods, IEEE TAES 2024 (10.1109/taes.2023.3329797); Piston aero-engine fault cross-domain diagnosis, EAAI 2024 (10.1016/j.engappai.2024.109159); FD-LLM, Advanced Engineering Informatics 2025 (10.1016/j.aei.2025.103208); Real-time aero-engine fault diagnosis using 5G edge computing and deep learning, Measurement 2025 (10.1016/j.measurement.2025.118784); Predictive maintenance for aero-engine fleets with uncertainty-aware RUL, RESS 2026 (10.1016/j.ress.2026.113432).",
        "",
    ]
    open(os.path.join(PAPERS, "ROSTER.md"), "w", encoding="utf-8").write("\n".join(out))
    print(len(rows), "papers written to ROSTER.md")


if __name__ == "__main__":
    main()
