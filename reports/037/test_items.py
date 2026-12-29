"""Guard against accidental pooling, timing unchecked runs or losing the scope witness."""
from pathlib import Path
import gzip,json,tempfile,unittest
from item_models import load,titles
from crossover import cross
p=Path(__file__).with_name('shared-items.json.gz')
class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases=load(p)
    def test_complete(self):
        for n in (400,1600):
            self.assertEqual(set(t for size,t in self.cases if size==n),set(titles))
    def test_counts(self):
        for t,(b,s) in dict(digit=(1,1),type=(3,1599),end=(1,1601),fan=(52,1599),bodies=(2,215),rename=(2,1599),missing=(2,199)).items():
            for policy in ('Ordinary','Adapton'):
                a=self.cases[1600,t][policy]['audit']
                self.assertEqual((a['bodies'],a['summed']),(b,s))
    def test_coordinates(self):
        rows=self.cases[1600,'type']
        self.assertEqual(cross((rows['Adapton']['B'],rows['Adapton']['A']),(rows['Ordinary']['B'],rows['Ordinary']['A'])),3)
        for name,b,a in [('Fresh',178.95,178.4),('Ordinary',180.2,17.45),('Adapton',192.75,13.1)]:
            self.assertAlmostEqual(rows[name]['B'],b,places=4)
            self.assertAlmostEqual(rows[name]['A'],a,places=4)
            self.assertEqual(self.cases[1600,'digit'][name]['B'],rows[name]['B'])
    def test_stress(self):
        self.assertEqual([t for n,t in self.cases if n==6400],['bodies'])
        row=self.cases[6400,'bodies']
        for m in ('Ordinary','Adapton'):
            a=row[m]['audit']
            self.assertEqual((a['bodies'],a['summed'],a['contexts']['stale']),(2,861,13648))
        self.assertEqual(cross(*[(row[m]['B'],row[m]['A']) for m in ('Adapton','Ordinary')]),34)
    def test_stored_contexts(self):
        for name in ['Ordinary','Adapton']:
            c=self.cases[1600,'type'][name]['audit']['contexts']
            self.assertEqual((c['input'],c['stale'],c['expressions']),(0,4793,4801))
    def test_reject_changes(self):
        with tempfile.TemporaryDirectory() as d:
            file=Path(d)/'bad.gz'
            for field in ['diag','elab','input','site','body','order','mutation']:
                obj=json.loads(gzip.decompress(p.read_bytes()))
                runs=obj['1600-two']['replay']
                a=runs[2]['actions'][2]
                if field in ['diag','elab']:a['check'][field]['ok']=False
                if field=='input':a['contexts']['input']=1
                if field=='site':a['contexts']['sites'][0]=47
                if field=='body':runs[3]['actions'][1]['bodies']=0
                if field=='order':runs[3:6]=runs[6:9]
                if field=='mutation':obj['mutation']['replay'][4]['actions'][2]['check']['diag']['ok']=True
                file.write_bytes(gzip.compress(json.dumps(obj).encode(),compresslevel=1))
                with self.assertRaises(AssertionError,msg=field):load(file)

class BindingPilot(unittest.TestCase):
    def test_projected_leads(self):
        from pilot.refresh97.results import summarize
        root = p.parent / 'pilot/recorded97'
        for size, expected in [(5, [16, 39]), (50, [3, 5]), (200, [2, 4])]:
            _, ordinary, _, reads, _, binding = summarize(size, root)
            self.assertEqual([cross((binding[0], binding[i]), (ordinary[0], ordinary[i]))
                              for i in [1, 2]], expected)

    def test_inner_demand(self):
        from pilot.refresh97.components import rows
        from pilot.refresh97.results import summarize
        root = p.parent / 'pilot/recorded97'
        size, points, (plain, cached) = list(rows(root))[-1]
        self.assertEqual(size, 6400)
        self.assertEqual([round(x,4) for x in points], [0.4045,2.53,7.975])
        self.assertEqual([round(x,2) for x in plain+cached],[380.25,472.75,16.25,19.25])
        _, ds, _, reads, _, binding = summarize(200,root)
        self.assertEqual([ds[3],reads[3],binding[3]],[171.85,162.50,159.45])
        self.assertEqual(cross((reads[0],reads[2]),(ds[0],ds[2])),3)

    def test_binding_audit(self):
        from pilot.fine97.results import read
        rows = read(200, 1, p.parent / 'pilot/recorded97')
        previous, binding = [r['actions'] for r in rows[-2:]]
        self.assertTrue(all(a['innerExpressions'] == 404 for a in binding))
        self.assertEqual(previous[2]['work']['inner']['checked'], 200)
        digit, change = [a['work']['inner'] for a in binding[1:3]]
        self.assertEqual((digit['copied'], digit['entries']), (622, 104))
        self.assertEqual((change['finished'], change['rebased']), (400, 196))

if __name__=='__main__':unittest.main()
