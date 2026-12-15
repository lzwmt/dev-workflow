[中文](README.md) | [English](README.en.md)

# dev-workflow

一套让 AI 编程 agent 不跳步、不自审自批、交付可核查的开发工作流。

装上之后，你对 agent 说一句「用 dev-workflow 做 X」，它就会按固定门禁走完：写规格、先审规格、等你批准、冻结、复述确认后才写代码、换一个上下文审完工、按清单逐条验收、等你批准才合并。你只在两个地方拍板：批规格、批合并。

## 它有什么

- **7 道硬门禁**：规格审、owner 批规格、冻结、复述放行、完工审、accept 验收、owner 批合并，缺一不许往下
- **轮次有硬顶、特批有上限**：规格审 1 轮、完工审 2 轮封顶；owner 特批的额外修复轮每单最多 2 回（两段合并计数），再往后只剩砍范围合入／不合入关单／挂起三选
- **审查报告机器绑定、必达**：报告须以代号／冻结哈希／单号／版本哈希任一令牌绑定到派单才算数；送审守护盯到报告落盘为止，审查员卡住自动解卡、缺失自动补派
- **验收矩阵带反例**：每条判据必须配一个故意写错的反例并断言其失败，证据清单随规格一并冻结，清单校验脚本机检把关
- **三种通道自动分流**：新功能走全流程，线上 bug 走分诊→评估→修→验→复盘，小改动走微改通道
- **模板齐全**：规格、验收清单、简报、决策页、审查简报、交付报告，开箱即填
- **零依赖可跑**：不需要任何外部服务；两个小脚本只做对账——冻结哈希防偷改规格，清单校验防空清单
- **不挑 agent**：Claude Code、Codex、Cursor、pi 等能读 SKILL.md 的 agent 都能用
- **完工信号不靠运气**：电平触发＋事件账本待确认＋快照快报，执行者完工十几秒内就能被发现，没人接手会一直提醒（见 [references/watching.md](references/watching.md)）
- **协调者直达通信**：派单登记协调者坐标，复述/完工/报告落盘信号双投协调者本人，不靠第三方中转唤醒；投递失败立即报警
- **审查运行器可选**：可见窗口或无头运行同一审查契约，完成只认报告落盘；模型默认用审查工具自己的默认模型，可按轮指定并留痕；复核命令一律套超时
- **脚本随技能分发**：派单/送审/合并脚本路径相对化、副本同步可校验；合并支持任意仓库的通用模式；协调者在目标机本机时走本机模式，不绕 SSH 跳自己
- **复述锚点附录**：派单时由检查脚本生成锚点附录随简报下发，复述逐字带入附录节，差异正文只讲疑问——机检要查的词先摆在明处，不再误报
- **工厂登记表与每单记分**：一张机读总表登记谁干活、14 道门怎么交接，每单交付记分落账（一次通过率、平均轮次、按执行者/模型分组），基准任务红绿验收可重放对比（见 [references/factory-registry.md](references/factory-registry.md)）
- **探索通道**：方向未定、须先看方案再拍板时，协调者并行派多个 worker 出方案（agy /swarm、Claude Code、pi 任选，协议与 agent 解耦），产出排名+推荐+三类标记的决策材料，不合并、选定后回主线（见 [references/exploration-channel.md](references/exploration-channel.md)）
- **可选扩展**：审查、账本、执行三处都是接口，想要双审、GitHub Issues、Linear、多 agent 并行再接 adapter

## 安装

```bash
git clone https://github.com/lzwmt/dev-workflow ~/.claude/skills/dev-workflow
# 或在仓库内：./install.sh
```

把 `config.example.yaml` 复制为项目里的 `config.yaml`，不填也能跑（默认单 agent + 本地账本 + 另开上下文审查）。

## 使用

在你的项目里对 agent 说：

> 用 dev-workflow 给这个项目加登录功能

两个入口指令（`skills/` 下的薄入口技能）：新需求用 `dev-new`（走主线全流程），修 bug 用 `dev-bug`（走 bug-fix 五步）。

详见 [examples/mini-project/](examples/mini-project/)：一个小功能从规格到合并的完整样例。

## 目录

- `SKILL.md` — 核心流程（给 agent 读）
- `templates/` — 核心 6 个模板；`templates-optional/` — 其余场景模板清单
- `scripts/` — freeze-pkg、checklist-lint、restate-check
- `adapters/` — reviewer / tracker / executor 三个扩展接口
- `references/` — 可选门禁细则

## 许可证

MIT
