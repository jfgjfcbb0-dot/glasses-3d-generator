# -*- coding: utf-8 -*-
import numpy as np, trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly

scene = trimesh.load("glasses.glb")
meshes = list(scene.geometry.values())

# 视图投影: 名称, 投影轴(保留两个轴), 深度轴
views = {
    "正面 Front":  (0, 2, 1),
    "侧面 Side":   (1, 2, 0),
    "俯视 Top":    (0, 1, 2),
}

fig, axes = plt.subplots(1, 3, figsize=(15, 5.2))
for ax, (title, (ax0, ax1, dep)) in zip(axes, views.items()):
    for mesh in meshes:
        v = mesh.vertices
        vc = mesh.visual.face_colors[:, :3]/255.0
        for f, col in zip(mesh.faces, vc):
            tri = v[f][:, [ax0, ax1]]
            ax.add_patch(MPoly(tri, closed=True, facecolor=col.tolist(),
                               edgecolor="none"))
    ax.set_title(title, fontsize=13)
    ax.set_aspect("equal"); ax.axis("off")
    ax.autoscale_view()
fig.tight_layout()
fig.savefig("preview.png", dpi=130, bbox_inches="tight", facecolor="white")
print("preview saved")
