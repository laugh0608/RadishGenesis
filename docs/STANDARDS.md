---
maintenance: normative
---

# 文档规范

本规范对齐 [RadishIntelligence/.github `agent-policy/v1`](https://github.com/RadishIntelligence/.github/tree/main/agent-policy/v1)。简体中文正文，专有名词、代码、单位和路径保留原文；用相对链接，正文能独立回答所负责的问题。用 Git 追溯编辑历史，不维护手工版本号或文末版本表；实验协议的身份和版本另按[研究规范](research/method.md)保存。

## 三类文档入口与职责分离

| 入口角色 | 回答的问题 | 本仓承载 |
| --- | --- | --- |
| **约束入口** | 动研究或代码前不能违反什么红线与契约？ | 根 [AGENTS.md](../AGENTS.md)、`normative` 规范与架构边界 |
| **维护入口** | 当前做到哪一步、活跃缺口与下一步是什么？ | [当前进度](status/current.md) |
| **接入入口** | 新增一项实验协议或同类模块具体要补哪些字段与检查？ | [实验协议模板](experiments/template.md)及后续模块接入清单 |

## 归属、同步与方案写法

- [文档导航](README.md)只列纯导航链接与简短标题，不堆叠长摘要或易漂移篇数。[研究路线](roadmap.md)维护问题依赖与停止线，[专题归属地图](topics.md)维护四大专题与子专题唯一归属，[架构与进度图](architecture/architecture-map.html)提供离线全景视图。
- 长期取舍归 `adr/`，协作与仓库治理归 `governance/`，条件推导归 `research/`，装置和评估归 `experiments/`，架构边界与全景图归 `architecture/`。有实测后再建立 `records/`。被否决但保留有价值实测或排错证据的方案归入 `deprecated/`，标注 `status: closed` 与 `maintenance: frozen`。冻结决定由新决定替代，原文保留。
- **A / B / C 同步分级**：
  - **A 级**：涉及世界规律、观测接口、学习信号、评估、隐私、公共契约或专题归属，同批更新权威正文、[当前进度](status/current.md)与受影响的[专题归属地图](topics.md)／[架构与进度图](architecture/architecture-map.html)。
  - **B 级**：改变完成度、阻塞或结论，补证据并更新[当前进度](status/current.md)（涉及证据等级变化时同步架构图节点）。
  - **C 级**：内部整理且保持语义、验收和操作均不变，仅在提交说明中交代。
- **方案与 ADR 写法**：待执行方案给出唯一推荐路线与可证伪验收标准，不写死易过期的源码行号；ADR 采用“结论前置 + 被否决替代方案与取舍理由”。
- 附外部来源须给出标题、原始链接、核对日期、支持的具体论点与限制。私聊、绝对路径、原始日志、真实身份资料不进入公开材料。

## 文档头

`docs/` 中除 `README.md` 外的 Markdown 使用下列单行字段，第一行和结束行都是 `---`。

| 字段 | 约定 |
| --- | --- |
| `maintenance` | 必填。`living` 随进展更新，`normative` 约束后续操作，`frozen` 保留原貌 |
| `status` | 计划可填 `open`、`partial`、`done`、`blocked`、`closed`（只写受控词） |
| `statusNote` | 单行非空说明。状态为 `partial` 或 `blocked` 时必填 |
| `authority` | 外部或纯参考材料用 `reference`，不自动成为开发或研究依据 |
| `projectLifecycle` | 仅状态主文档（`current.md`）使用，与文档级 `maintenance` 正交：`active`（持续迭代）、`maintenance`（观察维护，非只读、不停止迭代）、`paused`（外部阻塞暂缓，非只读）、`frozen`（唯一整仓只读归档态）；不得由 AI 自行切换，须由萝卜SAMA当次明确决定 |
| `lifecycleNote` | 单行非空说明；`projectLifecycle` 为 `paused` 或 `frozen` 时必填，存在时须同时声明 `projectLifecycle` |

文档维护属性只描述如何更新。实验是否已运行、是否复现须在正文列证据。`status: done` 也可能对应一个被反例否定的猜想。目录级参考或归档分区（如 `reference/`、`archive/`、`deprecated/`）优先于单文件字段；外来材料升级为正式规范前须按本规范改写后再移出，禁止仅删除 `authority` 假提级。

## 文本检查

使用 UTF-8 无 BOM、LF、文件末换行和无行尾空白。Markdown 内部链接采用行内相对路径，章节优先使用简明稳定的标题。检查器核对本地文件目标、frontmatter 受控值及架构图数据结构与依据链接；章节锚点、外部链接、公式和语义需人工核对。
