# 3D 眼镜模型生成脚本

## 这是什么

用 Python 代码参数化生成一副**眉框金属眼镜**的 3D 模型：黑色眉框上沿、银色金属下框、镜腿、透明鼻托和铰链；不依赖建模软件，改脚本顶部的毫米尺寸即可重新生成。

## 依赖

```bash
pip install numpy trimesh shapely matplotlib
# 如果 scene.save_image 预览失败，还需要 trimesh 的渲染后端（如 pyglet）或注释掉该调用
```

## 用法

```bash
python3 build_glasses.py    # 生成 glasses.stl、glasses.glb、glasses.obj 和 preview.png
python3 preview.py          # 读取 glasses.glb，输出三视图 preview.png（matplotlib）
```

| 文件 | 作用 |
|---|---|
| `build_glasses.py` | 生成模型；顶部常量是镜片宽高、鼻梁宽、镜腿长度等（单位：毫米） |
| `preview.py` | 读取已生成的 `glasses.glb`，绘制正面/侧面/俯视预览图 |

## 可调参数（在 `build_glasses.py` 顶部）

- `LENS_W` / `LENS_H`：单镜片宽和高
- `BRIDGE_W`：两镜片内侧间距（鼻梁宽）
- `FRAME_T` / `BROW_H` / `BROW_T`：金属框丝半径、眉框高度和厚度
- `TEMPLE_LEN` / `TEMPLE_W` / `TEMPLE_T`：镜腿长度/宽度/厚度

## 注意

- 输出文件（`glasses.stl`、`glasses.glb`、`glasses.obj`、`preview.png`）是生成产物，已加入 `.gitignore`，不需要提交。
- 单位按毫米建模；如果要 3D 打印，请按打印机材料和眼镜装配公差自行缩放/校准，不能直接保证可佩戴。
