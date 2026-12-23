# SLRCC · Paper Reader v2

**沿着作者的行文，读懂每个实验为何出现，以及哪条证据改变了答案。**

只安装一个技能 `$paper-reader`。解读前先了解读者的学科，已有信息无需重复提供。课题可选，也可以直接说“按通用视角读”。同一篇文章可以结合临床、测序、组织成像、模型或理论解读。

全文精读覆盖正文和补充材料。可在聊天中阅读，也可生成离线 HTML 和 Markdown 证据清单。

1. **全文深度精读**。先提炼科学问题，再讲研究背景、研究思路、研究方法、主要结论、创新性、文章缺点、学科联系、研究启发、精读者的独立观点和可继续讨论的科学问题。独立观点和追问可以回查图表依据。
2. **逐图精读**。主图和补图的每个子图都按九问讲解，依次说明动机、上一步的疑问、方法原理、分组对照、指标、结果、结论、证据是否充分和后续动机。按正文首次引用顺序穿插图表和文字证据，重复引用回链，仅见于补充材料或图注的项目也要读。详见[精读指南](paper-reader/references/close-reading.md)。

## v2 的三项改进

1. **追溯作者为什么选这个靶点。** 同图只有几个候选时逐一说明，未进入下一步的候选也要交代。点击后续证据编号可回到对应图表。详见[候选与机制指南](paper-reader/references/selection-mechanism.md)。
2. **逐环判断机制证据。** 分别核查每一段关系及中介主张，标明模型、支持程度、反证与替代解释。判断与证据可以双向跳转。原文数字冲突时保留两处说法和出处。
3. **直接看子图。** HTML 只生成一份精读版，固定使用[方案 A](paper-reader/references/report.md)，白底、海军蓝标题、深青结论、赭黄边界、暗红冲突。每张子图保留原色及必要的共用图例，直接展示观察、判断和推断边界。点击“展开本图详解”可查看该图的完整九问，其他子图保持原样。打印和 Markdown 保留完整九问。

版本号 v2 指技能版本。调用名仍为 `$paper-reader`，新报告沿用第 4 版清单，已有清单可继续读取。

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

示例还保留了一处值得练习的图文冲突。图 1C 的点估计写作 −0.30，圆点却不在 −0.3 刻度上。报告分别记录原文数字、图形所见和需要回查的内容。不能把读图者猜测的数值换进原图。

另一篇[虚构短文](examples/selection/source.md)并列三个候选信号。作者只在第二批读者中核对 A 的方向。报告保留 B、C 的去向，标出表格的 +3 和正文的 +4，并分别判断“两批变化同向”和“A 导致反应变慢”。

## 安装

从**要使用的分支**下载源码，将完整的 [paper-reader](paper-reader/) 目录复制到 Codex 的个人技能目录。默认位置为 `~/.codex/skills/paper-reader/`，Windows 通常是 `%USERPROFILE%\.codex\skills\paper-reader\`。如果自定义了 `CODEX_HOME`，使用其下的 `skills` 目录。确认 `paper-reader/SKILL.md`、`agents/`、`references/`、`scripts/` 在同一层。已有同名技能时先另存原版，不要把新旧目录叠放。重新打开客户端后在新会话中调用。

无需把仓库的测试和样例目录一起安装。问答只需阅读指令。生成报告用 Python 3.10 或更高版本，图像处理另需 Pillow。直接渲染 PDF 时使用 Poppler 或 pypdfium2。可在独立虚拟环境里安装依赖。

```sh
python -m pip install "Pillow>=10" "pypdfium2>=4"
```

## 三种用法

- `$paper-reader 这篇论文作者真正要问什么？用一句话概括，指出引言依据和能区分两种解释的关键证据。`
- `$paper-reader 逐个讲 Figure 2 的 A 到 H。裁出每一张子图，说明比较、读数、方法、推断边界以及如何回答主问题。`
- `$paper-reader 我的方向是运动康复。请精读正文和补充材料，按行文讲每个子图，评议证据与课题启发，生成双语 HTML 和 Markdown 清单。`

只有标题或摘要时先说明可判断的范围。图谱、方法、综述、理论和定性文章沿用同一提问方法，根据证据形态调整，不虚构假设、图表或实验。

## 用示例检验安装

在**仓库根目录**运行，输出使用新目录。示例自带复核过的坐标和签名，供核验工具使用。处理自己的材料时必须根据实际图像重新标注与核对。

```sh
python paper-reader/scripts/panels.py preview examples/mixed/reading.json --out work/preview
python paper-reader/scripts/reader.py check examples/mixed/reading.json examples/mixed/audit.json
python paper-reader/scripts/reader.py build examples/mixed/reading.json examples/mixed/audit.json --out work/report
python paper-reader/scripts/reader.py verify examples/mixed/reading.json examples/mixed/audit.json --out work/report
python paper-reader/scripts/reader.py build examples/selection/reading.json examples/selection/audit.json --out work/selection
python paper-reader/scripts/reader.py verify examples/selection/reading.json examples/selection/audit.json --out work/selection
python -m unittest discover -s tests -v
```

打开 `work/report/` 与 `work/selection/` 目录中的 `report.html` 和 `ledger.md`。脚本只在本地处理提供的清单和图片，不联网检索论文，也不会自行推断科学问题。提问、原文判断、坐标定位与独立复核由阅读者完成。

## 修改和迁移

- [主入口](paper-reader/SKILL.md) · [科学问题提炼法](paper-reader/references/question.md) · [逐子图核对](paper-reader/references/panels.md)
- [报告格式](paper-reader/references/report.md) · [第 4 版字段](paper-reader/references/record.md) · [虚构示例](examples/mixed/)
- 原临床、生信和分流入口合并为一个技能。原有六类生信专题按需读取，基础与其他研究方法作为同一技能下的视角。新版的分图规则取代旧版只展示整图的限制。
- 第 3 版清单仍可读取，新建报告使用第 4 版。迁移时保留原文件，从原文补齐全文评议、分图九问及独立核对的段落引述次序。程序可检查缺项、顺序差异、切片和文件一致性，不能代替真实论文试读和科学评议。
