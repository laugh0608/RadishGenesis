# 参与 RadishGenesis

最有帮助的贡献可能是一条反例。请说明假设、最小场景、预期差异，以及什么结果会使你改变判断。可通过研究提案或错误报告提交不含私人信息的描述。安全问题按[私下报告流程](SECURITY.md)处理。

请先阅读[正式许可](LICENSE)。个人阅读许可不包含本地运行或修改项目的授权。请先讨论方案，再取得所需的书面许可。提交拟纳入项目的材料前，确认自己有权提交并同意第 5 节的贡献条款。第三方代码、数据和模型须另附来源与许可说明。以下流程适用于已有授权的协作者。

## 一次可复核的改动

1. 读[当前进度](docs/status/current.md)和对应专题。研究变更请使用[实验模板](docs/experiments/template.md)，说明哪些结果会反驳解释。
2. 维护者日常使用 `dev`。隔离改动走 `agent/<topic> → dev`。不直接向稳定主线提交日常变更。
3. 核对仓内钩子和已有本地设置。新副本可以执行 `git config --local core.hooksPath .githooks`。已有配置时先协商，避免覆盖。
4. 在仓库根运行 `./scripts/check-repo.sh`、`python3 -B scripts/test_governance.py` 和适用的专题检查。核对 `git diff --cached --check` 与实际暂存差异。
5. 使用形如 `research(g01): 补充固定中槽反例` 的标题。PR 写清证据、未覆盖项与受影响的既有记录。按[仓库治理](docs/governance/repository-governance.md)处理主线晋级和回流。

审查时请优先寻找替代解释。任何人都可以指出证据不足，负结果与正结果采用相同的报告标准。请遵守[行为准则](CODE_OF_CONDUCT.md)。
