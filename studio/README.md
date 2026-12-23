# 让模型按图层搜索、绘制和审稿

[paint.py](paint.py) 一次处理一个物体组。每一轮先找照片，把照片和上一步的合成图一起交给模型。模型写出 Python 绘图函数并运行，另一次视觉检查决定本层能否锁定。锁定后才开始搜索下一层。

## 跑第一层

在仓库根目录使用 Python 3.10 或更新版本。安装 [Codex CLI](https://developers.openai.com/codex/cli/) 并登录后执行以下命令。

```sh
python -m pip install -r garden/requirements.txt
python studio/paint.py --out runs/autumn --through 1
```

打开 `runs/autumn/01-valley/`。查看 `refs-*/sources.json` 里的照片出处，读 `observations.md` 里的形态分析，再对照 `draw.py` 和 `layer.png`。按原计划继续画完八层，保留已通过的山湖。

```sh
python studio/paint.py --out runs/autumn
```

最后一层通过后，成画保存在 `runs/autumn/final.png`。每个图层目录里的 `step.png` 记录这一步的累计画面。

## 换一幅画

```sh
python studio/paint.py --out runs/rain --scene "雨后的江南石巷，午后逆光，一座小桥，桥边有一棵柳树，一只白鹭站在浅水里。写实，分五层。"
```

[构图提示词](../prompts/plan.md)将文字变成 `plan.json`。模型决定每个物体的落点、要查的实景和最终谁遮住谁。也可以复制[秋水园计划](../plans/qiushui.json)，改成自己的场景，运行 `python studio/paint.py --plan my-plan.json --out runs/mine`。

## 看一轮搜索

下面的命令直接使用默认计划，下载第一层参考图、保存来源、生成本层任务书，停在写绘图代码之前。这个步骤只需要 Python 和绘图依赖。

```sh
python studio/paint.py --out runs/study --prepare
```

阅读 `runs/study/01-valley/try-0001/draw.md`，按同目录 `images.json` 的顺序查看附图。移除 `--prepare` 再运行，模型会沿用这组参考图。

[references.py](references.py) 用中英文维基百科词条找图，再从 Wikimedia Commons 取实景照片。选择词条名能控制主体，加上 `::` 可按文件名筛选角度或季节。检索 `Ginkgo biloba::during autumn` 可以把银杏限定在秋景。八层的实际搜索样例见[逐层提示词与参考图](../plans/qiushui.md)。

如需换一组参考，给下一个待画图层指定词条。下例从已经完成五层的作品另开版本，为水面寻找倒影。旧版本保留在原目录。

```sh
python studio/paint.py --fork runs/autumn --after 5 --out runs/pond --through 6 --query "Reflection (physics)" --query "Jichang Garden"
```

## 每一轮怎么工作

| 环节 | 输入 | 输出 |
| --- | --- | --- |
| 构图 | 场景描述或已有计划 | `plan.json`，区分绘制顺序和叠放顺序 |
| 找图 | 当前层的检索词 | `refs-*/`，照片、标题、检索词、原始页面与校验值 |
| [观察与绘制](../prompts/draw.md) | 本层参考照片、前序画面、依赖层的副本 | `observations.md`、`draw.py`、`object.png` 与 `offset.json` |
| 合成 | 完整物件和偏移量 | `layer.png` 保留画幅内像素，`step.png` 依照 `bottom_to_top` 叠放 |
| [视觉检查](../prompts/review.md) | 参考照片、前序画面、完整物件和新合成图 | `review.json`，包含检查结果、修订意见与补搜词 |
| 确认 | 通过检查的作品 | `approved.json` 记录采用的试画版本和文件校验值 |

每次试画都保留在 `try-0001/` 这样的独立目录里。模型可以在开画前要求补搜，也可以在审稿后带着意见改画。默认每层取三张参考，最多尝试三轮，分别用 `--refs` 和 `--attempts` 调整。中途退出或用完本轮次数，重复原命令即可从第一个未确认的图层继续。运行 `--fork` 生成的新版本后，续画只需指定新版本的 `--out`。

[model.py](model.py) 通过 [codex exec](https://developers.openai.com/codex/noninteractive/) 的图片参数传入照片和合成图。规划和审稿使用只读模式，绘图在当前尝试的工作目录中进行。使用当前 CLI 账号与模型，也可以用 `--model` 指定支持图片的模型。运行会使用该账号的模型额度。

## 验证

```sh
python -m unittest discover -s studio -v
```

离线测试覆盖图片筛选、来源记录、去重、逐轮补搜、审核未通过时暂停、物件偏移、叠放顺序、锁层校验、续画和回退。
