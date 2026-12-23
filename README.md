# SLR-PAPERREAING-PRO

**读懂一张子图，也看清它怎样改变整篇论文的结论。**

[产品介绍和安装](https://reslrr.github.io/SLRCC/pro/) · [直接下载 ZIP](https://reslrr.github.io/SLRCC/pro/SLR-PAPERREAING-PRO.zip) · [打开虚构示例](https://reslrr.github.io/SLRCC/pro/demo.html) · [技能目录](slr-paperreaing-pro/)

这是一个采用 [Agent Skills 格式](https://agentskills.io/specification) 的论文精读技能。给它正文、补充材料和已有的高清图集，可以只追问一个结论，也可以生成可离线阅读的双语报告和完整的 Markdown 证据清单。图表和解读可相互跳转。

## 安装

从下列三种方式中选择一种。项目分支已从 `v2` 改名为 `SLR-PAPERREAING-PRO`，技能目录和调用标识为 `slr-paperreaing-pro`。

### 复制给 Agent

把下列请求粘贴到可以联网和管理项目文件的 Agent。先核对来源和目标目录，再确认执行。

~~~text
请按当前 Agent 支持的方式将这个技能安装到本项目。
https://github.com/RESLRR/SLRCC/tree/SLR-PAPERREAING-PRO/slr-paperreaing-pro
请保留完整目录，遇到同名技能先询问。安装后检查 SKILL.md 和配套文件，并告诉我如何调用。若无法自动安装，请给出适用于本客户端的导入步骤。
~~~

### 通过命令行

在项目目录运行 [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-add)，按提示选择目标 Agent 和范围。请先准备 Node.js 22.20 或更高版本和 Git。仅检查可用技能时在末尾加上 `--list`。

~~~sh
npx skills add https://github.com/RESLRR/SLRCC/tree/SLR-PAPERREAING-PRO/slr-paperreaing-pro
~~~

### 手动导入

[下载单技能包](https://reslrr.github.io/SLRCC/pro/SLR-PAPERREAING-PRO.zip)。支持 ZIP 导入的客户端可直接选择该文件。需要目录时，将解压后的整个 `slr-paperreaing-pro` 文件夹放入客户端指定的技能目录。确认入口 `slr-paperreaing-pro/SKILL.md` 与配套的 `agents/`、`references/`、`scripts/` 齐全。先备份同名旧版，刷新技能列表或新建会话后按所用工具的方式调用。

普通问答可以直接开始。生成离线报告需要 Python 3.10 或更高版本，处理图片还需 Pillow，直接渲染 PDF 需要 Poppler 或 pypdfium2。缺少依赖时可在独立 Python 环境中运行以下命令。

```sh
python -m pip install "Pillow>=10" "pypdfium2>=4"
```

## 第一次提问

```text
请用 slr-paperreaing-pro 按通用视角精读所附正文、补充材料和图集。先用一句话说清科学问题，再按正文首次引用顺序逐个讲主图和补图，核对图文分歧，生成带图表导航的离线 HTML 和 Markdown 清单。
```

也可以指定研究方向或问题。举例来说，“只讲图 2 的 A 到 H。作者为什么选择这个靶点？每个分图都回答九问，指出哪些替代解释还在。” 只提供摘要时，报告会注明材料范围。

## 阅读与导航

| 操作 | 用途 |
| --- | --- |
| 顶部“图表导航”或 `/` | 按图号、表号或关键词查找，选择字母直达子图 |
| “查看整图”或 `W` | 在原图中标出刚才的分图，点选另一区域进入解读 |
| 关联主图、相关补图 | 依据原图注明示的关系互相跳转 |
| “返回” | 恢复跳转前的阅读位置 |
| `←` 和 `→` | 按图注登记顺序切换同图的分图 |
| `[` 和 `]` | 按作者首次引用顺序切换，主图与补图可以交错 |
| “速览、精读、九问” | 看结论、看结果及边界、查看完整九问。可单独展开一幅图 |
| “Aa” 与图片查看器 | 调整字号和图文布局，在大图中缩放、平移或选择子图。窄屏自动上下排列 |

仅含表格和文字的报告使用行文索引。有图的 `report.html` 内嵌原图、切片、样式及固定导航脚本，离线即可阅读。禁用脚本时仍有静态图表链接。打印与 `ledger.md` 保留完整九问。阅读器不主动联网，只有手动打开来源链接才需要访问外部站点。

## 读到什么

- **全文评议**涵盖科学问题、研究背景、研究思路、方法、结论、创新、局限、学科联系、研究启发、独立判断与讨论问题。
- **逐图九问**依次解释动机、前一步的疑问、方法原理、分组对照、指标、观察结果、支持的结论、证据边界和下一步。参阅[精读指南](slr-paperreaing-pro/references/close-reading.md)。
- **追溯候选与机制**保留未入选项的去向、各环节的证据强度和替代解释。图表与正文不一致时就地列出两种说法。参阅[评议指南](slr-paperreaing-pro/references/selection-mechanism.md)。

## 样例和复核

[样例一](examples/mixed/source.md)是虚构的肌肉恢复研究。图 1C 的点估计标注和圆点位置不一致，可用于练习图文核对。[样例二](examples/selection/source.md)用无图材料演示候选去向和机制判断。示例均为教学数据。

从本仓库根目录运行以下命令。每次构建使用尚不存在的输出文件夹。

```sh
python slr-paperreaing-pro/scripts/panels.py preview examples/mixed/reading.json --out work/preview
python slr-paperreaing-pro/scripts/reader.py check examples/mixed/reading.json examples/mixed/audit.json
python slr-paperreaing-pro/scripts/reader.py build examples/mixed/reading.json examples/mixed/audit.json --out work/demo
python slr-paperreaing-pro/scripts/reader.py verify examples/mixed/reading.json examples/mixed/audit.json --out work/demo
python -m unittest discover -s tests -v
python tools/build_product.py --out work/product
```

产品页的源码在 [site](site/)。构建器只打包正式技能文件和仓库内指定的虚构样例，生成可直发的单文件 HTML、ZIP、示例报告与校验信息。不会扫描用户的论文目录。

脚本从阅读清单和独立复读记录生成结果，负责结构、图片和文件一致性校验。科学问题、图像边界、证据含义和机制判断都需要回到原文复核。新报告使用第 4 版清单，仍可读取第 3 版历史记录。导航扩展字段是可选项。

[主入口](slr-paperreaing-pro/SKILL.md) · [提炼科学问题](slr-paperreaing-pro/references/question.md) · [切片复核](slr-paperreaing-pro/references/panels.md) · [报告规范](slr-paperreaing-pro/references/report.md) · [字段约定](slr-paperreaing-pro/references/record.md)
