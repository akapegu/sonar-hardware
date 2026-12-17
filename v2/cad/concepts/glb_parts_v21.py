"""Web-viewer model for parts_v21: the six printed parts and the three boards as one Y-up GLB, also as base64 text.
Run after parts_v21.py. Output: viewer_v21/glasses_v21.glb and .txt"""
import os, pickle, base64
import numpy as np, trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
GL = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])   # CAD (X left, Y back, Z up) -> glTF (Y up)
NODES = {"front": ("frame__front", (42, 44, 48)), "cap_mic": ("cap__mic", (214, 110, 40)),
         "cap_speaker": ("cap__speaker", (47, 114, 217)), "temple_left": ("frame__temple_left", (42, 44, 48)),
         "housing_lid": ("frame__lid", (70, 74, 80)), "temple_right": ("frame__temple_right", (42, 44, 48)),
         "board_mic": ("board_mic", (40, 110, 60)), "board_speaker": ("board_speaker", (40, 110, 60)),
         "board_main": ("board_main", (29, 106, 51)),
         "plug_mic": ("plug_mic", (236, 230, 205)), "plug_speaker": ("plug_speaker", (236, 230, 205))}

M = pickle.load(open(os.path.join(HERE, "parts_v21", "meshes.pkl"), "rb"))
scene = trimesh.Scene()
for k, (node, rgb) in NODES.items():
    m = M[k].copy()
    m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
        baseColorFactor=list(rgb) + [255], roughnessFactor=0.55))
    scene.add_geometry(m, node_name=node, geom_name=node)
scene.apply_transform(GL)
od = os.path.join(HERE, "viewer_v21")
glb = scene.export(file_type="glb")
open(os.path.join(od, "glasses_v21.glb"), "wb").write(glb)
open(os.path.join(od, "glasses_v21.txt"), "w").write(base64.b64encode(glb).decode())
print("glb", len(glb) // 1024, "KB; txt", len(base64.b64encode(glb)) // 1024, "KB")
