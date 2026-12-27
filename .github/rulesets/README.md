# 稳定主线保护

[master-protection.json](master-protection.json) 是供 GitHub REST API 使用的目标配置。`active` 描述应用后的状态。提交这份文件不会安装规则。以下操作仅用于获授权的仓库管理，不能从开发或 PR 授权推定。

## 从空仓开始

1. 复核仓库为 `laugh0608/RadishGenesis`、可见性、许可状态、现有规则和远端所有引用。若已有分支、标签或保护冲突，停止空仓流程，先审阅现有历史。空仓显示的默认名称可能为 `main`。
2. 按[初始化决定](../../docs/adr/0002-bootstrap-baselines.md)在 `dev` 保留唯一根和后续初始化提交。资产与体量策略须在后续提交写入真实根 ID。后接入的目录策略保留接入前的提交 ID。核对候选通过[本地检查](../../docs/governance/repository-governance.md)，首次推送前再次确认远端为空。
3. 仅在明确授权公开推送后，用 `RADISH_GENESIS_BOOTSTRAP=1 git push --atomic origin dev:refs/heads/master dev:refs/heads/dev` 从同一个已验证的 `dev` 顶端同时创建两条分支。钩子只允许这组创建请求，不能代替远端空仓核对。失败先读回，勿强推。
4. 获取远端引用，建立 `dev` 对 `origin/dev` 的跟踪，核对两条分支 SHA 一致。经授权把 GitHub 默认分支设为 `master`，再次读回，更新本地 `origin/HEAD`。仅开启 merge 与 rebase，关闭 squash 和合并后自动删分支。
5. 在默认分支已有工作流、Actions 可用后，手动运行 `PR Checks`。核对实际检查名恰为 `Candidate Quality`，来源为预期的 GitHub Actions，且对应预期提交。没有成功记录前不启用强制检查。

## 应用与核对

- 先读取规则列表及目标分支所有生效规则。核对管理员角色 ID、绕过范围和合并选项。保存旧设置和可恢复的请求字段于仓外，不提交响应中的个人或管理信息。
- 无同范围规则时才考虑新建。已有规则时核实来源、ID 和差异，获授权后精确更新。组织级规则不能通过本仓配置消除。
- 只保护 `master`，禁止删除和非快进，必须 PR、讨论全部解决，单人期审批数 0。管理员仅可在 PR 内例外处理。`Candidate Quality` 要求分支跟上基线，严格检查不豁免新建。模板按 context 绑定，实际来源须另核对，其他工作流不得复用同名 job。
- 合并方式与是否删除分支还须核对仓库设置。模板不强制来源分支名，晋级来源由评审确认。`dev` 不设强制规则。

以下为只读核对示例。须以有相应权限的身份查看，权限不足的返回不能证明未配置绕过者。

```sh
gh api repos/laugh0608/RadishGenesis --jq '{default_branch,allow_merge_commit,allow_rebase_merge,allow_squash_merge,delete_branch_on_merge}'
gh api --paginate repos/laugh0608/RadishGenesis/rulesets
gh api repos/laugh0608/RadishGenesis/rules/branches/master
```

## 验收与恢复

用获授权的测试 PR 观察未解决讨论、子检查失败、分支落后及重跑成功的实际表现。核对目标分支、候选 SHA、工作流事件和执行来源，记录例外。不得在稳定线尝试破坏性推送来测试保护。

如配置使正常 PR 受阻，先定位工作流、检查名称和叠加规则。需要恢复时，经授权按原 ID 还原先前配置或停用本次新建规则，读回确认，保留原因和修复记录。不得靠直推、临时绿灯或删除失败记录绕过。

2026-12-24 核对了 [Rulesets REST 字段](https://docs.github.com/en/rest/repos/rules#create-a-repository-ruleset)、[严格状态检查](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)和[工作流依赖语义](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idneeds)。远端实际执行需单独验证。
