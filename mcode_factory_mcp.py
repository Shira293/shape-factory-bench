"""Expose the factory as one stdio MCP tool, with image-only map observations."""
import base64
import json
import os
from pathlib import Path
import sys
from task_catalog import REPAIRS, lesson_name

SCHEMA = {"type":"object","properties":{
    "op":{"type":"string","enum":["observe","inspect","test","edit","reset","step","submit"]},
    "edits":{"type":"array","description":"Rows [integer x, integer y, kind, N/E/S/W] or [integer x, integer y, remove].",
             "items":{"type":"array","items":{"anyOf":[{"type":"integer"},{"type":"string"}]}}},
    "ticks":{"type":"integer"},"x":{"type":"integer"},"y":{"type":"integer"}},
    "required":["op"],"additionalProperties":False}


def schema_for(lesson):
    if lesson_name(lesson) not in REPAIRS:
        return SCHEMA
    fields = dict(SCHEMA["properties"], diagnosis={"type":"string","description":"Written fault diagnosis and verification evidence for submit."})
    return dict(SCHEMA, properties=fields)


def main(folder, lesson):
    lesson = lesson_name(lesson)
    folder.mkdir(parents=True, exist_ok=True)
    os.environ["FACTORY_LESSON"] = "" if lesson == "split-crown-01" else lesson
    from session import Session
    from judge import replay
    game = Session()
    log = folder/"actions.jsonl"
    if log.exists():
        records = [json.loads(s) for s in log.read_text("utf8").splitlines()]
        game.game = replay(records)
        game.closed = any(r["request"].get("op")=="submit" and r["result"]=="OK" for r in records)
        game.actions = records
    for line in sys.stdin:
        msg = json.loads(line)
        if "id" not in msg:
            continue
        method = msg.get("method")
        response = {"jsonrpc":"2.0","id":msg["id"]}
        if method == "initialize":
            result = {"protocolVersion":msg["params"]["protocolVersion"], "capabilities":{"tools":{}},
                      "serverInfo":{"name":"shape-factory","version":"1.0"}}
        elif method == "tools/list":
            result = {"tools":[{"name":"factory","description":"Operate the factory. Read the returned PNG. Start with observe and finish with submit.","inputSchema":schema_for(lesson)}]}
        elif method == "tools/call" and msg["params"].get("name") == "factory":
            args = msg["params"].get("arguments", {})
            reply = game.act(args)
            frame = f"frame-{len(game.actions)-1:03}.png"
            (folder/frame).write_bytes(base64.b64decode(reply["image"]))
            with log.open("a", encoding="utf8") as stream:
                print(json.dumps(dict(**game.actions[-1],frame=frame)),file=stream)
            result = {"content":[{"type":"text","text":reply["message"]},
                                  {"type":"image","mimeType":"image/png","data":reply["image"]}]}
        elif method == "ping":
            result = {}
        else:
            response["error"] = {"code":-32601,"message":"Method not found"}
        if "error" not in response:
            response["result"] = result
        print(json.dumps(response),flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
