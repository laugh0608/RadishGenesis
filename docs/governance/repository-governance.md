---
maintenance: normative
---

# 仓库治理

稳定主线与日常集成的选择见 [ADR 0001](../adr/0001-branch-and-pr-governance.md)。首次发布需满足 [ADR 0002](../adr/0002-bootstrap-baselines.md) 的唯一根与共享门禁条件。这里的要求适用于获授权的操作。分支创建和远端保护有[单独的启用步骤](../../.github/rulesets/README.md)。

## 分支与晋级

| 路径 | 用途 | 合并与检查 |
| --- | --- | --- |
| 直接在 `dev` 开发 | 维护者串行推进 | 先本地检查，授权后普通推送。常规 push 不触发 CI |
| `agent/<topic> → dev` | 隔离、并行、独立审查 | PR 运行相同检查。可 merge 或 rebase，注意提交身份变化 |
| `dev → master` | 可说明范围的阶段基线 | 仅 PR，优先 merge commit。核对候选与审查记录 |
| `agent/<topic> → master` | 从稳定线切出的紧急修复 | 仅限明确的修复范围，按同一门禁，完成后也要回流 |

不启用 squash、自动删除来源分支或自动发布。稳定主线不允许直接推送、强推或删除。共享 `dev` 不改写历史，不删除。日常开发不额外创建分支、worktree 或重复 PR。

## 本地检查

需 Git、POSIX shell、Bash 和 Python 3.9+ 标准库。检查不请求网络、GPU 或模型。先检查 `git config --show-origin --get core.hooksPath`，确认无冲突并审核钩子后，在每个开发副本用 `git config --local core.hooksPath .githooks` 启用。克隆不能继承这项本地设置。若原来未设置，停用时仅撤销本地该键，否则恢复原值。

| 入口 | 实际范围 |
| --- | --- |
| `./scripts/check-repo.sh` | 先运行目录策略的 `--audit`，再检查已跟踪文件当前内容及非忽略未跟踪文件，含首个提交前的工作树 |
| `./scripts/check-repo.sh --staged` | 索引内全部候选文件及模式，使用当前工作区的检查器。由 pre-commit 调用 |
| `bash .radish-assets/check.sh --staged` / `--pre-push` / `--range` | Radish 家族共享二进制资产与禁止路径门禁，配置见 `.radish-assets/policy.tsv` |
| `bash .radish-size/check.sh --staged` / `--pre-push` / `--range` | Radish 家族共享单文件体量四维门禁（含存量棘轮），配置见 `.radish-size/policy.tsv` |
| `bash .radish-layout/check.sh --audit` / `--staged` / `--pre-push` / `--range` | 目录命名、嵌套仓、静态夹具与系统杂物检查，配置见[目录策略](../../.radish-layout/policy.tsv) |
| `./scripts/check-repo.sh --range BASE_SHA HEAD_SHA` | 两个完整提交 ID 之间的 `base..head` 提交信息及逐提交文件，另验 head 结构 |
| `python3 -B scripts/test_governance.py` | 独立临时 Git 样本、策略反例和聚合检查失败路径 |

仓内保留 `layout-policy/v1` 的[检查脚本](../../.radish-layout/check.sh)，基线是接入前的提交。资产与体量仍沿用 [ADR 0002](../adr/0002-bootstrap-baselines.md) 的根基线。目录审计读取整个 Git 索引，并检查工作树顶层的嵌套仓。新增文件须暂存后才纳入路径检查。`pre-commit` 对三项策略分别执行 `--staged`，`pre-push` 将同一组引用交给各检查器核对传入提交。

`commit-msg` 与历史检查共享标题约定。类型为 `feat fix docs research test ci build chore refactor perf revert style`，可加小写 scope 与破坏性标志。例 `docs: 解释初态分布`。实际多父合并允许平台或维护者的非空标题，仍拦截常见 AI 生成、联署标记。普通提交不因标题含 Merge 而豁免。

