# 读稿和独立复核的数据约定（第 4 版）

只在制作 HTML 报告时需要。普通精读问答不必填表。两份文件均为 UTF-8 JSON，不允许重复键、空占位符或 HTML 标记充当内容。标识以英文字母开头，后接字母、数字、点、短横线或下划线。所有大类的 `id` 在整篇内唯一。`at` 写为 `来源ID#原文位置`，例如 `P#p.5 Fig.2C`。定位到页面、段落或图表，不能只写“见文章”。

## reading.json

顶层包括 `schema_version: 4`、`mode`、`paper_id`、`title`、`citation`、`reader`、`sources`、`questions`、`figures`、`evidence`、`methods`、`bridges`、`passages`、`absent`、`review`。顶层数组即使为空也保留。模式可用 `full`（所需材料完整）、`partial`（材料或解释受限）、`demo`（纯虚构演示，不得用于真实论文）。

SLR-PAPERREAING-PRO 沿用第 4 版数据格式。已有第 4 版清单仍可使用。下文新增的候选、机制、图文冲突和分图版式字段均可选，第 3 版不支持这些扩展。

### reader 读者视角

先了解学科再解读。在 `reader.discipline` 写用户给出的方向，跳过时写“通用视角”。`reader.project` 可选，只在用户提供且适合写进报告时简述课题。不要记录私密细节。下面是两个不同的示例。

```json
{"discipline":"通用视角"}
```

```json
{"discipline":"运动康复学","project":"老年人步行后的力量恢复"}
```

### sources[] 来源

每项含 `id, label, state, scope`。状态为 `read / partial / missing`。在 scope 中说明版本、访问或阅读范围和缺口。有公开来源可填 `url`，仅接受 http 或 https。缺失材料不能被引用为已读证据。来源至少有一项。

### questions[] 作者要回答的问题

每一问分别填下列字段，至少有一个主问题。

| 字段 | 含义 |
| --- | --- |
| id, role | 例如 Q1。角色为 main、sub 或 exploratory。后两者必须填 parent，指向一个主问 |
| ask | 读者能直接理解的完整问句，用问号收尾。不要写成结果的同义改写 |
| origin | explicit 为原文明示目的，reconstructed 为重建，tentative 为暂定 |
| known, gap, distinguish | 主问必填。分别写已知、具体分歧、什么观察或比较能区分可能答案 |
| anchors | 原文线索数组，含 kind（aim、gap、design、clue、claim）、at、format（quote 或 paraphrase）、text。引语必须可逐字核对 |
| ambiguity | 重建或暂定时必填。写另一种解释、尚缺的出处与选择依据 |
| hypothesis | 有作者明示的预期时填写，单独保留方向 |
| answerable | 设计可以回答的范围，独立于作者的愿望 |
| author, verdict, limit | 作者怎样说、证据实际能答到哪里、仍不能排除什么 |
| key | 非空证据 ID 数组。每项须以非背景关系反向关联这一问 |

明示目标至少有 aim 依据。重建要有两个独立位置，至少一处为目标、缺口或设计线索。不能仅凭结论反推主问题。材料不足时采用暂定归纳和 partial。实在无法确定时直接给限定范围的问答。

### figures[] 整图与 evidence[] 独立证据

整图字段为 `id, label, at, supplement, alt, synthesis, image, size`。supplement 用布尔值。alt 说明可见内容，synthesis 说明合并解读。image 为相对 reading.json 的本地 PNG 或 JPEG，size 是真实显示方向的像素宽高数组。可用 shared 字典定位共用图例。无法取得整图时仅在 partial 下用 missing 说明替代 image、size。详见 [分图示例](panels.md)。

证据至少一项。每项必填：

- `id, kind, label, at`。kind 取 panel、table、result、argument、method_only。分图另填 `figure`（整图 ID）、`crop` 和单个原标签 label。表格另填布尔值 `supplement`。无图结果、论证或只有方法没有结果的项目也能独立登记。
- `purpose, comparison, unit, readout`。依次写本项具体追问、比较或所用材料、独立单位、怎样读这一项数据或推导。表格需说明行列、基准模型和参照，理论文章可以写命题对象与适用条件。
- `finding, interpretation, limit, next`。先描述观察，再写作者解读、推断边界与逻辑去向。最后一个项目说明如何回到主问题。没有数值不许编造。
- `domains` 是非空对象。每个键都对应一段针对当前证据的解释，可同时有 clinical、bioinformatics、basic、other。多个领域同项时还要有 `interface`，写明对象、分母或推断如何衔接。
- `methods` 是方法 ID 数组；若为空须给 `no_method` 解释为何无需或无法确定独立方法。
- `links` 是非空数组。每项有 `question, relation, why`。关系为 supports、challenges、limits、inconclusive、context 之一，分别表示支持、挑战、限定、不能区分、背景。why 写这项证据为何改变判断。同一证据对不同问题可有不同作用。method_only 不作支持或反驳的实证。

