"""Renumber research/papers/<Member>/NN_<Title>.pdf so 01-05 are the recommended picks (ranked) and 06+ the
alternatives in order of relevance. Keeps the title part of each file name; updates _doi_map.txt.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PAPERS = os.path.join(HERE, "..", "papers")

ORDER = {
    "Aayush_Deshpande": [
        "10.3390/pr14142298",             # twin + residual detection + LLM agent: the whole ANUMAAN loop
        "10.3390/s25164944",              # UAV telemetry processed at the edge
        "10.3390/s25092945",              # real-time streaming pipeline
        "10.3390/electronics14152938",    # real-time 3D visualisation of a digital twin
        "10.3390/electronics15102108",    # CAN intrusion detection (secure telemetry)
        "10.1038/s41529-025-00557-y",     # ML virtual sensors in a twin
        "10.1109/access.2025.3585956",
        "10.1007/s10846-025-02312-6",
        "10.36001/ijphm.2026.v17i2.5076",
        "10.3390/app15063166",
        "10.3389/frai.2025.1655470",
        "10.3390/aerospace12070588",
    ],
    "Prasad_Bhalerao": [
        "10.3390/technologies14120794",   # piston general-aviation aircraft: autoencoder + LSTM + decision logic
        "10.3390/aerospace13121156",      # ML expected-value baselines of EGT and fuel flow (the residual idea)
        "10.1038/s41598-026-82459-w",     # UAV flight-data anomaly detection + abnormal parameter location
        "10.1080/09540091.2026.2707826",  # conformal thresholds with a false-alarm budget
        "10.3390/s26123896",              # persistence-based alarm confirmation
        "10.3390/pr14162627",
        "10.1109/access.2026.3681073",
        "10.3390/aerospace12070645",
        "10.1038/s41598-025-05322-4",
        "10.3390/info17010072",
        "10.3390/math14183413",
        "10.1016/j.heliyon.2024.e25120",
    ],
    "Krushna_Bade": [
        "10.3390/pr12020367",             # UAV engine fault diagnosis with little fault data
        "10.1038/s41598-026-36883-7",     # Bayesian network root cause for aircraft engines
        "10.2478/tar-2026-0007",          # simulated UAV telemetry + SHAP explanations
        "10.3390/app16189247",            # digital twin + RAG LLM agent for maintenance questions
        "10.3390/app16062812",            # LLM restricted to deterministic tools (MCP)
        "10.3390/s25082378",
        "10.3390/s25061924",
        "10.3390/s26020702",
        "10.3390/app152111515",
        "10.3390/computers14080329",
    ],
    "Suyash_Deshmukh": [
        "10.1038/s41598-025-23473-2",     # tree-ensemble RUL -> maintenance scheduling
        "10.3390/s26072249",              # conformal RUL intervals
        "10.32604/cmc.2026.077392",       # UAV engine health status assessment
        "10.1007/s40747-025-02027-z",     # digital twin + deep learning aero-engine RUL
        "10.1038/s41598-025-30410-w",     # UAV mission feasibility / reliability before take-off
        "10.1109/access.2026.3751338",
        "10.3390/electronics14071265",
        "10.3390/app162110864",
        "10.1038/s41598-025-19957-w",
        "10.17531/ein/203458",
        "10.1371/journal.pone.0347312",
    ],
}


def main():
    path_of = {}
    for line in open(os.path.join(PAPERS, "_doi_map.txt"), encoding="utf-8"):
        if line.strip():
            p, d = [x.strip() for x in line.split("|")]
            path_of[d] = p
    listed = {d for ds in ORDER.values() for d in ds}
    missing = set(path_of) - listed
    if missing:
        raise SystemExit(f"DOIs on disk but not ranked: {missing}")
    moves = []
    for member, dois in ORDER.items():
        for i, d in enumerate(dois, 1):
            old = path_of[d]
            title_part = re.sub(r"^\d{2}_", "", os.path.basename(old))
            moves.append((d, old, f"{member}/{i:02d}_{title_part}"))
    for d, old, new in moves:                       # two phases so no name collides mid-way
        os.replace(os.path.join(PAPERS, old), os.path.join(PAPERS, new + ".tmp"))
    lines = []
    for d, old, new in moves:
        os.replace(os.path.join(PAPERS, new + ".tmp"), os.path.join(PAPERS, new))
        lines.append(f"{new} | {d}")
    open(os.path.join(PAPERS, "_doi_map.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(len(lines), "files renumbered")


if __name__ == "__main__":
    main()
