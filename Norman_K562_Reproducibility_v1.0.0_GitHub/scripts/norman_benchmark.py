"""Norman K562 held-out pair benchmark. Requires h5py, numpy and reportlab."""
import argparse
import csv
import hashlib
import json
import re
import platform
from collections import Counter
from pathlib import Path

import h5py
import numpy as np
import reportlab
from reportlab.graphics import renderPDF, renderSVG
from reportlab.graphics.shapes import Drawing, String, Line, Circle
from reportlab.lib import colors

MD5 = "c870e6967d91c017d9da827bab183cd6"
SEEDS = (1027, 2027, 3027, 4027, 5027)

def strings(node):
    if isinstance(node, h5py.Group):
        categories = strings(node["categories"])
        codes = node["codes"][:]
        return np.array([categories[c] if c >= 0 else "" for c in codes])
    return node.asstr()[:]

def write_rows(path, rows):
    rows = list(rows)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def pearson(a, b):
    if np.ptp(a) <= 1e-12 or np.ptp(b) <= 1e-12:
        return np.nan
    return np.corrcoef(a, b)[0, 1]

def load(path, label, control, scale, good_coverage_only):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "md5").hexdigest()
    if digest != MD5:
        raise ValueError(f"Unexpected file MD5 {digest}")
    with h5py.File(path) as f:
        obs = f["obs"]
        labels = strings(obs[label])
        keep = obs['good_coverage'][:].astype(bool) if good_coverage_only else np.ones(len(labels), dtype=bool)
        counts = Counter(labels[keep])
        if set(counts) != set(labels):
            raise ValueError('Coverage filter removed a locked perturbation identity')
        if control not in counts:
            raise ValueError(f"Missing control: {counts}")
        audit = {"md5": digest, "obs_fields": list(obs), "label": label,
                 "control": control, "cell_counts": dict(counts),
                 "matrix_attributes": {k: str(v) for k, v in f["X"].attrs.items()},
                 "layers": list(f.get("layers", {})), "scale": scale,
                 "software": {"python": platform.python_version(), "numpy": np.__version__,
                              "h5py": h5py.__version__, "reportlab": reportlab.Version}}
        for field in ("batch", "replicate", "gemgroup", "is_control", "cell_line", "nperts"):
            if field in obs:
                node = obs[field]
                values = strings(node) if isinstance(node, h5py.Group) or node.dtype.kind in "OSU" else node[:]
                audit[field] = dict(Counter(str(x) for x in values))
                audit[field + "_controls"] = dict(Counter(str(x) for x in values[(labels == control) & keep]))
        group = f["X"]
        if group.attrs["encoding-type"] != "csc_matrix":
            raise ValueError("Expected CSC X in the pinned release")
        shape = tuple(group.attrs["shape"])
        if np.any(group["data"][:100000] < 0):
            raise ValueError("Expected nonnegative X")
        audit["shape"] = [int(n) for n in shape]
        cell_ids = strings(obs[obs.attrs["_index"]])
        audit["cell_id_example"] = [str(v) for v in cell_ids[:5]]
        guide = strings(obs["guide_id"])
        audit["control_guide_ids"] = dict(Counter(guide[(labels == control) & keep]))
        audit["var_fields"] = list(f["var"])
        audit["uns_fields"] = list(f["uns"])
        names = strings(f["var"][f["var"].attrs["_index"]])
        keys, codes = np.unique(labels, return_inverse=True)
        totals = np.zeros((len(keys), shape[1]), dtype=float)
        ptr = group["indptr"][:]
        library = np.zeros(shape[0], dtype=float)
        if scale == "log1p_cp10k":
            for lo in range(0, int(ptr[-1]), 2_000_000):
                hi = min(lo + 2_000_000, int(ptr[-1]))
                values = group["data"][lo:hi].astype(float)
                if np.any(values != np.floor(values)) or np.any(values < 0):
                    raise ValueError("Count normalization requires nonnegative integer-valued X")
                library += np.bincount(group["indices"][lo:hi], weights=values, minlength=shape[0])
            if np.any(library <= 0):
                raise ValueError("Found an empty library")
        for lo in range(0, shape[1], 256):
            hi = min(lo + 256, shape[1])
            left, right = ptr[lo], ptr[hi]
            values = group["data"][left:right].astype(float)
            cell = group["indices"][left:right]
            gene = np.repeat(np.arange(hi-lo), np.diff(ptr[lo:hi+1]))
            if scale == "log1p_cp10k":
                values = np.log1p(values * (10000 / library[cell]))
            retained = keep[cell]
            cell, gene, values = cell[retained], gene[retained], values[retained]
            index = codes[cell] * (hi-lo) + gene
            totals[:, lo:hi] = np.bincount(index, weights=values, minlength=len(keys)*(hi-lo)).reshape(len(keys), hi-lo)
        totals /= np.bincount(codes[keep], minlength=len(keys))[:, None]
    return dict(zip(keys, totals)), names, audit

