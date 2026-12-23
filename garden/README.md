# 秋水园 · 逐层绘图

八个 Python 模块各画一张 2048 × 1280 的 RGBA 图。水榭、曲桥和桥墩共用一层，鸳鸯、倒影和尾波共用一层。修改鸳鸯的位置时，水上的尾波会一起移动。

## 从零绘制

在仓库根目录执行以下命令。后续示例都在 `garden/` 目录内运行。

```sh
cd garden
python -m pip install -r requirements.txt
python render.py --out version1
```

打开 `version1/garden.png` 看最终画面。每一步都有两张图，例如 `layers/03.png` 只含水榭与曲桥，`layers/step03.png` 展示它们叠在山湖和秋林上的效果。

[scene.json](scene.json) 记录物件名、绘制顺序、合成顺序与依赖关系。[record.txt](record.txt) 是原作逐层确认时记录的 PNG 校验值。用 Python 3.15.2、NumPy 2.5.4 和 Pillow 13.0.0 复现时，八层校验值均与原作一致。

## 逐层试画与确认

试画第 1 层，查看 `studio/test.png` 的独立画面和 `studio/preview.jpg` 的合成预览。修改 [valley.py](valley.py) 后可重复运行试画命令。

```sh
python build.py 1 valley --out studio
```

满意后确认第 1 层，再试画第 2 层。

```sh
python build.py approve --out studio
python build.py 2 woodland --out studio
```

每次确认都会将 PNG、校验值和累计画面写入 `studio/layers/`。继续按下表的顺序试画、确认。确认第 8 层后得到 `studio/garden.png`。

## 每层的实景参考与画法

每个模块的 `draw(previous)` 接收上一步的画面，返回本层。绘图时使用 [art.py](art.py) 的噪声、调色与纹理函数。[trees.py](trees.py) 和 [shore.py](shore.py) 分别负责树丛与石岸。下列实景图片用于观察，运行代码可以离线完成。

| 步骤 | 绘图代码 | 实景参考 | 观察与绘制 |
| --- | --- | --- | --- |
| 01 | [valley](valley.py) | [江南山景与雾层](https://www.sohu.com/a/871266903_121117468) | 画三条山脊，远山轮廓更软，近山露出树梢。用薄雾拉开距离。 |
| 02 | [woodland](woodland.py) | [拙政园秋景](https://dp.pconline.com.cn/photo/list_4992261.html) | 先画枝干，再让透光的树冠、灌木和护岸连成一片。 |
| 03 | [hall](hall.py) | [水榭临水面](https://hk.trip.com/moments/detail/suzhou-11-127950075/) · [园林俯视](https://www.suzhou.gov.cn/szsrmzf/tpxw/202511/f7fbe9eef9d44165be27a5ceada9f92e.shtml) | 放大屋脊和柱廊，确定双层瓦面、飞檐、花窗与折桥的比例。 |
| 04 | [maples](maples.py) | [太湖西山](https://kaerozhi.com/travels/dongcun-and-tangli) · [雕花楼庭院](https://gs.ctrip.com/html5/you/sight/suzhou11/144161.html) | 红枫压住右岸，树根穿插在湖石和苔藓之间。 |
| 05 | [oldtree](oldtree.py) | [苏州秋景](https://news.2500sz.com/doc/2022/10/24/914665.shtml) | 用暗枝托住逆光黄叶，枝梢盖住左侧屋檐，水榭的完整轮廓仍在第 03 层。 |
| 06 | [water](water.py) | [雾中园林](https://k.sina.com.cn/article_2056346650_7a915c1a02000qxjn.html) · [园林文化特展](https://www.ltbwg.cn/sys-nd/530.html) | 分别投影水榭、桥墩和石岸，压暗桥下水面，再用波纹打碎倒影。 |
| 07 | [vapor](vapor.py) | [日出时的水雾](https://pipafineart.com/products/nature-landscape-photography-golden-mist-on-waples-pond-at-sunrise-fine-art-canvas-home-decor-unframed-wall-art-prints) | 沿水线铺半透明雾气，让斜照下的雾带略偏暖。 |
| 08 | [duck](duck.py) | [雄鸳鸯侧面](https://naturfotografen-forum.de/o1824063-Erpel%20der%20Mandarinente) · [鸳鸯照片](https://animalia.bio/pl/mandarin-duck) | 对照头部白斑、眼后纹、橙色翼羽与吃水线，画出鸳鸯及其倒影和尾波。 |

**从下往上的合成顺序为 01 → 06 → 02 → 03 → 04 → 05 → 07 → 08。** 第 06 步读取前五张独立原图来计算倒影，合成时将它插在山湖和对岸秋林之间。

## 续画与局部重绘

只画前五步，然后从第六步接着画。每次批量绘制指定一个新的输出目录。

```sh
python render.py --through 5 --out before-reflections
python render.py --reuse before-reflections/layers --out finished
```

在 [duck.py](duck.py) 中把 `cx=1412` 改为 `cx=1260`，运行下面的命令。鸳鸯会向左游动 152 像素，前七张图层保持原样。

```sh
python render.py --reuse version1/layers --redo duck --out moved-bird
```

如果重画水榭，`--redo hall` 会连带重画池水与倒影。大幅移动建筑时，在 [water.py](water.py) 中同步调整水榭和曲桥的水线参数 `base` 和 `ba`。

## 导出原稿与模型

```sh
python export.py version1 --ora --glb
```

- `version1/qiushui-garden.ora` 可在 Krita 或 GIMP 中分层编辑。[wide.py](wide.py) 将 02、04、05 层的树冠和石岸延伸到画框外，完整物件和偏移坐标保存在 `version1/wide/`。
- `version1/qiushui-exploded.glb` 内嵌八张已确认的 PNG。[glb.py](glb.py) 按合成顺序排列三维画板，给晨雾和鸳鸯添加可隐藏的衬板。