每个 `panel` 还须写 `previous, principle, controls, sufficiency` 四段独立文本。主图、补图、仅能定位而无法裁切的面板均按[九问](close-reading.md)处理。

| 顺序 | 对应字段 |
| --- | --- |
| 1 为什么做 | purpose |
| 2 前面留下的疑问 | previous，写出承接哪项发现或知识空白 |
| 3 方法与原理 | 引用的方法名或 no_method，加 principle 解释在本图如何得到读数 |
| 4 分组与对照 | comparison、unit 和 controls，区分参照组与实际对照 |
| 5 检测指标 | readout |
| 6 观察结果 | finding |
| 7 能得出的结论 | interpretation，区分作者主张与能支持的结论 |
| 8 证据是否充分 | sufficiency 给出有理由的判断，limit 说明尚存的解释 |
| 9 后续动机 | next，指向行文下一项或回到主问，推断理由时说明是重建 |

原文未报告、不适用或无法核实时写明具体原因与影响。图序与论证顺序分开记录。`evidence` 中同图的标签按图注盘点，讲解顺序由下文 `passages` 决定。

第 4 版另有两个可选字段。

- 任何证据项均可用 `conflict` 记录已核实的图文冲突。用非空文本并列原图与文字的具体说法、位置和影响。没有冲突时省略，材料缺失或一般推断限制写入 `limit`。
- 仅 `panel` 可写 `layout`。默认 `auto`，切片宽度至少为高度的两倍时通栏展示。密集显微图等可选 `wide` 指定通栏。此字段不进入复核清单，也不改变裁切签名。

### 图表导航的可选字段

整图清单按论文图号排列。同一整图下的 `evidence` 保留图注的标签顺序，供左右键切换。文章部分仍按 `passages` 首次引用顺序展开，方括号键沿这条顺序切换。常用编号如 `F1`、`F1A`、`S2`、`S2A`、`T1`、`TS1` 便于检索。既有清单可继续采用自定义 ID。第 3 版没有第 4 版的九问字段，不能补造不存在的回答。

- 补图图注若明确对应主图，可在该补图写 `"related_main": ["F2"]`。可列多项。第一项出现在顶部，全部关联可在侧栏和整图中找到。无可靠依据时不填，补图仍能返回自己的整图。只按图注登记，勿把编号相同当作关联。
- 未编号的图形摘要使用 `"graphical_abstract": true`。编号 GA 的旧清单默认按图形摘要显示。整图和分图的计数在清单中单独说明。
- 主要点击区域直接取自该子图的已核准 `crop.box`。只有某个 `shared` 区域含分立的附属读数，且能准确定位时，才在整图的 `navigation_regions` 里加区域。每项必须属于对应分图实际使用的图例，坐标为整图原像素且不得越出图例。一个区域只能对应一项。勿用图例遮挡相邻子图。含义不唯一的通用图例不建额外链接。

以下为局部数据示例。它假设 S2C 已经使用了名为 `right` 的图例且该图例包含此框。

```json
{
  "id": "S2",
  "related_main": ["F1"],
  "navigation_regions": [{"panel":"S2C","shared":"right","box":[900,230,1160,390]}]
}
```

新增导航字段不改变已有切片的像素或签名。改动原图、切片坐标、分图定位或所用图例时仍需重新预览。独立复核关联关系时，同步在 `audit.json` 写入下列键，未使用的可省略。

```json
{
  "figure_links": {"S2":["F1"]},
  "navigation_regions": {"S2":[{"panel":"S2C","shared":"right","box":[900,230,1160,390]}]}
}
```

### methods[] 方法与 bridges[] 证据衔接

