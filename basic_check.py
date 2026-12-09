"""Host-side acceptance check over every legal one-machine blueprint."""
import base64
import json
import sys
from pathlib import Path
from engine import DIR, Factory, LESSON, LEVEL, ROOT, SPECS
from render import frame
from session import Session


EXPECTED = {
    "B01": [3, 3, "belt", "E"],
    "B02": [7, 5, "cut", "N"],
    "B03": [5, 4, "turn", "S"],
    "B04": [8, 2, "blue", "W"],
    "B05": [5, 5, "fuse", "E"],
    "B06": [7, 2, "stack", "W"],
}


def main():
    empty = Factory()
    assert not empty.score()["passed"]
    correct = EXPECTED[LESSON]
    solved = []
    total = 1  # Include the empty blueprint.
    for x in range(LEVEL["width"]):
        for y in range(LEVEL["height"]):
            if (x, y) in empty.fixed:
                continue
            for kind, (price, _) in SPECS.items():
                if price > LEVEL["budget"]:
                    continue
                for direction in DIR:
                    row = [x, y, kind, direction]
                    f = Factory()
                    f.edit([row])
                    total += 1
                    result = f.score()
                    if result["passed"]:
                        solved.append(row)
    assert solved == [correct], (LESSON, solved)
    ref = Factory()
    ref.edit([correct])
    score = ref.score()
    expected_count = 3 if LESSON == "B04" else 18
    assert score["correct"] == [expected_count] * 2
    assert score["wrong"] == [0, 0]
    ref.advance(44)
    assert all(part == LEVEL["target"] for _, part in ref.deliveries)
    folder = ROOT / "basics" / "validation" / LESSON
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "initial.png").write_bytes(frame(empty))
    (folder / "reference.png").write_bytes(frame(ref, report=score))
    result = {"lesson": LESSON, "legal_blueprints": total, "passing_blueprints": solved,
              "target": LEVEL["target"], "score": score}
    (folder / "check.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(LESSON, total, solved, score["correct"])


def audit(folder):
    def rows(name):
        return [json.loads(line) for line in (folder / name).read_text("utf8").splitlines()]

    session = Session()
    tests = []
    builds = []
    records = rows("actions.jsonl")
    for row in records:
        req = row["request"]
        reply = session.act(req)
        assert reply["message"] == row["result"]
        assert base64.b64decode(reply["image"]) == (folder / row["frame"]).read_bytes()
        if req["op"] == "edit":
            builds.append({"frame": row["frame"], "request": req, "status": row["result"],
                           "blueprint": session.game.blueprint()})
        if req["op"] == "test" and row["result"] == "OK":
            score = session.game.score()
            tests.append({"frame":row["frame"], "correct":score["correct"], "wrong":score["wrong"]})
    result = json.loads((folder / "result.json").read_text("utf8"))
    assert result["lesson"] == LESSON and result["submitted"] == session.closed
    assert result["score"] == (session.game.score() if session.closed else None)
    requests = rows("requests.jsonl")
    assert all(r["tools"] == ["factory"] and r["images"] == r["inline"] for r in requests)
    assert any(r["inline"] for r in requests)
    first = next((b["blueprint"][0] for b in builds if b["status"] == "OK" and b["blueprint"]), None)
    expected = EXPECTED[LESSON]
    summary = dict(lesson=LESSON, first_placement=first,
                   first_cell=bool(first and first[:2]==expected[:2]),
                   first_device=bool(first and first[2]==expected[2]),
                   first_direction=bool(first and first[3]==expected[3]),
                   edits=builds, tests=tests, verified_frames=len(records),
                   final_blueprint=session.game.blueprint(), score=result["score"])
    (folder / "audit.json").write_text(json.dumps(summary, indent=2), "utf8")
    print(LESSON, first, len(builds), tests, summary["final_blueprint"])


if __name__ == "__main__":
    if len(sys.argv) == 2:
        audit(Path(sys.argv[1]))
    else:
        main()
