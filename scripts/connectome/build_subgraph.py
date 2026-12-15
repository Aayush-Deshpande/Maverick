"""Build the reservoir's connectome file from the official Janelia Male CNS release (D80 candidate).

Source: Janelia FlyEM Male CNS connectome v1.0, CC-BY (https://male-cns.janelia.org/download/), files from
gs://flyem-male-cns/v1.0/connectome-data/flat-connectome/:
  connectome-weights-male-cns-v1.0-minconf-0.5-traced-only.feather   body_pre, body_post, weight (synapse count)
  body-neurotransmitters-male-cns-v1.0.feather                       body, consensus_nt
Download them to a folder on D: (D40) and pass it with --src. Reading .feather needs pyarrow (build time only).

Subgraph: the top --n neurons by total synapse count (in + out) over the whole traced connectome, and every
connection among them. Sign per presynaptic neuron from its consensus neurotransmitter, the convention of the fly
whole-brain LIF model (Shiu et al., Nature 2024): acetylcholine excitatory (+1), GABA and glutamate inhibitory (-1);
other or unknown transmitters are kept as +1 and counted in the output (sign_rule).
Output keeps the format backend/detect/reservoir.py connectome_matrix() reads: neurons [[body, type, nt, sign]],
pre, post, w (indices into neurons), plus provenance with the SHA-256 of both inputs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.feather as feather

ROOT = Path(__file__).resolve().parents[2]
WEIGHTS = "connectome-weights-male-cns-v1.0-minconf-0.5-traced-only.feather"
NT = "body-neurotransmitters-male-cns-v1.0.feather"
INHIBITORY = {"gaba", "glutamate"}
EXCITATORY = {"acetylcholine"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, required=True, help="folder holding the two official .feather files")
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--out", type=Path, default=ROOT / "configs" / "connectome" / "malecns_v1.0_top1000.json")
    a = ap.parse_args()

    t = feather.read_table(a.src / WEIGHTS, columns=["body_pre", "body_post", "weight"])
    pre, post, w = (t.column(c).to_numpy() for c in ("body_pre", "body_post", "weight"))
    bodies, inv = np.unique(np.concatenate([pre, post]), return_inverse=True)
    ip, iq = inv[: len(pre)], inv[len(pre):]
    degree = np.bincount(ip, weights=w, minlength=len(bodies)) + np.bincount(iq, weights=w, minlength=len(bodies))
    top = np.argsort(-degree, kind="stable")[: a.n]
    index = np.full(len(bodies), -1)
    index[top] = np.arange(a.n)
    keep = (index[ip] >= 0) & (index[iq] >= 0)

    nt = feather.read_table(a.src / NT, columns=["body", "cell_type", "consensus_nt"])
    nt = nt.filter(pc.is_in(nt.column("body"), value_set=pa.array(bodies[top])))
    info = {b: (ct, (n or "unknown").lower()) for b, ct, n in zip(nt.column("body").to_pylist(),
            nt.column("cell_type").to_pylist(), nt.column("consensus_nt").to_pylist())}
    neurons, counts = [], {"excitatory": 0, "inhibitory": 0, "other_as_excitatory": 0}
    for b in bodies[top]:
        ct, n = info.get(int(b), (None, "unknown"))
        sign = -1 if n in INHIBITORY else 1
        counts["inhibitory" if sign < 0 else "excitatory" if n in EXCITATORY else "other_as_excitatory"] += 1
        neurons.append([int(b), ct, n, sign])

    out = {
        "source": "Janelia FlyEM Male CNS connectome v1.0 (CC-BY), https://male-cns.janelia.org/download/",
        "files": {WEIGHTS: sha256(a.src / WEIGHTS), NT: sha256(a.src / NT)},
        "selection": f"top {a.n} neurons by total synapse count (in + out) over the traced-only connectome",
        "sign_rule": "consensus_nt: acetylcholine +1; gaba, glutamate -1; other/unknown +1 (Shiu et al. 2024 LIF convention)",
        "sign_counts": counts,
        "neurons": neurons,
        "pre": index[ip[keep]].tolist(),
        "post": index[iq[keep]].tolist(),
        "w": w[keep].astype(int).tolist(),
    }
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{a.out}: {a.n} neurons, {int(keep.sum())} connections, signs {counts}, "
          f"{a.out.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
