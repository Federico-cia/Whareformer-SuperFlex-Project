"""Independent demo/production-worker GPU contract probe; no pipeline edits.

Demo main is taken from its hash-pinned source, with only input/checkpoint paths,
read-only capture hooks and termination before its viewer. Its numerical
statements are retained. Child processes isolate models, RNG and mutable state.
"""
import argparse
import ast
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import traceback
import numpy as np


class InputMismatchError(RuntimeError):
    pass


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False), encoding='utf-8')


def demo_program(source, checkpoint_folder, input_ply):
    """Keep original computation; return an auditable effective AST program."""
    tree = ast.parse(source)
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    prefix, patched, attached = [], [], 0
    overrides = {'checkpoints_folder': str(checkpoint_folder), 'checkpoint_file': 'ckpt.pt',
                 'path_to_point_cloud': str(input_ply)}
    for node in main.body:
        # Exclude only the interactive server and everything following it.
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'server' for t in node.targets):
            break
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in overrides:
                node.value = ast.Constant(overrides[name]); patched.append(name)
        prefix.append(node)
        if (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Attribute) and node.value.func.attr == 'eval'
            and isinstance(node.value.func.value, ast.Name) and node.value.func.value.id == 'model'):
            prefix.append(ast.parse('_capture(model)').body[0]); attached += 1
    assert set(patched) == set(overrides) and attached == 1
    assert any(isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'mesh' for t in n.targets) for n in prefix)
    prefix.append(ast.parse('return locals()').body[0])
    main.body = prefix
    # viser is only used by the excluded viewer, and need not be installed.
    imports = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))
               and not (isinstance(n, ast.Import) and any(a.name == 'viser' for a in n.names))]
    effective = ast.fix_missing_locations(ast.Module(body=imports + [main], type_ignores=[]))
    return effective, {'path_overrides': overrides, 'forward_capture_hooks': True,
                       'viewer_removed': True, 'viser_import_removed': True,
                       'normalization_forward_inverse_export_statements_changed': False}


def array_delta(a, b, atol=1e-6, rtol=1e-5):
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape:
        return {'compatible': False, 'shape_mismatch': [list(a.shape), list(b.shape)]}
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        return {'compatible': False, 'nonfinite': True}
    delta = np.abs(a.astype(np.float64) - b.astype(np.float64))
    allowed = atol + rtol * np.maximum(np.abs(a), np.abs(b))
    return {'compatible': bool(np.all(delta <= allowed)),
            'exact': bool(np.array_equal(a, b) and a.dtype == b.dtype),
            'max_abs': float(delta.max(initial=0)),
            'max_tolerance_ratio': float(np.max(delta / allowed, initial=0)),
            'dtype_a': str(a.dtype), 'dtype_b': str(b.dtype)}


def compare_npz(a, b, atol, rtol, ignore=()):
    with np.load(a, allow_pickle=False) as za, np.load(b, allow_pickle=False) as zb:
        ka, kb = set(za.files) - set(ignore), set(zb.files) - set(ignore)
        if ka != kb:
            return {'compatible': False, 'key_mismatch': [sorted(ka), sorted(kb)]}
        fields = {k: array_delta(za[k], zb[k], atol, rtol) for k in sorted(ka)}
    return {'compatible': all(v['compatible'] for v in fields.values()),
            'exact': all(v.get('exact', False) for v in fields.values()), 'fields': fields}


def mesh_delta(a, b, atol, rtol):
    import trimesh
    from scipy.spatial import cKDTree
    ma, mb = trimesh.load(a, process=False), trimesh.load(b, process=False)
    va, vb = np.asarray(ma.vertices), np.asarray(mb.vertices)
    if not len(va) or not len(vb) or not np.isfinite(va).all() or not np.isfinite(vb).all():
        return {'compatible': False, 'invalid_mesh': True}
    # Same resolution and exporter; allow harmless vertex ordering/merging changes.
    distance = max(float(cKDTree(va).query(vb)[0].max()), float(cKDTree(vb).query(va)[0].max()))
    radius = max(float(np.linalg.norm(va - va.mean(0), axis=1).max()),
                 float(np.linalg.norm(vb - vb.mean(0), axis=1).max()))
    tolerance = atol + rtol * radius
    return {'compatible': distance <= tolerance, 'max_nearest': distance,
            'tolerance': tolerance, 'vertices': [len(va), len(vb)],
            'faces': [len(ma.faces), len(mb.faces)],
            'exact': bool(np.array_equal(va, vb) and np.array_equal(ma.faces, mb.faces))}


