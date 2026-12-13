
"""Criterion-level scorer using the frozen ELLIPSE experiment. Demo only; never writes inference checkpoints."""
from pathlib import Path
from string import Template
import argparse
import hashlib
import json
import math
import os
import time
import gc

def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def strict_pairs(pairs):
    obj={}
    for k,v in pairs:
        if k in obj: raise ValueError("duplicate JSON key")
        obj[k]=v
    return obj
def finite_number(x):
    return type(x) in (float,int) and math.isfinite(x)
def parse_output(raw, essay, CRITERIA, ALLOWED):
    t=raw.strip()
    if t.startswith("```"):
        lines=t.splitlines()
        if len(lines)>2 and lines[0].strip().lower() in ("```","```json") and lines[-1].strip()=="```":
            t="\n".join(lines[1:-1])
    try:
        o=json.loads(t, object_pairs_hook=strict_pairs)
        json_valid=isinstance(o,dict)
        if not json_valid: o={}
    except (ValueError,TypeError):
        o={}; json_valid=False
    parsed={}
    for c in CRITERIA:
        v=o.get(c,{})
        if not isinstance(v,dict): v={}
        score=v.get("score"); conf=v.get("confidence"); quote=v.get("evidence"); just=v.get("justification")
        valid=finite_number(score) and score in ALLOWED
        conf_ok=finite_number(conf) and 0<=conf<=1
        evidence_ok=isinstance(quote,str) and bool(quote.strip()) and quote in essay
        just_ok=isinstance(just,str) and bool(just.strip())
        parsed[c]={"score":float(score) if valid else None,"score_valid":valid,
                   "confidence":float(conf) if conf_ok else None,"confidence_valid":conf_ok,
                   "evidence":quote if isinstance(quote,str) else None,"evidence_exact":evidence_ok,
                   "justification":just if isinstance(just,str) else None,"justification_present":just_ok,
                   "exact_fields":set(v)=={"score","confidence","evidence","justification"}}
    return {"json_valid":json_valid,"exact_criteria":json_valid and set(o)==set(CRITERIA),"criteria":parsed}

class Scorer:
    def __init__(self, project, key="llama", token=None):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig, set_seed
        self.torch=torch
        self.GenerationConfig=GenerationConfig
        self.set_seed=set_seed
        self.project=Path(project)
        self.frozen=read_json(self.project/"configs/experiment_config.json")
        assert self.frozen["status"]=="frozen_for_heldout_inference"
        assert self.frozen["precision"]=="bfloat16" and self.frozen["quantization"] is None
        self.key=key
        assert key in self.frozen["models"]
        self.criteria=read_json(self.project/"configs/dataset_metadata.json")["criteria"]
        self.allowed=read_json(self.project/"configs/dataset_metadata.json")["allowed_scores"]
        for name,digest in self.frozen["rubric_files_sha256"].items():
            assert sha256(self.project/name)==digest, name
        self.system=(self.project/"prompts/system_prompt.txt").read_text(encoding="utf-8").rstrip("\n")
        self.template=Template((self.project/"prompts/prompt_template.txt").read_text(encoding="utf-8").rstrip("\n"))
        self.blocks={c:(self.project/"prompts"/f"{c}.txt").read_text(encoding="utf-8").rstrip("\n") for c in self.frozen["conditions"]}
        if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported(including_emulation=False):
            raise RuntimeError("Use a CUDA GPU with native BF16 and enough VRAM, e.g. L4/A100.")
        entry=self.frozen["models"][key]
        kwargs={"revision":entry["revision"],"token":token or os.environ.get("HF_TOKEN"),"trust_remote_code":False}
        self.tokenizer=AutoTokenizer.from_pretrained(entry["model_id"],**kwargs)
        self.tokenizer.padding_side="left"
        if self.tokenizer.pad_token_id is None:
            self.tokenizer.pad_token=self.tokenizer.eos_token
        self.model=AutoModelForCausalLM.from_pretrained(entry["model_id"],dtype=torch.bfloat16,device_map={"":0},attn_implementation="sdpa",**kwargs).eval()
        assert all(p.device.type=="cuda" for p in self.model.parameters())
        assert all(p.dtype==torch.bfloat16 for p in self.model.parameters() if p.is_floating_point())
        assert not getattr(self.model,"is_quantized",False)
        runtime=self.frozen["model_runtime_config"][key]
        assert self.model.generation_config.eos_token_id==runtime["eos_token_id"]
        assert self.tokenizer.pad_token_id==runtime["pad_token_id"]

    def score(self, essay, condition="full_rubric", seed=42):
        if not isinstance(essay,str) or not essay.strip():
            raise ValueError("Enter a nonempty essay.")
        if condition not in self.blocks: raise ValueError("Unknown condition.")
        messages=[{"role":"system","content":self.system},
                  {"role":"user","content":self.template.substitute(rubric_block=self.blocks[condition],essay=essay)}]
        extra={"enable_thinking":False} if self.key=="qwen" else {}
        prompt=self.tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True,**extra)
        inputs=self.tokenizer([prompt],padding=True,truncation=False,add_special_tokens=False,return_tensors="pt")
        width=inputs.input_ids.shape[1]
        params=self.frozen["generation"]
        if width+params["max_new_tokens"]>self.model.config.max_position_embeddings:
            raise OverflowError("Essay exceeds model context. No truncation was performed.")
        inputs=inputs.to("cuda")
        eos=self.model.generation_config.eos_token_id
        if eos is None: eos=self.tokenizer.eos_token_id
        eos_set=set(eos if isinstance(eos,list) else [eos])
        settings=self.GenerationConfig(**params,eos_token_id=eos,pad_token_id=self.tokenizer.pad_token_id,bos_token_id=self.tokenizer.bos_token_id)
        self.set_seed(seed)
        self.torch.cuda.synchronize()
        start=time.perf_counter()
        with self.torch.inference_mode():
            out=self.model.generate(**inputs,generation_config=settings)
        self.torch.cuda.synchronize()
        elapsed=time.perf_counter()-start
        tokens=out[0,width:].cpu().tolist()
        n=next((j+1 for j,t in enumerate(tokens) if t in eos_set),len(tokens))
        raw=self.tokenizer.decode(tokens[:n],skip_special_tokens=True)
        parsed=parse_output(raw,essay,self.criteria,self.allowed)
        return {"mode":"single_essay_demo_not_evaluation","model":self.frozen["models"][self.key],"condition":condition,
                "seed":seed,"batch_size":1,"precision":"bfloat16","gpu":self.torch.cuda.get_device_name(0),
                "latency_seconds":round(elapsed,3),"input_tokens":width,"generated_tokens":n,
                "raw_output":raw,**parsed}
    def close(self):
        del self.model,self.tokenizer
        gc.collect()
        self.torch.cuda.empty_cache()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project",type=Path,default=Path("."))
    ap.add_argument("--model",choices=["qwen","llama"],default="llama")
    ap.add_argument("--condition",choices=["full_rubric","names_only","shuffled_rubric"],default="full_rubric")
    ap.add_argument("--essay-file",type=Path,required=True)
    ap.add_argument("--seed",type=int,default=42)
    a=ap.parse_args()
    essay=a.essay_file.read_text(encoding="utf-8")
    scorer=Scorer(a.project,a.model)
    try: print(json.dumps(scorer.score(essay,a.condition,a.seed),ensure_ascii=False,indent=2))
    finally: scorer.close()

if __name__=="__main__":
    main()
