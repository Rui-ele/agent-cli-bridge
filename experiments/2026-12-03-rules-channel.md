# 作业规则随任务送达：实机通道测试

- 发起：维护者要求先确认「规则送达」这条通道是通的；主持会话（Claude Fable 5.2，Claude Code 桌面版）执行。
- 被测：分支 `feat/attach-rules-by-kind` 上的 `cc_delegate.py`（未安装到用户目录，直接从仓库运行）。
- 版本：codex-cli 0.171.0，agy 1.5.22，Python 3.10.2。

## 做法

`CC_DELEGATE_RULES_DIR` 指向一个临时目录，里面两份文件各写一句带暗号的规则：`base.md` 要求 summary 第一条原样写出暗号甲，`channel-test.md` 要求第二条写出暗号乙。任务说明里不出现暗号，只说「按你收到的作业规则作答，不要读文件、不要运行命令」。三个任务同时派出：

```bash
CC_DELEGATE_RULES_DIR=<临时目录> python3 baseline/cc-delegate/cc_delegate.py run \
  --to <接单方> --model <模型> --kind channel-test --context none --mode ro \
  --project-dir <工作目录> --task "<任务说明>"
```

## 结果（已核实：回执原文）

| 接单方 | 模型 | 后端 | 回执 `rules` | 暗号甲 | 暗号乙 | 耗时 |
|---|---|---|---|---|---|---|
| Codex | `gpt-6.2-sol`（high） | daemon | `base,channel-test` | 原样写出 | 原样写出 | 约 7 秒 |
| Codex | `gpt-6.2-astra`（high） | daemon | `base,channel-test` | 原样写出 | 原样写出 | 约 9 秒 |
| agy | `gemini-pro-orchestrator-neon` | `agy -p` | `base,channel-test` | 原样写出 | 原样写出 | 约 23 秒 |

三家都收到了通用规则和自定义类型的规则，并照规则做了。自定义类型名 `channel-test` 不在内置四种里，说明新增一种流程只需放一个文件。

## 没测的

- `--to claude`、Codex 的 exec 后端、agy 的 ACP 后端、`--caller codex`、写入模式、失败改派：只有离线测试（模拟 CLI）覆盖。
- 规则长、任务也长时，模型是否仍然照做。这次规则只有一句话，任务也只有这一件事。
- 每家只跑了一次。