每个独立分析记录 `id, name, at, purpose, input, principle, unit, output, audit, parameters`。audit 交代假设、材料一致性、偏倚或复现限制。每个参数分别写 `name, statement, methods, legend, impact`，依次说明名称、原文设定、方法与附录出处、图注或表注出处、影响。参数确实不适用时用空数组和 `no_parameters` 说明。应报未报时明确登记，不得以空表规避。每个方法至少由一项证据引用。

bridges 每项有 `from, to`（证据 ID）、`overlap`（样本或数据重合）、`link`（承接关系）、`limit`（限制）。在不同领域之间核查材料、单位与推断。单一证据里的多个视角由 interface 接续；其他未连接的领域用 bridges 说明，包括无法衔接的原因。单一领域也可以用 bridges。

### passages[] 原文单元和 absent

每段按原文顺序填 `id, section, at, original, zh, comment, evidence`。section 为 abstract、results、discussion、conclusion 或 body。comment 分开说清作者的论点和证据，evidence 是有关证据 ID 数组。结果段必须有对应证据。原文受限时改用 `summary, restriction` 两个字段替代 original 和 zh，模式为 partial。

正文和补充材料分别按行文录入。段内 `evidence` 依原文提及顺序列出，每段内同一 ID 只写一次。摘要的概述不改变讲解顺序。其他段落首次实质引用时展开细读，后续段落保留引用并在 comment 里说明新作用。没有相应段落的项按 `evidence` 中的次序附后，明确是补读。不要为了让图号连续而交换段落。

absent 是对象，为前四类中确实没有单元的每一类给出原因，齐全时填 `{}`。没有固定章节的文章可用 body 保留全部论证，并注明原文结构。

### review 全文评议

[十一项解读](close-reading.md)的第一项取自主问题 `questions`，其余内容按下表填写。除明确标为数组的字段外都写非空文本。把原文图号、段落或其他定位写进解释，保留关键反证。

| 角度 | review 中的字段 |
| --- | --- |
| 研究背景、思路、方法、主要结论 | background、reasoning、design、conclusions |
| 创新性、文章缺点 | innovation、weaknesses |
| 学科联系、研究启发 | connections、inspiration，结合 reader 的真实信息或通用视角 |
| 我的独立观点 | perspective，另用 perspective_evidence 给出非空证据 ID 数组 |
| 抛出问题 | discussion 为非空数组，每项写 question（问句）、evidence（非空证据 ID 数组）、distinguish（什么观察能区分解释） |
| 复核 | consistency、citations、unresolved 分别写一致性、引文核查和未决之处 |

例如，`review.discussion` 中的一项可以写成

```json
{"question":"两类纤维的组间差异真的不同吗？","evidence":["F1C","F1D"],"distinguish":"若两类的组间差值之差接近零，且区间足够窄，便不支持明显的类型差异。"}
```

### 候选筛选与机制判断（可选）

按[候选选择与机制证据指南](selection-mechanism.md)分别判断是否需要 `review.selections` 和 `review.mechanisms`。两者均为非空数组，缺少相应分析时省略相应键。每条记录的下列字段都必填。证据 ID 均指向 `evidence[].id`，引用数组按讲解顺序排列，数组内不重复。

**`review.selections[]`**　每项记录一次选择，同一来源证据最多一项。

| 字段 | 内容 |
| --- | --- |
| source | 起始证据 ID，可以是分图、表或其他证据。勿填文献来源 ID |
| rationale | 作者给出的选择依据和出处。未报告或材料受限时具体说明 |
| limit | 这次筛选仍不能区分什么 |
| candidates | 至少一个候选。每项填名称 `name`、原文观察 `observation`、取舍与去向 `decision`、后续证据 ID 数组 `followup`。同一来源内的名称去除所有空白后不能重复。无后续证据时填 `[]` 并在 `decision` 说明，不能把 `source` 自身列入 `followup` |

**`review.mechanisms[]`**　每项审查一条具体主张。不同模型的同一关系若需分列，将对象写进主张以示区别。

| 字段 | 内容 |
| --- | --- |
| claim | 可单独判断的主张，整篇不重复 |
| model | 适用对象、模型及条件 |
| status | `supported` 支持、`partial` 部分支持、`unresolved` 尚不能区分、`challenged` 有反证。此处的 `partial` 只描述该条主张 |
| evidence | 非空证据 ID 数组，包含与判断相关的支持、限制或反证。仅 `unresolved` 可全部引用 `method_only` |
| limit | 说明判断根据、适用边界和仍然成立的替代解释 |

