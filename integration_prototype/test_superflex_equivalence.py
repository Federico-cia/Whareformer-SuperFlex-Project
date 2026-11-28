"""CPU tests of the diagnostic's failure detection, not model-quality tests."""
import ast
import copy
import os
from pathlib import Path
import tempfile
import unittest
import numpy as np
from superflex_equivalence import array_delta, classify_pairs, compare_npz, demo_program, pair_delta


class ContractTests(unittest.TestCase):
    def test_array_change_and_nonfinite_are_detected(self):
        a=np.array([0.,1.],dtype=np.float32)
        self.assertTrue(array_delta(a,a)['exact'])
        self.assertFalse(array_delta(a,a+.01)['compatible'])
        self.assertFalse(array_delta(a,np.array([0.,np.nan]))['compatible'])
        self.assertFalse(array_delta(a,a[:1])['compatible'])

    def test_no_false_equivalence_when_noise_or_input_differs(self):
        good={'input_exact':True,'compatible':True,'exact':True}
        self.assertEqual(classify_pairs([good],[good]),'EXACT')
        self.assertEqual(classify_pairs([good],[dict(good,exact=False)]),'NUMERICALLY_COMPATIBLE')
        self.assertEqual(classify_pairs([good],[dict(good,compatible=False)]),'DIFFERENT')
        self.assertEqual(classify_pairs([dict(good,compatible=False)],[good]),'INCONCLUSIVE_REPEAT_VARIABILITY')
        self.assertEqual(classify_pairs([good],[dict(good,input_exact=False)]),'INPUT_MISMATCH')

    def test_npz_missing_field_and_inactive_parameter_change(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d)/'a.npz',Path(d)/'b.npz'
            np.savez(a,parameters=np.array([0.,0.]))
            np.savez(b,parameters=np.array([0.,1.]))
            self.assertFalse(compare_npz(a,b,1e-6,1e-5)['compatible'])
            np.savez(b,wrong_name=np.array([0.,0.]))
            self.assertIn('key_mismatch',compare_npz(a,b,1e-6,1e-5))

    def test_actual_demo_computation_is_preserved(self):
        demo = Path(os.environ.get('SUPERFLEX_SRC', Path(__file__).resolve().parents[1]/'SuperFlex-repo')) / 'demo_viser.py'
        if not demo.is_file():
            self.skipTest('Sorgente esterno SuperFlex assente; impostare SUPERFLEX_SRC per il controllo della demo')
        source=demo.read_text()
        original=ast.parse(source)
        main=next(n for n in original.body if isinstance(n,ast.FunctionDef) and n.name=='main')
        expected=[]
        names={'checkpoints_folder','checkpoint_file','path_to_point_cloud'}
        for n in main.body:
            if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='server' for t in n.targets):break
            if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in names:continue
            expected.append(ast.dump(n,include_attributes=False))
        tree,edits=demo_program(source,'/verified/weights','/frozen/input.ply')
        fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef))
        actual=[]
        for n in fn.body:
            if isinstance(n,ast.Return):continue
            if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in names:continue
            if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='_capture':continue
            actual.append(ast.dump(n,include_attributes=False))
        self.assertEqual(actual,expected)
        self.assertFalse(edits['normalization_forward_inverse_export_statements_changed'])
        compile(tree,'effective_demo','exec')


class MeshContractTests(unittest.TestCase):
    def setUp(self):
        try:
            import trimesh
            import scipy.spatial
        except ImportError:
            self.skipTest('Mesh contract tests require trimesh and scipy')

    def make_branch(self, folder, reverse=False, input_offset=0.):
        import trimesh
        folder.mkdir()
        np.savez(folder/'forward_input.npz',x=np.array([[[input_offset,0.,0.]]],dtype=np.float32))
        np.savez(folder/'raw_prediction.npz',scale=np.ones((1,1,3)))
        np.savez(folder/'prediction.npz',exist=np.ones((1,1)),scale=np.ones((1,1,3)),names=np.array(['ignored label']))
        vertices=np.array([[0.,0.,0.],[1.,0.,0.],[0.,1.,0.]])
        faces=np.array([[0,1,2]])
        if reverse:
            vertices=vertices[::-1];faces=np.array([[2,1,0]])
        trimesh.Trimesh(vertices=vertices,faces=faces,process=False).export(folder/'reconstruction.ply')

    def test_vertex_reordering_is_not_a_geometric_difference(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d)/'a',Path(d)/'b'
            self.make_branch(a);self.make_branch(b,reverse=True)
            result=pair_delta(a,b,1e-6,1e-5)
            self.assertTrue(result['compatible'])
            self.assertFalse(result['mesh']['exact'])
            self.assertEqual(result['mesh']['max_nearest'],0.)

    def test_changed_input_cannot_pass_even_with_identical_output(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d)/'a',Path(d)/'b'
            self.make_branch(a);self.make_branch(b,input_offset=.01)
            result=pair_delta(a,b,1e-6,1e-5)
            self.assertFalse(result['input_exact'])
            self.assertFalse(result['compatible'])
            self.assertEqual(classify_pairs([], [result]),'INPUT_MISMATCH')


if __name__=='__main__':unittest.main()
