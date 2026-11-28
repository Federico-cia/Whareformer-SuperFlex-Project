"""Independent reimplementation for an archived 66-row oracle calibration export.

NOT the original HPC source. Requires numpy, scipy. Uses original exported logits,
labels, shape-distance masks and chronological 53/13 split. Both model networks
stay frozen: no Torch or checkpoint needed for this re-fit from already exported rows.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp


def load_rows(path):
    with open(path, encoding="utf-8") as file:
        rows = [json.loads(line) for line in file if line.strip()]
    if not rows:
        raise ValueError("No oracle rows")
    for row in rows:
        if len(row["logits"]) != len(row["distances"]):
            raise ValueError("Mismatched logits/distance list length")
        if row["distances"][0] is not None:
            raise ValueError("New Track must have no geometry")
        if not (0 <= row["target_index"] < len(row["logits"])):
            raise ValueError("Invalid target index")
    if any(rows[i]["frame_index"] > rows[i + 1]["frame_index"] for i in range(len(rows) - 1)):
        raise ValueError("Oracle rows are not in chronological order")
    return rows


def ce(rows, b, w):
    losses = []
    correct = 0
    for row in rows:
        old = np.asarray(row["logits"], dtype=np.float64)
        d = np.asarray([v if v is not None else 0.0 for v in row["distances"]], dtype=np.float64)
        valid = np.asarray([v is not None for v in row["distances"]], dtype=bool)
        new = old.copy()
        new[valid] += b - w * d[valid]
        target = int(row["target_index"])
        losses.append(logsumexp(new) - new[target])
        correct += int(np.argmax(new) == target)
    return float(np.mean(losses)), correct / len(rows)


def fit(rows, reg=0.001, bias_only=False):
    distances = np.array([v for r in rows for v in r["distances"] if v is not None and v > 0], dtype=float)
    if len(distances) == 0:
        raise ValueError("No positive valid geometry distances")
    scale = float(np.median(distances))
    # Optimize scaled_w = raw_w * median_distance for numerical conditioning.
    def objective(p):
        b = float(p[0])
        scaled_w = 0.0 if bias_only else float(p[1])
        loss, _ = ce(rows, b, scaled_w / scale)
        return loss + reg * (b * b + scaled_w * scaled_w)

    if bias_only:
        result = minimize(objective, np.array([0.0]), method="L-BFGS-B")
        b, scaled_w = float(result.x[0]), 0.0
    else:
        result = minimize(objective, np.array([0.0, 0.0]), method="L-BFGS-B", bounds=[(None, None), (0.0, None)])
        b, scaled_w = map(float, result.x)
    if not result.success:
        raise RuntimeError(f"Fit failed: {result.message}")
    return b, scaled_w / scale, scale, result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("oracle_rows_jsonl", type=Path)
    ap.add_argument("--train-count", type=int, default=53)
    args = ap.parse_args()
    allrows = load_rows(args.oracle_rows_jsonl)
    if len(allrows) != 66 or args.train_count != 53:
        raise ValueError("This reconstruction was verified only for the original 66 rows / 53-row training split")
    tr, val = allrows[:args.train_count], allrows[args.train_count:]
    b, w, scale, result = fit(tr)
    bb, _, _, _ = fit(tr, bias_only=True)
    print("INDEPENDENT REIMPLEMENTATION: this is NOT the original HPC source.")
    print("source:", args.oracle_rows_jsonl.name)
    print("n_train:", len(tr), "n_val:", len(val), "median_distance:", scale)
    print("fit: b=%.9f w=%.9f; success=%s" % (b, w, result.success))
    print("bias_only_b=%.9f" % bb)
    for title, sample in [("TRAIN", tr), ("VALIDATION", val)]:
        print(title)
        for name, p in [("baseline", (0, 0)), ("bias_only", (bb, 0)), ("bias_and_shape", (b, w))]:
            entropy, accuracy = ce(sample, *p)
            print("  %-14s CE=%.9f accuracy=%.6f" % (name, entropy, accuracy))


if __name__ == "__main__":
    main()
