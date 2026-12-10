import base64,json,unittest
from engine import ROOT,Factory,process
from session import Session
from task_catalog import TASKS, TASK_NAMES, load_level, rules_for, task_id
from judge import replay

class FactoryTests(unittest.TestCase):
    def test_numbered_catalog(self):
        self.assertCountEqual(TASK_NAMES.values(), TASKS)
        for identifier, name in TASK_NAMES.items():
            with self.subTest(identifier=identifier):
                self.assertRegex(identifier, r'^SF-[0-9]{3}$')
                self.assertEqual(identifier, task_id(name))
                self.assertEqual(load_level(identifier), load_level(name))
                self.assertEqual(rules_for(identifier), rules_for(name))

    def ref(self,name):
        f=Factory();f.edit(json.loads((ROOT/'references'/name).read_text()));return f

    def test_geometry(self):
        half=process('cut',['CuCuCuCu'])
        self.assertEqual(half,'Cu----Cu')
        right=process('turn',[process('turn',[half])])
        red=process('red',[right])
        base=process('fuse',[red,'Ru----Ru'])
        self.assertEqual(base,'RuCrCrRu')
        self.assertIsNone(process('fuse',[right,right]))
        self.assertEqual(process('stack',[base,'--Sb----']), 'RuCrCrRu:--Sb----')
        self.assertIsNone(process('stack',['CuCuCuCu:'*3+'CuCuCuCu','RuRuRuRu']))

    def test_reference_and_cold_replay(self):
        for name,cost,n in [('standard.json',46,10),('fast.json',58,30)]:
            f=self.ref(name);before=f.score()
            self.assertEqual((before['passed'],before['cost'],before['correct'],before['wrong']),(True,cost,[n]*3,[0]*3))
            f.advance(100);self.assertEqual(before,f.score())
            f.edit([[7,4,'remove']]);self.assertEqual(f.tick,0)
            self.assertFalse(f.score()['passed'])

    def test_geometry_changes_evaluated_by_engine(self):
        f=self.ref('fast.json')
        f.edit([[8,2,'belt','S']]);r=f.score()
        self.assertEqual(r['correct'],[0]*3);self.assertTrue(all(v>0 for v in r['wrong']))
        f=self.ref('fast.json');f.edit([[8,4,'stack','S']])
        self.assertFalse(f.score()['passed'])

    def test_commands_atomic_and_capped(self):
        f=self.ref('fast.json');previous=f.blueprint()
        for edits in [[[4,7,'red_fast','E']],[[0,1,'belt','E'],[0,4,'remove']],[[1,1,'belt','X']]]:
            with self.assertRaises(ValueError):f.edit(edits)
            self.assertEqual(previous,f.blueprint())

    def test_observations_and_trace(self):
        s=Session()
        for action in [{'op':'observe'},{'op':'edit','edits':self.ref('standard.json').blueprint()},
                       {'op':'step','ticks':90},{'op':'inspect','x':6,'y':4},{'op':'test'},{'op':'submit'}]:
            response=s.act(action)
            self.assertEqual(set(response),{'message','mime','image'})
            self.assertEqual(response['message'],'OK')
            self.assertTrue(base64.b64decode(response['image']).startswith(b'\x89PNG'))
        self.assertEqual(s.game.tick,90)
        self.assertNotEqual(s.act({'op':'reset'})['message'],'OK')
        recovered=replay(s.actions)
        self.assertEqual(recovered.score(),s.game.score())
        self.assertEqual(recovered.deliveries,s.game.deliveries)

if __name__=='__main__':unittest.main()