def pair_delta(a, b, atol, rtol):
    with np.load(a/'forward_input.npz') as za, np.load(b/'forward_input.npz') as zb:
        input_exact = np.array_equal(za['x'], zb['x']) and za['x'].dtype == zb['x'].dtype
    raw = compare_npz(a/'raw_prediction.npz', b/'raw_prediction.npz', atol, rtol)
    saved = compare_npz(a/'prediction.npz', b/'prediction.npz', atol, rtol, ignore=('names',))
    with np.load(a/'prediction.npz') as za, np.load(b/'prediction.npz') as zb:
        mask_exact = np.array_equal(za['exist'] > .5, zb['exist'] > .5)
    mesh = mesh_delta(a/'reconstruction.ply', b/'reconstruction.ply', atol, rtol)
    return {'input_exact': bool(input_exact), 'active_mask_exact': bool(mask_exact),
            'raw': raw, 'saved': saved, 'mesh': mesh,
            'compatible': bool(input_exact and mask_exact and raw['compatible'] and saved['compatible'] and mesh['compatible']),
            'exact': bool(input_exact and mask_exact and raw.get('exact') and saved.get('exact') and mesh.get('exact'))}


def classify_pairs(within, cross):
    if not all(p['input_exact'] for p in within + cross): return 'INPUT_MISMATCH'
    if not all(p['compatible'] for p in within): return 'INCONCLUSIVE_REPEAT_VARIABILITY'
    if not all(p['compatible'] for p in cross): return 'DIFFERENT'
    return 'EXACT' if all(p['exact'] for p in within + cross) else 'NUMERICALLY_COMPATIBLE'


def resolve_runtime(path):
    path = Path(path).resolve()
    cfg = json.loads(path.read_text())
    runtime = dict(cfg.get('superflex', cfg))
    for name in ('checkpoint', 'config'):
        runtime[name] = str((path.parent / runtime[name]).resolve())
    return runtime


