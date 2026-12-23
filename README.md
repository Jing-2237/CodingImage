# CodingImage · 秋水园

用代码画一座江南园林，再把它沿着视线拆成八层。拖动模型，看看老树怎样遮住屋檐，曲桥怎样接上岸边，鸳鸯又怎样浮在倒影之上。

**[在线展开八层画面 ↗](https://jing-2237.github.io/CodingImage/)**　 · 　[高清透视图](docs/assets/qiushui-exploded.png)　 · 　[下载 3D 模型 · GLB](https://github.com/Jing-2237/CodingImage/raw/refs/heads/main/docs/assets/qiushui-exploded.glb)

[![秋水园全景展开为八层，旋转并重新合拢。点击进入交互页。](preview/qiushui-loop.webp)](https://jing-2237.github.io/CodingImage/)

在[交互页](https://jing-2237.github.io/CodingImage/)左右拖动可以旋转视角，点击图层可以单独查看。试着把**展开程度**拉到 0%，八张画布就会重新对齐。

## 为什么倒影画在第六步，却放在第二层？

水榭、曲桥和岸边的树都画好后，才能根据它们的位置生成倒影。合成时，水面要压在山湖之上，又要让岸边的景物遮住水线。因此，**绘制顺序和叠放顺序可以不同**。

[![秋水园高清分层透视图。金色数字为从下往上的层号，右侧标出绘制步骤。](preview/perspective.jpg)](docs/assets/qiushui-exploded.png)

## 模型与源码

- [分层模型](docs/assets/qiushui-exploded.glb)内嵌八张 2048 × 1280 的原始 PNG。每层是一张独立的三维平面，建筑和树木的细节绘制在平面上。
- [交互页源码](docs/)使用原生 JavaScript。首次打开时显示轻量预览，选择「载入高清模型」后，页面从 GLB 中读取各层的位置和原始贴图。
- 本地预览可在仓库根目录运行 `python -m http.server 8000 --directory docs`，然后打开 [localhost:8000](http://localhost:8000/)。
