"""Replay a blueprint or saved JSONL command trail, then score from a cold start."""
import argparse,json,os
from pathlib import Path
from task_catalog import TASKS, ORIGINAL, lesson_name, task_id

def replay(records):
    from engine import Factory, LEVEL
    game=Factory.start_session()
    limit = records[0].get('action_limit') if records else None
    for rec in records[:limit]:
        req=rec['request']
        if rec['result']!='OK':continue
        if req['op']=='edit':game.edit(req['edits'])
        elif req['op']=='step':game.advance(req['ticks'])
        elif req['op']=='reset':game=Factory.start_session()
        elif req['op']=='submit':
            if 'upgrade_sites' in LEVEL:
                game.apply_submission_upgrade(req)
            break
    return game

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('file',type=Path)
    p.add_argument('--level',type=lesson_name,choices=TASKS,metavar='ID_OR_NAME',default=os.environ.get('FACTORY_LESSON') or ORIGINAL)
    a=p.parse_args()
    os.environ['FACTORY_LESSON']='' if a.level==ORIGINAL else a.level
    from engine import Factory, LEVEL
    content=a.file.read_text('utf-8-sig')
    if a.file.suffix=='.jsonl':
        records=[json.loads(s) for s in content.splitlines() if s]
        game=replay(records)
        score=game.score()
        limit = records[0].get('action_limit') if records else None
        if limit is not None:
            submitted = any(r['result']=='OK' and r['request'].get('op')=='submit' for r in records[:limit])
            score.update(layout_passed=score['passed'], passed=score['passed'] and submitted,
                         submitted=submitted, action_limit=limit, actions=min(len(records),limit))
            if submitted and 'upgrade_sites' in LEVEL:
                req=next(r['request'] for r in records[:limit] if r['result']=='OK' and r['request']['op']=='submit')
                score.update(game.upgrade_assessment(req['forecast']))
    else:
        game=Factory.from_blueprint(json.loads(content))
        score=game.score()
    print(json.dumps(dict(task_id=task_id(a.level), **score),indent=2))
