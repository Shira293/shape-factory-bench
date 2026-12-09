"""Names and public rules shared by the simulator and evaluation entry points."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ORIGINAL = "split-crown-01"
BASICS = json.loads((ROOT/"basic_levels.json").read_text())
ADVANCED = json.loads((ROOT/"advanced/levels.json").read_text())
TASKS = [*BASICS, ORIGINAL, *ADVANCED]


def load_level(name):
    if not name or name == ORIGINAL:
        return json.loads((ROOT/"level.json").read_text())
    if name in ADVANCED:
        level = dict(ADVANCED[name])
        # shapez uses NE, SE, SW, NW. Factory uses NW, NE, SE, SW.
        level["target"] = ":".join(layer[-2:] + layer[:-2] for layer in level["original_code"].split(":"))
        return level
    return dict(width=13, height=8, rocks=[], budget=6, max_devices=1,
                warmup=8, window=18, windows=2, minimum=3, **BASICS[name])


def rules_for(name, layer_view=True):
    if name in ADVANCED:
        rules = (ROOT/"advanced/rules.md").read_text("utf8").replace("{budget}", str(ADVANCED[name]["budget"]))
        if layer_view:
            rules += "\n" + (ROOT/"advanced/feedback.md").read_text("utf8")
        return rules
    return (ROOT/("basics/rules.md" if name in BASICS else "agent_rules.md")).read_text("utf8")
