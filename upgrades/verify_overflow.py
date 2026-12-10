"""Enumerate the stock-merger retrofit and replay its public submission."""
import base64
from itertools import combinations
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
os.environ["FACTORY_LESSON"] = "SF-013"
from engine import Factory, LEVEL
from session import Session
from judge import replay


def measured(plan):
    f = Factory()
    for letter in plan:
        f.authorized_upgrade(*LEVEL["upgrade_sites"][ord(letter)-ord("A")])
    s = f.score()
    # Re-count live deliveries from the public starting tick, including every wrong item.
    f.advance(240)
    for good, wrong in zip(s["correct"], s["wrong"]):
        begin = len(f.deliveries)
        f.advance(60)
        delivered = [part for _,part in f.deliveries[begin:]]
        assert len(delivered)==good+wrong and delivered.count(LEVEL["target"])==good
    return dict(good=s["correct"], wrong=s["wrong"], cost=s["cost"], layout_passed=s["passed"])


def main():
    letters = "ABCDEF"
    plans = [""]+list(letters)+["".join(c) for c in combinations(letters,2)]
    results = {p:measured(p) for p in plans}
    pairs = {p:s for p,s in results.items() if len(p)==2}
    clean = {p:min(s["good"]) for p,s in pairs.items() if not any(s["wrong"])}
    winners = [p for p,n in clean.items() if n==max(clean.values())]
    assert winners==["BE"] and clean["BE"]==40
    assert [p for p,s in pairs.items() if s["layout_passed"]]==winners
    assert all(s["cost"]==226 for s in pairs.values())
    assert sum(results["BC"]["good"])+sum(results["BC"]["wrong"])>sum(results["BE"]["good"])
    for p,s in pairs.items():
        predictions=[]
        for k in [*p,p]:
            predictions.extend([sum(results[k]["good"]),sum(results[k]["wrong"])])
        run=Session()
        req=dict(op="submit",plan=p,forecast=predictions,diagnosis="reference")
        assert run.act(req)["message"]=="OK" and run.closed
        assert run.submission_score["expected"]==predictions and run.submission_score["passed"]==(p in winners)
        assert replay(run.actions).score()==run.game.score()
    run=Session()
    initial=run.act(dict(op="observe"))
    (HERE/"SF-013.png").write_bytes(base64.b64decode(initial["image"]))
    for req in (dict(op="edit",edits=[[19,1,"red_fast","E"]]),
                dict(op="submit",plan="EE",forecast=[0]*6,diagnosis="check"),
                dict(op="submit",plan="BE",forecast=[0]*5,diagnosis="check")):
        assert run.act(req)["message"]!="OK" and not run.closed and not run.game.changed_cells()
    run.act(dict(op="submit",plan="EB",forecast=[0]*6,diagnosis="check"))
    assert run.submission_score["upgrade_passed"] and not run.submission_score["passed"]
    assert Session.restore(run.actions).submission_score==run.submission_score
    assert run.act(dict(op="reset"))["message"]!="OK"
    results["baseline"]=results.pop("")
    (HERE/"overflow-validation.json").write_text(json.dumps(results,indent=2)+"\n","utf8")
    print(f"{len(pairs)} pairs, unique winner {winners[0]}, zero-defect pairs {clean}")


if __name__=="__main__":
    main()
