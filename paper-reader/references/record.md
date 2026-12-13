# 读稿和独立复核的数据约定（第 3 版）

只在制作 HTML 报告时需要。普通精读问答不必填表。两份文件均为 UTF-8 JSON，不允许重复键、空占位符或 HTML 标记充当内容。标识以英文字母开头，后接字母、数字、点、短横线或下划线。所有大类的 `id` 在整篇内唯一。`at` 写为 `来源ID#原文位置`，例如 `P#p.5 Fig.2C`。定位到页面、段落或图表，不能只写“见文章”。

## reading.json

顶层包括 `schema_version: 3`、`mode`、`paper_id`、`title`、`citation`、`sources`、`questions`、`figures`、`evidence`、`methods`、`bridges`、`passages`、`absent`、`review`。数组即使为空也保留。模式可用 `full`（所需材料完整）、`partial`（材料或解释受限）、`demo`（纯虚构演示，不得用于真实论文）。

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

### methods[] 方法与 bridges[] 证据衔接

每个独立分析记录 `id, name, at, purpose, input, principle, unit, output, audit, parameters`。audit 交代假设、材料一致性、偏倚或复现限制。每个参数分别写 `name, statement, methods, legend, impact`，依次说明名称、原文设定、方法与附录出处、图注或表注出处、影响。参数确实不适用时用空数组和 `no_parameters` 说明。应报未报时明确登记，不得以空表规避。每个方法至少由一项证据引用。

bridges 每项有 `from, to`（证据 ID）、`overlap`（样本或数据重合）、`link`（承接关系）、`limit`（限制）。在不同领域之间核查材料、单位与推断。单一证据里的多个视角由 interface 接续；其他未连接的领域用 bridges 说明，包括无法衔接的原因。单一领域也可以用 bridges。

### passages[] 原文单元、absent 和 review

每段按原文顺序填 `id, section, at, original, zh, comment, evidence`。section 为 abstract、results、discussion、conclusion 或 body。comment 分开说清作者的论点和证据，evidence 是有关证据 ID 数组。结果段必须有对应证据。原文受限时改用 `summary, restriction` 两个字段替代 original 和 zh，模式为 partial。

absent 是对象，为前四类中确实没有单元的每一类给出原因，齐全时填 `{}`。没有固定章节的文章可用 body 保留全部论证，并注明原文结构。review 是对象，含 `consistency, innovation, citations, unresolved`，对应一致性复核、新增认识、引文核查和未决问题。

## audit.json

从原始材料独立重读后填写。用相同的编号规范独立列项，不得复制 reading.json 后声称复读。复核程序匹配字段内的标识与顺序。两次盘点有差异，回到来源判定。

| 键 | 结构 |
| --- | --- |
| schema_version, paper_id, reread | 版本 3、同一论文标识、说明第二遍实际检查的来源与发现 |
| sources | 来源 ID → 阅读状态 |
| questions | 每个主问的 ID → 不重复的原文线索 at 数组，按字符串升序 |
| figures | 整图 ID → 全部分图标签，按阅读顺序排列 |
| supplement | 补图整图 ID 和补表 ID 合并后按字符串升序列成数组，空时填 [] |
| evidence | 证据 ID → [kind, at, 领域名1, 领域名2, …]，领域按英文字母升序 |
| methods | 方法 ID → 逐个参数名称，按出现顺序排列 |
| passages | 章节名 → 段落 ID 数组，五个章节键都要有，空章节填 [] |
| bridges | 由 [from, to] 构成的数组，先按 from 再按 to 升序 |
| crops | 每个实际切片 ID → {"signature":"预览给出的完整签名","note":"逐张目视复核的具体所见"}，没有切片则填 {} |

复核清单中没有的对象类用空字典或空数组，不要凭空设项目。`check` 会在不一致处指出项目。缺少可信原文、缺截图或不能完成逐图检查时，明确局部范围，切勿虚构复核签名。
