# PCE CODEX 开发指令规范管理 V1.2

日期：2026-08-19  
最近原位合并修订：2026-09-08  
本次原位增补：2026-09-29，新增第 34 节“业务流程中心优先开发原则”；保留 V1.2 既有正文和保护门禁。  
版本：V1.2（持续生效；未建立并行版本）  
阶段：PCE CODEX Development Instruction Governance Standard V1.2（PCE CODEX 开发指令治理规范 V1.2）  
类型：GOVERNANCE DOCUMENT UPDATE ONLY（治理规范更新，仅修改规范文件）  
适用范围：Dev-PCE 后续全部 CODEX 设计、评审、准备、证据构建和实施指令  
规范权威：本文件是 PCE CODEX 指令结构、边界、归档和回读要求的唯一规范来源  
实施授权：NOT APPLICABLE；本文件不授权任何业务或技术实施  
升级来源：V1.1 完整母版；V1.2 新增 Risk-Based Review（风险分级审查）、自动升级触发、分级正文交付和审查质量指标；2026-09-08 原位合并《CODEX INSTRUCTION CONTROL & USER-VISIBLE ACCEPTANCE CONTRACT V1.0》  
## 1. 文档目的

本规范统一 PCE 项目中 CODEX 指令的生成、执行、验证、归档、回读和审查方法，防止指令依赖临时记忆、个人习惯或聊天上下文。 目标：
1. 保证开发质量、设计质量以及架构与治理基线一致；
2. 保证每个任务只有一个核心目标，授权范围可判断、可阻断；
3. 保证输出完整、可追溯、可回读，并可由 ChatGPT 和人工负责人直接审查；
4. 保证实施、数据写入和外部副作用均需明确授权，失败或未完成不得包装为 PASS。
## 2. 规范权威与适用原则
### 2.1 唯一规范来源

后续 PCE CODEX 指令必须引用本文件：
```text
D:\Dev-PCE\Source\docs\governance\PCE CODEX开发指令规范管理V1.2.md
```
聊天记录、个人模板、旧任务文本和模型记忆只能作为上下文，不能替代本规范。 发生冲突时优先级为：
```text
用户明确授权 → AGENTS.md/安全边界 → PCE 架构与专项规范 → 本规范 → 任务补充 → 历史聊天/个人习惯
```
更高层规则不能被本规范降低；当前任务也不能隐式扩大已冻结的业务或安全边界。
### 2.2 证据优先

任何“存在、完成、通过、未修改”判断必须基于文件、代码、数据库只读结果、测试或签发证据。禁止只根据文件名、聊天摘要或预期设计下结论。
### 2.3 授权显式

没有明确授权即视为不允许。Design Complete（设计完成）、Preparation Complete（准备完成）、Gate PASS（门禁通过）均不自动等于 Implementation Authorized（实施已授权）。
## 3. 已读取治理基线与经验来源
### 3.1 架构治理基线

| 实际路径 | 文件用途 | 关键原文 | 固化规则 |
|---|---|---|---|
| `D:\Dev-PCE\Source\docs\governance\PCE Business Action Contract V1 BAC-0架构签发报告.md` | 架构基线和实施授权边界 | “架构规则批准，不代表代码实施批准” | 架构签发与实施授权分离 |
| `D:\Dev-PCE\Source\docs\governance\PCE Business Action Contract V1 BAC-1架构与契约定义设计报告.md` | 设计任务和真实仓库证据 | `BAC-1 IMPLEMENTATION = NOT AUTHORIZED` | 设计报告不得实施模型/API |
| `D:\Dev-PCE\Source\docs\governance\PCE Organization Operating Model V2 OOM-4实施准入与验收门禁设计报告.md` | Gate 管理 | “任一 P0、证据或人工签发缺失，最终状态必须为 NOT READY” | Gate 必须证据化且不可豁免 |
| `D:\Dev-PCE\Source\docs\governance\PCE Organization Operating Model V2 OOM-4 Gate重新评估报告.md` | 文档修复后的重新评估 | “修复仅解除 Gate-1 的文档完整性阻断” | 单项修复不得自动扩展结论 |
### 3.2 CODEX 使用过程经验

| 过程文件 | 观察 | 固化经验 |
|---|---|---|
| `PCE Organization Operating Model V2 OOM-3.3.1主数据对象与系统能力映射设计报告.md` | 正式正文曾被 5 行状态摘要替代 | 禁止摘要覆盖正文；保存后必须完整回读 |
| `PCE Organization Operating Model V2 OOM-4.1.1组织模型Schema实施包设计报告.md` | 设计了 Schema/Migration，但保持未授权 | 设计包只定义未来实施，不创建 Migration |
| `PCE Organization Operating Model V2 OOM-4.1.2组织服务能力实施包设计报告.md` | 报告规模较大且包含多个能力面 | 长任务应拆分；行数上限是硬门禁 |
| `PCE Organization Operating Model V2 OOM-4.1.3组织管理页面实施包设计报告.md` | 页面依赖 Schema 和服务，当前 Gate FAIL | 前置条件不满足时必须停止，不用页面假实现补齐 |
| `PCE Organization Operating Model V2 OOM-4.1.4组织数据初始化与验收实施包设计报告.md` | 候选数据与正式事实严格分离 | 分析、候选、模拟不得写成正式业务事实 |
| Gate-2/3/4/5 解除准备报告 | Preparation Design 均 COMPLETE，但 Gate 均 BLOCKED | 准备完成不等于证据建立或门禁通过 |
| OOM-4 Gate 综合路线图 | Gate 要求实施证据，但正式实施未授权 | 使用 Controlled Evidence Build 解决授权闭环，不降低 Gate 标准 |
| `PCE Organization Operating Model V2 Controlled Evidence Build Authorization设计报告.md` | `Controlled Evidence Build Authorization = NOT GRANTED` | 只读取当前任务所需章节；执行与设计必须独立授权 |
| `PCE Organization Operating Model V2 Controlled Evidence Build Authorization评审与授权申请设计报告.md` | `Controlled Evidence Build Authorization Request Instance = NOT CREATED` | 单次指令只处理一个状态阶段，避免全链同时执行 |
| `PCE Organization Operating Model V2 OOM-4 Gate综合状态评估与解除路线图报告.md` | `Gate-2 Data = BLOCKED`；其余治理、技术、业务 Gate 同为 BLOCKED | Gate 评估应按门禁拆分，综合报告只消费冻结结论 |
### 3.3 V1.2 升级直接依据

| 实际路径 | 关键原文/事实 | V1.2 判断 |
|---|---|---|
| `D:\Dev-PCE\Source\docs\governance\PCE CODEX开发指令规范管理V1.1.md` | “禁止在同一次长响应中同时承担超长正文生成、完整回读和全量传输” | 保留归档回读，正文交付按风险分级 |
| `D:\Dev-PCE\Source\docs\governance\PCE Organization Operating Model V2 Controlled Evidence Build Authorization评审与授权申请设计报告.md` | “APPROVED 不表示证据构建已经 ACTIVE（执行中）” | 授权、Gate 和实施节点使用高等级审查 |
| `D:\Dev-PCE\Source\docs\governance\PCE Controlled Evidence Build Authorization Request Template设计报告.md` | 468 行；`Review Level` 尚未成为交付字段 | 长模板设计无需默认全文回传，但必须完整归档回读 |
## 4. CODEX 指令生命周期

完整生命周期：
```text
需求提出
↓
任务澄清与边界识别
↓
大任务拆解
↓
CODEX 指令生成
↓
基线文件读取与 Preflight（实施前检查）
↓
CODEX 受控执行
↓
结果验证与保护检查
↓
文档归档
↓
归档原文回读
↓
ChatGPT / 人工审查
↓
下一阶段决策或停止
```
任何阶段发现缺少授权、关键基线、输入文件或可恢复路径时，必须停止在当前阶段并输出 BLOCKED，不得跳到下一阶段。
### 4.1 生命周期状态

| 状态 | 含义 | 是否允许下一阶段 |
|---|---|---|
| DRAFT | 指令或报告未冻结 | 否 |
| READY FOR EXECUTION | 输入、边界和授权已确认 | 仅允许当前阶段 |
| IN PROGRESS | 当前任务执行中 | 否 |
| BLOCKED | 存在授权、证据或依赖阻断 | 否 |
| COMPLETE | 当前任务目标和验证完成 | 等待人工决定 |
| PASS | 指定 Gate 或验收通过 | 仅按规则申请下一阶段 |
| NOT AUTHORIZED | 未获实施权限 | 否 |
## 5. 标准 CODEX 指令结构

所有正式指令必须按以下顺序编写：
| 顺序 | 章节 | 强制内容 |
|---:|---|---|
| 1 | 任务名称 | 系统、模块、阶段、唯一目标；禁止“继续处理”等模糊名称 |
| 2 | 任务性质 | Stage、Type、当前允许状态、明确不是哪些阶段 |
| 3 | 背景与事实基线 | 当前任务所需已确认事实；不能替代真实文件读取 |
| 4 | 唯一目标 | 一个核心问题和一个主要结果；支撑章节不能变成多个实施阶段 |
| 5 | 必须读取文件 | 路径、文件名、用途、需要确认的事实 |
| 6 | 允许范围 | 本阶段可执行动作；未列明的高影响动作默认禁止 |
| 7 | 禁止事项 | 代码、数据库、Migration、API、页面、权限、Workflow、数据、副作用、下一阶段 |
| 8 | 核心任务 | 每项输入、判断、输出和停止条件 |
| 9 | 输出要求 | 文件名、绝对路径、格式、行数、必含章节、正文回传要求 |
| 10 | 保护要求 | 第 14 节统一模板和专项保护对象 |
| 11 | 结束状态 | COMPLETE/PASS/BLOCKED、保持不变的 Gate、未授权阶段、立即停止 |
## 6. 基线阅读管理规范
### 6.1 核心基线

每个任务按适用范围读取：
| 基线类别 | 典型文件 | 适用条件 |
|---|---|---|
| 架构 | BAC、OOM、ERP 架构与运行边界 | 所有架构、服务和跨模块任务 |
| Runtime | Runtime 职责规范、运行层文件职责规范 | Provider、Runtime、页面、流程任务 |
| Permission | PCE-BUSINESS-ACTION-PERMISSION、AuthorizationService 报告 | 任何读写动作或权限展示 |
| Schema | Schema 规范、目标模型报告、Migration 设计 | 数据结构或模型任务 |
| Workflow | Workflow Runtime 和流程治理规范 | 审核、批准、任务、状态任务 |
| Acceptance | 真实运行验收规范、Gate 报告 | 任何 COMPLETE/PASS 判断 |
| Module | 采购、SCM、Finance 等专项保护报告 | 涉及相邻业务对象时 |
### 6.2 当前任务基线

在核心基线之外，只增加直接支撑当前目标的设计、实施、整改、验收和保护报告。
禁止为了减少时间随意删除关键基线，也禁止无差别读取全部历史文件造成判断污染。
### 6.3 阅读证据

正式报告必须列出：实际读取路径、文件用途、关键原文或结构化摘录、判断依据。
仅写“已检查”“已读取”不合格。
### 6.4 文件缺失或命名不一致

必须先使用仓库文件搜索确认真实路径。找不到时输出 MISSING 和影响，不得凭历史聊天重建原文或假定文件存在。
### 6.5 Context Management（上下文管理）

CODEX 任务必须主动控制读取、推理和输出规模。标准路径：
```text
任务目标明确
↓
读取最小必要基线
↓
完成单一任务
↓
验证与归档
```
禁止无目的读取全部历史文件、重复加载已经冻结但与当前判断无关的报告，或把整个项目历史作为默认上下文。
已经读取的文件只有在内容可能变化、任务要求重新核验或需要精确原文时才重新读取；历史聊天摘要不能替代当前活动基线。
### 6.6 基线文件分层

| 层级 | 定义 | 读取规则 |
|---|---|---|
| Level 0 | CODEX 核心规范基线 | 每个正式 CODEX 任务必须读取当前活动版本 `PCE CODEX开发指令规范管理V1.2.md` |
| Level 1 | 阶段基线 | 只读取当前阶段最新冻结文件；OOM 读取 OOM 冻结基线，Controlled Evidence 读取相应冻结基线 |
| Level 2 | 专项基线 | 只读取当前目标直接依赖的模型、服务、页面、数据、Gate 或保护文件 |
规则：没有明确依赖，不读取。旧版本只在版本差异、追溯或修复任务中读取，不能与活动版本并列作为权威来源。
### 6.7 输入文件数量控制

出现任一条件必须在 Preflight 重新评估拆分：
- 单次输入文件超过 10 个；目标报告预计超过 500 行；
- 涉及超过 3 个系统模块。
如仍决定不拆分，指令必须记录不可拆分原因、上下文控制办法和输出分阶段方案；没有说明不得执行。
## 7. 小步快走规则

一个任务必须遵循：
```text
一个主题
+ 一个核心目标
+ 一个主要报告或一个受控实现包
+ 一个冻结点
= 一个可审查任务
```
禁止一个 CODEX 指令同时包含多个实施阶段。
推荐拆分示例：
```text
Schema Design
→ Service Design
→ UI Design
→ Initialization Design
→ Authorization Review
→ Controlled Evidence Build
→ Production Implementation
```
每步完成后停止，等待人工决定下一步。
## 8. 设计、准备、证据构建与实施分离

| 阶段 | 允许 | 禁止/边界 | 合法输出 |
|---|---|---|---|
| Design（设计） | 架构、模型、字段、规则、接口概念、测试和路线 | 修改代码、数据库、API、页面和正式数据 | Design Complete |
| Preparation（准备） | 实施包、证据清单、Runbook 草案、候选模板和准入条件 | 把草案当执行证据或 Gate PASS | Preparation Complete |
| Controlled Evidence Build（受控证据构建） | 独立授权的隔离实现与演练 | 生产实施和正式数据写入 | 隔离证据状态 |
| Implementation（正式实施） | 明确授权的对象、环境、代码/Schema/Data、测试和回退 | 隐式扩展授权 | Implementation 状态 |
状态等式：
```text
Design Complete ≠ Preparation Complete
Preparation Complete ≠ Evidence Established
Evidence Established ≠ Gate PASS
Gate PASS ≠ Implementation Authorized
Implementation Complete ≠ Human Acceptance PASS
```
## 9. Controlled Evidence Build 规范
### 9.1 目的

