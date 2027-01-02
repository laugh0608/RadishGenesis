# RadishGenesis

**在一个已经足够安全的世界里，智能体还会自己做实验吗？**

溪流分成两支。两块石头同时压下，水改了道。现在，把石头都拿走，让一个刚才目睹这一切的小家伙站在永远不会被淹没的高台上。那里有三块石头，它可以随意摆放，也可以一直待着。

我们想知道它会先动哪一块。更有意思的是，如果它提前知道了水为什么改道，它还会做出同样的选择吗？

RadishGenesis 是一个研究智能起源的微型世界项目。我们希望能停下时间，复制一段经历，只改变一条线索，比较接下来发生的事。远一点的目标是让世界里的个体自己组合物件，创造连它也不会预测的现象，再想办法理解它。

## 从哪儿开始

| 想了解什么 | 入口 |
| --- | --- |
| 如何从一个没有预设个体的宇宙，问到「自己」何时诞生 | [第一个宇宙](docs/research/first-universe.md) · [忒修斯之船](docs/research/continuity.md) |
| 两个三角面如何互相修复，怎样辨认谁补了谁 | [共同维持](docs/research/interdependence.md) · [两面互修与有限额度](docs/research/mutual-repair.md) |
| 为什么从选择实验一路追问到个体的起源 | [起源札记](docs/research/origins.md) |
| 一个生存目标能推出多少探索行为 | [永恒庇护所与一比特信息](docs/research/shelter.md) |
| 怎样区分求知、习惯和碰巧猜对 | [G01 · 三块石头和一股水](docs/experiments/G01-stones.md) |
| 谁能看见暗闸，谁可以改变策略 | [世界、个体与观察者](docs/architecture/boundaries.md) |
| 哪些问题值得继续，什么结果会改变方向 | [研究路线](docs/roadmap.md) · [当前进度](docs/status/current.md) |

目前可以在纸上复核推导、反例和实验方案。仓库里的可执行工具用于检查仓库本身。本仓尚未提供模拟器、训练过的智能体或正式实验结果，也未选定模型架构。

## 在本地检查

已获授权的开发副本需要 Git、POSIX shell、Bash 和 Python 3.9+ 标准库。首次检查无需联网、下载模型或安装依赖。

```sh
./scripts/check-repo.sh
python3 -B scripts/test_governance.py
```

[文档导航](docs/README.md) · [贡献说明](CONTRIBUTING.md) · [协作约定](AGENTS.md) · [安全报告](SECURITY.md)

## 使用范围

项目采用 [RadishGenesis Source-Available License 1.0](LICENSE)，允许在授权平台上为个人学习和参考而阅读原创代码、脚本和研究文档。复制运行、复现实验、修改分发、模型训练和商用等额外用途请事先取得书面许可。适用法律、平台条款和单独授权已允许的行为不受影响。第三方材料和研究产物另看各自的条款。
