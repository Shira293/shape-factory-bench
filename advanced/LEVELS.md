# Shapez 第 23、24 关

两关复刻原版国际版的产品订单，使用本模拟器的固定地图、自动原料口和自带颜料的涂装机。产品层号从底部开始计数，每层的朝向以屏幕为准。[原版订单定义](https://github.com/tobspr-games/shapez.io/blob/8a79de5255fb6756f3a1d26579b1e9bc36e0c811/src/js/game/modes/levels.js#L336-L349) · [本地地图与原料配置](levels.json)

| 关卡 | 订单 | 地图与预算 |
| --- | --- | --- |
| SF-008 · 第 23 关 | 第一层和第三层的左上、右下是黄色星形，右上、左下是青色圆片。中层交换两条对角线的位置。 | 13 × 8，6 个原料口，预算 115。[初始图](validation/shapez-23/initial.png) |
| SF-009 · 第 24 关 | 底层为交错的青色方块和圆片；第二层是白色，方块与圆片交换位置；第三层只保留右上红星和左下白星；顶层是完整黄圆。 | 18 × 10，7 个原料口，预算 135。[初始图](validation/shapez-24/initial.png) |

## 试玩与验收

在仓库根目录运行。Windows 用户也可以双击 `play.cmd`，按 8 或 9 进入对应关卡。

```sh
python -m pip install -r requirements.txt
python play.py --level shapez-23
python play.py --level shapez-24
```

点击原料口查看来料，点击交付口查看最近交付的一件产品。冷启动试车先预热 40 拍，再连续统计三个 60 拍窗口。每窗至少 7 件合格品且错品为零才通过。试车图把订单与最后一件计分期样品按层、按同一朝向上下对齐；尚无交付时会显示 NO DELIVERY。[设备规则](rules.md) · [方向与反馈说明](feedback.md) · [第 24 关错品试车示例](validation/shapez-24/trial.png)

## 离线验证

| 关卡 | 普通参考线（成本 / 每窗合格） | 快速参考线（成本 / 每窗合格） | 验证记录 |
| --- | --- | --- | --- |
| SF-008 · 第 23 关 | [74 / 10](shapez-23-standard.json) | [110 / 30](shapez-23-fast.json) | [查看](validation/shapez-23/check.json) |
| SF-009 · 第 24 关 | [104 / 10](shapez-24-standard.json) | [134 / 30](shapez-24-fast.json) | [查看](validation/shapez-24/check.json) |

四条参考线在三个窗口内的错品数均为零。验证脚本还为每关分别改错一个象限和一种颜色，确认能持续交付错品的生产线会被判为失败。

```sh
python advanced/check.py
python judge.py --level shapez-24 advanced/shapez-24-fast.json
```
