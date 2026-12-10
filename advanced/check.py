"""Check the replicated orders, reference production and discriminating negatives."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from task_catalog import ADVANCED, lesson_name, rules_for


def check(name):
    os.environ["FACTORY_LESSON"]=name
    from engine import Factory, LEVEL
    from render import frame
    expected = {"shapez-23":"SyCcSyCc:CcSyCcSy:SyCcSyCc",
                "shapez-24":"RcCcRcCc:CwRwCwRw:--Sr--Sw:CyCyCyCy"}
    assert LEVEL["target"] == expected[name]
    out=HERE/"validation"/name
    out.mkdir(parents=True,exist_ok=True)
    files=[HERE/"levels.json",HERE/"rules.md",HERE/"feedback.md"]
    reference={}
    for mode,n in [("standard",10),("fast",30)]:
        path=HERE/f"{name}-{mode}.json"; files.append(path)
        f=Factory()
        f.edit(json.loads(path.read_text()))
        score,sample=f.cold_test()
        assert sample and sample[1]==expected[name]
        assert score["passed"] and score["correct"]==[n]*3 and score["wrong"]==[0]*3
        f.advance(220)
        assert {piece for _,piece in f.deliveries}=={expected[name]}
        assert f.score()==score
        reference[mode]=score
    negatives={}
    rotate=([[2,2,"belt","S"],[3,3,"turn","W"]] if name=="shapez-23" else [[11,4,"belt","S"]])
    wrong_color=([[2,1,"red","S"]] if name=="shapez-23" else [[16,7,"white","W"]])
    for why,edit in [("wrong_quadrant",rotate),("wrong_color",wrong_color)]:
        f=Factory()
        f.edit(json.loads((HERE/f"{name}-standard.json").read_text()))
        f.edit(edit)
        score,sample=f.cold_test()
        assert not score["passed"] and score["correct"]==[0]*3 and score["wrong"]==[10]*3
        assert sample and sample[1]!=expected[name]
        if why=="wrong_quadrant":
            (out/"trial.png").write_bytes(frame(f,report=score,sample=sample))
        negatives[why]=score
    blank=Factory()
    empty_score,empty_sample=blank.cold_test()
    assert not empty_score["passed"] and empty_sample is None
    (out/"initial.png").write_bytes(frame(blank))
    # Hash canonical UTF-8/LF text so Windows and Unix checkouts agree.
    hashes={p.name:hashlib.sha256(p.read_text("utf8").encode("utf8")).hexdigest() for p in files}
    data=dict(task=name,original=LEVEL["original_code"],local=LEVEL["target"],references=reference,
              negatives=negatives,sha256=hashes,rules_sha256=hashlib.sha256(rules_for(name).encode()).hexdigest())
    (out/"check.json").write_text(json.dumps(data,indent=2)+"\n","utf8")
    print(name,"standard / fast:",reference["standard"]["cost"],reference["fast"]["cost"],
          "all three windows and both negative cases verified")


if __name__=="__main__":
    if len(sys.argv)==1:
        for name in ADVANCED:
            subprocess.run([sys.executable,__file__,name],check=True)
    else:
        check(lesson_name(sys.argv[1]))
