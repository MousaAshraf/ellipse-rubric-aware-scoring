"""One-command execution of frozen experiment/analysis notebooks using a prepared local project.

Run analysis of a fixed set of checkpoint files, or run remaining inference then analysis.
Requires original committed artifacts and prepared dataset; never modifies notebook source.
"""
import argparse
import json
import os
from pathlib import Path
import sys

def notebook_code(path,project,confirm):
    """Adapt only Colab-specific mounting/secrets/path operations for a local Python runtime."""
    notebook=json.loads(path.read_text(encoding="utf-8"))
    for i,cell in enumerate(notebook["cells"]):
        if cell["cell_type"]!="code": continue
        src="".join(cell["source"])
        src=src.replace("from google.colab import drive, userdata","import os\nclass userdata:\n    get = staticmethod(os.environ.get)")
        src=src.replace("from google.colab import userdata","import os\nclass userdata:\n    get = staticmethod(os.environ.get)")
        src=src.replace("from google.colab import drive\n","")
        src=src.replace('drive.mount("/content/drive")\n',"")
        src=src.replace('Path("/content/drive/MyDrive/ellipse_research")',f"Path({str(project)!r})")
        src=src.replace('shutil.disk_usage("/content")','shutil.disk_usage(PROJECT)')
        if "CONFIG_COMMITTED = False" in src:
            if not confirm: raise RuntimeError("Full run requires --confirm-frozen after checking committed config.")
            src=src.replace("CONFIG_COMMITTED = False","CONFIG_COMMITTED = True")
        assert "from google.colab" not in src and "drive.mount(" not in src, f"Unexpected Colab operation in cell {i}"
        yield i,compile(src,f"{path.name}:cell_{i}","exec")

def run_notebook(path,project,confirm):
    from IPython.display import display
    import matplotlib
    matplotlib.use("Agg")
    ns={"__name__":"__main__","display":display}
    for i,code in notebook_code(path,project,confirm):
        print(f"Running {path.name} cell {i}",flush=True)
        exec(code,ns)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project",type=Path,default=Path("."))
    p.add_argument("--notebooks",type=Path,default=None,help="Folder containing 04 and 05 notebooks; defaults to PROJECT/notebooks.")
    p.add_argument("--stage",choices=["analysis","all"],default="analysis")
    p.add_argument("--confirm-frozen",action="store_true")
    a=p.parse_args()
    project=a.project.resolve()
    notebooks=(a.notebooks or project/"notebooks").resolve()
    for f in ["configs/experiment_config.json","configs/inference_order.json","data/processed/evaluation_labels.csv"]:
        if not (project/f).exists(): p.error(f"Missing prepared artifact: {project/f}")
    if a.stage=="all":
        if not a.confirm_frozen: p.error("--stage all requires --confirm-frozen")
        if not os.environ.get("HF_TOKEN"): p.error("Set HF_TOKEN securely in your shell environment.")
        run_notebook(notebooks/"04_heldout_inference.ipynb",project,True)
    run_notebook(notebooks/"05_statistical_analysis.ipynb",project,a.confirm_frozen)
if __name__=="__main__":
    main()