用于解决 Gate 需要真实实施、测试和恢复证据，但生产实施尚未授权的治理闭环。
### 9.2 必须单独授权

受控证据构建不是默认能力。授权指令必须明确：环境、分支、数据来源、允许文件、允许 Migration、测试范围、网络隔离、写入计数和销毁/保留策略。
### 9.3 允许

- 严格隔离的开发或测试环境；非生产数据库副本；
- 匿名化、合成或明确授权的测试数据；候选代码、Migration 和 API 实现；
- 单元、集成、安全、并发和回退演练；生成 Gate 所需技术证据。
### 9.4 禁止

- 生产代码部署或生产数据库修改；正式业务数据写入或企业数据导入；
- 生产密钥、证书、网络端点或外部副作用；自动切换业务状态、Workflow、RRE 或采购流程；
- 把隔离环境 PASS 声明为生产验收 PASS；未授权扩大文件、模块或数据范围。
### 9.4.1 隔离验证文件身份和恢复（2026-12-21）

1. 首先列出运行源、数据库、指针、冻结证据和拟写集合。验证材料按需只读复用。每个写入方独占新目录，默认仅复制必要文件，禁止把运行硬链接、联接、符号链接或指向共享依赖的可写缓存当作副本。
2. 按共同规则第6.5.1节执行。创建、测试夹具、兼容替换、失败处理、输出、清理、回滚都先查受控根、祖先重解析点、文件身份、链接数和预期指纹。越界或身份不明先拒绝，改从已核实只读来源复制到新目录。共享文件只可在本轮私有目录断开别名并核实独立身份后使用，禁止原位打开写入。缓存和报告另存独占新路径。
3. 仅恢复本次实际成功安装且未再变化的对象。先隔离旧身份，核实版本再以不覆盖方式发布，遇漂移、共享、占用及并发新写立即停止该项，保留证据，不重试覆盖。已进入的多项按逆序退出，报告失败不得跳过清理。进程清理另核本任务创建凭据、启动时间及命令归属。不得对旧目录执行递归清理。
4. 用独立临时样本验证正常、异常、部分安装、并发、更换身份和恢复。留存前后身份、指纹、写入与失败记录。内容未变也要记录实际写入和时间戳异常。新工具不保证历史脚本自动受控。无法满足要求不得开始写测试。

### 9.5 证据要求

必须记录环境清单、代码提交、Migration 标识、数据摘要、执行者、时间、测试结果、失败日志、恢复结果、SHA256 和销毁/保留决定。
### 9.6 结束状态
```text
Controlled Evidence Build = COMPLETE / FAILED / BLOCKED
Production Implementation = NOT AUTHORIZED
Unauthorized Business Writes = 0
```
## 10. 执行控制规范
### 10.1 Preflight（执行前检查）

CODEX 必须确认：
1. 当前工作目录和 AGENTS.md；
2. 指定输入文件真实存在；
3. 当前任务是设计、准备、证据构建还是实施；
4. 允许和禁止范围无冲突；
5. 目标文件是否已存在；
6. 工作区已有变更属于谁；
7. 是否需要备份、数据库摘要或保护数量；
8. 输出行数和原文回传要求。
9. 任务是否只有一个核心目标；
10. 每个输入文件是否直接必要，并已按 Level 0/1/2 分类；
11. 是否触发“超过 10 个文件、500 行、3 个模块”的拆分复评；
12. 指令是否包含明确实施授权，或应保持 Design/Preparation；
13. 生成、归档回读和正文传输是否需要分阶段。
14. 初始 Review Level 是 A、B 还是 C，是否存在自动升级触发条件；
15. `Full Content Review Required` 是否与 Review Level 一致。
### 10.2 执行中

- 只修改目标范围内文件；
- 不清理、不覆盖、不归因用户已有改动；
- 发现必须扩展 Schema、权限或模块时停止并申请新授权；
- 工具执行超过合理时间时提供简短进度；
- 输出中断后从完整章节重新开始，不以半句续写归档。
### 10.3 验证

按风险验证文件、语法、测试、数据库摘要、业务数量、保护对象和最终状态。设计任务至少验证文件完整性、行数、围栏配对、异常字符和 SHA256。
## 11. 文档归档与可审查规范
### 11.1 强制归档闭环

完成报告后必须依次执行：
1. 保存正式 Markdown 文件；
2. 确认目标路径和文件名完全一致；
3. 重新读取刚生成的完整文件；
4. 验证标题、章节、表格、代码围栏和最终状态；
5. 计算实际行数；
6. 计算 SHA256；
7. 将回读内容与预期目标比对；
8. 向用户提供完整文件路径；
9. 按 Review Level（审查等级）提供摘要、关键章节或完整正文；Level C 必须提供完整正文或连续、标号明确且无缺失的正文块；
10. 明确等待 ChatGPT / 人工审查。
### 11.2 强制状态
```text
Documentation Archived = YES
Archive Content Readback = YES
ChatGPT Reviewable = YES
Review Level = A / B / C
Full Content Review Required = YES / NO
```
前三项任何一项不是 YES，文档任务不得声明归档完成。Review Level 和全文要求必须与任务实际风险一致。
### 11.3 禁止的交付方式

禁止只返回本地路径、行数、SHA256 或 COMPLETE 状态；禁止返回与 Review Level 不匹配的证据；禁止返回被截断的开头或结尾。
路径、行数和 SHA256 是完整性元数据，不能单独替代可审查内容。Level A 必须提供关键结论和保护状态；Level B 必须提供关键章节、判断依据和风险；Level C 必须提供完整正文。
### 11.4 正文过长

优先在任务设计阶段拆分报告。只有 Review Level C 或人工明确要求全文时，长文才按 `Part 1/N` 至 `Part N/N` 返回；每部分必须标明连续章节，最后提供全文 Hash。Level A/B 不得为了形式要求无风险地重复传输全文。
长报告的交付必须分为两个可恢复阶段：
```text
阶段 A：生成并验证文件
输出：文件路径、行数、SHA256
↓
阶段 B：归档回读与可审查交付
输出：Archive Content Readback、ChatGPT Reviewable、按 Review Level 提供摘要、关键章节或连续正文块
```
禁止在同一次长响应中同时承担超长正文生成、完整回读和全量传输；文件落盘与校验完成后，即使连接中断也应复用同一归档正文，不得重新生成不同版本。
## 12. 文件完整性规范

归档前必须检查：
- 标题完整且与任务一致；
- 文件名和路径完全匹配；
- 日期、版本、阶段、类型存在；
- 所有必含章节存在；
- 表格列数一致；
- Markdown 代码围栏成对；
- 无零宽字符、乱码或异常编码；
- 无半句、截断标题、未完成列表或占位符；
- 保护状态完整；
- 最终状态与正文判断一致；
- 行数在指令范围内；
- SHA256 基于最终保存内容重新计算。
若检查失败，必须先修复并重新完整回读，再交付。
### 12.1 报告规模分级

| 任务类型 | 建议规模 | 控制规则 |
|---|---:|---|
| Small Design（小设计） | 200–400 行 | 单一对象、单一决策或单一模板 |
| Medium Governance（中型治理） | 300–500 行 | 一个治理主题及其证据、风险和状态 |
| Large Report（大型报告） | 超过 500 行 | 必须拆分为独立小报告，不得直接生成 |
任务另有更小上限时执行更严格限制。不得用压缩可读性、删除证据或合并不相干目标的方式规避行数门禁。
### 12.2 Risk-Based Review（风险分级审查规范）

风险分级审查用于在保持关键节点深度审查的同时，避免普通设计任务重复传输超长正文。审查等级决定对话中的交付深度，不降低文件归档、完整回读、证据真实性、授权边界或保护要求。
#### 12.2.1 Level A：快速治理审查

适用范围：

- 普通 Design（设计）文档、模板设计、治理流程设计和状态确认；无代码、数据库、Migration、API、页面、权限、Workflow 或正式业务数据变化；不作架构冻结、Gate 裁决、实施授权或生产决定。

交付要求：

- 文件路径、行数、SHA256 和归档回读状态；任务状态、关键结论、保护状态和必要章节摘要；实际输入文件数量及关键证据核验结果。

Level A 不强制在对话中传输全文。需要全文时应通过已回读归档文件提供，或由人工明确升级审查。
#### 12.2.2 Level B：重点审查

适用范围：

- 架构设计、Gate 评估、Schema 设计、Service 设计、权限设计、Workflow 设计和数据模型设计；涉及多个模块、事实来源、权限边界、运行边界或重要兼容决策；核心治理规范的新版本升级。

交付要求：

- Level A 的全部元数据和状态；关键章节、关键判断依据、风险点、边界和最终状态；对直接支撑结论的原文或结构化证据进行核验。

Level B 默认不强制全文传输；审查人认为关键上下文不足、结论存在争议或文件不可直接读取时，可以要求全文或指定章节。
#### 12.2.3 Level C：强制全文审查

以下任务必须使用 Level C：

- Implementation（正式实施）、Migration、数据导入或业务数据切换；
- Permission（权限）变更、Workflow 上线、RRE 启动或生产外部副作用；
- Gate PASS 裁决、OOM-4.2 Implementation Authorization Review（实施授权评审）；
- 发现异常、冲突、未授权写入、关键证据不一致或回退失败。

Level C 要求：
```text
Documentation Archived = YES
Archive Content Readback = YES
ChatGPT Reviewable = YES
Full Content Review Required = YES
```

完整正文必须可直接审查；正文过长时使用连续分块，不得只提供摘要、路径或 Hash。
#### 12.2.4 默认审查策略
```text
设计任务 = Level A
架构任务 = Level B
实施任务 = Level C
```

任务同时符合多个等级时采用最高等级。核心治理规范升级至少为 Level B，不得因“只修改文档”降为 Level A。
#### 12.2.5 自动升级触发规则

Level A 自动升级为 Level B 的条件：

- 发现架构影响；涉及多个模块；涉及权限、数据、组织事实或运行边界；
- 需要冻结模型、契约、治理规则或兼容决策；
- 摘要不足以支撑关键判断。

Level B 自动升级为 Level C 的条件：

- 代码、数据库、Migration、API、页面或正式业务数据发生变化；
- 发生权限变更、Workflow 上线、RRE 启动或生产副作用；
- 作出实施授权、Gate PASS 或生产放行裁决；
- 发现异常、冲突、证据漂移、未授权写入或无法证明回退。

升级后不得继续使用较低等级的交付规则。审查等级只能因范围和风险变化上调；任务完成前不得为了缩短输出而下调。
#### 12.2.6 ChatGPT Reviewable（可审查）定义

`ChatGPT Reviewable = YES` 表示已按当前 Review Level 提供充分材料，不再等同于所有任务都已在对话中传输全文：
| Review Level | 可审查材料 |
|---|---|
| A | 摘要、状态、关键证据和保护状态足以判断 |
| B | 关键章节、判断依据、风险、边界和状态足以判断 |
| C | 完整正文可直接审查，必要时连续分块 |

无论等级如何，`Archive Content Readback = YES` 都要求 CODEX 实际重新读取完整归档文件，而不是只检查文件存在。
#### 12.2.7 上下文控制升级

- 禁止为满足形式上的全文要求，对无代码、无数据、无授权裁决的低风险任务重复传输超长正文；
- 优先交付归档文件、SHA256、Review Level、关键章节和保护状态；
- 已验证的活动基线不因全文传输要求而重复加载；没有明确依赖的历史文件不得读取；
- 若对话连接不稳定，先保全最终归档文件和 Hash，再按当前等级恢复交付；不得重新执行已完成写入。
#### 12.2.8 Review Level 决策记录

Preflight 必须记录初始等级、触发依据和是否要求全文。执行中触发升级时，必须记录升级原因。最终状态必须使用实际最终等级。
```text
Review Level = A / B / C
Full Content Review Required = YES / NO
```

Level A/B 的 `Full Content Review Required = NO` 不代表正文缺失；正文仍必须完整归档并完成回读。
## 13. 报告证据规范

所有正式报告至少包含：
1. 日期；
2. 版本或阶段；
3. 任务类型；
4. 目标与非目标；
5. 实际输入文件路径；
6. 文件用途；
7. 关键原文、代码片段或结构化事实；
8. 判断依据；
9. 当前状态与差距；
10. 风险及优先级；
11. 保护状态；
12. 最终状态；
13. 归档行数和 SHA256；
14. 回读及可审查状态。
15. Review Level、等级依据和是否要求全文。
引用代码或模型时必须提供真实路径；不能只写“仓库中存在”。
## 14. 保护状态统一模板

