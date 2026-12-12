# 工厂登记表与每单记分

流程跑久了，规矩会散在技能、脚本参数和记忆里。这一页把三件量化工具收成机读总表：谁在干活、每道门怎么交接、每单花了多少轮次。

## 一张机读总表

`templates/factory.example.yaml` 是入口，一份文件登记四件事：

- **workers**：协调者、执行者、审查员各是谁、用什么模型、有什么限制（如对外发布和花钱必须等 owner 点头）。可以加更多执行者，校验器只要求三个必含角色在场且 id 不重复。
- **triggers**：完工信号、兜底定时这类触发器，登记名字、种类和投递去向。
- **stages**：14 道门逐门一项，每门写清 inputs、outputs、gate（过门条件）、script（绑定的脚本或 manual/owner）和 next。门与门用 next 串成一条链，校验器会沿链走到底，断链即 FAIL。
- **scoring**：记分账本路径与字段契约，必填和可选字段写死在表里。

改完登记表跑校验，逐条 FAIL 逐条修：

```bash
python3 scripts/factory-check.py templates/factory.example.yaml
# FACTORY_CHECK_OK
```

secrets 只登记名字、不登记值。

## 每单记分

交付时跑一条命令落账，账本是 append-only 的 JSONL：

```bash
python3 scripts/score-record.py --slug my-task --issue ISSUE-1 --date 2026-01-01 \
  --executor executor --model my-model --spec-rounds 1 --impl-rounds 1 \
  --blockers-total 0 --rework-rounds 0 --duration-min 45 --merged true --merge-sha abc1234
python3 scripts/score-report.py
```

汇总给出总单数、一次通过率（完工审 1 轮且零返工）、平均规格/完工轮次，并按执行者、模型、基准任务分组。重复记分会被拒绝，更正用 `--force` 追加一行更正记录，历史不改写。坏行会被计数并输出 WARN，不会静默吞单。

记分先手动跑，不进派单热路径。攒够数据后，换执行者、换模型、换档位之前先看账本，再决定。

## 红绿基准任务

`benchmarks/tasks.yaml` 定义三道可重放的小任务：修失败测试、给脚本加参数、写带负例的校验器。每道题有 `setup_cmd` 和 `verify_cmd`，验收标准写死：

- setup 之后、没做任务时，verify 必须非零退出（红）；
- 做完任务后，verify 必须零退出（绿）。

verify 测的是任务产出本身，不是仓库里已有的测试。换模型或档位时同题重跑，记分时带 `--benchmark <任务 id>`，汇总会单独分组对比。