def run(args):
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    profiles, names, audit = load(args.file, args.label, args.control, args.scale, args.good_coverage_only)
    (out / "data_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    control = profiles.pop(args.control)
    groups, group_counts = {}, Counter()
    for label, vector in profiles.items():
        genes = tuple(sorted(x.strip() for x in re.split(args.separator, label)))
        if any(not x for x in genes) or len(genes) > 2:
            raise ValueError(f"Unexpected target label {label!r}")
        n = audit["cell_counts"][label]
        groups[genes] = groups.get(genes, 0) + vector * n
        group_counts[genes] += n
    profiles = {g: v / group_counts[g] for g, v in groups.items()}
    singles = sorted(g for g in profiles if len(g) == 1)
    pairs = sorted(g for g in profiles if len(g) == 2)
    eligible = {p for p in pairs if all((g,) in profiles for g in p) and p[0] != p[1]}
    vocabulary = sorted({gene for g in profiles for gene in g})
    def design(groups):
        return np.array([[float(gene in group) for gene in vocabulary] for group in groups])
    rows, splits, selected, tuning = [], [], [], []
    for seed in SEEDS:
        order = np.random.default_rng(seed).permutation(len(pairs))
        n = int(0.2 * len(pairs))
        test, val, train = [[pairs[i] for i in idx] for idx in
                            (order[:n], order[n:2*n], order[2*n:])]
        train = singles + train
        for fold, items in (("train", train), ("validation", val), ("test", test)):
            splits.extend(dict(seed=seed, fold=fold, perturbation="+".join(g),
                               cells=group_counts[g], additive_eligible=g in eligible) for g in items)
        assert not (set(train) & set(val) or set(train) & set(test) or set(val) & set(test))
        train_delta = np.stack([profiles[g] - control for g in train])
        rank_score = control if args.gene_panel == 'control-expression' else train_delta.var(axis=0)
        idx = np.argsort(-rank_score, kind='stable')[:1000]
        selected.extend(dict(seed=seed, rank=i, gene=names[j]) for i, j in enumerate(idx, 1))
        ref = control[idx]
        mean = train_delta[:, idx].mean(axis=0)
        design_train = design(train)
        x_mean = design_train.mean(axis=0)
        x = design_train - x_mean
        y = train_delta[:, idx] - mean
        observed_val = np.stack([profiles[g][idx] - ref for g in val])
        candidates = []
        for alpha in (0.01, 0.1, 1.0, 10.0, 100.0):
            beta = x.T @ np.linalg.solve(x @ x.T + alpha*np.eye(len(x)), y)
            val_pred = mean + (design(val) - x_mean) @ beta
            score = np.mean((val_pred - observed_val)**2)
            tuning.append(dict(seed=seed, alpha=alpha, validation_mse=score))
            candidates.append((score, alpha, beta))
        _, alpha, beta = min(candidates, key=lambda candidate: candidate[0])
        for group, pred in zip(test, mean + (design(test) - x_mean) @ beta):
            truth = profiles[group][idx] - ref
            predictions = {"no-change": np.zeros_like(truth), "train-mean": mean, "ridge": pred}
            if group in eligible:
                predictions["additive"] = sum(profiles[(g,)][idx] - ref for g in group)
            for model, v in predictions.items():
                add = predictions.get("additive")
                residual = np.sqrt(np.mean(((v-add)-(truth-add))**2)) if add is not None else np.nan
                rows.append(dict(seed=seed, perturbation="+".join(group), model=model, alpha=alpha if model=="ridge" else "",
                                 additive_eligible=group in eligible, raw_pearson=pearson(v+ref, truth+ref),
                                 delta_pearson=pearson(v, truth), centered_delta_pearson=pearson(v-mean, truth-mean),
                                 interaction_residual_rmse=residual))
    write_rows(out / "split_manifest.csv", splits)
    write_rows(out / "training_genes.csv", selected)
    write_rows(out / "ridge_validation.csv", tuning)
    write_rows(out / "test_metrics.csv", rows)
    metrics = ("raw_pearson", "delta_pearson", "centered_delta_pearson", "interaction_residual_rmse")
    models = ("no-change", "train-mean", "additive", "ridge")
    summaries = []
    for cohort in ("all_pairs", "additive_eligible"):
        for seed in SEEDS:
            for model in models:
                matched = [r for r in rows if r["seed"] == seed and r["model"] == model and
                           (cohort == "all_pairs" or r["additive_eligible"])]
                if not matched or (cohort == "all_pairs" and model == "additive"):
                    continue
                for metric in metrics:
                    values = [r[metric] for r in matched if np.isfinite(r[metric])]
                    summaries.append(dict(cohort=cohort, seed=seed, model=model, metric=metric,
                                          mean=np.mean(values) if values else np.nan,
                                          defined=len(values), tested=len(matched)))
    write_rows(out / "split_summary.csv", summaries)
    comparisons = []
    indexed = {(r["seed"], r["perturbation"], r["model"]): r for r in rows}
    for seed in SEEDS:
        for model in ("no-change", "train-mean", "ridge"):
            for metric in metrics:
                differences = []
                for r in rows:
                    if r["seed"] == seed and r["model"] == model and r["additive_eligible"]:
                        other = indexed[seed, r["perturbation"], "additive"]
                        difference = r[metric] - other[metric]
                        if np.isfinite(difference):
                            differences.append(difference)
                comparisons.append(dict(seed=seed, model=model, reference="additive", metric=metric,
                                        mean_difference=np.mean(differences) if differences else np.nan,
                                        median_difference=np.median(differences) if differences else np.nan,
                                        defined=len(differences)))
    write_rows(out / "paired_vs_additive.csv", comparisons)
    drawing = Drawing(660, 403)
    ink, blue, grey = [colors.HexColor(v) for v in ("#162a38", "#12638a", "#dbe3e8")]
    titles = ("A  Expression Pearson", "B  Control-referenced Pearson",
              "C  Training-mean-centred delta Pearson", "D  Interaction residual RMSE")
    labels = ("No change", "Train mean", "Additive", "Ridge")
    for k, (metric, title) in enumerate(zip(metrics, titles)):
        x0, y0 = 58 + 325*(k % 2), 240 - 192*(k // 2)
        series = [[r["mean"] for r in summaries if r["cohort"] == "additive_eligible"
                   and r["model"] == model and r["metric"] == metric and np.isfinite(r["mean"])]
                  for model in models]
        flat = [v for values in series for v in values]
        if k == 0:
            upper = 1
            lower = max(0, float(np.floor((min(flat)-0.001)*100)/100))
        elif k in (1, 2):
            lower, upper = -1, 1
        else:
            lower, upper = 0, float(np.ceil(max(flat)*100)/100)
        def y(value):
            return y0 + 130*(value-lower)/(upper-lower)
        drawing.add(String(x0-15, y0+143, title, fontName="Helvetica-Bold", fontSize=11, fillColor=ink))
        for mark in (np.arange(970, 1001, 5)/1000 if k == 0 and lower == .97 else np.linspace(lower, upper, 5)):
            draw_y = y(mark)
            drawing.add(Line(x0, draw_y, x0+255, draw_y, strokeColor=grey, strokeWidth=.65))
            drawing.add(String(x0-7, draw_y-3, f"{mark:.3f}" if k in (0,3) else f"{mark:.1f}", textAnchor="end", fontSize=8, fillColor=ink))
        for j, values in enumerate(series):
            x = x0 + (j+.5)*63.75
            drawing.add(String(x, y0-15, labels[j], textAnchor="middle", fontSize=8, fillColor=ink))
            if values:
                for jitter, value in zip(np.linspace(-7,7,len(values)), values):
                    drawing.add(Circle(x+jitter, y(value), 2.7, fillColor=blue, strokeColor=None))
                my = y(np.mean(values))
                drawing.add(Line(x-12,my,x+12,my,strokeColor=ink,strokeWidth=1.4))
            else:
                drawing.add(String(x, y0+14, "Undefined", textAnchor="middle", fontSize=8, fillColor=ink))
    renderPDF.drawToFile(drawing, str(out / "norman_holdout.pdf"))
    renderSVG.drawToFile(drawing, str(out / "norman_holdout.svg"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--label", default="perturbation")
    parser.add_argument("--control", default="control")
    parser.add_argument("--separator", default="_")
    parser.add_argument("--scale", choices=("deposited", "log1p_cp10k"), required=True)
    parser.add_argument('--good-coverage-only', action='store_true')
    parser.add_argument('--gene-panel', choices=('training-variance', 'control-expression'), default='training-variance')
    run(parser.parse_args())