每个指令按实际授权填写 YES/NO，不得先写结论后忽略实际变更。
```text
Documentation Changed = YES/NO
Code Changed = YES/NO
Database Changed = YES/NO
Migration Created = YES/NO
API Created = YES/NO
Page Created = YES/NO
Organization Data Changed = YES/NO
Responsibility Data Changed = YES/NO
Employee Data Changed = YES/NO
Permission Model Changed = YES/NO
Workflow Runtime Changed = YES/NO
ApprovalTask Changed = YES/NO
RRE Started = YES/NO
Unauthorized Business Writes = 0
```
专项任务必须增加对应保护，例如 PurchaseOrder 数量、SupplierMaterialPrice 数量、外部网络调用、银行发送、生产密钥和业务状态写入。
`Unauthorized Business Writes` 只允许为 0；若大于 0，立即停止、保留证据并报告 FAILED/BLOCKED。
## 15. 大任务拆分规则
满足任一条件必须评估拆分：
- 涉及多个模块；
- 涉及 Schema、服务、页面、数据等多个层；
- 同时包含设计和实施；
- 包含多个 Migration 或业务数据批次；
- 预计报告超过指定上限；
- 需要不同签发人或不同 Gate；
- 一个失败点会阻断其他独立工作。
- 输入文件超过 10 个；
- 预计正文超过 500 行；
- 涉及超过 3 个系统模块。
标准拆分：
```text
大问题
↓
小任务 1 → 小报告 1 → 冻结点 1
↓
小任务 2 → 小报告 2 → 冻结点 2
↓
综合评估
↓
下一阶段授权
```
每个子任务独立声明输入、输出、保护和停止状态。禁止在完成子任务后自动进入下一子任务。
大任务的标准治理链为：
```text
大问题
↓
阶段任务
↓
单个目标
↓
单份报告
↓
冻结
↓
下一阶段
```
禁止一个 CODEX 指令同时包含设计、实施、测试和部署；即使它们属于同一业务主题，也必须按授权阶段拆分。
## 16. 指令质量门禁
发送给 CODEX 前，指令编制人必须检查：
| 编号 | 检查 | FAIL 条件 |
|---|---|---|
| IQ-01 | 任务名称唯一 | 无模块/阶段/目标 |
| IQ-02 | 任务类型明确 | 设计与实施混用 |
| IQ-03 | 唯一目标 | 两个以上独立结果 |
| IQ-04 | 基线完整 | 缺核心架构/权限/Runtime 文件 |
| IQ-05 | 允许范围明确 | 只能从禁止项反推允许项 |
| IQ-06 | 禁止范围完整 | 未覆盖代码/数据/下一阶段 |
| IQ-07 | 输出可定位 | 缺文件名、路径或格式 |
| IQ-08 | 报告规模可控 | 无行数范围或明显超载 |
| IQ-09 | 保护模板完整 | 缺未授权写入状态 |
| IQ-10 | 归档可审查 | 未要求完整回读，或可审查材料与 Review Level 不匹配 |
| IQ-11 | 结束状态明确 | 完成后可能自动继续 |
| IQ-12 | 授权依赖无闭环 | PASS 需要被禁止的证据却无受控阶段 |
| IQ-13 | Context Scope | 无最小必要基线或无目的读取历史文件 |
| IQ-14 | Input Files | 超过 10 个但未复评拆分 |
| IQ-15 | Module Scope | 超过 3 个模块但未复评拆分 |
| IQ-16 | Output Size | 超过 500 行但未拆分 |
| IQ-17 | Review Level | 未分级、等级低于实际风险或未处理升级触发 |
| IQ-18 | Full Content Review | Level C 未要求全文，或 Level A/B 无理由强制超长全文 |
任一 P0 项 FAIL，指令不得执行。
## 17. 标准指令模板
```markdown
# Codex 指令
## 任务名称

[系统 / 模块 / 阶段 / 唯一目标]
## 一、任务性质

阶段：...
类型：DESIGN / PREPARATION / CONTROLLED EVIDENCE BUILD / IMPLEMENTATION
本轮只解决：...
完成后立即停止。
## 二、必须读取治理基线

1. 路径、文件、用途、确认事项
2. 当前任务专项文件
## 二-A、Completed Module Protection（强制，不得删除）

COMPLETED MODULE GOVERNANCE READING RECEIPT

Preservation Standard Read = YES / NO

Completed Module Registry Read = YES / NO

Affected Frozen Modules = [...]

Freeze Contracts Read = [...]

Unfreeze Authorization = YES / NO

Preserve-and-Extend Analysis = ...

Non-Regression Plan = ...

User Reality Conflict Rule = USER REALITY OVERRIDES AUTOMATION

Preflight Result = SAFE TO MODIFY / UNFREEZE AUTHORIZATION REQUIRED

以上字段缺失、读取为 NO、或 Preflight 未通过时，指令不得执行源码修改。无用户明确授权不得修改 Frozen Core Contract。
## 三、允许范围

- ...
## 四、禁止事项

- 代码 / 数据库 / Migration / API / 页面 / 数据 / 权限 / Workflow / 下一阶段
## 五、唯一目标

生成或完成：...
## 六、核心任务

1. 输入、判断、输出
2. 风险和停止条件
## 七、输出要求

文件名：...
路径：...
格式：Markdown
行数：... 至 ...
## 八、原文可见性与归档

- 保存
- 完整回读
- 行数
- SHA256
- Review Level A：摘要、状态、关键证据
- Review Level B：关键章节、判断依据、风险和状态
- Review Level C：完整正文或连续分块正文
## 九、保护要求

[统一模板 + 专项保护]
## 十、结束状态

[当前 COMPLETE/PASS/BLOCKED]
[下一阶段 NOT STARTED / NOT AUTHORIZED]
执行完成后停止。
```
## 18. 归档、版本与修订管理
### 18.1 文件命名
使用稳定的系统、模块、版本、阶段和主题。禁止同一正式报告存在多个仅空格或标点不同的文件名。
### 18.2 修订
修订正式文档时：
- 保留原文件名，除非正式升级版本；
- 不用状态摘要覆盖完整正文；
- 记录修订原因、前后状态和影响；
- 修订后重新计算行数和 SHA256；
- 重新执行完整回读；
- 如影响 Gate，发起独立重评，不能自动改 Gate。
### 18.3 版本升级
规则语义变化使用 V1.2、V2.0 等新版本，并提供替代关系。旧文件可归档，但不能与新版本同时作为活动唯一规范。
### 18.4 V1.2 替代关系

V1.2 自归档完成后替代 V1.1 成为活动唯一规范。V1.1 及 V1.0 作为历史母版保留，只用于审计、差异比较和历史任务解释。
后续正式指令必须引用：
```text
D:\Dev-PCE\Source\docs\governance\PCE CODEX开发指令规范管理V1.2.md
```
## 19. 异常、阻断与恢复
### 19.1 输出中断
文件已完整落盘但聊天输出中断：先回读确认文件，随后按 Review Level 从完整章节、关键章节或标号分块恢复发送，不重新生成不同正文。
### 19.2 文件写入失败
不得声明 COMPLETE。报告错误、目标路径、已有临时结果和是否发生其他变更。
### 19.3 基线冲突
停止并列出冲突文件、原文、影响和需要人工裁决的问题，不自行选择对自己最方便的规则。
### 19.4 发现越权需求
只输出设计说明或授权缺口；不得“顺便”修改 Schema、Permission、Workflow 或业务数据。
### 19.5 网络与流稳定性保护

出现以下任一错误时，不得无限重复“继续”：
- `stream disconnected`；`Transport error`；
- `response body decoding error`。
处理顺序：
```text
停止当前连接尝试
↓
确认文件是否已完整落盘
↓
检查输入、上下文和输出规模
↓
拆分生成、回读和正文传输阶段
↓
从最后一个已验证冻结点恢复
```
禁止因传输失败重新执行已经完成的代码、数据库或业务写入。不得在未核验落盘状态时重复生成同名报告。
### 19.6 恢复点要求

长任务必须在“输入确认、文件落盘、完整性验证、归档回读”形成可识别恢复点。恢复时复用最终文件和 SHA256，不依赖模型记忆续写半句。
## 20. 本规范的验收清单
| 编号 | 验收项 | 结果 |
|---|---|---|
| CGS-01 | 唯一规范来源声明 | PASS |
| CGS-02 | 指令生命周期 | PASS |
| CGS-03 | 标准指令结构 | PASS |
| CGS-04 | 基线阅读规范 | PASS |
| CGS-05 | 小步快走与拆分 | PASS |
| CGS-06 | Design/Preparation/Evidence/Implementation 分离 | PASS |
| CGS-07 | Controlled Evidence Build | PASS |
| CGS-08 | 归档完整回读 | PASS |
| CGS-09 | ChatGPT 可审查正文 | PASS |
| CGS-10 | 文件完整性 | PASS |
| CGS-11 | 报告证据 | PASS |
| CGS-12 | 保护模板 | PASS |
| CGS-13 | Context Management | PASS |
| CGS-14 | Level 0/1/2 基线分层 | PASS |
| CGS-15 | 输入文件、报告行数和模块数量门禁 | PASS |
| CGS-16 | 生成与归档回读阶段拆分 | PASS |
| CGS-17 | 网络错误停止与恢复 | PASS |
| CGS-18 | CODEX 执行质量指标 | PASS |
| CGS-19 | Risk-Based Review 三级审查 | PASS |
| CGS-20 | 自动升级触发规则 | PASS |
| CGS-21 | 分级 ChatGPT Reviewable 定义 | PASS |
| CGS-22 | Level C 强制全文审查 | PASS |
### 20.1 CODEX 执行质量指标

每个正式任务必须在最终状态附近报告：
```text
Context Scope = CONTROLLED
Input Files = [实际数量]
Task Scope = SINGLE
Output Size = [实际行数 / 指令上限]
Review Level = A / B / C
Full Content Review Required = YES / NO
Archive Readback = YES
ChatGPT Reviewable = YES
```
任一指标无法确认时不得声明完整归档；数值必须来自最终文件和实际输入，不得预填。
## 21. 本轮保护确认
```text
Documentation Changed = YES
Code Changed = NO
Database Changed = NO
Migration Created = NO
API Created = NO
Page Created = NO
Organization Data Changed = NO
Responsibility Data Changed = NO
Employee Data Changed = NO
Permission Model Changed = NO
Workflow Runtime Changed = NO
ApprovalTask Changed = NO
RRE Started = NO
Unauthorized Business Writes = 0
```
## 22. 最终状态
```text
PCE CODEX Development Instruction Governance Standard V1.2 = COMPLETE
Context Scope = CONTROLLED
Input Files = 3
Task Scope = SINGLE
Output Size = WITHIN 300-700 LINES
Review Level = B
Full Content Review Required = NO
Documentation Archived = YES
Archive Content Readback = YES
ChatGPT Reviewable = YES
Source Excerpts Verified = YES
No Implementation / No Code Change / No Database Change
No Migration / No API
No Business Data Change
```
本规范编制与归档完成后立即停止，不进入任何 CODEX 实际开发、OOM 实施、Schema、Migration、API、页面或数据导入任务。

## 23. CODEX 指令控制与用户可见验收合同

### 23.1 合同地位

自 2026-09-08 起，《CODEX INSTRUCTION CONTROL & USER-VISIBLE ACCEPTANCE CONTRACT V1.0》的全部有效约束原位合并到本文件。本文件继续作为唯一正式治理归宿，不建立 `V2`、`WholeHouse` 或其它平行治理文件。

本次合并不替换第 1–22 节，而是 `PRESERVE + EXTEND`。如旧条款与本节相比约束较弱，以本节更严格的控制、非回归和用户可见验收要求为准；更高层安全与用户明确授权仍优先。

项目级自动读取入口 `D:\Dev-PCE\AGENTS.md` 只登记核心强制规则和本文件路径，不承担第二份完整规范的职责。

### 23.2 长文档例外

本文件在合并前已超过 500 行。因用户明确要求唯一正式治理位置并禁止重复治理文件，本次允许继续原位合并。后续通过稳定章节编号、控制模板、登记表和按需回读控制上下文；不得以行数为由拆出内容重叠的平行规范。

## 24. EFFECTIVE INSTRUCTION SET 与 INSTRUCTION REGISTER

### 24.1 有效指令集

每个多轮任务必须维护 `EFFECTIVE INSTRUCTION SET`，至少包含：

1. 当前用户已明确发出的 ACTIVE 指令；
2. 未被明确取代且仍有效的历史约束；
3. 用户已经作出的人工裁决；
4. 已冻结范围、停止点、数据写入边界和非回归基线；
5. 适用的 `AGENTS.md` 与正式治理规范。

只处理最后一条消息、遗忘前轮仍有效约束或将聊天摘要当成完整指令集，均属于指令控制失败。

`NOT YET SENT ≠ ACTIVE`。用户尚未发送、仅被预告、推测或模型自行扩展的后续指令不得进入 ACTIVE 状态，也不得据此开始实施。

### 24.2 指令状态

| 状态 | 含义 |
|---|---|
| ACTIVE | 当前必须执行且尚未被取代的指令 |
| SUPERSEDED | 已被用户后续明确指令全部取代；必须记录取代者 |
| FROZEN | 结果或边界已冻结，后续任务不得擅自改动或重跑 |
| COMPLETED | 指令工作已完成，但其中标注为持续有效的约束仍进入有效指令集 |

不得因状态为 `COMPLETED` 就删除长期约束；不得将部分变化误报为整条指令 `SUPERSEDED`。

### 24.3 指令登记表模板

每个正式多轮任务开始时建立并持续更新下表：

| ID | 日期 | 目的 | 状态 | Superseded By | 仍有效约束 | 用户裁决 |
|---|---|---|---|---|---|---|
| `[任务-ID]` | `YYYY-MM-DD` | `[单一目标]` | `ACTIVE/SUPERSEDED/FROZEN/COMPLETED` | `[ID/NONE]` | `[范围/边界/停止点]` | `[明确裁决/NONE]` |

登记表可以位于当前正式任务文档或最终合并报告中；不得另建与本规范竞争的治理总表。

### 24.4 当前合同登记

| ID | 日期 | 目的 | 状态 | Superseded By | 仍有效约束 | 用户裁决 |
|---|---|---|---|---|---|---|
| CIC-20260908-001 | 2026-09-08 | 建立指令控制、非回归、用户可见真实路径与最终合并报告合同 | ACTIVE | NONE | 全部第 23–32 节；不进入业务开发 | 用户真实页面优先；人工验收独立且只由用户授予 |
| BPC-20260929-001 | 2026-09-29 | 确立业务流程中心优先开发主线 | ACTIVE | NONE | 第 34 节；不降低既有保护与授权门禁 | 用户明确要求以后所有 PCE 开发指令遵循业务流程中心优先原则 |

## 25. PRE-DEVELOPMENT GOVERNANCE READ

### 25.1 强制读取顺序

任何设计、修改、实施、测试或状态判定前必须：

1. 从所在目录向上读取全部适用 `AGENTS.md`；
2. 完整读取本文件；
3. 读取与任务范围直接相关的专项治理、架构和验收规范；
4. 建立有效指令集、指令登记表和控制单；
5. 在首次修改前输出治理读取回执。

