# Skin tests on small GLB files built here, they run the skin passes of the userscript with Node, from the repo root: python -m pytest tests
import json, os, struct, subprocess
import numpy as np
import pytest
from conftest import HERE, validate


# GLB bytes of skinned triangles, one per entry of parts: (name, triangle size, joint scale)
def skinned_glb(parts):
    nodes, meshes, skins, accs, views, blobs = [], [], [], [], [], bytearray()

    def add(arr, target=None):
        while len(blobs) % 4:
            blobs.append(0)
        views.append({'buffer': 0, 'byteOffset': len(blobs), 'byteLength': arr.nbytes, **({'target': target} if target else {})})
        blobs.extend(arr.tobytes())
        return len(views) - 1

    scene = []
    for name, size, jscale in parts:
        pos = np.array([[0, 0, 0], [size, 0, 0], [0, size, 0]], dtype=np.float32)
        a = len(accs)
        accs.append({'bufferView': add(pos, 34962), 'componentType': 5126, 'count': 3, 'type': 'VEC3',
                     'min': pos.min(0).tolist(), 'max': pos.max(0).tolist()})
        accs.append({'bufferView': add(np.zeros((3, 4), dtype=np.uint8), 34962), 'componentType': 5121, 'count': 3, 'type': 'VEC4'})
        accs.append({'bufferView': add(np.tile(np.array([1, 0, 0, 0], dtype=np.float32), (3, 1)), 34962), 'componentType': 5126, 'count': 3, 'type': 'VEC4'})
        accs.append({'bufferView': add(np.eye(4, dtype=np.float32).reshape(1, 16)), 'componentType': 5126, 'count': 1, 'type': 'MAT4'})
        accs.append({'bufferView': add(np.array([0, 1, 2], dtype=np.uint16), 34963), 'componentType': 5123, 'count': 3, 'type': 'SCALAR'})
        meshes.append({'name': name, 'primitives': [{'attributes': {'POSITION': a, 'JOINTS_0': a + 1, 'WEIGHTS_0': a + 2}, 'indices': a + 4}]})
        mesh_node, skel, joint = len(nodes), len(nodes) + 1, len(nodes) + 2
        nodes.append({'name': name, 'mesh': len(meshes) - 1, 'skin': len(skins)})
        nodes.append({'name': name + ' skeleton', 'children': [joint]})
        nodes.append({'name': name + ' bone', 'scale': [jscale] * 3})
        skins.append({'inverseBindMatrices': a + 3, 'joints': [joint], 'skeleton': skel})
        scene += [mesh_node, skel]
    nodes.append({'name': 'scene_root', 'children': scene})
    gltf = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [len(nodes) - 1]}], 'nodes': nodes, 'meshes': meshes, 'skins': skins,
            'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(blobs)}]}
    js = json.dumps(gltf).encode()
    js += b' ' * (-len(js) % 4)
    blobs.extend(b'\0' * (-len(blobs) % 4))
    return (struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blobs)) + struct.pack('<II', len(js), 0x4E4F534A) + js
            + struct.pack('<II', len(blobs), 0x004E4942) + bytes(blobs))


# Runs the skin passes on a GLB and returns the summary
def tidy(tmp_path, parts):
    src, dst = tmp_path / 'in.glb', tmp_path / 'out.glb'
    src.write_bytes(skinned_glb(parts))
    out = subprocess.check_output(['node', os.path.join(HERE, 'tidy_runner.js'), str(src), str(dst)], text=True)
    res = json.loads(out)
    res['glb'] = dst.read_bytes()
    return res


# (parts, kept): a part drawn 1000 times smaller than the others is a hidden outfit, a small part drawn at the normal scale is not
@pytest.mark.parametrize('parts, kept', [
    ([('body', 1.0, 1.0), ('spare outfit', 1.0, 0.001)], ['body']),
    ([('body', 1.0, 1.0), ('eye', 0.02, 1.0)], ['body', 'eye']),
    ([('outfit a', 1.0, 0.001), ('outfit b', 1.0, 0.001)], ['outfit a', 'outfit b']),
    ([('body', 1.0, 1.0), ('outfit a', 1.0, 0.001), ('outfit b', 1.0, 0.002)], ['body']),
], ids=['hidden-outfit', 'small-part-kept', 'all-hidden-kept', 'two-hidden'])
def test_hidden_skins(tmp_path, parts, kept):
    res = tidy(tmp_path, parts)
    assert res['kept'] == kept, res
    assert res['after']['skins'] == len(kept) and res['after']['meshes'] == len(kept)
    assert validate(res['glb'])['errors'] == 0