def child(args):
    import torch
    from omegaconf import OmegaConf
    from scene_superflex_worker import ProductionBackend, load_input, process
    from superflex.superflex import SuperFlex
    assert torch.cuda.is_available(), 'An assigned CUDA GPU is required'
    root = Path(args.manifest).resolve().parent
    manifest = json.loads(Path(args.manifest).read_text())
    case = next(c for c in manifest['cases'] if c['id'] == args.case)
    runtime = resolve_runtime(args.runtime)
    assert runtime['seed'] == manifest['trusted_runtime']['seed']
    import inspect
    import trimesh
    import scipy
    assert Path(inspect.getfile(SuperFlex)).resolve() == (root.parent/'authors/superflex/superflex.py').resolve(), 'Wrong author module imported'
    assert Path(inspect.getfile(ProductionBackend)).resolve() == Path(__file__).with_name('scene_superflex_worker.py').resolve(), 'Wrong worker module imported'
    for name in ('checkpoint', 'config'):
        assert sha(runtime[name]) == runtime[name + '_sha256'] == manifest['trusted_runtime'][name + '_sha256']
    path, ply = root / case['input'], root / case['ply']
    assert sha(path) == case['input_sha256'] and sha(ply) == case['ply_sha256']
    out = Path(args.output).resolve(); out.mkdir(parents=True, exist_ok=False)
    os.chdir(out)
    seed = runtime['seed']
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed_all(seed)
    # Record actual default runtime settings; do not force deterministic kernels
    # or change TF32 relative to the production environment.
    context = {'branch': args.branch, 'repeat': args.repeat, 'case': case['id'], 'seed': seed,
               'torch': str(torch.__version__), 'cuda': torch.version.cuda,
               'python': sys.version, 'numpy': np.__version__, 'trimesh': trimesh.__version__, 'scipy': scipy.__version__,
               'gpu': torch.cuda.get_device_name(0),
               'tf32_matmul': torch.backends.cuda.matmul.allow_tf32,
               'tf32_cudnn': torch.backends.cudnn.allow_tf32,
               'cudnn_benchmark': torch.backends.cudnn.benchmark,
               'deterministic_algorithms': torch.are_deterministic_algorithms_enabled(),
               'checkpoint_sha256': runtime['checkpoint_sha256'], 'config_sha256': runtime['config_sha256']}
    captured = {'pre': 0, 'post': 0}

    def capture(model):
        # Guard against the author's custom strict loader allowing missing heads.
        checkpoint = torch.load(runtime['checkpoint'], map_location='cpu', weights_only=False)
        assert set(model.state_dict()) == set(checkpoint['model_state_dict']), 'Actual checkpoint keys differ'
        del checkpoint
        def before(module, inputs):
            x = inputs[0].detach().cpu().numpy().copy()
            assert x.shape == (1,4096,3) and x.dtype == np.float32
            np.savez_compressed(out/'forward_input.npz', x=x)
            with np.load(path) as data:
                if not np.array_equal(x[0], data['normalized_points'].astype(np.float32)):
                    raise InputMismatchError('Actual model input differs from frozen contract')
            captured['pre'] += 1
        def after(module, inputs, output):
            fields = {k: v.detach().cpu().numpy().copy() for k,v in output.items() if isinstance(v,torch.Tensor)}
            assert fields and all(np.isfinite(v).all() for v in fields.values())
            np.savez_compressed(out/'raw_prediction.npz', **fields)
            captured['post'] += 1
        model.register_forward_pre_hook(before)
        model.register_forward_hook(after)

    if args.branch == 'demo':
        source_path = root.parent / 'authors/demo_viser.py'
        assert sha(source_path) == manifest['demo_sha256']
        # Preserve the demo's own path handling by supplying its expected pair
        # of filenames as links to the existing verified weights/configuration.
        pair = out/'checkpoint_pair'; pair.mkdir()
        for name, filename in [('checkpoint','ckpt.pt'),('config','config.yaml')]:
            (pair/filename).symlink_to(runtime[name])
        tree, edits = demo_program(source_path.read_text(), pair, ply)
        (out/'effective_demo.py').write_text(ast.unparse(tree) + '\n')
        namespace = {'_capture': capture, '__name__': 'original_demo_contract_probe'}
        exec(compile(tree, str(source_path), 'exec'), namespace)
        values = namespace['main']()
        assert values['mesh'] is not None
        assert values['normalize'] is True and values['z_up'] is False and values['resolution'] == 30
        values['mesh'].export(out/'reconstruction.ply')
        (out/'test.npz').rename(out/'prediction.npz')
        context['demo_edits'] = edits
    else:
        # Exercise the unchanged worker, including its FPS validator, process,
        # normalization inverse, mesh export and downstream feature extraction.
        backend = ProductionBackend(runtime)
        capture(backend.model)
        result = process(path, case['input_sha256'], out/'worker', backend=backend)
        assert result['status'] == 'ready', result
        import shutil
        for name in ('prediction.npz','reconstruction.ply'):
            shutil.copyfile(out/'worker'/name, out/name)
    assert captured == {'pre':1,'post':1}, captured
    context['actual_input_sha256'] = hashlib.sha256(np.load(out/'forward_input.npz')['x'].tobytes()).hexdigest()
    write_json(out/'metadata.json', context)


