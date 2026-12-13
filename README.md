# SLRCC · Paper Reader

**先说清作者究竟想知道什么，再用每个分图检验答案。**

只安装一个技能 `$paper-reader`。一篇文章可以同时包含临床样本、测序、组织成像、模型和理论。读者先看到原文的知识缺口和一句主问，接着看到什么观察能区分不同解释、哪些证据最关键、哪些结论仍需保留。全文精读时生成离线 HTML 和 Markdown 证据清单。

## 读者会看到什么

以下例子使用[完全虚构的短文和图表](examples/mixed/source.md)。

> 老年人步行后力量恢复快慢与肌肉 R 信号的关系，能否仅由肌纤维类型比例不同解释？

这个问法保留了研究开始前的不确定性。只说“分析肌肉单核测序数据”会丢掉作者想区分的两种解释。直接写“R 如何导致恢复变慢”又会把方向和因果关系提前当成事实。

| 原文线索 | 它帮助回答什么 |
| --- | --- |
| 引言末段、摘要目的、方案 | 主问是作者明示的，还是根据文中不同线索重建的？ |
| 图 1A、表 1 | 哪些人进入比较？整体差别是否存在？ |
| 图 1B | 两组构成是否不同？ |
| 图 1C、D | 固定类型后差异还在吗？每一型的结果是否同样明确？ |
| 补图 S1A | 蛋白测量是否给出一致证据？是否用了独立样本？ |

每张编号图保留整图。每个分图在讲解旁有按原始像素截取的局部图，必要时另附共用图例。点图可以放大或还原，点证据编号可以在主问与分图之间往返。准确裁切依赖原图和目视复核。无法分清的区域保留整图定位和限制说明。

## 安装

从**要使用的分支**下载源码，将完整的 [paper-reader](paper-reader/) 目录复制到 Codex 的个人技能目录。默认位置为 `~/.codex/skills/paper-reader/`，Windows 通常是 `%USERPROFILE%\.codex\skills\paper-reader\`。如果自定义了 `CODEX_HOME`，使用其下的 `skills` 目录。确认 `paper-reader/SKILL.md`、`agents/`、`references/`、`scripts/` 在同一层。已有同名技能时先另存原版，不要把新旧目录叠放。重新打开客户端后在新会话中调用。

无需把仓库的测试和样例目录一起安装。问答只需阅读指令。生成报告用 Python 3.10 或更高版本，图像处理另需 Pillow。直接渲染 PDF 时使用 Poppler 或 pypdfium2。可在独立虚拟环境里安装依赖。

```sh
python -m pip install "Pillow>=10" "pypdfium2>=4"
```

## 三种用法

- `$paper-reader 这篇论文作者真正要问什么？用一句话概括，指出引言依据和能区分两种解释的关键证据。`
- `$paper-reader 逐个讲 Figure 2 的 A 到 H。裁出每一张子图，说明比较、读数、方法、推断边界以及如何回答主问题。`
- `$paper-reader 精读正文和补充材料。追踪患者、测序样本与组织证据的关系，生成双语 HTML 和 Markdown 清单。`

只有标题或摘要时先说明可判断的范围。图谱、方法、综述、理论和定性文章沿用同一提问方法，根据证据形态调整，不虚构假设、图表或实验。

## 用示例检验安装

在**仓库根目录**运行，输出使用新目录。示例自带复核过的坐标和签名，供核验工具使用。处理自己的材料时必须根据实际图像重新标注与核对。

```sh
python paper-reader/scripts/panels.py preview examples/mixed/reading.json --out work/preview
python paper-reader/scripts/reader.py check examples/mixed/reading.json examples/mixed/audit.json
python paper-reader/scripts/reader.py build examples/mixed/reading.json examples/mixed/audit.json --out work/report
python paper-reader/scripts/reader.py verify examples/mixed/reading.json examples/mixed/audit.json --out work/report
python -m unittest discover -s tests -v
```

打开 `work/report/report.html` 与 `work/report/ledger.md`。脚本只在本地处理提供的清单和图片，不联网检索论文，也不会自行推断科学问题。提问、原文判断、坐标定位与独立复核由阅读者完成。

## 修改和迁移

- [主入口](paper-reader/SKILL.md) · [科学问题提炼法](paper-reader/references/question.md) · [逐子图核对](paper-reader/references/panels.md)
- [报告格式](paper-reader/references/report.md) · [第 3 版字段](paper-reader/references/record.md) · [虚构示例](examples/mixed/)
- 原临床、生信和分流入口合并为一个技能。原有六类生信专题按需读取，基础与其他研究方法作为同一技能下的视角。新版的分图规则取代旧版只展示整图的限制。
- 旧版清单缺少原文提问依据、证据反向链接和裁片核对。保留原文件，按原文迁移。不要只改版本号。程序验证结构、切片和文件一致性，不能代替真实论文试读和科学评议。