### 25.2 GOVERNANCE READING RECEIPT 模板

```text
GOVERNANCE READING RECEIPT
Project Instruction Entry = [path]
Formal Governance Location = [path]
Applicable Specialized Standards = [paths / NONE]
Governance Files / Versions = [{path, version/current status}]
Key Applicable Rules = [本任务直接适用条款]
Current Task Constraints = [范围、数据、权限、验收与停止约束]
Effective Instruction Set Built = YES / NO
Instruction Register Updated = YES / NO
Conflicts Found = [NONE / description]
Resolution = [rule / user decision]
Authorized Scope = [scope]
Stop Condition = [condition]
```

没有该回执，不得开始修改。读取文件名但未读取正文不算完成。

## 26. INSTRUCTION CONTROL SHEET

每个正式开发任务必须在首次修改前填写以下控制单：

```text
INSTRUCTION CONTROL SHEET
Original Goal = [最初目标]
Current Goal = [当前经合法变更后的目标]
IN SCOPE = [允许事项]
OUT OF SCOPE = [禁止事项]
User Decisions = [已明确裁决]
Frozen Facts / Functions = [不得重跑或改变的事实与功能]
Non-Regression Baseline = [修改前可见模块、路由、数据与能力]
Database Boundary = [只读/允许的受控写入/禁止写入]
User Acceptance Path = [正常菜单点击路径；非 UI 任务填 N/A]
Required Evidence = [代码/API/UI/截图/计数]
Stop Condition = [第一停止点]
```

范围改变时必须更新 `Current Goal`、登记关联指令 ID 并重新检查授权；不得静默扩大范围。

## 27. PCE NON-REGRESSION GATE

### 27.1 强制原则

```text
NEW FUNCTION = PASS
EXISTING FUNCTION REGRESSION = 0
OVERALL = PASS
```

只要新功能存在但任何未经授权的旧功能减少、消失、不可见、不可进入或事实退化，`OVERALL = FAIL`。

### 27.2 修改前冻结

修改 Navigation、Router、Registry、页面组合、API 合同或数据投影前，必须以只读证据冻结：

- 现有模块、菜单、路由和页面集合；
- 当前用户真实点击路径；
- 页面标题、默认选中项和可见记录总数；
- 权限动作与维护入口；
- 当前正式数据源和关键事实计数。

Navigation 任务还必须保护左侧主菜单、系统配置、组织结构、业务流程中心、个人工作台、分析中心及所有修改前已存在的系统配置模块。企业基础资料等既有页面的“物料与供应、产品工程、制造资源、仓储基础”等页内结构必须保持；新增验收能力只能增强模块操作，不得提升成平行目录或破坏原页面布局。

Navigation 专项门禁固定表达为：

```text
EXPECTED_EXISTING_NAVIGATION ⊆ CURRENT_NAVIGATION
```

禁止全局回滚。发现缺陷时必须 `fix current scope only`，保留其它已完成且有效的修改。

### 27.3 Gate 模板

| Gate | 修改前基线 | 修改后结果 | 判定 | 证据 |
|---|---|---|---|---|
| Expected Existing Modules ⊆ Current Modules | `[set]` | `[set]` | PASS/FAIL | `[registry/menu]` |
| Existing Routes Reachable | `[routes]` | `[routes]` | PASS/FAIL | `[click trace]` |
| Existing Page Responsibilities Unchanged | `[mapping]` | `[mapping]` | PASS/FAIL | `[title/source]` |
| Existing Visible Data Not Reduced | `[count]` | `[count]` | PASS/FAIL | `[UI/API/DB]` |
| Existing Authorized Actions Preserved | `[actions]` | `[actions]` | PASS/FAIL | `[permission UI]` |
| Unauthorized Business Writes | `0` | `[count]` | PASS/FAIL | `[write evidence]` |

所有适用项 PASS 才能声明非回归门禁 PASS。

## 28. USER-VISIBLE REAL-PATH 与 UI DATA VISIBILITY GATE

### 28.1 用户可见验收原则

用户可见结果必须从业务用户正常入口实际点击验证。手工输入内部 URL、组件测试、Router 测试、API 数量或直接打开技术 Route 均不能单独证明用户可见 PASS。

每次 UI 验收至少记录：

```text
USER_CLICK_PATH = [逐级中文点击路径]
FINAL_URL = [最终 URL]
FINAL_PAGE_TITLE = [用户实际看到的标题]
VISIBLE_MODULES = [用户实际可见模块]
VISIBLE_RECORD_COUNT = [列表实际可见总数]
VISIBLE_PRIMARY_ACTIONS = [用户实际可见操作]
EXPECTED = [预期结果]
ACTUAL = [实际结果]
RESULT = [PASS/FAIL]
RETURN_PATH = [面包屑/返回入口]
REFRESH_RESULT = [PASS/FAIL]
PERMISSION_RESULT = [PASS/FAIL]
SCREENSHOT_EVIDENCE = [artifact/path]
```

必须保留最终页面供用户检查；除非用户要求，不得在取证后自动跳离。

用户提供的截图、实际操作结果和业务判断属于正式 Acceptance Evidence。截图证明页面为空、菜单丢失、数据错误或入口错误时，不得继续引用旧的自动化 PASS 否定用户结果。

### 28.2 页面职责不得混用

不同正式对象的页面、Route、默认选中状态与数据源必须一一对应。相关对象可以导航互通，但不得用另一个对象页面或另一个对象的计数冒充当前对象可见。

### 28.3 UI DATA VISIBILITY GATE 模板

当 DB 或 API 正式记录数大于 0 时，正式页面必须显示相同业务范围的记录总数和真实记录；加载失败不得伪装为 0。

| 层级 | 数据源/端点 | 期望记录数 | 实际记录数 | 业务范围一致 | 判定 |
|---|---|---:|---:|---|---|
| Database | `[formal model]` | `[n]` | `[n]` | YES/NO | PASS/FAIL |
| API | `[formal endpoint]` | `[n]` | `[n]` | YES/NO | PASS/FAIL |
| Formal UI | `[normal user path]` | `[n]` | `[visible total]` | YES/NO | PASS/FAIL |

`DB/API > 0` 且 `Formal UI = 0/unknown/wrong object` 时，本 Gate 必须 FAIL。

## 29. 事实来源与验证等级分离

### 29.1 数据来源标签

来源事实、正式数据、Preview、模拟补充和系统派生必须显式分开：

```text
SOURCE / FORMAL / PREVIEW / SIMULATED_FOR_TEST / SYSTEM_DERIVED
```

不得用 Preview 或模拟数据制造正式数据 READY；不得覆盖来源真实值；系统生成技术标识不得冒充用户历史事实。

### 29.2 三状态独立

每个模块必须分别报告：

```text
DEVELOPED = TRUE/FALSE
DATA PRESENT = TRUE/FALSE
USER VALIDATED = TRUE/FALSE
```

页面存在不等于数据存在；数据存在不等于用户已验收。

### 29.3 验证层级独立

以下状态必须分别给出，不得互相替代：

```text
Code Inspection
Unit Test
API / Contract Test
Build
Codex Self-Validation
User-Visible Real-Path Validation
User Manual Validation
```

`USER VALIDATED = TRUE` 只能来自用户明确的人工裁决。Codex、测试、截图、API 或数据库计数都无权自动授予。

Codex 负责代码、Schema、API、事务、Migration、权限、审计与自动测试的专业技术验证；用户负责客户、物料、工艺、产能、计划真实性以及页面操作习惯的业务人工验证。不得要求用户代替 Codex 验证技术内部对象。

正式开发顺序必须为：

```text
READ GOVERNANCE
→ READ ORIGINAL / CURRENT CODE
→ INSTRUCTION CONTROL SHEET
→ IMPLEMENT
→ AUTOMATED TEST
→ SELF VALIDATION
→ USER-VISIBLE REAL PATH VALIDATION
→ NON-REGRESSION VALIDATION
→ PACKAGE / PAGE READY
→ USER MANUAL VALIDATION
```

自行验证必须使用最终封包内容，并证明：

```text
tested-code == delivered-code
tested-route == delivered-route
tested-config == delivered-config
tested-page == delivered-page
```

每个关键 PASS 必须绑定对象、验证位置、进入方式、可见内容、记录数量、预期、实际和 Evidence；任一项无法回答时不得 PASS。

## 30. REPORT ≠ USER REALITY 冲突规则

一旦用户截图、真实点击结果或明确观察与 Codex 报告不一致，必须立即：

1. 撤销相关 PASS，状态改为 FAIL 或 NOT READY；
2. 冻结下一阶段，禁止继续后续 Group、模块或业务流程；
3. 分类根因并比较 Codex 测试路径与用户真实路径；
4. 记录用户实际路径、最终 URL、页面标题和可见数量；
5. 只整改当前缺陷，不做全局回滚，不重跑已冻结业务数据；
6. 重新从正常菜单路径验证；
7. 等待用户人工确认。

用户真实页面是 UI 验收的最高事实来源。Codex 自动化报告不能覆盖用户实际观察。

Blocker 整改固定遵循：

```text
CURRENT BLOCKER → MINIMAL REMEDIATION → TARGETED RETEST
```

已经冻结的 PASS 不得为解决无关 Blocker 而重跑。

### 30.1 DELIVERED USER STATE CONTRACT

所有需要用户人工验收的 UI 任务，最终交付必须同时满足并分别记录：

```text
TESTED USER PATH = PASS
FINAL DELIVERED BROWSER STATE = PASS / NOT GUARANTEED
USER TAKES OVER SAME STATE = GUARANTEED / NOT GUARANTEED
USER MANUAL VALIDATION = PENDING
```

“测试过程中到达过页面”不等于“已经把同一页面状态交付给用户”。最终回复前必须在全部自动测试、构建和非退化检查完成之后，再使用用户实际可见的同一浏览器上下文与同一 Tab 执行最后一次正常业务路径，并采集 `FINAL_DELIVERED_USER_SCREEN_EVIDENCE`。

最终交付证据必须记录：

```text
DELIVERED_BROWSER_TAB = [同一实际应用浏览器与Tab标识]
DELIVERED_URL = [最后一次浏览器操作后的URL]
DELIVERED_PAGE_TITLE = [最后一次浏览器操作后的页面标题]
DELIVERED_ACTIVE_MODULE = [当前业务模块]
DELIVERED_ACTIVE_MODE = [当前查看/维护/来源对照/人工验收模式]
DELIVERED_VISIBLE_PRIMARY_CONTENT = [用户接手时直接可见的主要内容]
DELIVERED_TIMESTAMP = [带时区的采集时间]
```

最后一次交付取证完成后必须 `STOP ALL BROWSER ACTIONS`。不得再切换 Tab、导航、刷新、重启前端、运行会操作浏览器的测试或访问其它页面；否则当前交付证据立即失效，必须重新执行最后交付路径和取证。

最终回复前必须重新读取当前可见浏览器状态，不得依赖内存、旧截图、测试阶段页面、隐藏 Tab 或其它 Browser Context。只有 URL、页面标题、活动模块、活动模式和主要验收内容全部仍符合时，才能报告 `DELIVERED USER STATE = PASS`。

如果工具不能证明用户接手的是同一实际可见浏览器上下文与同一 Tab，必须报告：

```text
TESTED USER PATH = PASS / FAIL
DELIVERED USER STATE = NOT GUARANTEED
USER NAVIGATION REQUIRED = [正常中文点击路径]
```

不得在无法保证时声称“浏览器已停在验收页面”。用户随后提供的截图或实际观察仍是最高交付事实；如与报告冲突，立即按本章撤销 PASS。

## 31. FINAL CONSOLIDATED REPORT 与 COMPLIANCE MATRIX

### 31.1 最终报告规则

每轮正式任务只在工作真实结束或到达停止点后提交一份 `FINAL / CONSOLIDATED` 报告。中间更新不得包装为最终完成。

最终报告至少包含：目标、实际变更、未变更边界、证据、非回归结果、用户可见路径结果、数据可见性结果、人工验收状态、剩余阻断和停止点。

### 31.2 最终合规矩阵模板

| Compliance Item | Result | Evidence / Note |
|---|---|---|
| Original Goal | PASS/FAIL | `[原始目标与最终交付]` |
| Governance Reading Receipt | PASS/FAIL | `[receipt]` |
| Effective Instruction Set | PASS/FAIL | `[register IDs]` |
| Scope / Stop Condition | PASS/FAIL | `[control sheet]` |
| Existing Results Preserved | PASS/FAIL | `[baseline comparison]` |
| Automated Tests | PASS/FAIL/N/A | `[code/unit/API/build results]` |
| User-Visible Real Path | PASS/FAIL/N/A | `[click trace]` |
| UI Data Visibility | PASS/FAIL/N/A | `[DB/API/UI count]` |
| Non-Regression | PASS/FAIL | `[gate evidence]` |
| User Manual Validation | PASS/FAIL/PENDING/N/A | `[explicit user decision]` |
| Production Boundary | PASS/FAIL | `[write count / prohibited scope]` |
| Report vs User Reality Conflict | NONE/RESOLVED/BLOCKED | `[note]` |
| Final Stop Condition | PASS/FAIL | `[stop evidence]` |

任何 FAIL 不得在总状态中写成 PASS；`PENDING` 的用户人工验收不得由 Codex 改写为完成。

### 31.3 双主题任务与企业人工验收（2026-12-20）