以下是虚构的 `review` 局部字段。假定图 3A 展示候选，图 3B 只检测定位。

```json
{
  "selections": [{
    "source": "F3A",
    "rationale": "正文选甲继续定位，未说明舍乙取甲的依据。",
    "limit": "甲乙均在目标群富集，无法据此比较特异性。",
    "candidates": [
      {"name": "甲", "observation": "目标群信号较高。", "decision": "用于定位。", "followup": ["F3B"]},
      {"name": "乙", "observation": "目标群信号也较高。", "decision": "已读材料未见后续分析。", "followup": []},
      {"name": "丙", "observation": "另一群也有较高信号。", "decision": "未见作者用丙定位。", "followup": []}
    ]
  }],
  "mechanisms": [{
    "claim": "甲驱动目标群扩增",
    "model": "作者研究的组织样本",
    "status": "unresolved",
    "evidence": ["F3A", "F3B"],
    "limit": "表达和定位不能判定甲是驱动因素还是伴随标志。"
  }]
}
```

## audit.json

从原始材料独立重读后填写。用相同的编号规范独立列项，不得复制 reading.json 后声称复读。复核程序匹配字段内的标识与顺序。两次盘点有差异，回到来源判定。

| 键 | 结构 |
| --- | --- |
| schema_version, paper_id, reread | 版本 4、同一论文标识、说明第二遍实际检查的来源与发现 |
| sources | 来源 ID → 阅读状态 |
| questions | 每个主问的 ID → 不重复的原文线索 at 数组，按字符串升序 |
| figures | 整图 ID → 全部分图标签，按图注盘点次序排列 |
| supplement | 补图整图 ID 和补表 ID 合并后按字符串升序列成数组，空时填 [] |
| evidence | 证据 ID → [kind, at, 领域名1, 领域名2, …]，领域按英文字母升序 |
| methods | 方法 ID → 逐个参数名称，按出现顺序排列 |
| passages | 章节名 → 段落 ID 数组，五个章节键都要有，空章节填 [] |
| narrative | 按行文列出每个非摘要段落的 [段落 ID, 本段引用的全部证据 ID 数组]。后文再次提及也记，无引用填空数组。若有仅能补读的项，末尾另列 [null, 剩余证据 ID 数组] |
| bridges | 由 [from, to] 构成的数组，先按 from 再按 to 升序 |
| crops | 每个实际切片 ID → {"signature":"预览给出的完整签名","note":"逐张目视复核的具体所见"}，没有切片则填 {} |

上表中没有的对象类用空字典或空数组，不要凭空设项目。`check` 会在不一致处指出项目。缺少可信原文、缺截图或不能完成逐图检查时，明确局部范围，切勿虚构复核签名。

第 4 版复读时，另从原文独立追踪每项候选的去向，复判各条机制主张并查找图文冲突。下列三个顶层键仅在有对应记录时必填，无对应项时省略。核对程序检查标识和次序，具体理由、观察和限制仍需对照原文。

| 键 | 结构 |
| --- | --- |
| selections | `{起始证据ID: {候选名: [后续证据ID, …]}}`，各候选的后续 ID 按顺序列入，没有后续也须保留候选名和空数组 |
| mechanisms | `[[claim, status, [证据ID, …]], …]`，保留主张次序及各条证据次序 |
| conflicts | 所有含 `conflict` 的证据 ID，按字符串升序排列 |

上面虚构例子对应的复核片段如下。若另外在图 3B 核实了图文冲突，并在该证据中填写了 `conflict`，还应在复核清单顶层加入 `"conflicts": ["F3B"]`。

```json
{
  "selections": {"F3A": {"甲": ["F3B"], "乙": [], "丙": []}},
  "mechanisms": [["甲驱动目标群扩增", "unresolved", ["F3A", "F3B"]]]
}
```

例如，`audit.narrative` 如下时，首次讲解顺序为图 2C、补图 S1A、图 2A。R2 重提 2C，结尾另补读图 2B。

```json
[["R1",["F2C","S1A"]],["R2",["F2A","F2C"]],[null,["F2B"]]]
```

### 第 3 版迁移

旧版两份清单仍可一起读取，报告会提示缺少新版复核。升级需从原文补齐读者视角、全文评议、每个分图的新字段和独立的行文顺序记录，两份版本号一同改为 4。原始材料不足时保留旧版或注明局部范围。不要只改版本号。
