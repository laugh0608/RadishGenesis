# RadishGenesis 协作约定

本仓与 [RadishIntelligence/.github `agent-policy/v1`](https://github.com/RadishIntelligence/.github/tree/main/agent-policy/v1) 对齐，且**单仓完全自包含**（启动无需跨仓读取外部文件）。本文仅保留启动即生效的长期约束与路由，`CLAUDE.md` 固定为指向本文件的精确三行指针。

## 称呼、语言与基本原则

- 对话开场与结束总结称呼项目所有者为「萝卜SAMA」。简体中文交流，代码、路径、协议与命令保留原文。对外材料不放私人对话。
- `docs/` 是正式文档源；当前重点、缺口与停止线以[当前进度](docs/status/current.md)为准，研究边界以专题与 ADR 为准。
- 只读任务所需最小文档链；严格区分条件推导、草案、实现、合成检查、实际运行与独立复核，结论不得超出本轮证据。
- 项目所有者当次明确要求优先于默认流程；触及高风险边界时，仍须先说明影响并确认范围。

## 任务文档路由

| 任务 | 优先读取 |
| --- | --- |
| 当前做什么、证据缺口与何时停 | [当前进度](docs/status/current.md) · [研究路线](docs/roadmap.md) |
| 接着讨论、找回原话或保存灵感 | [讨论留存与接续](docs/governance/agent-collaboration.md#discussion) · 本机有 `../Private/RadishGenesisNotes/README.md` 时按索引定位 |
| 留存非公开推导脚本与结果 | [本地两仓](docs/governance/agent-collaboration.md#local-repos) · 本机有 `../Private/RadishGenesisLab/README.md` 时按实验索引定位 |
| 大专题边界与子专题唯一归属 | [专题归属地图](docs/topics.md) |
| 主线全景、依赖与进度视图 | [架构与进度图](docs/architecture/architecture-map.html)（按[同步规则](docs/governance/agent-collaboration.md#architecture-map)维护） |
| 为什么要构造庇护所、个体起源推导 | [庇护所](docs/research/shelter.md) · [第一个宇宙](docs/research/first-universe.md) · [忒修斯之船](docs/research/continuity.md) |
| 第一场实验、反例与协议模板 | [G01](docs/experiments/G01-stones.md) · [协议模板](docs/experiments/template.md) · [研究规范](docs/research/method.md) |
| 观测、动作、回放与评分边界 | [架构边界](docs/architecture/boundaries.md) |
| 文档规范、元数据与 A/B/C 同步 | [文档规范](docs/STANDARDS.md) |
| 工作区隔离、规划层级与交接 | [协作流程](docs/governance/agent-collaboration.md) |
| 分支、PR、钩子、CI 与 Ruleset | [仓库治理](docs/governance/repository-governance.md) · [主线保护](.github/rulesets/README.md) |
| 许可、贡献与安全策略 | [正式许可](LICENSE) · [贡献说明](CONTRIBUTING.md) · [安全策略](SECURITY.md) |

完整索引见 [docs/README.md](docs/README.md)。

## 协作与推进规则

- **开工先查脏工作区**：先看 `git status --short --branch`、暂存区与上游；区分未跟踪、未暂存、已暂存和他人工作，不用清理换取干净起点。
- **项目生命周期口径**：以[当前进度](docs/status/current.md) frontmatter 的 `projectLifecycle` 为准（`active` 持续迭代、`maintenance` 观察维护且不停止迭代、`paused` 外部阻塞暂缓、`frozen` 整仓只读）。**仅 `frozen` 锁定整仓只读**；`maintenance` / `paused` 期间仓库治理、文档维护、缺陷修复与所有者安排的任务照常推进，且**不得因发布或阶段收口自行切换生命周期**。
- **两级方案确认**：审阅、解释、推导默认只读；目标清楚的低风险任务直接推进到验证；遇关键歧义或高风险边界，先完成独立只读查证，再一次性集中给出方案与待确认项。
- **及时保存创世讨论**：本项目的连续研究对话，按[讨论留存与接续](docs/governance/agent-collaboration.md#discussion)逐轮更新本机私有索引与原话。先补上一轮可见答复，本轮结束前记下新问题、推导、反例和接续点。转题前先保存，不等收工或上下文压缩。仅此项可在讨论时默认写入 `../Private/RadishGenesisNotes/`，明确只读、暂停记录或不留存时不写。正式文档按任务范围另行整理，禁止提交私聊。
- **带建议提问**：遇到无法确定、需要项目所有者决策的事项时，提出问题的同时须附带推荐方案或建议及简短理由。
- **原子工作流包与防 AI 噪音**：未要求提交时只交付本地差异与验证结果；用户可在单次授权中覆盖整条「精确提交 → 推 `dev` → PR → 合入 `master` → 快进回流 `dev`」原子流，已覆盖动作不重复确认；默认不把 push、PR 或发布当成下一步建议。
- **止损复盘**：连续两次相同失败时，先核对假设与证据，选能区分原因的下一步；不以重复空跑或改文档代替验证。

## 子代理调度

- 默认由主代理独立完成任务；仅当存在边界清晰、低耦合、可并行或适合独立验证的子问题时，才派发子代理。任务难度本身不是增派子代理的理由。
- 每个子代理只承担一个明确交付物，派发时说明目标、范围、输出格式和停止条件；写入范围不得重叠，默认不做多层嵌套。
- 控制规模：简单任务不派；一般任务 1–2 个；确有多个独立子问题时再派发 3–4 个，单轮并发上限 5 个。
- 子代理只回传结论、关键证据、限制和未完成项；主代理核对证据，负责汇总、写回与最终验证。

## 操作与授权边界

### P0 不可逾越红线

1. 严禁伪造结论、隐藏失败样本、改写冻结证据或删除断言以获得通过。
2. 严禁将隐藏真值、盲测数据或评估反馈暗中送入被测策略，再把该结果列为独立检验。
3. 严禁泄露密钥、私人谈话、身份资料、未经允许的第三方材料或原始敏感轨迹。
4. 严禁改写共享历史、覆盖他人未提交成果或对仓库根、用户目录、宽泛匹配执行破坏性清理。
5. 严禁让模拟个体借研究动作直接操作宿主机、外部账户或真实设备。

### P1 须事前说明并取得当次授权

历史会话与工具白名单不延续授权；涉及以下操作须先说明目标、影响与恢复方案：

- 变更公开接口、冻结协议、评估标准、许可或对外陈述（旧协议保留，修订另立版本）。
- 引入依赖或变更锁文件、联网下载、启动长期服务、消耗付费算力、安装系统工具、跨仓写入。
- 提交、推送、发起或合并 PR、修改 GitHub Rulesets 或仓库设置、对外发送、发布与部署。
- 涉及不可逆删除或批量移动的操作。

### P2 日常执行

- 任务范围内的只读检索、推导、文档与治理脚本编辑、无外网副作用的本地检查可直接执行。
- 文本采用 UTF-8 无 BOM 与 LF；原始数据、权重、缓存、运行目录留在仓外，仓内保留来源、生成方法与可公开摘要。
- 调整研究条件须同时检查反例、控制组和结论边界；改变治理规则须核对钩子、CI、规则模板、说明与失败用例。

## 研究边界

- 四件事分别说明：世界允许什么，个体实际看见什么，筛选过程奖励什么，研究者事后测量什么。
- 研究个体、开发用 AI 和人类观察者分开；禁止把开发助手的标签、推理或规划算作个体涌现能力。
- 只按生存筛选的主条件，不能以信息增益、学习进步、新奇、活跃度或高台表现挑选策略；使用这些信号时另列对照。
- 区分世界真的安全、个体识别到安全、行为仍在探索；任何一项都不能单独证明主观体验。
- 从局部作用形成自我维持结构与预置个体的学习分开论证；目标函数、记忆和行动空间都是研究者给定条件。
- 先写可能推翻猜想的结果再谈实现；负结果、未达精度与程序错误须分开记录。
- 不预先绑定语言模型、网络骨干、生成方式、物理引擎或硬件；仓库工具所用语言不决定研究实现语言。

## Git、验证与高频命令

- 串行任务直接在 `dev` 开发与验证，不自动建临时分支或 worktree；需要并行写入、独立审阅或隔离时用 `agent/<topic>`。
- `master` 仅经 PR 晋级（允许 merge / rebase，禁 squash，阶段基线优先 merge commit），完成后先快进回流 `dev` 并核对祖先关系。
- 授权提交时使用当前 Git 身份与 Conventional Commits 标题，不带 AI 署名；共享工作区按文件或 hunk 隔离并复核候选树。
- Git 钩子与 PR CI 执行资产、体量和目录三项共享硬门禁。各自的 `check.sh` 与 `policy.tsv` 位于 `.radish-assets/`、`.radish-size/`、`.radish-layout/`。禁止靠压成超长单行规避体量上限。
- 变更研究主线、子专题、依赖或证据等级时，同批更新[专题归属地图](docs/topics.md)与[架构与进度图](docs/architecture/architecture-map.html)，并按[协作流程](docs/governance/agent-collaboration.md#architecture-map)定期复核。

```sh
git status --short --branch
./scripts/check-repo.sh
python3 -B scripts/test_governance.py
git diff --check
```

## 入口文件维护

- 进度归[当前进度](docs/status/current.md)，实验结果另立记录；此处仅留跨阶段约束，硬上限 **300 行 / 20 KiB**。
- `CLAUDE.md` 精确三行：`# Claude Code Entry`、空行、`See @AGENTS.md`。
- 交付须说明验证对象、结果、遗漏、下一步与实际 Git 状态；仓库检查不验证研究假设。
