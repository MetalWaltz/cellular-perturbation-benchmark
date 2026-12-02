from pathlib import Path
import csv, re, shutil, statistics as st
import argparse

parser = argparse.ArgumentParser(description='Summarize the three Norman benchmark settings and test-outcome strata.')
parser.add_argument('primary_outputs', type=Path)
parser.add_argument('rerun_directory', type=Path)
args = parser.parse_args()
out = args.primary_outputs
work = args.rerun_directory
supp = out / "norman_sensitivity"
supp.mkdir(exist_ok=True)
def read(folder, name):
    with (folder/name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
def write(name, rows):
    with (supp/name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
def assignments(folder):
    return [(r["seed"],r["fold"],r["perturbation"],r["additive_eligible"]) for r in read(folder,"split_manifest.csv")]

runs = {"Main":work/"main_refresh", "High coverage only":work/"coverage",
        "Top control expression":work/"control_expression"}
metrics = ["interaction_residual_rmse","centered_delta_pearson"]
rows, strata, membership = [], [], []
for label, folder in runs.items():
    assert assignments(folder) == assignments(out)
    profiles = read(folder,"test_metrics.csv")
    if label == "Main":
        assert profiles == read(out,"test_metrics.csv")
    else:
        dest = supp/folder.name
        dest.mkdir(exist_ok=True)
        for name in ("data_audit.json","split_manifest.csv","training_genes.csv","ridge_validation.csv","test_metrics.csv","split_summary.csv","paired_vs_additive.csv"):
            shutil.copyfile(folder/name, dest/name)
    for seed in sorted({r["seed"] for r in profiles}):
        test = [r for r in profiles if r["seed"] == seed]
        add = {r["perturbation"]:r for r in test if r["model"] == "additive"}
        ridge = {r["perturbation"]:r for r in test if r["model"] == "ridge"}
        assert add.keys() == ridge.keys() and len(add) == 26
        def paired(names):
            return {m:st.mean(float(ridge[n][m])-float(add[n][m]) for n in names) for m in metrics}
        rows.append(dict(setting=label,seed=seed,pairs=len(add),**paired(add),
                         no_change_raw=st.mean(float(r["raw_pearson"]) for r in test if r["model"]=="no-change")))
        if label == "Main":
            ordered = sorted(add,key=lambda n:(float(add[n][metrics[0]]),n))
            for group, names in (("Lower observed departure",ordered[:13]),("Higher observed departure",ordered[13:])):
                strata.append(dict(group=group,seed=seed,pairs=len(names),**paired(names)))
                membership.extend(dict(seed=seed,perturbation=n,group=group,additive_rmse=add[n][metrics[0]],
                                       ridge_rmse=ridge[n][metrics[0]]) for n in names)
write("S1_settings_by_split.csv",rows)
write("S2_strata_by_split.csv",strata)
write("S2_stratum_membership.csv",membership)