所有开发任务按[共同开发与统一交付规则第6.6节](PCE_TWO_THEME_COLLABORATION.md#66-双主题分工与企业人工验收去重2026-12-20修订)确定唯一牵头方，在现有共享台账登记九项责任和验收信息。牵头主题汇总一次人工验收安排和一份合并回执。技术验证、交叉复核与企业人工结论分别记录。复用有效原证据，仅对实际变更影响、新异常或原范围不足的部分写明缘由并补验。保留历史事实，不得重复安排已通过项目。

## 32. 本次合同建立的停止边界

本次工作只允许：治理现实检查、唯一正式位置确认、合同原位合并、指令登记表、控制单、非回归门禁、用户可见验收门禁和最终合规矩阵的建立。

明确禁止进入：GROUP 3B、BOM、Routing、GROUP 4、Planning、订单流程以及任何生产业务数据写入。

本次合并完成后状态为：

```text
CODEX INSTRUCTION CONTROL CONTRACT = ESTABLISHED
INSTRUCTION REGISTER = ACTIVE
PRE-DEVELOPMENT GOVERNANCE READ = MANDATORY
NON-REGRESSION GATE = MANDATORY
USER-VISIBLE REAL-PATH VALIDATION = MANDATORY
UI DATA VISIBILITY GATE = MANDATORY
USER MANUAL VALIDATION = SEPARATE / REQUIRED
FINAL CONSOLIDATED REPORT = MANDATORY
REPORT ≠ USER REALITY CONFLICT RULE = ACTIVE
```

到达本节停止点后立即停止，不进入任何业务开发。

## 33. PCE 前端页面身份单一事实源合同

### 33.1 单模块单身份

```text
ONE BUSINESS MODULE = ONE CANONICAL IDENTITY
```

每个业务模块只能有一个 canonical module identity。模块身份至少统一声明：业务域、模块标识、导航键、页面键、Route 名称、Route 路径、页面组件、正式数据源、API、权限和可用模式。导航、Router、页面注册和页面组件不得各自维护一份可决定业务对象的平行映射。

### 33.2 页面模式不是业务模块

```text
PAGE MODE != BUSINESS MODULE
```

`view / maintain / source_compare / acceptance` 只是同一模块的页面模式。切换模式必须保留 canonical module identity、正式数据源和页面上下文，不得以“人工验收页”“来源对照页”为名创建第二个业务模块。

### 33.3 Route 必须确定性表达页面状态

```text
ROUTE MUST EXPRESS MODULE + MODE
```

URL 和 Route meta 必须共同、确定性地解析为 `module + mode + recordId + filters/subview`。刷新、Deep Link 和同模块操作切换后必须得到相同状态。除应用根入口外，未知或冲突 Route 禁止静默回退到任意默认业务模块。

### 33.4 导航与 Router 只消费 canonical registry

```text
NAVIGATION / ROUTER MUST CONSUME CANONICAL REGISTRY
```

左侧导航、企业基础资料页内分组、人工验收中心、Route binding、页面标题和正式数据适配必须由同一个 canonical registry 派生。兼容旧入口只能重定向到 canonical route，不能继续成为页面身份 authority。

### 33.5 已测试前端必须等于实际服务前端

```text
TESTED FRONTEND = SERVED FRONTEND
```

构建或开发服务必须暴露可核对的运行身份，至少包含 Router、canonical registry、页面组件的内容哈希以及构建/运行标识。最终 PASS 必须证明测试读取的哈希与当前服务实例返回的哈希逐项一致；不一致时不得使用旧测试结论。

### 33.6 页面身份冲突必须失败

```text
PAGE IDENTITY MISMATCH = FAIL
```

Route 路径、Route meta、组件输入、canonical module、组件实现或数据适配器任一不一致时，必须显示可见诊断并停止加载，不得静默展示其它模块。前端验收 Gate 必须包含 canonical 唯一性、全模式解析、冲突注入、Golden Case、正常菜单真实路径与非回归检查。

## 34. PCE 业务流程中心优先开发原则

### 34.1 地位与建设顺序

自 2026-09-29 起，`BUSINESS PROCESS CENTER FIRST` 是 PCE 后续模块、流程、功能、数据模型、权限及支撑能力建设的最高业务主线。业务建设顺序固定为：

```text
企业业务流程 → 业务节点 → 业务对象 → 责任关系 → 权限控制 → 数据模型 → 软件实现
```

不得先建设孤立技术能力，再寻找业务用途。本原则决定开发目标与优先级，不豁免既有安全、人工授权、数据库保护、Frozen Core、Source/Baseline Gate 或非回归门禁；发生保护冲突时先停止并按既有规则处理。

### 34.2 业务流程中心与模块定位

业务流程中心是 PCE 正式业务的统一入口。正式业务应能从业务流程中心进入相应模块唯一正式流程；模块目录用于业务分类，不是第二套流程权威、重复工作台或额外必经门户。适用域包括 CRM、PDE、EMD、SCM、PLAN、MRP、MPS、APS、WMS、MES、QMS、BI/FDM、KPI、ProfitOS、FIN 等，但目录存在、流程节点存在、页面存在和用户可操作分别是不同事实，不能互相冒充。

新增或整合流程须遵守第 27–30、33 节以及《PCE 已开发模块固化与变更保护规范 V1.0》第 13 节：保留已验收菜单、路由、页面、API、数据权威、权限、Workflow、上下游关系与真实用户路径，优先连接、整合和完善，不为重画流程推翻已有成果。

### 34.3 开发入口问题与支撑能力约束

每个后续开发任务在设计或实施前必须回答：服务哪个业务流程；流程起点与终点；涉及哪些节点、对象和上下游；谁负责、谁操作、谁审核；业务人员从流程中心如何进入及完成。缺少这些信息时，任务可继续做有限的流程定义或必要保护整改，但不得把独立技术模块长期推进为正式业务交付。

组织、员工、权限、主数据、GRA、Workflow、审计和基础配置属于支撑能力。它们须说明所服务的流程节点和业务结果；GRA仅增强“谁负责”的治理证据，不替代流程、组织、岗位或系统权限。支撑能力的范围讨论不得无期限占用业务流程主线；但正式保护、授权或安全 Gate 未满足时，仍必须阻断受影响的实施动作，不得以“流程优先”绕过。

### 34.4 验收与后续指令

开发完成不能仅由代码、页面或 Build 证明。正式验收应从业务流程中心正常入口验证：入口、实际流程路径、操作步骤、服务端数据结果、业务规则、异常处理与返回路径；用户人工验收仍独立于 Codex 自动验证。任务报告须分别声明流程定义、技术实现、实际可见运行与人工验收状态，不得用流程图或模块目录推断业务已可操作。

后续 PCE 开发指令必须记录本节的流程定位、起止、对象、责任、入口和验收路径。与本原则冲突的拟议开发应先重新评估；本节仅建立开发规范，不授权任何 Phase B Source/Baseline、GRA、Migration、数据写入或开发实施。

## 35. 全系统岗位与业务场景个性化界面开发治理（2026-12-19）

用户已确认长期有效规则 PCE-ENTERPRISE-PERSONALIZED-UI-STANDARD-20261219。具体正式设计、十项前置核查、终端验收、诊断语义和非回归要求统一收录于 [PCE-WEB-ACCEPTANCE-V1.1 第26节](../standards/PCE-WEB-ACCEPTANCE-V1.1.md#26-岗位与业务场景个性化界面设计规范2026-12-19)。

所有后续新开发、页面整改和公共管理页面按实际岗位职责、场景流程与终端设计。页面注册、数据权威、业务计算、权限、审批、审计、上下文和已固化保护依然适用；公共页面区域按语义契约统一，视觉优先级和呈现方式按第26节核查。项目级台账维护待开发清单、实际岗位和业务场景验收证据。该规则本身不授权重写既有页面、改变业务数据、岗位权限或加载任何运行环境。

### 35.1 多端筛选及导出一致性（2026-12-20）

电脑、手机及横竖平板共用权威业务数据、计算、操作和权限规则，按终端适配呈现。通用候选、筛选、详情及导出均受原岗位及数据范围约束。新开发和后续整改执行 WEB 验收规范第 6.1、9.1 节，按字段性质选用手输、候选、模糊或范围查询，Excel 保持真实业务类型。已固化范围继续执行原保护及变更制度。

## 36. 业务完成事实自动采集与进度追踪复用（2026-12-19）

企业批准 PCE-ERP 018产品设计完成自动采集及既有进度追踪接入专项，以下长期开发原则适用于全系统后续新开发及受授权整改，继续服从第34节业务流程中心主线、原固化保护和原岗位权限。

1. 先查历史、再查现状、优先复用、按需补充、避免过度开发。以实际源码、运行绑定、历史验收及当前授权/数据范围区分已开发、已加载、已验证、未加载、无授权、缺少数据、待接入、局部完善及真正缺失。不得重复建设或重复要求已通过的限定人工验收。
2. 员工正常办理业务时，原专业服务自动采集可靠取得的业务对象、精确版本、业务发生时间、系统登记时间、实际办理及责任人员、数量、质量、用途、结果与来源审计。能够自动取得的数据不得要求员工重复录入。缺可靠原始依据时明确待核，不猜测、不补造；历史补录、故障及纠错沿原授权、来源与审计办理。
3. 同一业务事实一次采集、多模块共享。业务完成事实、设计保存、送审/批准、工程确认、正式生产准入及考核得分按原业务语义独立。原始事实、变更、退回、返工、撤销及修订须可追溯，重复提交和并发不重复形成有效业务或统计。
4. 时间、进度、计划执行及偏差复用分析中心既有后台进度追踪体系及原专业权威数据、有效计算能力。绩效及专业页面从同一后台和计算结果取数，不从网页、浏览器缓存或Excel反向取得权威事实。不得为了形式集中化另建重复时间、进度或偏差计算体系、独立业务副本或者进行大规模重构；原服务满足要求时不新增服务及数据表。
5. 计划与实际、原计划与调整、业务发生与登记、真实未知与零值分别提供；同源查询应表明计算日期、口径、有效计划及来源。计划已过且无有效完成事实可以预警，禁止虚构实际完工日期。模拟、演示、健康评分和无合法依据的历史记录不用于正式员工绩效；相关实际权限与用途门禁保持。绩效按企业正式制度使用统一进度事实。此规范本身不授权数据修改、变更审批、全系统重构或实际运行发布。

### 36.1 新旧客户端及历史入口统一业务保护（2026-12-19）

新旧页面、旧客户端、兼容接口及所有保留的业务办理入口必须执行同一套当前有效的后台业务保护规则。不得因兼容旧版本保留绕过业务真实性、权限、精确版本、有效计划、用途、完成唯一性或绩效资格的写入路径。服务端不以当前最新版本替代客户端未明确确认的旧版本，也不以缺省模式变相启用手工正常完成。正常事实应由受治理业务动作自动采集，既有历史补录、返工、异常纠错应明确区分并保存真实凭据、原值、新值、责任人员、登记时间和关联审计；缺证保持待核并排除真实绩效。升级相关记录时须核查旧客户端、不同版本混用、重复提交、并发、错误范围、异常退出和历史数据保护；不得用界面禁用替代后台门禁。本节仅作为后续开发约束及本次PDE已授权整改的治理依据，不授权全系统批量改造、改变企业审批制度或实际运行加载。

### 36.2 业务结果反馈、异常恢复与移动端可用性（2026-12-20）

沿用第36节和36.1的同源、真实时间及新旧入口保护。各模块新增或整改业务办理功能时，执行以下要求。

1. 明确显示办理中、办理成功、明确失败及原因、结果待核，普通用户可在业务对象上核对结果。技术状态和追踪标识按需展开。不得把接口响应、预留、等待超时、未查到记录或清除缓存当成真实业务结论。正常办理不增加重复操作。
2. 以本人、企业、授权范围和原请求为依据，服务端保护业务事实唯一、批次完整、跨会话一致。优先复用既有请求、幂等、事务、业务记录及审计。无服务器记录时不得虚报已保留资料。恢复前重验原内容、版本、责任人及资格，继续写入由本人明确发起，禁止静默重试或换号绕过保护。重叠批次、迟到请求和安全结束必须互斥；已生效不覆盖，已结束未生效请求不得迟到生效。
3. 技术预留、首次点击、异常、核对、恢复和实际生效分开记录或说明可证范围。仅真实有效业务产生完成、进度或绩效事实，恢复不倒填，不改变原有效时间。
4. 移动端验收按实际可用宽度验证主要业务字段可读、必要操作可见且可触达，检查滚动两端、固定区域占宽、工具栏及详情入口，不能仅依赖页面无横向溢出。保持统一业务事实、权限和必要操作。

本条为后续开发约束，不授权批量改造、变更审批或发布版本。

### 36.3 审批工作与业务进度（2026-12-21）

1. 凡涉及人员审批、审核、复核或确认的业务，专业模块须按原职责和授权明确本人待办、本人发起、本人已办、办理结果反馈、原业务追溯。本人首页及岗位工作复用现有公共工作流、专业业务事实和服务端可见范围，原业务复核公司、对象、版本及当前办理权。不同业务类型、不同申请、任务及决定分别追溯。批次汇总保留每项独立意见和处理结果，区分批数与项数，不得按部件合并覆盖记录。
2. 设计完成率按当前有效设计交付项数除以应交付项数计算。技术内容未变且审批、版本与交付依据完整可核时沿用原交付，保留原人、时间和计划，不新增工作量。技术变化按受影响项重新判定。模拟用途不得进入正式生产或真实绩效。
3. 设计审批完成进度按有效已批准设计项数除以应批准设计项数计算。审批通过率按已批准数量除以已有审批结论数量计算，明确结论范围和统计期间。工程资料齐套率按该对象实际必需资料、已满足资料及工程准入条件核定，单列仍有的阻断。没有可靠分母时说明缺口，不以设计交付或批准替代齐套结论。
4. 以上指标由原专业服务给出统一口径，首页、列表、详情、导出不得另行计算。既有未接入业务按订单运作顺序分批核实，不由本条自动新增审批、变更正式业务或迁移历史数据。


## 37. PCE-ERP全系统业务自动化及人工操作设计规范

**专项版本 V1.0　生效日期 2026-12-21　正式归档后执行**

本节原位纳入《PCE CODEX 开发指令规范管理》V1.2。适用于全部专业、跨专业和公共管理功能，约束功能主题、软用主题、以后新增或接续的主题以及相关设计、开发、测试和验收。按第34至36节和项目治理总纲执行。本节规定业务设计和验收要求，不直接授权业务写入、迁移、解除冻结、上线或重放历史数据。

### 37.1 人员作判断，系统执行确定的规则

从企业实际经营、生产组织与工作量出发，先画清起止节点、对象、责任和交接。凡须人员作出业务判断或承担管理责任的事项，由有权人员办理。已有明确规则、可靠依据且无需再次人工判断的事项，由系统自动完成。目标是减少劳动、提高效率、保证准确性与责任可追溯。内部技术处理、数据维护和运行便利不能成为增加员工操作的理由。

**每项新增人工操作，均须在已有设计或任务记录回答六问。**

1. 为什么需要人来操作，省去这一步会产生什么业务风险？
2. 哪个岗位有权且负责办理？
3. 办理人须作出什么新的业务判断？
4. 须补充哪些已有来源无法提供的新资料？
5. 办理人承担什么管理责任，如何留下证据？
6. 哪些部分可由现有业务事实自动完成，仍须人工处理的依据是什么？

没有新增判断、资料或责任时，原则上自动处理。不得为内部状态转换要求人员反复确认、保存、生成、传递、同步或刷新。必要的风险确认、真实授权、独立复核和审批继续保留。程序不得代替人员决定是否批准、采购承诺、供应商选择、质量判定、生产放行、付款、对外发送等独立业务事项。

### 37.2 一次录入，全程复用与真实采集

在原企业、岗位、数据范围和对象关系内，从权威来源自动读取、引用、传递已有可靠资料。包括客户、订单、产品与部件、材料与规格、设计尺寸与数量、工艺路线和工序、计划日期、负责人和办理人、审批意见和结果、数量单位、业务来源及实际办理时间。不得把转录、重新选一次或重复填写作为接续前提。确需调整时保存原值、新值、原因、责任人、时间、来源和前后版本。已确认的人工事实受保护，刷新、重算、重入及默认规则不得静默覆盖。

以真实动作和可靠采集条件为准，自动记录实际办理人、提交、审批、开工、完成、交接和交付时间，以及业务来源、结果、版本变化、审批复核意见和审计。人员负责判断和提供意见，系统采集其真实提交内容。区分业务发生时间、登记时间、系统处理时间和业务时区。无依据时按语义显示未采集、待确认或不适用，不得以页面打开、保存资料、技术预留、计划时间代替实际发生时间。历史补录、更正和异常处理沿用受控机制，不得倒填或模拟人工操作。

### 37.3 状态、责任传递及公共工作台

以有效业务事实为触发点。提交后自动进入待审，批准后更新批准状态，退回后向原责任人产生修改要求，符合条件时生成获准版本并归档。任务完成、交接生效后相应更新完成和交接状态。依原前置条件重新判定可办理资格、进度及统计，反馈成功、退回或待核结果。不得另设没有独立管理意义的确认、同步和结果更新。

上游生效后，系统按条件、对象和职责自动判定下一节点及责任范围。满足条件的工作交给相应岗位或责任人，未满足的显示原因、缺项和处理路径。本人首页、岗位工作、业务流程中心、订单运作中心和专业模块共享同一服务端事实。按业务性质展示本人待办、本人发起、本人已办、审批结果、退回及修改要求、异常和超期提醒、后续事项、原业务直达与追溯。不得依赖口头通知、人工转抄单号或反复查找。分别表示未接入、读取失败、无权查看、暂无待办。只有授权范围完整且成功读取为空时才能报零。部分成功明确已接入范围及未知部分，不泄露越权信息。

### 37.4 批量办理及审批简化

同类对象存在重复动作时，必须评估并优先提供批量办理。按业务适用性支持单项、勾选多项、产品分组、订单、筛选范围及业务批次，说明不能合并的原因。适用于产品设计及资料送审审批、工程资料、工程与物料核算、物料清单、采购申请与审批、计划排产、工单生成下达、备领料、派报工、工序交接、品质检验、仓储出入库、交付和结算等场景。

明确区分显示范围和实际办理对象。提交前明确范围、精确对象、动作、依据、版本、可办项及排除原因，翻页、排序和筛选不得静默扩选。共用内容一次填写，个别资料或意见逐项保留。按业务支持部分通过、退回、暂缓、部分完成和异常单独处理。服务端逐项重验权限、资格、状态、版本及来源。保留可追溯的批次及逐项凭据，明确事务边界。必须原子办理的批次失败时整体回滚并保留输入，允许分项提交的须明确成功、失败、未处理及待核范围，禁止静默部分成功。不得因个别异常要求已成功项重办。

审批须有明确的管理价值、责任分工和权限依据。已有有效审批不得无依据重复，保留申请与审批分离、独立复核和必要授权。批准后具备确定规则的版本生成、归档、状态与进度更新、反馈和任务传递由系统完成。例如设计资料批准后自动形成对应获准版本，纯审批换版且技术未变、证据完整时按第36.3节承接原交付。技术变更按受影响对象重新判定。退回不生成获准版本，直接反馈原责任人。自动衍生不得混入未批准内容，历史补处理须单独受控，不随升级自动补办。

### 37.5 指标、异常与可靠性

计划、完成、进度、偏差、延期、齐套、合格率等由原服务根据真实有效事实自动计算。每项定义统计对象、分子、分母、计量单位、时间口径和业务范围，分别处理零分母、缺失及不适用。岗位、页面和终端按同一口径读取。技术换版、页面切换、重复读取不得丢失事实或重复计算完成量、工作量和绩效。模拟与正式用途依原制度隔离。

正常流程减少等待，优先提示缺资料、业务冲突、技术条件不足、质量、交期或数量异常、权限不足、审批退回、供料不足及其他须判断的事项。每项提示说明发生什么、具体原因、影响对象、责任人或岗位、处理方法和从何处继续原业务。保留合法输入与成功结果，不要求正常项重办。

自动处理须有明确触发事实、授权与前置条件。服务端校验企业、岗位、对象、来源、内容、状态和版本，防止并发覆盖、重复生效和越权读取。记录触发来源、原责任人、审批责任人、系统动作、实际处理时间、处理结果及关联审计，不得伪造再次人工操作。强一致业务优先同事务，跨事务须能发现中断、查原结果、明确恢复并防止迟到重放。未知结果遵守第36.2节，不盲目重试，不以超时或未查到判定失败。自动传递任务不等于代行审批或交易，生成下游业务对象须有专项授权和权限契约。不得绕过质量、生产准入及其他必要门禁。

### 37.6 操作界面、模块职责与开发范围

优先展示当前工作、关键对象、状态、必要依据、风险和异常、主要操作、办理结果与下一步。历史、长说明、诊断、原始数据及低频资料分区折叠，保留展开追溯。减少反复查找、上下滚动、跨页和重复输入。按钮与状态使用企业人员理解的业务语言，普通操作不要求掌握技术编号。电脑、平板、手机共用业务逻辑、权限、事实与处理规则，只适配呈现和操作方式。

|层次|职责及边界|
|---|---|
|专业业务层|CRM、PDE、SCM、MES、WMS、QMS 等维护专业资料，执行本专业办理和资格校验。|
|跨专业业务层|订单运作中心、KPI、ProfitOS 等衔接跨专业流程、运作和管理分析，复用专业事实。|
|公共管理层|审批、权限、进度跟踪、异常、工作台、消息提醒、数据分析与审计等提供共用能力。|

沿用既有服务、授权、记录和组件，禁止平行业务主档、重复计算、重复审批或相互冲突的系统。按行业、规模和实际管理价值控制范围。不得因局部问题擅自扩大为专项体系，不无据增加字段、必填资料、基础维护、审批层级、人工确认、重复计算、业务限制及技术参数。特殊要求仅约束有相应条件的对象，保留已有合用能力。

### 37.7 开发、整改和验收十二项检查

在原任务记录和合并回执中逐项给出结论与证据。不适用说明原因，未验证注明缺口，不以自动检查代替岗位实用性。

1. 是否存在不必要的人工操作，新增操作是否通过六问？
2. 可靠资料是否仍被重复录入？
3. 是否重复审批或确认同一事项？
4. 是否具备业务所需的批量办理能力并保留逐项保护？
5. 是否能自动传递到下一个有权岗位？
6. 办理结果、退回意见及异常是否自动反馈？
7. 业务状态及进度是否随有效事实自动更新？
8. 能否直接定位准确的原业务、对象和版本？
9. 责任、来源、意见、时间、版本和审计能否完整追溯？
10. 操作方式、容量和准确性是否适合企业实际业务量？
11. 是否存在可避免的等待、切换、查找或重复刷新？
12. 是否过度开发，特殊要求是否无条件限制普通业务？

高频、批量业务按实际规模、同等样本和同一权限比较前后人工操作次数、办理用时与效率，区分人工判断、页面响应、提交、回读、异常恢复。区分实测、推算和未测，不能以技术通过代替便利、准确和高效。沿用既有验收去重与冻结保护。存量差距在原共享台账登记，注明影响、优先级及后续触发节点，按真实业务演练和受影响开发顺序逐步修正，不因本节暂停在办任务或启动全系统重构。

## 38. 企业业务责任与授权一致性

PCE-ERP-DEVELOPMENT-RESPONSIBILITY-STANDARD-V1.0　2026-12-23 企业裁决，长期有效。适用于所有模块、业务流程、主题、开发整改、应用、人工模拟及验收。此节为唯一正文，变更须企业明确裁决。与第34至37节及已完成模块保护共同执行。

### 38.1 启动前按顺序核实

开发、整改前，进入新环节、安排人工操作前，按以下顺序记录当前证据。

企业业务事项 → 责任部门 → 责任岗位 → 岗位职责 → 实际员工 → 登录账号 → 角色及权限 → 业务办理资格 → 实际业务操作。

1. 部门。核实企业与有效组织架构、部门职能、专业分工和企业决定。通用名称及程序提示不证明真实组织。
2. 岗位。查责任节点和有效职责，分别核实经办、复核、审核、批准、发布、执行、承接、监督与查看。不得把正式评审或发布等同于草稿编制。
3. 人员。查在职状态、员工编号、部门岗位、有效任职、账号唯一绑定。兼岗、代理、委托及临时授权另验依据、期限与范围。
4. 权限。查账号、实际角色、菜单功能、动作权限、数据与公司、部门、单据范围、对象状态及服务端当前资格，同时查越权、缺权、错配和职责冲突。不得由权限反推职责，不凭可见页面、历史经办、测试身份或全权账号指派人员，不借管理员代办或擅自加权。

§37.1 六问之前先回查组织架构、部门职能、岗位职责、流程责任节点、员工账号、角色权限、数据业务范围、已有功能及办理历史、原企业分工裁决、固化保护十类依据。优先继承，冲突时按最新企业明确裁决及有效配置分别记录应然与实然。相同事项可引用前证，须核实组织、人员、任职、权限、范围、裁决、业务版本及有效期仍一致。变更或无法证明时重新核验。由系统和开发程序优先自动取证，不新增企业填表、审批或重复录入。

### 38.2 差异与提交边界

A 岗位正确但权限不足。B 权限超出职责。C 部门或岗位归属不符。D 员工、岗位与登录关系异常。E 经办、审核、批准或发布冲突。F 历史测试、兼容或临时授权待定。G 责任分工未明确。可多选，逐项记录实际情况、应有职责、差异原因、形成历史、影响范围、建议方案、是否需企业裁决。未证实的证据注明未知。
职责或资格未明确时暂停对应实际提交。其余开发、只读核查和隔离验证继续。未经企业明确批准不得调整组织、职责、任职、权限、角色或数据范围。保留既有合法业务和原办理人、数据、审计。沿当前订单及近期流程逐步复核，优先跨部门冲突，不集中重做历史模块。

### 38.3 协作与页面

专业模块办理，订单运作中心组织跨专业衔接，复用公共进度、分析和异常能力。逐节点列出上游提供人、本岗事项、自动承接数据、人工判断、下游接收人及所需资料、异常责任与原风险传递。不得以跨模块授权跳过部门职责。功能负责核实服务端责任及权限依据，软用独立复核原岗位页面、真实入口、可办及不可办原因。当前事项、责任部门及岗位、办理人、已完成、待办、缺项、异常、下一操作与责任岗位必须依据有效事实展示。职责未明显式待核。仅查看人员需能区分无权、未办理、资料缺失、读取失败和真实零值。

### 38.4 人工模拟指导与交接模板

企业指引依次填写以下十四项，开发侧生成，简明中文。未知项说明缺口并暂停相应提交，技术证据可折叠。

1. 当前业务事项
2. 上一步完成情况
3. 责任部门
4. 责任岗位
5. 实际办理人姓名
6. 员工编号及登录账号
7. 岗位职责依据
8. 实际权限与办理资格
9. 操作菜单及按钮
10. 人工判断或录入
11. 系统自动承接
12. 预期结果
13. 下一责任部门、岗位和人员
14. 异常处理方法

### 38.5 持续检查

每次启动、交接、压缩恢复或开发人员切换，回读本节和共享台账，交接事项与范围、四核证据来源和有效时间、未决差异、禁止提交范围、继承成果、下游及风险。功能与软用合并交付时，在第37.7节十二项检查基础上，FINAL／CONSOLIDATED 必须列四核顺序与结果、A–G差异、受限提交、人工指引适用性、历史保护及独立复核边界。使用现有 verify:completed-module-contracts 全量检查规范引用。开发侧可追加 --responsibility=<核查JSON路径> 检查证据结构和提交建议。自动检查不等于职责认定或操作授权。

### 38.6 业务职责与权限对应总表

PCE-ERP-RESPONSIBILITY-PERMISSION-MASTER-V1.0 由本节统一接入。新主题、接续、交接和发版按 [总表维护规范 V1.0](PCE-ERP业务职责与权限对应总表维护规范V1.0.md) 回查适用动作。由 completed_module_registry.v1.json 的 responsibilityMaster 指向受控总表。开发前后、实施、培训、验收及上线均执行，按原第38节报告四项结论、总表变更、版本证据和残余影响。不能由程序指定人员或仅按权限任命。


### 38.7 全系统岗位授权与业务分工

PCE-ERP-ALL-MODULE-POSITION-AUTHORIZATION-V1.0，自企业裁决起长期生效。适用于存量、在建和新增的所有专业、跨专业及公共模块，覆盖开发、实施、日常运作、人工模拟、岗位培训、功能及岗位验收、上线和后续交接。改变原则须企业明确裁决。

1. 岗位统一授权。按企业、部门职能、岗位职责和流程动作确定常设权限及范围。复用组织、岗位、角色、数据范围和原授权服务。禁止在程序中固化客户、员工、账号、订单或样本编号。
2. 人员按岗继承。入职、调岗、离职、停用、兼岗、代理和到期按当前有效任职及期限重新判定。兼岗代理须有依据并核职责分离及不相容职责。失去任职或分工须停止原资格。完整保留授权依据、变更记录、历史操作及原办理人。
3. 业务自动匹配。按企业、组织、业务归属、职责、任务分工、对象、用途、状态、有效版本和上下游关系取交集。严禁逐单授权，包含逐单申请、审批、维护授权名单或配置记录。正常派工、负责人指定、业务审批和交接仍按原业务进行，分工不得代替岗位资格。两者有效即自动匹配，跨模块承接不得重复授权或增加人工审批。
4. 系统实时核验。服务端在查看、新增、修改、删除、保存、提交、审核、审批、发布、撤销、导出、批量等动作核验同一事实。菜单、直达、接口、复制、派生和等效入口同受约束。对象范围缺失不得放行。保留企业隔离、正式与测试隔离、制衡和原审批关系，按钮及前端参数不能充当权限依据。

第38.1节启动核原成果及总表，第38.4节指导只列必要业务操作，第38.5节统一交付。每项变更附同岗第二张合格单零新增权限、同岗换人、跨单跨企业、无分工、岗位或授权失效、等效入口、职责分离和历史保护证据。分开记录资格成立、资料齐备及真实办理结果。按第38.6节登记十类存量风险，先核后改，优先当前订单及高风险动作。未覆盖须明确留项。未获企业批准不批量改变现行权限，不推定存量已经合规。


#### 38.7.1 业务分工与变相授权的边界

PCE-ERP-BOM-BUSINESS-DIVISION-1902。全系统禁止把逐单授权改成逐客户、逐项目、逐产品或逐部件申请、审批、建名单、配置或维护系统权限。企业按岗配置常设动作和范围。主管安排工作、人员交接、期限和接替只改变业务归属，不授予岗位、角色或额外功能。不得自派扩大本人业务范围，不增加权限审批。跨模块按本业务真实关系承接。

工艺及测试BOM在有效任职、职责、动作资格与业务条件成立后，依次核对具体工程技术任务、项目技术负责人、有效客户技术负责人、部门已配置的常规分工。不能唯一确定时由责任主管安排。高优先级存在明确排除、失效、冲突、未完成的交接时停止对应办理，不能回退到更宽的资格。客户技术负责人可选，不强制先建档。允许一人多客户、同客户分项目、同项目分任务、按产品类别安排常规工作。无一有效依据时不得放开全部数据。其他模块按各自业务关系实施四项原则，不机械套用该顺位。

工艺部门经理负责本部门技术任务的安排、调整、期限及交接，不据此管理系统角色、通用权限或其他部门人员。复用原业务入口，变更校验当前任职、适用范围、职责分离和上次业务事件。领取、预检、提交、派生及回读按当前有效事实重新核验。分开记录资格、工作分工与业务结果，保留失效前的办理人、版本、申请及审计。入场与交接须核在办业务，按第38.7节补验两单零增量、无客户专档、分组边界和旧窗口失效。


#### 38.7.2 常规分工长期有效、正常业务自动承接

PCE-ERP-BOM-REGULAR-DIVISION-1906。全系统适用场景执行第38.7节四项原则。稳定的岗位职责与常规业务分工可以长期有效。正常业务进入已覆盖的范围后，系统自动匹配办理人，实时核验任职、职责、范围、对象、用途、状态、有效期、职责分离及适用的业务依据。客户、项目或单据是新增的，不单独构成重新登记或确认的理由。没有明确截止日期且业务允许时，可按长期分工办理。长期分工不豁免每次资格复核。

不得以重复分工登记、重复任务确认、重复人工操作或重复跨模块确认变相实行逐单授权。首次设立或调整常规范围时由责任主管按实际工作判断。保留确有管理意义的派工、业务分配、专业判断、审批、交接及特殊任务调整。有明确例外、排除、到期、冲突、交接未完成或无法匹配时，仅暂停受影响范围，交原责任主管核实，不能向更宽范围自动回退。其他合格业务继续承接。

工艺和测试BOM日常优先建立部门常规分工，运行时仍按第38.7.1节从具体到一般匹配。其他模块按各自业务关系执行。开发、实施、培训及验收须在原证据中区分首次投入和每张正常业务的人工操作，至少对照同范围第二笔、越界和真实交接。既有岗位和分工足够时，新增系统授权、重复分工和重复任务确认均为零。特殊干预应有实际业务理由及可追溯结果。不要求企业另填核查资料。


#### 38.7.3 标准BOM、工艺材料消耗与差异承接

PCE-018-BOM-SUPPLY-1911-LOAD-CONTINUATION。开发、实施、岗位培训、人工模拟、系统验收及客户上线长期执行。以原业务流程为先，沿用原工程、物料、版本、BOM、工艺和计算服务。相同的产品结构、自制半成品结构、直接用料、工序消耗和配方只维护一次，按有效版本复用。正常订单自动匹配，严禁逐单或逐部件重复录入、重复分派或重复确认。系统承担对照与计算，工艺岗位处理特殊要求、缺项、冲突和差异。适用第38.7至38.7.2节，禁止以重复操作变相授权。

匹配前核实企业与对象范围、产品及类别、材料、规格尺寸、工艺及工序、基数、计量单位与换算、审批、用途、状态、版本和有效期。版本唯一且来源、适用关系和业务资格均有效时才可承接。保留引用版本、计算输入、来源、精度和差异依据。变更须分析在办单影响，按原机制形成新版本，不改写旧单快照和审计。未命中、重叠、失效、特殊例外或未知量，明确缺项并暂停相应计算。不得推定用料、供期、损耗、配方、规格或库存。测试、历史、正式及隔离模拟分列。

工程净量已含件数时不再乘件数。先按可互换池、可用日期和用途核实库存、占用、冻结及有效在途，抵扣半成品后仅对待制量向下展开，直接用料独立计算。损耗、利用率、余量和换算均只计一次。分工序核实材料需求、齐套及计划影响。验证同条件第二笔自动复用、条件差异、权限、冲突、跨用途、未知量、版本变更和历史回读。缺项只交相应责任岗位，不扩展审批，不以试算代替正式准入。按总表维护规范6.3归档。


#### 38.7.4 工程数据自动承接与反向追溯

PCE-018-BOM-MRP-APS-INTEGRATION-1915。全部模块在开发、系统集成、企业实施、岗位培训、人工模拟、系统验收及客户上线长期执行。一次有效录入，多环节自动引用。一次有效计算，多环节共享结果。原始依据完整保留，后续业务自动承接。业务结果能够反向追溯，变更影响能够向后查询。有效输入不得要求下游重填、重算、重认或重批。人工只处理新增专业判断、差异、例外、变化及实际决定。继续执行第37节、第38节四项核查、岗位授权与自动匹配，禁止逐单或逐客户、项目、产品、材料、部件变相授权。

按实际适用性贯穿销售评审、拆单设计、工程、BOM、消耗、路线产能、供应库存、MPS、MRP、APS、批次计划、工单、MES、派工报工完工、转序齐套、品质异常、进度、入库发运交付与运作中心。关联企业、客户、项目、订单行、类别、产品部件、实例、批准修订、材料规格与供应、尺寸数量单位、面积见光封边、方向加工纹理、孔位安装、配方损耗及利用率、资源日历、审批风险与交期，及实际完成、合格、返工报废。保持产品数、部件项目与实物、编码、规格、可互换池、自制外购、任务与工序口径分离。按原精度分单位汇总，显示与业务取整分离。

以授权范围内可靠主外键、业务对象和版本为依据。禁止名称拼接、顺序推断、编号加减。双向保留原始值、单位、来源编号、版本、有效时间、计算方法、经办人员及结果。核对工单至订单行、需求至原始尺寸、投产量至部件及产能标准的真实关联。上游变化须列明影响，未办理重核范围，草稿提示差异，已确认走原变更，已下达、已开工、已完工保留原版、计算依据、审批与实绩，不得静默换版、覆盖冻结值或自动改变执行。资料未知、无权、未办和读取失败分列。

按总表维护规范6.4登记业务数据承接及反向追溯对应表。018优先，其他按风险滚动。正向验证同源复用和逐项反查，反向验证缺链、错误版本、跨范围与异常。未实测须列缺口，规范及自动检查不能代替业务验收。


#### 38.7.5 运行保障和业务接续

适用于全系统现有模块及新增、升级、实施和运维。按业务流程和实际岗位验证启动、查看、断线、重连及恢复，功能与界面共同保护用户未提交输入。只有明确批准启用、版本与数据库绑定核验通过的环境可以自动启动。沿原入口逐层验证依赖、进程与接口，禁止默认库、备用源码、并行旧入口和跨环境会话。例行登录、睡眠唤醒、进程退出和长时间空闲后应重新检查，有限次退避、超限停启、保留证据。停用、维护、冲突和绑定不明时不强制拉起，不终止不明进程。不得关闭系统安全或电源策略。

登录失效应由本人重新认证，重核公司、岗位、对象、用途和版本后恢复已授权只读导航。保留业务键和未提交输入，不在网址、日志中带凭据，不代登录，不重放提交、保存、审批或生成。结果不明按原申请号回读。内存试算失效明确提示重新试算。继承 BOM 结构扩展、工程数据自动承接和反向追溯。开发、实施、培训、模拟、验收、客户上线、升级及日常运维按 Deployment Guide 的部署分类和证据要求交接。适用的活动环境清单在交付或变更前传入原保护检查器 --runtime-continuity，未完成实机重启、唤醒或跨夜的不得通过长期验收。


#### 38.7.6 订单全过程优先（PCE-ERP-018-TWO-ROUND-SIMULATION-R1）

企业长期决定，适用于全部模块、共同开发、接续整改、企业实施、业务模拟、培训、验收和后续维护。

**先贯通整个订单运作流程，再深化各专业模块，避免过度开发。**

1. 启动时按实际销售接单到交付顺序，查最近一个已完成事实、下一个原岗位需要办理的动作、阻断原因及可以继续的其他环节。优先处理影响运作、数据完整性与安全的真实断点。
2. 先查原功能、来源、原菜单和既有业务结果。新增前说明当前必要性、岗位使用价值及对主线的影响。可复用即承接。非必要算法、专业细节、扩展和组合研究分期登记，注明重启条件。
3. 每轮优先交付岗位能操作、前后有连续业务记录、数据能自动承接且可恢复的成果。分别记录代码、隔离验证、企业本人操作、实际加载和正式验收。报告篇幅、测试数量和模型比较不能代替真实贯通。已完成且未受影响的操作不重办、不重复验收。
4. 按第37、38节保留权限、原审批、质量、库存、职责分离及放行保护。局部缺项只阻断真正依赖它的动作。模拟条件、事实来源、作用范围及与正式业务的隔离须明确。保留BOM结构可扩展、工程及业务数据自动承接、双向追溯、稳定运行与异常恢复四项要求。正式执行须另有有效业务依据。
5. 交接说明当前可操作的第一步、上游与下游责任、最短连续实测路径、未通过或待裁决事项以及延期处理安排。后续变更按企业明确裁决办理。


##### COMP001-R1-APS-V2-1934　第一轮批次执行与质检接续（企业裁决 2026-12-25）

仅限该企业有效制度。成品检验包含适用路线的油漆检验。沿用成品检同一正式工序、工时、检验依据及独立质量职责，禁止重复建检验工序、任务或齐套点。油磨质检、成品对色及面漆按原工艺保留，不替代成品检。试装、白坯检验、成品检验分别加工后整组放行；包装须开工前齐套、完工后整组放行，含应包装的无油漆路线。适用成员按批次版本和原有效工艺，不因早到、零转序分摊或物料假定齐套而自动接收。
本工序及下道工序各由有效班组长按本人工作中心办理转出、实收，双方分别核量、核状态和交接依据。保留独立复核、质检及不相容职责。工序映射与任职读取受控配置，历史试排只读，语义澄清不得改写历史、自动重排或扩大正式授权。原始裁决与限定验收见共享台账 manualAcceptanceRecords 同编号。


#### 38.7.7 原专业软件维护、模拟及上线验证最高运作规范（第四阶段企业裁决）

本规范适用于ChatGPT、Codex及所有相关开发、维护、核查话题。

1. 软件模拟必须使用原来已经开发的软件成果。

2. 必须按照原专业模块、原操作页面、原业务流程、原业务单据、原岗位职责及原审批机制进行。

3. 允许对原有软件进行维护、修改、缺陷修复和必要完善。

4. 未经企业明确同意，不得进行新的业务功能开发。

5. 不得以模拟、隔离、适配、临时过渡、验证方便等名义，另行开发与原有功能相同或相近的业务处理程序。

6. 不得另行建立独立的模拟业务状态、业务审批、报工、产出、转序、签收、库存及进度处理逻辑。

7. 同一业务功能必须保持唯一性。电脑、手机、工作台及其他入口必须共用原业务规则和原业务凭证。

8. 原功能出现问题时，应首先查明原因，在原功能基础上维护和修改。

9. 如确实需要新增业务功能或改变核心业务对象关系，必须逐项说明原功能、现有缺口、修改方案、新增理由及影响范围，提交企业批准后方可实施。

10. 不得将新增功能通过更换名称、拆分程序或在原文件内增加独立逻辑等方式归入维护修改。

启动及交付时逐项登记原页面、原服务、原凭证、岗位、核准依据、改前改后差异与回退。核实等效入口共用凭据，区分原页面、原服务、实体终端和未验证。按38.7.6优先保障原专业路径，禁止将辅助入口的独立状态认作原专业业务。


#### 38.7.8 原专业成果优先、软件完善与模拟数据清理（第五阶段裁决）

本条补充38.7.7。适用于全部相关开发、维护、测试、模拟和上线话题。关于专属模拟资料的保留与处置如有冲突，以本条最新企业裁决为准。

（一）原开发成果优先使用原则

1. 模拟阶段及以后真正上线测试阶段，必须使用原来已经开发的软件成果。

2. 必须按照原专业模块、原操作页面、原业务流程、原业务单据、原岗位职责及原审批机制进行软件运作。

3. 允许对原有软件进行维护、修改、缺陷修复及必要完善。

4. 未经企业明确同意，不准进行新的业务功能开发。

5. 不得以模拟、隔离、适配、临时过渡、验证方便等名义，另行建立与原有功能相同或相近的业务处理程序。

6. 同一项业务功能必须保持唯一性。

7. 电脑、手机、二维码、工作台及以后可能采用的语音操作，必须共用原专业业务规则、业务单据和业务处理结果。

8. 对原功能进行维护、修改时，应首先查明原功能的设计目的、业务规则、使用范围及实际问题。

9. 不得通过修改原文件名称、拆分程序或在原程序中加入独立业务状态等方式，将新增开发归入维护修改。

10. 确需新增业务功能时，必须逐项提出新增理由、现有功能缺口、原功能复用方案、影响范围及具体建议，提交企业批准。

（二）软件完善优先于模拟数据保留原则

本条为企业本次新增的最高运作规范。

1. 所有模拟数据均不得成为PCE-ERP软件开发、维护、修改和完善的障碍。

2. 软件模拟的目的，是通过实际业务操作发现问题、解决问题、完善软件，最终使软件符合企业真实管理及运营要求。

3. 不得为了保留已经办理的模拟业务，牺牲软件架构的合理性、业务逻辑的正确性、数据关系的完整性及软件功能的唯一性。

4. 不得为了接续历史模拟数据，另外开发重复业务程序、模拟专用业务规则、临时业务单据或长期保留不合理的兼容处理。

5. 当本次模拟数据与正确的软件业务逻辑发生冲突，确实影响软件维护、修改和完善时，企业同意删除本次模拟产生的全部专属模拟资料。

6. 以前关于必须保留018模拟现场、必须保留23笔模拟流水、不得放弃已办模拟进度的要求，按本次新规定调整。

7. 如现有模拟数据不影响软件完善，可继续保留，作为问题追溯和历史验证依据。

8. 如现有模拟数据确实影响软件完善，可以放弃原模拟进度，不再要求从原办理节点接续。

9. 待软件维护、修改和完善后，允许采用新的订单，从原始销售接单开始，按照原专业软件完整业务路径重新进行人工模拟。

10. 不再将018订单能否原地恢复接续，作为判断软件整改成功与否的必要条件。

（三）模拟资料清理的授权范围及要求

企业已经同意在上述条件成立时清理本次模拟资料。

请先核实数据性质和关联范围，区分：

A. 本次模拟专属业务数据。
B. 本次模拟形成的临时数据及模拟状态。
C. 本次模拟使用的隔离测试数据。
D. 企业共用基础资料及正式业务数据。
E. 软件开发成果、技术资料及历史审核依据。

如确有必要，可清理A、B、C类中能够明确认定为本次模拟专属、且清理不会影响其他业务的数据。

清理前应完成：

1. 明确说明现有模拟数据影响软件完善的具体原因。
2. 列明拟清理的数据对象、数量、关联关系及影响范围。
3. 建立独立备份及恢复点。
4. 验证恢复可行性。
5. 核实清理不会影响其他订单及企业正式业务。
6. 保留清理前后的记录及核查结果。

满足上述条件后，在本次授权范围内可以执行，无需重复要求企业批准同一清理事项。

以下资料不得按照模拟专属数据直接删除：

1. 企业组织架构、部门、岗位及人员。
2. 企业现有账号、权限及职责配置。
3. 共用产品、材料、工艺路线及标准产能。
4. 共用工程核算标准及规则。
5. 其他订单正在使用的资料。
6. 正式采购、库存、财务、销售及其他真实业务数据。
7. 软件源程序、有效开发成果及项目治理资料。
8. 企业已经审核确定的管理制度及审批意见。
9. 应保留的原始审计、变更记录和独立备份。

018订单如涉及正式销售来源、真实审批资料与模拟资料混合，必须逐项识别。

无法明确区分的数据，先保留并单独报告，不得扩大删除范围。

不得直接清空企业数据库。

本次授权属于有条件的模拟数据清理授权，不要求立即删除全部模拟资料。


#### 38.7.9 工程核算整合、软件唯一性与组织保护（第八阶段企业决定）
1. 变更前追两次工程核算的版本、来源、服务、接口、数据表、规则和原始回执。按同一批准版本、精度及业务条件实测比较。保留后期有效改进与必要原内核，不因单笔阻断退回旧方式，不建第三套核算。预核与批准后核算、计划与实绩、标准与实际效率、净需求与可用量、报工与合格、独审与质检、计划与实收分开。
2. 同对象、动作、适用范围和结果，办理逻辑、计算规则、权威来源、有效写入、状态转换、权限审批、数量与进度结果、可追溯的当前业务凭证八项各自唯一。修改、统计、查询、导出、缓存失效及恢复前后均核验。单件、整单、电脑、移动、扫码、运作中心、报表、导出和待办复用原服务。禁止双写、重复审批、静默读取旧快照、历史模拟作为当前事实或缺源回退。列调用图、来源键、失效条件和唯一活跃入口，保留历史只读。替代能力、反例、恢复和回退实证齐备后才能提出退出。实际退出、加载、迁移另批。
3. 组织、部门、岗位及职责、任职、角色、菜单、动作、数据范围、审批、工作中心、业务责任默认保持。先核真实配置、隔离差异、测试任职、程序取值、兼岗、期限及对象。仅限实际必要增加、明显错误、明确矛盾、与已批准业务职责冲突四类逐项提出调整，未经批准不得实施。不得借账号、取消本人范围或为测试扩大权限。
4. 启动、接续、自查及交付前均核对以上要求，附版本及来源证据、正反例、实际差异和可恢复证明。原专业页面、服务、函数、历史、静态和未验、失败分别记录。人工结论与开发验证分开。原43项及已批4项在既定范围内继承。


#### 38.7.10 基础资料权威、部件工艺和版本追溯（第九阶段及补充指令01）

1. 企业最新明确裁决及已确认的管理要求优先。现行业务只使用系统中经过合法维护、按原制度审核、批准、发布且在相应业务时点和范围有效的数据。历史业务按当时批准依据和冻结版本追溯。多环境、多版本须查明环境、来源、历次维护、审批发布、适用范围和实际生效关系，禁止按最大编号、最新修改、首条或最早导入选择。
2. 最初导入 Excel 仅作来源追溯及历史程序复现。不得据此判定现行数据错误，不得拿旧表恢复、覆盖、替换、纠正后续系统资料或重新导入以打通程序和测试。现行系统也须查错。区分原录入、后续维护、基础关联、程序读取匹配计算、历史与现行混用、环境不同步、业务要求变化，逐项记录证据、实际后果、处理和待验。
3. 门、墙、柜体是产品分类。产品可含多个部件、配件及材料，各自可采用相同或不同适用工艺，油漆、免漆、无工艺及其他有效工艺分别核实。免漆与无工艺不得合并。整体工艺不得覆盖部件。同一材料可按不同设计和加工要求采用不同适用工艺。禁止仅凭名称、编码、分类、背板名称、见光为零或封边为零推定工艺。
4. 分别核对分类、材料属性、部件加工要求、工艺、路线及工序执行决定。按批准拆单、部件要求、适用关系和有效路线版本逐件确定所经工序。缺失、冲突、失效、无权均须明确提示并阻止错误办理，禁止回落到销售行或产品默认值。标准路线沿用原发布版本及批准依据，不为单件选择改变企业标准。
5. 同一产品内多路线按原组装、试装、检验、包装等规定汇合和齐套。区分独立量加工、必经无独立量计时、有据随批保管交接、不经过后续汇合。不得强加经过、报工、审核、转序或假量。共同资源按批次、成员、修订和路线核验，单行亦可多部件多路线。纠偏须按原修订审批重新冻结并核查下游有效性，历史保留。
6. 开发维护、交接、数据恢复、版本回退、模拟和上线逐项分列历史版本复现、现行有效数据验证、企业最新要求验证。恢复须核同点程序与库、审批冻结和后续维护数据保护、回读与禁止错误消费。遗漏任一适用核查不得称全链通过。


#### 38.7.11 订单优先、部件技术数据及物料承接边界（第十阶段企业决定）

1. 原专业订单运作从营销接单至交付，优先接通工程核算、执行安排、工时、批次排程、工单和车间。物料系统继续独立运作。暂缓半成品展开、排版损耗、库存抵扣、缺料请购、自动备发领料的完整衔接。保留原净需求、BOM、采购、仓储、正式控制与审批。从部件净需求原记录保留公司、订单行、实例、部件、版本、审批、尺寸数量单位精度、材料与技术要求、工艺路线、必要色板、S/Q/R、核算与BOM、变更及有效性双向追溯。不得另建账或给排产增加物料专项前提。
2. 厚度为技术数据。坯板、拆单、成品的厚度分别记录。可靠来源自动取得，不能取得时原技术岗位可手填。未知保留为空，不猜测、不默认零或18毫米、不新增审批。仅相应技术、工艺适用性及质量要求按原职责处理。厚度本身不参与工序投产量、标准产能、工时、计划和排程，不得阻断工单或无关生产环节。用自动、手工、空值、未接入、坯板与成品不同五种同条件样本验证。
3. 门墙柜按批准部件、有效技术要求和适用关系取工艺和路线，允许一行多路线。无工艺、免漆、油漆等分开。分别处理独立量、必经无独立量、零贡献实物与不经过。共同批次按企业、订单号、批次号、内部身份、版本、审批和分配修订校验，共用资源占用一次，核部分撤回、余额、全撤、重排及旧版拒绝。生产计划与标准产能按原分工，系统自动计算投产量，不逐单增审。
4. 假定齐套仅在原隔离测试机制内有效，未核、假定、库存齐套、备、发、领分开。正常与返工工时分开，合格产量不得重计。油漆质检、成品对色归油漆车间，白坯检、油磨检、成品检及必要放行按品保原责，不普加审批。产品及整批交齐按各自应收范围最后有效实收，保留加工、独审、转出、接收、入库各时点。
5. 遵守38.7.7至10，原专业单据及有效读取唯一。旧模拟只供历史查询，缺源不得回落。订单测试进度不阻碍维护，未经批准不关闭在用入口。完整链按同一合法订单、同一隔离库和同候选检验，不用分库、旧样本或预览冒充。代码、同点恢复、岗位实测、企业验收分列。


#### 38.7.12 原专业连续模拟、缺陷与后续需求分列（第十二阶段及补充01、02）

1. 开发、维护、模拟及上线测试先用原专业模块、原页面、原服务、原单据、原计算和原审批串联订单。优先验证 APS 计划、共同排程、资源和工单，再沿 MES 原任务贯通派工至实收、品质、齐套及入库。回归、运行性能、保护和全端权威读取同步进行。以同一合法复杂订单、同一隔离库、同一有效版本的真实证据评价。不得用修改量、测试数、历史样本或不同分支拼成通过。
2. 能运行的立即模拟。原缺陷直接在批准范围内隔离修复并复验。配置缺失优先补合法验证条件。确属未开发且未批的功能只登记。原流程中任一阻断保留事实，先继续其余可行路径。禁止降低权限、审批、数量、质量、用途或有效性门禁。不得为保留旧订单另造流程。依次查原单、派工前完整恢复点、新独立复杂订单，分支分开登记。
3. 统一续编《PCE-ERP本轮模拟及已批准缺陷整改跟踪表》和《PCE-ERP功能完善与后续开发计划》。前者跟踪原有模拟、企业已批修复及有限扩展、原程序缺陷、结果和未结原因，未完成不得移出。后者按永久编号仅列确缺或明确暂缓的新功能，保留需求、依据、影响、优先级、依赖、工作量（未知写待评估）、验收、企业意见、状态和台账版本。登记不构成批准。生产跟单分管、替岗、撤回到期及待办接续继续执行。生产任务改派、已开工换人、在制品变更保管人、共享成员任意退出、完整物料自动衔接及语音新增暂缓，原模块照常使用。
4. 新复杂订单派工前一次核实订单及产品、部件独立材料工艺、有效路线、工作中心、标准产能及日历、执行工序、执行人、交出和接收人、跟单、独审、必要质检和主管、齐套汇合条件、测试仓资格、全部测试身份合法性和恢复方式。逐工序查部门、岗位、任职、人员、动作、角色、节点、数据范围和职责分离。任务冻结后不得借用人员或修改责任绕过。关键恢复依据覆盖核算后、排程后、下达后、接单后、派工前、开工前、品质异常处置前、转序前、包装和成品入库前。复用同点备份并回核业务内容。
5. 每步就原凭据分别核实际办理、拒绝、防重复、版本失效和恢复。同车间范围实收与跨车间交出在途分列。无独立量按实物与独立工时，零贡献随批实物保留，明确跳过另列。未经企业另批不改保护基准、不切换实际环境、不改实际权限。


### 38.7.13 企业管理依据先查后报（第十二阶段补充03，长期执行）

涉及组织、部门、岗位、人员、职责、权限、工艺、工序、物料、产品、计量单位、工作中心及生产管理规定时，先查原系统对应模块、有效属性、原始业务记录、批准版本及历史变更。注明环境、对象、业务时点、适用范围与证据位置。保留历史冻结事实，按最新企业裁决核现行要求。原始 Excel 只供导入追源，不作现行依据，不得据此回灌。系统已有明确依据的事项不得要求企业凭记忆重述。

只有资料确实缺失、不同有效资料矛盾、系统与最新裁决明显冲突或需要新的管理决定，才集中报企业核定。列出原证、缺口、影响及最小决定，不把新管理要求视作未经批准的新功能开发授权。
