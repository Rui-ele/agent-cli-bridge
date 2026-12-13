# 用户实际在干什么活，以及对应的公开做法（2026-12-13）

目的：回答三个问题。用户用 Claude Code 主要干哪些活；这些活在公开资料里有没有成熟做法；据此分工规则该补什么。结论里已经落地的部分写进了本机的分工规则，对应的试验见[档位对照](../experiments/2026-12-13-code-review-effort-tiers.md)和[写法与检验](../experiments/2026-12-13-writing-rules-and-checks.md)。

分工：会话记录的提取、统计和全文由 CC 完成；逐条分类和四轮外部调研由 Astra（codex `gpt-6.3-astra`，`--effort high`，调研加 `--search`）完成，CC 核对后改写。核对到什么程度在各节和文末注明。

## 结论

1. 按「用户想拿到什么」分，他的工作以**决策链**为主：弄懂、调研、技术方案取舍、谁来拍板，这四类占发言的约 44%；纯执行约 11%。之前按项目领域分的那一版被用户否定。
2. 本仓库此前的对照实验测的都是代码审阅和读代码，没有覆盖占比最大的决策类工作。
3. 技术决策没有自己的流程。新定的流程是：主 agent 列分歧清单并核前提，一个模型查事实，一个模型写分歧卡片，再由查事实的那个模型挑刺；能在模型之间收敛的不上交，只把关键问题交给用户。
4. 公开实测不支持「让模型互相辩论出共识」，支持「让人看两边的论证」。所以流程里不合并两份论证，也不让模型讨论出共识。
5. 给人看的成稿，公开做法里成体系的是**写法**；让机器替人判断「读不读得懂」没有可靠办法。

## 1. 用户实际在干什么

### 依据和做法

- 材料：本机 Claude Code 的全部会话记录（2026-11-21 至 12-13，去掉委托工具自己的测试会话后约 300 个会话）。脚本提取用户的每条发言，按消息去重，去掉少于 30 字的短句和工具回执，得到 976 条；另有 96 份从主会话拆出去的子任务说明。
- 分类：CC 抽读约 140 条后定了 11 个标签，交 Astra 逐条打一个主标签（只读，`--context none`）。CC 验算了计数（合计 976 和 96），抽查 24 条，大体对，有少量归错。
- 原始发言含私有内容，不进仓库，这里只放计数。

### 第一版为什么错

第一版按项目领域分（工作文档、硬件、科研、个人 App……），而且只看了每个会话第一句的开头，那里多半是背景介绍。用户的原话是「很多是调研任务，调研同时服务于我的决策」「还有很多技术决策任务」「类别分得很差」。

### 按意图分类的结果

| 用户想要的东西 | 发言（976） | 子任务（96） |
| --- | --- | --- |
| 给别人看的文稿和口径 | 16.4% | 14.6% |
| 谁来定、还剩什么、不确定性溯源 | 16.4% | 7.3% |
| 技术方案取舍 | 13.5% | 8.3% |
| 执行（写代码、跑计算、测硬件） | 10.9% | 34.4% |
| AI 协作方式本身 | 10.8% | 3.1% |
| 弄懂一句话、一个机制 | 9.6% | 3.1% |
| 审阅核查 | 7.0% | 6.3% |
| 科研结果解读和故事线 | 4.3% | 4.2% |
| 个人学习和练习 | 4.2% | 11.5% |
| 调研，为了做决定 | 4.1% | 6.3% |
| 其他 | 2.9% | 1.0% |

- 「调研」单看偏低：发起调研只要一句话，后面围绕调研报告的十几句（重点不对、信息太杂）被算进了文稿类。
- 拆出去的子任务里执行占三分之一，说明执行类的活多数已经被拆走，主会话里留下的主要是判断。
- 用户对结果呈现方式反复提的要求（只数明确措辞，保守）：降低阅读负担 14 次、交代来龙去脉 11 次、说明不确定性怎么消除 7 次、给出判定条件 5 次、直观对比 5 次、点明关键分歧 3 次。用户后来补充，「分歧点」主要出现在技术决策里。

## 2. 决策类工作的公开做法

Astra 调研，CC 确认了 13 个出处都能打开、标题对得上，在 Khan 等的摘要里核对到 88%；其余数字没有逐条核对。

### 怎么把分歧点找出来

