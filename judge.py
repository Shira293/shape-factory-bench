"""Replay a blueprint or saved JSONL command trail, then score from a cold start."""
import argparse,json
from pathlib import Path
from engine import Factory

def replay(records):
    game=Factory()
    for rec in records:
        req=rec['request']
        if rec['result']!='OK':continue
        if req['op']=='edit':game.edit(req['edits'])
        elif req['op']=='step':game.advance(req['ticks'])
        elif req['op']=='reset':game=Factory()
        elif req['op']=='submit':break
    return game

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('file',type=Path);a=p.parse_args()
    content=a.file.read_text('utf-8-sig')
    if a.file.suffix=='.jsonl':game=replay([json.loads(s) for s in content.splitlines() if s])
    else:game=Factory();game.edit(json.loads(content))
    print(json.dumps(game.score(),indent=2))
