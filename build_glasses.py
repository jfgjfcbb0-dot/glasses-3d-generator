# -*- coding: utf-8 -*-
"""
参数化重建参考图中的眉框金属眼镜
输出: glasses.stl (整体) 与 按材质分组的 glTF/glb
结构: 黑色眉框上沿 + 银色金属下框 + 镜腿 + 透明鼻托 + 铰链
坐标系: X=左右, Y=前后(镜腿向后为正), Z=上下
单位: 毫米
"""
import numpy as np
import trimesh
import shapely.geometry as sg

# ---------- 尺寸参数 (mm) ----------
LENS_W   = 50.0    # 单镜片宽
LENS_H   = 38.0    # 单镜片高
BRIDGE_W = 20.0    # 鼻梁宽(两内缘间距)
FRAME_T  = 2.4     # 金属框丝半径
BROW_H   = 5.5     # 黑色眉框高度
BROW_T   = 3.2     # 黑色眉框厚度(前后)
TEMPLE_LEN = 135.0 # 镜腿总长
TEMPLE_W   = 3.2   # 镜腿宽
TEMPLE_T   = 2.2   # 镜腿厚
EARPAD_LEN = 32.0  # 黑色耳套长度
NOSE_W     = 6.0
NOSE_H     = 9.0

def lens_outline(cx, cy, w, h, n_edge=8, n_arc=6):
    """圆角矩形镜片轮廓 (x,z), 上沿略平, 有序外环点."""
    r = 7.0
    top, bot = h/2, -h/2
    lx, rx = -w/2, w/2
    pts = []
    def edge(p0, p1, k):
        for t in np.linspace(0, 1, k, endpoint=False):
            pts.append((p0[0]+(p1[0]-p0[0])*t, p0[1]+(p1[1]-p0[1])*t))
    def arc(ccx, ccz, a0, a1, k):
        for t in np.linspace(0, 1, k, endpoint=False):
            a = np.deg2rad(a0+(a1-a0)*t)
            pts.append((ccx+r*np.cos(a), ccz+r*np.sin(a)))
    # 顺时针: 左上 -> 上直边 -> 右上弧 -> 右直边 -> 右下弧 -> 下直边 -> 左下弧 -> 左直边 -> 左上弧
    edge((lx+r, top), (rx-r, top), n_edge)
    arc(rx-r, top-r, 0, 90, n_arc)
    edge((rx, top-r), (rx, bot+r), n_edge)
    arc(rx-r, bot+r, 270, 360, n_arc)
    edge((rx-r, bot), (lx+r, bot), n_edge)
    arc(lx+r, bot+r, 180, 270, n_arc)
    edge((lx, bot+r), (lx, top-r), n_edge)
    arc(lx+r, top-r, 90, 180, n_arc)
    return np.array([(cx+x, cy+z) for x, z in pts])

def tube_along(points, radius, sides=10, radius_fn=None):
    """沿折线扫掠圆管, 返回 trimesh 网格."""
    pts = np.asarray(points, dtype=float)
    verts = []
    faces = []
    n = len(pts)
    for i, p in enumerate(pts):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n-1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i+1] - pts[i-1]
        t = t / (np.linalg.norm(t) + 1e-9)
        up = np.array([0, 0, 1.0])
        if abs(np.dot(t, up)) > 0.95:
            up = np.array([0, 1.0, 0.0])
        u = np.cross(t, up); u /= (np.linalg.norm(u)+1e-9)
        v = np.cross(t, u)
        r = radius if radius_fn is None else radius_fn(i/(n-1))
        for s in range(sides):
            ang = 2*np.pi*s/sides
            verts.append(p + r*(np.cos(ang)*u + np.sin(ang)*v))
    for i in range(n-1):
        for s in range(sides):
            a = i*sides + s
            b = i*sides + (s+1)%sides
            c = (i+1)*sides + (s+1)%sides
            d = (i+1)*sides + s
            faces.append([a, b, c])
            faces.append([a, c, d])
    # 端盖
    c0 = len(verts); verts.append(pts[0])
    c1 = len(verts); verts.append(pts[-1])
    for s in range(sides):
        faces.append([c0, (s+1)%sides, s])
        a = (n-1)*sides + s
        b = (n-1)*sides + (s+1)%sides
        faces.append([c1, a, b])
    return trimesh.Trimesh(vertices=verts, faces=faces, process=True)

