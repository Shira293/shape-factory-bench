"""Private host endpoint used by the Pi extension; stdout contains only PNG and generic notice."""
import json,sys,base64
from pathlib import Path
from judge import replay
from session import Session
from engine import ROOT

def main():
    folder=Path(sys.argv[1]);log=folder/'actions.jsonl'
    records=[json.loads(s) for s in log.read_text('utf8').splitlines()] if log.exists() else []
    s=Session();s.game=replay(records)
    s.closed=any(r['request'].get('op')=='submit' and r['result']=='OK' for r in records)
    req=json.load(sys.stdin);response=s.act(req)
    name=f'frame-{len(records):03}.png'
    (folder/name).write_bytes(base64.b64decode(response['image']))
    with log.open('a',encoding='utf8') as stream:
        print(json.dumps({**s.actions[-1],'frame':name}),file=stream)
    print(json.dumps(response))
if __name__=='__main__':main()
