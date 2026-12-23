# CodingImage · 秋水园

具体感受是，细节和边缘部分的渲染没有直接生图处理得好，但是每个部件的可替代性更强。如果我们给定了一张图片，要求替换某个部件，其实需要逆转录程可edit的格式，这里也就要求代码不能是无约束的画图，应该是以语义为单位的生图。

这里的任务是，用代码画一座江南园林，老树遮住屋檐，曲桥接上岸边，鸳鸯浮在倒影之上。

**[在线展开八层画面 ↗](https://jing-2237.github.io/CodingImage/)**　 · 　[高清透视图](docs/assets/qiushui-exploded.png)　 · 　[下载 3D 模型 · GLB](https://github.com/Jing-2237/CodingImage/raw/refs/heads/main/docs/assets/qiushui-exploded.glb)

[绘图提示词](prompts/README.md)　 · 　[八步检索词与参考图](plans/qiushui.md)　 · 　[模型逐层生图](studio/README.md)　 · 　[原画 Python 源码](garden/README.md)

[![秋水园全景展开为八层，旋转并重新合拢。点击进入交互页。](preview/qiushui-loop.webp)](https://jing-2237.github.io/CodingImage/)

在[交互页](https://jing-2237.github.io/CodingImage/)左右拖动可以旋转视角，点击图层可以单独查看。试着把**展开程度**拉到 0%，八张画布就会重新对齐。

## 让模型一层一层画

每画一层，先找这一层的实景照片。画水榭时看飞檐、柱脚和石桥的连接处，画鸳鸯时看白眉、帆羽和吃水线。模型把观察写进 Python，运行后对照单层图和新合成图。缺少细节就补搜，画错了就改当前层。通过检查后锁定这层，再去找下一组参考。

可以把[完整提示词](prompts/README.md)交给能看图和执行代码的模型，也可以用 [Codex CLI 跑完整流程](studio/README.md)。在仓库根目录运行下面的命令，换掉场景描述就能画新作品。

```sh
python -m pip install -r garden/requirements.txt
python studio/paint.py --out runs/pond --scene "深秋的池塘，远山倒映在水里，岸边一株红枫，一只鸳鸯游过。写实，分四层。"
```

| 想看什么 | 从这里开始 |
| --- | --- |
| 《秋水园》每一层搜什么、看什么、怎么画 | [八步绘图提示词](plans/qiushui.md) · [可运行计划](plans/qiushui.json) |
| 模型怎么拆层、观察照片、检查成画 | [构图](prompts/plan.md) · [绘制](prompts/draw.md) · [审稿](prompts/review.md) |
| 程序怎样找图、补搜、回退、锁定图层 | [图片检索](studio/references.py) · [逐层循环](studio/paint.py) · [模型调用](studio/model.py) |
| 从代码复现原画、单独移动鸳鸯、导出可编辑原稿 | [原画绘制与局部重绘](garden/README.md) |

### 离线复现《秋水园》

安装上面的绘图依赖后，运行以下命令。八张独立图层和每一步的合成图保存在 `runs/original/layers/`，最终画面为 `runs/original/garden.png`。

```sh
python garden/render.py --out runs/original
python garden/export.py runs/original --ora --glb
```

## 为什么倒影画在第六步，却放在第二层？

水榭、曲桥和岸边的树都画好后，才能根据它们的位置生成倒影。合成时，水面要压在山湖之上，又要让岸边的景物遮住水线。因此，**绘制顺序和叠放顺序可以不同**。

[![秋水园高清分层透视图。金色数字为从下往上的层号，右侧标出绘制步骤。](preview/perspective.jpg)](docs/assets/qiushui-exploded.png)

## 模型与源码

- [分层模型](docs/assets/qiushui-exploded.glb)内嵌八张 2048 × 1280 的原始 PNG。每层是一张独立的三维平面，建筑和树木的细节绘制在平面上。
- [交互页源码](docs/)使用原生 JavaScript。首次打开时显示轻量预览，选择「载入高清模型」后，页面从 GLB 中读取各层的位置和原始贴图。
- 本地预览可在仓库根目录运行 `python -m http.server 8000 --directory docs`，然后打开 [localhost:8000](http://localhost:8000/)。