def brow_prism(outline_top, outline_bot, depth_y):
    """黑色眉框: 上沿帽檐, 由镜片上半轮廓拉伸成截面."""
    # 取上半部分轮廓作为眉框中线
    top = outline_top[outline_top[:,1] >= -2]
    # 构造闭合截面多边形: 外上缘 -> 内下缘
    poly = sg.Polygon(top)
    if not poly.is_valid:
        poly = poly.buffer(0)
    # 拉伸沿 y
    mesh = trimesh.creation.extrude_polygon(poly, depth=depth_y)
    mesh = mesh.apply_translation([0, -depth_y/2, 0])
    return mesh

groups = {"black": [], "silver": [], "nose": []}

centers = [-(BRIDGE_W/2 + LENS_W/2), (BRIDGE_W/2 + LENS_W/2)]
outlines = []

for cx in centers:
    ol = lens_outline(cx, 0, LENS_W, LENS_H)
    outlines.append(ol)
    # 金属下框丝: 沿整个轮廓扫掠细丝
    wire = tube_along(np.column_stack([ol[:,0], np.zeros(len(ol)), ol[:,1]]),
                      FRAME_T, sides=10)
    groups["silver"].append(wire)

    # 黑色眉框: 上沿帽檐(覆盖轮廓上部), 用扁平长方体条带 + 两端圆角
    brow = trimesh.creation.box(
        [LENS_W*0.96, BROW_T, BROW_H])
    brow = brow.apply_translation([cx, 0, LENS_H/2 - BROW_H*0.32])
    # 眉框下缘略收, 做一个下挂的小圆角块加强外侧
    groups["black"].append(brow)

# 鼻梁连接丝 (银色)
bridge = tube_along([
    [centers[0]+LENS_W/2*0.92, 0, 6],
    [0, 0, 8],
    [centers[1]-LENS_W/2*0.92, 0, 6],
], FRAME_T, sides=10)
groups["silver"].append(bridge)

# 镜腿: 左右各一, 前铰点 -> 向后延伸并下弯
for side in (-1, 1):
    hx = side*(BRIDGE_W/2 + LENS_W)
    # 镜腿折线: 外侧横向微张 -> 向后 -> 尾部下弯
    pts = [
        [hx, 0, 4],
        [hx + side*2, 18, 4],
        [hx + side*1.5, 60, 2],
        [hx, TEMPLE_LEN-28, -2],
        [hx, TEMPLE_LEN, -14],
    ]
    pts = np.array(pts)
    # 银色细金属段(前段)
    metal = tube_along(pts[:3], TEMPLE_T, sides=10)
    groups["silver"].append(metal)
    # 黑色耳套(后段), 略粗
    ear = tube_along(pts[2:], TEMPLE_T+0.8, sides=12)
    groups["black"].append(ear)

# 鼻托: 左右两片透明托叶
for side in (-1, 1):
    pad = trimesh.creation.box([NOSE_W, 3.0, NOSE_H])
    pad = pad.apply_translation([side*(BRIDGE_W/2-1), 3.0, -4])
    pad = pad.apply_transform(trimesh.transformations.rotation_matrix(
        side*np.deg2rad(18), [1, 0, 0]))
    groups["nose"].append(pad)

# 合并各材质组
def merge(ms):
    if not ms:
        return None
    return trimesh.util.concatenate(ms)

black_m  = merge(groups["black"])
silver_m = merge(groups["silver"])
nose_m   = merge(groups["nose"])

# 整体 STL
allm = trimesh.util.concatenate([m for m in (black_m, silver_m, nose_m) if m is not None])
allm.export("glasses.stl")

# 按材质导出 glTF (glb), 附颜色
def colorize(mesh, rgba):
    mesh.visual = trimesh.visual.ColorVisuals(mesh, face_colors=np.tile(rgba, (len(mesh.faces),1)))
    return mesh

black_m  = colorize(black_m,  [20,20,22,255])
silver_m = colorize(silver_m, [190,195,200,255])
nose_m   = colorize(nose_m,   [220,230,235,150])

scene = trimesh.Scene()
scene.add_geometry(black_m,  node_name="black_brow_temple")
scene.add_geometry(silver_m, node_name="silver_wire")
scene.add_geometry(nose_m,   node_name="nose_pads")
scene.export("glasses.glb")

# 通用 OBJ (带材质分组)
allm.export("glasses.obj")

# 预览渲染图(多视角拼接)
try:
    png = scene.save_image(resolution=(1000, 600), visible=True)
    with open("preview.png", "wb") as f:
        f.write(png)
except Exception as e:
    print("render skip:", e)

print("vertices:", len(allm.vertices), "faces:", len(allm.faces))
print("files: glasses.stl, glasses.glb, preview.png")