`pre-push` 拦截直接改写主线、删除或非快进更新 `dev`，本地已有 `origin/master` 时检查其祖先关系。新引用从可达根开始，已有引用检查远端旧值到新值之间的传入历史。旧对象缺失先 fetch 复核。钩子看不到尚未获取的远端变化，不能代替远端保护。仅支持从同一根初始化的[精确例外](../../.github/rulesets/README.md)。

### 文件与研究资产

从首个快照起执行 [policy.py](../../scripts/policy.py) 的全量文本检查。沿用家族的行数、字节数、最长行与非空行平均字节数四项限制，满 20 个非空行检查平均值；单文件离线[架构与进度图](../architecture/architecture-map.html)单独放宽体量并强制校验 `map-data` 结构、树形无环、上下游引用与本地依据链接。没有存量豁免和跨仓依赖。此阶段只接收可审阅的普通 UTF-8 文本文件，路径最多 200 字节。路径、大小、换行、冲突标记、入口契约、文档头、相对文件链接、架构图数据以及规则模板均在检查范围内。

原始轨迹、模型文件、运行目录、构建产物和私人材料不得进历史，即使在后续提交已删除。忽略规则用于减少误加，强制加入后仍受路径和内容检查。首次需要二进制材料时，先说明必要性、来源、许可、精确路径、体量和内容摘要，再修订准入规则与回归。自动检查不能识别所有隐私、许可问题或伪装成文本的数据，仍须人工审阅。

[本地笔记仓和实验仓](agent-collaboration.md#local-repos)位于仓外 `../Private/RadishGenesisNotes/` 与 `../Private/RadishGenesisLab/`，与主仓物理隔离。主仓继续忽略并由路径检查拒绝旧嵌套路径 `RadishGenesisNotes/`、`RadishGenesisLab/` 和 `private/` 内的文件，文件模式检查拒绝 gitlink。两仓的推送拦截仅作用于本机，不能代替访问控制。

## PR 与 CI

- PR 前获取最新基线，核对上游、差异、待提交内容和候选 SHA，运行上述本地检查及专题验证。分支更新后重查，不能沿用旧 SHA 的结论。
- [PR Checks](../../.github/workflows/pr-check.yml) 监听目标为 `dev`、`master` 的 PR 和手动触发。权限为只读内容，不传递仓库秘密。PR 检查合并候选树，另对事件中的 base 与 head 检查传入历史。PR 和手动运行都单独执行目录全量审计，再运行仓库检查。手动运行通过 `--history HEAD_SHA` 检查完整可达历史，并对三项共享门禁执行 `--range 0 HEAD_SHA`，覆盖各自基线之后的提交。晋级仍须核对真实 PR 事件的结果。
- `Repo Hygiene` 承担仓库检查和治理回归。`Candidate Quality` 是唯一稳定的必需检查名，始终评估依赖，要求每项均成功。失败、取消、跳过和缺项不能当作通过。新增组件须同步依赖、回归和本页。
- 合并前复核 PR 目标、最新 head SHA、基线、实际检查来源及结论、未解决讨论、合并方式和授权范围。涉及工作流或钩子时专门审查检查器自身。通过门禁不等于实验验收。

## 回流

获授权合并后，先确认实际 merge SHA、父提交与两端树差异。工作区干净且 `dev` 已跟踪远端时，按下列顺序同步。每步失败即停，避免向未复核的分支推送。

```sh
git fetch origin
git switch dev
git merge --ff-only origin/dev
git merge --ff-only origin/master
git merge-base --is-ancestor origin/master dev
git push origin dev
git fetch origin
git merge-base --is-ancestor origin/master origin/dev
git rev-list --left-right --count origin/master...origin/dev
```

最后一行左侧必须为 0。纯快进且无人追加时两侧均为 0。若发生分叉，核对是否有并发提交、紧急修复或 rebase merge。确认归属与合并范围后用普通 merge 保留历史。冲突或内容变化须重新验证，不能 reset、rebase 或强推共享分支。涉及恢复已合并改动时，走新增更正或 revert 的 PR。