def run(args):
    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text())
    package = manifest_path.parent.parent
    # Verify code as shipped before importing anything on the GPU.
    for rel, expected in manifest['files'].items():
        assert sha(package/rel) == expected, f'Changed package member: {rel}'
    assert sha(__file__) == manifest['runner_sha256']
    out = Path(args.output).resolve(); out.mkdir(parents=True, exist_ok=False)
    result = {'schema':'superflex-demo-worker-equivalence-v1', 'state':'running',
              'manifest_sha256':sha(manifest_path), 'repeats':args.repeats,
              'atol':args.atol, 'rtol':args.rtol, 'cases':[],
              'scope':'fixed-input numerical equivalence; not reconstruction accuracy, canonicalization or tracking'}
    write_json(out/'status.json', result)
    start = time.monotonic()
    try:
        assert args.repeats >= 3, 'At least three repeats required by this probe'
        for case in manifest['cases']:
            folders = {'demo':[], 'worker':[]}
            for repeat in range(args.repeats):
                # Alternate which branch runs first to expose order effects.
                for branch in (('demo','worker') if repeat%2==0 else ('worker','demo')):
                    dest = out/case['id']/f'{branch}_{repeat}'
                    dest.parent.mkdir(exist_ok=True)
                    command = [sys.executable, str(Path(__file__).resolve()), '--branch', branch,
                        '--manifest', str(manifest_path), '--runtime', str(Path(args.runtime).resolve()),
                        '--output', str(dest), '--case', case['id'], '--repeat', str(repeat)]
                    with (dest.parent/f'{branch}_{repeat}.log').open('w') as log:
                        execution = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
                    if execution.returncode:
                        failure = dest/'failure.json'
                        if failure.exists() and json.loads(failure.read_text())['kind']=='INPUT_MISMATCH':
                            raise InputMismatchError(f'{case["id"]}/{branch}_{repeat}: input contract mismatch; see child log')
                        raise RuntimeError(f'{case["id"]}/{branch}_{repeat}: child failed with exit {execution.returncode}; see child log')
                    folders[branch].append(dest)
                    print(json.dumps({'case':case['id'],'branch':branch,'repeat':repeat,'state':'complete'}),flush=True)
            within = [pair_delta(a,b,args.atol,args.rtol) for paths in folders.values()
                      for a,b in itertools.combinations(paths,2)]
            cross = [pair_delta(a,b,args.atol,args.rtol) for a,b in itertools.product(folders['demo'],folders['worker'])]
            item = {'case':case['id'], 'verdict':classify_pairs(within,cross), 'within':within,'cross':cross}
            write_json(out/case['id']/'comparison.json',item)
            result['cases'].append({'id':case['id'],'verdict':item['verdict']})
            write_json(out/'status.json', result)
        verdicts = [c['verdict'] for c in result['cases']]
        result.update(state='completed', verdict=(
            'INPUT_MISMATCH' if 'INPUT_MISMATCH' in verdicts else
            'DIFFERENT' if 'DIFFERENT' in verdicts else
            'INCONCLUSIVE_REPEAT_VARIABILITY' if 'INCONCLUSIVE_REPEAT_VARIABILITY' in verdicts else
            'EXACT' if all(v=='EXACT' for v in verdicts) else 'NUMERICALLY_COMPATIBLE'))
    except InputMismatchError:
        result.update(state='failed', verdict='INPUT_MISMATCH', error=traceback.format_exc())
    except Exception:
        result.update(state='failed', verdict='EXECUTION_ERROR', error=traceback.format_exc())
    result['seconds'] = time.monotonic() - start
    write_json(out/'status.json',result); write_json(out/'summary.json',result)
    print(json.dumps(result,indent=2),flush=True)
    return 0 if result['verdict'] in ('EXACT','NUMERICALLY_COMPATIBLE') else 2


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest',required=True);p.add_argument('--runtime',required=True)
    p.add_argument('--output',required=True);p.add_argument('--branch',choices=('demo','worker'))
    p.add_argument('--case');p.add_argument('--repeat',type=int,default=0)
    p.add_argument('--repeats',type=int,default=3)
    p.add_argument('--atol',type=float,default=1e-6);p.add_argument('--rtol',type=float,default=1e-5)
    a=p.parse_args()
    if a.branch:
        try:
            child(a);return 0
        except Exception as error:
            destination=Path(a.output).resolve();destination.mkdir(parents=True,exist_ok=True)
            write_json(destination/'failure.json',{'kind':'INPUT_MISMATCH' if isinstance(error,InputMismatchError) else 'EXECUTION_ERROR',
                                                  'error':traceback.format_exc()})
            raise
    return run(a)


if __name__=='__main__': sys.exit(main())