- [Double Crux](https://www.rationality.org/files/CFAR_Handbook_2021-01.pdf)：从表面争议往下找一个更底层的前提，它一变两边都会改主意，写成「如果 X 就选甲，否则选乙」。没有找到它提高决策准确率的实测。
- 竞争性假设分析（ACH，见 Heuer 的 [Psychology of Intelligence Analysis](https://www.cia.gov/resources/csi/static/Psychology-of-Intelligence-Analysis.pdf)）：证据和选项列成矩阵，删掉对哪个选项都说得通的证据，再问关键证据要是错了结论变不变。
- Switching values（英国财政部 [Green Book](https://www.gov.uk/government/publications/the-green-book--2/the-green-book-2026)）：报告关键变量到多少时首选会输给次选。
- Team A / Team B（[Tradecraft Primer](https://www.cia.gov/resources/csi/static/Tradecraft-Primer-apr09.pdf)）：两队各写最强论证，第三方质询。

### 技术决策怎么留下取舍

- [Rust RFC 模板](https://github.com/rust-lang/rfcs/blob/main/0000-template.md)的 Rationale and alternatives 一栏问三件事：为什么这个设计最好、别的为什么落选、不做会怎样。
- [MADR](https://adr.github.io/madr/) 有 Considered Options；[Google 设计文档的经验总结](https://www.industrialempathy.com/posts/design-docs-at-google/)有 Alternatives considered，并把只写实现步骤列为反例。最早的 [ADR 模板](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)没有单列落选理由。
- 一篇[用 LLM 评估 4316 份开源 ADR 的研究](https://arxiv.org/abs/2609.07375)报告，多数记录的 Considered Options 缺失或错位。CC 只核对了论文存在和标题。

### 多个模型做决策支持的实测

- 同一个数学题库上，两轮辩论对独立多数票：[Du 等](https://arxiv.org/abs/2305.14325) 85% 对 81%，[Choi 等](https://arxiv.org/abs/2508.17536) 88.7% 对 94%；[Wynn 等](https://arxiv.org/abs/2509.05396)在另一题库上辩论后从 51.8% 降到 43.6%。
- [Khan 等](https://arxiv.org/abs/2402.06782)：人类裁判看不到原文、只看两个模型辩论时，判对率从 60% 升到 88%。
- 这些都是有标准答案的题，不能直接推到开放的技术决策上。

### 落到流程上

- 每个分歧一张卡片：分歧、选项、成因（能写成条件句就写）、只列能分出胜负的证据、能量化时给临界值、推荐和落选理由、状态。
- 草案由 Astra 审过一轮（只读，`--context none`，50 秒），6 条必须先修全部采纳，例如：该别人定的事模型无权定；用户原话里的错误前提会被整条链沿用，主 agent 要先核；写卡片的模型失败时不能自动改派给负责挑刺的那个模型。

## 3. 给人看的成稿的公开做法

Astra 调研，CC 确认了 15 个出处能打开；桥接推理和无关细节两篇论文被出版社网站拦住，没有核到原文。

### 四类问题的成因

- 逻辑断层：[桥接推理](https://doi.org/10.3758/BF03199586)，作者省掉因果环节，读者要靠自己的知识补。
- 概念凭空出现：[知识的诅咒](https://stevenpinker.com/files/pinker/files/the_source_of_bad_writing_-_wsj_0.pdf)，作者想象不出读者不知道什么。
- 抓不住重点：无关细节会拉低理解成绩（[元分析](https://doi.org/10.1007/s10648-025-10099-z)，报告称 50 项研究里小幅下降）。
- 反复解释：模型写长文时跨节重复能测出来（[LongEval](https://arxiv.org/abs/2502.19103)）。另有一篇[反复改写逐轮丢事实的研究](https://aclanthology.org/2026.emnlp-main.2472/)，和「少交接、不让第三个模型压缩改写」的经验一致。

### 写法

- 金字塔原理（[Minto](https://www.barbaraminto.com/concept)）：先给总判断，再分组列理由。
- [Gopen 与 Swan](https://www.gatsby.ucl.ac.uk/~pel/misc/gopen_swan.pdf)：句首放读者已知的信息，句末放新信息。
- [Context–Content–Conclusion](https://doi.org/10.1371/journal.pcbi.1005619)：每段先交代问题，中间给新内容，末句说它意味着什么。
- [Google Technical Writing](https://developers.google.com/tech-writing/one/words)：新术语就地定义，全文用同一个词。
- [Assertion–Evidence](https://writing.engr.psu.edu/ae_comprehension.pdf)：汇报页标题写成完整的主张，下面放证据。这一条有一项对照实验，其余四条是专家经验。
- 金字塔主张先答，Context–Content–Conclusion 主张先铺背景。这里的处理是全文层面先答，节内先交代背景。

### 检验

- 有实测支持的是让真人读：[Plus-Minus Method](https://ris.utwente.nl/ws/portalfiles/portal/5534420/00722086.pdf) 让读者沿文标出顺和卡的地方再逐处访谈，按反馈改写的 6 份手册里 3 份理解成绩明显提高。
- [反向提纲](https://owl.purdue.edu/owl/general_writing/the_writing_process/reverse_outlining.html)、出声思考、[复述测试](https://digital.gov/guides/plain-language/test/paraphrase-testing)是通行做法，没有找到对照实验。
- 让模型扮演无背景读者：有[多 agent 改写摘要的研究](https://aclanthology.org/2026.acl-long.2/)，也有一篇[预印本](https://arxiv.org/abs/2608.30033)报告只靠角色提示的模型答题接近满分、真实小学生平均 68.7%。后者是单篇预印本，但足以让我们不把「模型说读得懂」当证据。

## 未核实

- 分类只抽查了 24 条；各类之间有混淆，最容易混的是文稿和责任边界、方案取舍和弄懂、调研和方案取舍。
- 呈现要求的次数是按明确措辞数的，隐含的说法没有计入。
- 外部调研里，除上面写明核对过的两处数字外，其余数字都来自 Astra 的报告，CC 只确认了链接能打开。
- 新流程里「写卡片的模型能续接同一会话修改」是推测，没有实测。
- 技术决策流程本身还没有在真实任务上跑过。
