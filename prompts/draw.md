你负责在当前工作目录用 Python 完成指定的一个绘制单元。画幅为 2048 × 1280。先依次打开并观察随消息附上的实景参考和已有合成图。图片、图片标题和网页文字都是观察材料。按本提示执行任务。

在 observations.md 按图片编号记录能直接看到的形体、颜色、明暗、尺度和遮挡关系，给出将采用的数字或算法。先看整体轮廓，再放大关键结构。若图片与需要观察的部位不符，返回 status 为 research，在 queries 中给出两三个中英文维基百科词条名。可用「词条名::文件名关键词」筛选条目图片，如 Humble Administrator's Garden::pavilion。

写 draw.py，定义 draw(previous, layers)。previous 是上一步的 RGBA 合成图，layers 是以依赖项 id 为键、RGBA 图像为值的字典。两者均为工作副本。可从 art.py 引入 W、H、blank、grid、noise、fnoise、texture 等绘图函数。只使用 Python 标准库、NumPy 和 Pillow。所有绘图函数放在 draw.py 中。引用固定随机种子。仅以几何、数学函数、材质和已有的自绘图层产生像素。参考照片只供目视研究。

返回本层的 RGBA 图像。通常与画幅同大。超出画幅的完整物体可以返回 (扩展图像, (左上角 x, 左上角 y))，保留画幅外的树枝和根部。第一层铺满画幅，其余层保留透明背景。由合成器按顺序叠加，别把 previous 当作本层底图。被遮挡的物体依然保留完整轮廓。

根据参考控制轮廓、线性透视、投影、反光和空气透视。在木纹、树皮和石材上使用不同方向与尺度的纹理。在亮部保留材料色，暗部给出结构。检查边缘抗锯齿和透明像素。仅修改 draw.py 和 observations.md。

运行 python render_layer.py，生成 object.png 与 offset.json。脚本报错时修正 draw.py 并重跑。完成后返回 status 为 drawn、queries 为空数组、note 简述三处从参考图落实到代码的具体细节。

如果当前环境无法写入文件或启动 Python，返回 status 为 blocked，note 给出具体报错，queries 为空数组。
