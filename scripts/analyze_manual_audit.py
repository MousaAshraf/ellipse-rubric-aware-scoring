"""Summarize a completed blinded manual evidence audit; no AI scoring."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

CATEGORIES = ("absent/non-verbatim", "verbatim but irrelevant",
              "relevant but insufficient", "relevant and reasonably supportive")
NAMES = ("absent_non_verbatim", "verbatim_irrelevant",
         "relevant_insufficient", "reasonably_supportive")
MODELS = ("qwen", "llama")
CONDITIONS = ("full_rubric", "names_only", "shuffled_rubric")
GROUPS = {(m,c) for m in MODELS for c in CONDITIONS}

def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def unique_by_id(rows):
    out = {r["audit_id"]:r for r in rows}
    if len(out) != len(rows) or any(not k for k in out):
        raise ValueError("Missing or duplicate audit ID")
    return out

def analyze(reviewed, key, out):
    review, mapping = unique_by_id(read_csv(reviewed)), unique_by_id(read_csv(key))
    if set(review) != set(mapping):
        raise ValueError("Audit ID mismatch: use the matching snapshot")
    if not review:
        raise ValueError("Audit must contain at least one row")
    rows = []
    for id, r in review.items():
        k = mapping[id]
        if r["review_category"] not in CATEGORIES:
            raise ValueError("Incomplete or unexpected category")
        if (k["model"], k["condition"]) not in GROUPS:
            raise ValueError("Unexpected model/condition")
        rows.append({**r, "model":k["model"], "condition":k["condition"], "essay_id":k["essay_id"]})
    by_essay = {}
    for r in rows:
        by_essay.setdefault(r["essay_id"], []).append(r)
    for subset in by_essay.values():
        if len({(r["model"],r["condition"]) for r in subset}) != len(subset):
            raise ValueError("Duplicate essay/model/condition")
        if len({r["criterion"] for r in subset}) != 1:
            raise ValueError("Criterion mismatch within essay")
    complete = {i for i, v in by_essay.items() if {(r["model"],r["condition"]) for r in v} == GROUPS}
    matched = [r for r in rows if r["essay_id"] in complete]
    result = []
    def add(sample, group, label, subset):
        n = len(subset)
        counts = Counter(r["review_category"] for r in subset)
        row = {"sample":sample,"group":group,"label":label,"n":n}
        for cat, name in zip(CATEGORIES,NAMES):
            row[name+"_count"] = counts[cat]
            row[name+"_pct"] = round(100*counts[cat]/n, 6) if n else ""
        result.append(row)
    for sample, subset in [("available",rows),("complete_all_six",matched)]:
        add(sample,"overall","all",subset)
        for m in MODELS:
            add(sample,"model",m,[r for r in subset if r["model"]==m])
            for c in CONDITIONS:
                add(sample,"model_condition",m+"/"+c,[r for r in subset if r["model"]==m and r["condition"]==c])
        for c in CONDITIONS:
            add(sample,"condition",c,[r for r in subset if r["condition"]==c])
        for k in sorted({r["criterion"] for r in subset}):
            add(sample,"criterion",k,[r for r in subset if r["criterion"]==k])
    out.mkdir(parents=True,exist_ok=True)
    with (out/"evidence_audit_aggregate.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(result[0])); writer.writeheader(); writer.writerows(result)
    summary={"planned_essays":30,"planned_rows":180,"reviewed_available_rows":len(rows),
             "distinct_available_essays":len(by_essay),"complete_all_six_essays":len(complete),
             "complete_all_six_rows":len(matched),"missing_planned_rows":180-len(rows),
             "reviewed_categories":dict(Counter(r["review_category"] for r in rows)),
             "exact_literal_quote_count":sum(bool(r["evidence"]) and r["evidence"] in r["essay_text"] for r in rows),
             "notes_present":sum(bool(r["reviewer_notes"].strip()) for r in rows),
             "interpretation":"Descriptive exploratory single-reviewer audit with AI guidance on evaluation categories; missing planned cases not replaced. Matched subset is a sensitivity check, not a confirmatory test."}
    (out/"evidence_audit_summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    plot(result,out)
    return summary

def plot(rows,out):
    import matplotlib.pyplot as plt
    colors=["#bd4242","#df9735","#e3c95e","#278768"]
    labels=["Absent/non-verbatim","Verbatim but irrelevant","Relevant but insufficient","Reasonably supportive"]
    fig, axes = plt.subplots(1,2,figsize=(12,5.3),sharey=True)
    for ax,sample in zip(axes,["available","complete_all_six"]):
        selected=[r for r in rows if r["sample"]==sample and r["group"]=="model_condition"]
        total=sum(r["n"] for r in selected)
        title=(f"Available cases ({total} outputs)" if sample=="available" else f"Matched subset ({total//6} essays, {total} outputs)")
        y=list(range(len(selected)))
        left=[0.0]*len(selected)
        for field,color,label in zip(NAMES,colors,labels):
            vals=[float(r[field+"_pct"] or 0) for r in selected]
            ax.barh(y,vals,left=left,color=color,label=label,height=.62)
            left=[a+b for a,b in zip(left,vals)]
        for j,r in enumerate(selected):
            ax.text(102,j,f"n={r['n']}",va="center",fontsize=9)
        ax.set_title(title,fontsize=12,weight="bold")
        ax.set_yticks(y,[r["label"].replace("/"," · ").replace("_"," ") for r in selected])
        ax.set_xlim(0,114); ax.set_xticks([0,25,50,75,100])
        ax.set_xlabel("Percentage of audited outputs")
        ax.spines[["top","right","left"]].set_visible(False)
        ax.set_axisbelow(True); ax.xaxis.grid(alpha=.18)
    axes[0].invert_yaxis()
    fig.legend(*axes[0].get_legend_handles_labels(),loc="lower center",ncol=2,frameon=False)
    fig.suptitle("Blinded evidence quality audit: descriptive results",fontsize=15,weight="bold")
    fig.tight_layout(rect=(0,.12,1,.92))
    fig.savefig(out/"evidence_audit_distribution.png",dpi=220,bbox_inches="tight")
    plt.close(fig)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--reviewed",required=True,type=Path)
    parser.add_argument("--key",required=True,type=Path)
    parser.add_argument("--out",required=True,type=Path)
    a=parser.parse_args()
    print(json.dumps(analyze(a.reviewed,a.key,a.out),indent=2))
