# 3D 眼镜模型生成脚本

用 Python 程序化生成眼镜 3D 模型，输出 GLB / OBJ / STL 并提供预览。

## 脚本

- `build_glasses.py`：生成粗版眼镜模型
- `preview.py`：模型预览 / 渲染辅助

## 用法

```bash
python3 build_glasses.py
python3 preview.py
```

依赖见脚本头部导入（`trimesh` / `numpy` 等，按报错自行安装）。

## 注意

- 模型尺寸、镜圈弧度、鼻托位置可在脚本参数中调整。
- 输出的模型文件属于示例产物，可按需保留或忽略。
