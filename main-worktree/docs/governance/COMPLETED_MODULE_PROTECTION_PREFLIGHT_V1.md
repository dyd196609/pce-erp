# COMPLETED MODULE PROTECTION PREFLIGHT V1

状态：ACTIVE。适用于每个正式开发、整改、Migration、Recovery、权限、页面、Meta/Registry、Runtime、Generator、测试和 Production 任务。

## 输入

- 拟修改文件与业务对象；
- 当前 `completed_module_registry.v1.json`；
- 命中模块的 Freeze Contracts 与 Source Baseline Manifests；
- 共享依赖反向索引；
- 用户 Unfreeze 授权原文。

## 强制步骤

1. 输出 Completed Module Governance Reading Receipt。
2. 将拟修改文件与直接实现文件、Frozen Shared Dependencies 做精确匹配。
3. 列出受影响模块、契约、风险与所需回归。
4. 检查业务对象、名称、路由、菜单、组件、API/Data Authority、权限、Workflow 和 Golden Identity 是否可能漂移。
5. 若命中 Frozen Core Contract 且无明确用户授权，停止修改。
6. 若未命中或仅命中声明的 Allowed Extension Point，制定非回归计划。

## 唯一输出

- `SAFE TO MODIFY`：没有未授权 Frozen Core 影响，且非回归计划完整；或
- `UNFREEZE AUTHORIZATION REQUIRED`：命中 Frozen Core/共享依赖但无有效授权。

任何不确定匹配按影响处理，不得静默放行。没有 Preflight 结果不得改源码。

## Build Gate Contract

正式 Build Chain 必须调用 `verify:pce-completed-module-protection`，对冻结契约、Route、API/Data Authority、Menu、Permission、Golden DB/API/UI continuity 和 Shared Dependency impact 做确定性检查；未授权 drift 非零退出。脚本缺失或未接入时，`Build Protection Gate Contract = PASS` 仅表示本契约成立，`Build Gate Runtime Integration = PENDING`，不得误报执行器已生效。

## 责任一致性门禁

PCE-ERP-DEVELOPMENT-RESPONSIBILITY-STANDARD-V1.0。每次新任务、接续、上下文恢复及交接必读[上位开发规范 V1.2 第38节](D:/Dev-PCE/Source/docs/governance/PCE%20CODEX开发指令规范管理V1.2.md)。部门、岗位、人员、权限依次核实。职责未明暂停相应实际提交，保留历史。开发前记录四项依据、范围与差异。交付时运行 node frontend/scripts/verifyCompletedModuleContracts.mjs --gate=all，另加 --responsibility=文件路径 可核开发侧证据。

- PCE-ERP-RESPONSIBILITY-PERMISSION-MASTER-V1.0 按上位开发规范 V1.2 第38.6节接续。启动、变更及合并交付核对 Completed Module Registry 的 responsibilityMaster 与总表维护规范，实施、培训、验收及上线沿用同一入口。


## 岗位授权预检

PCE-ERP-ALL-MODULE-POSITION-AUTHORIZATION-V1.0。依上位开发规范 V1.2 第38.7节执行岗位统一授权、人员按岗继承、业务自动匹配、系统实时核验。禁止逐单授权。核对对象字段、企业、任职期限、职责和动作范围。证据缺失暂停对应实际提交。原门禁 --gate=all --position-workspace 核两级入口，--position-authorization=本地JSON 核验证据声明和交付限制。


### 自动承接预检（上位38.7.4）
启动核对原来源和可复用计算。变更前核对范围、职责、版本、单位与实际状态，变更后验证正反向追溯、越权、历史保护及影响。执行现有 all 门禁并传 --trace-register=总表同目录上两级的decision-data.json，核对业务数据承接及反向追溯对应表。结构检查不作功能通过依据。


### 运行预检（上位38.7.5）
首次改动前确认环境类型、批准清单、依赖、版本和数据库、并发任务及维护状态。拒绝历史环境自动启用、占用端口强接管、无限重启、明文口令和业务重放。新增模块复用运行规则。新增部署或升级执行 node frontend/scripts/verifyCompletedModuleContracts.mjs --gate=all --runtime-continuity=<交付清单路径>，核查重复启动、冲突、恢复、故障及反例，按实测独立判定运行结果。


### 订单主线预检（上位38.7.6）
首次改动前记录已完成事实、下一岗位、真实断点、已有功能、必要增量、当前价值及影响、并行可继续的节点和延后项。交付回查业务连续、四项固化与正式保护，分开记录企业验收和开发验证。


### 原专业维护预检
启动、接续、核查和交付均必须全文读取上位《PCE CODEX开发指令规范管理V1.2.md》38.7.7 原专业软件维护、模拟及上线验证最高运作规范。预检须证明原专业办理路径唯一，新增或核心对象关系变化无逐项批准即阻断该项。


### 第五阶段最高运作规范预检
启动、原专业维护、模拟及上线复核执行上位第38.7.8节。查明原业务目的、唯一凭据和维护边界，先核模拟数据是否实质妨碍软件完善，再按分类及恢复条件处理。禁止将保留模拟进度作为验收门槛。


### 第七阶段唯一性与组织保护检查
共同启动、接续及交付前按上位规范第38.7.9节核查两次工程核算同条件择优、八项唯一性（含可追溯的当前业务凭证）、组织权限保持及仅四类差异（含与已批准业务职责冲突）提审。功能负责原服务、读写入口、原单据及恢复，软用独立核入口、岗位与跨端事实。保留同条件比对、失效拒绝、历史隔离和无双写证据。未通过项不得按完整链交付。


### 部件工艺与权威依据检查（第九阶段补充01）

按上位规范 V1.2 第38.7.10节执行。企业最新裁决优先，核业务时点系统合法维护审核批准发布版本及适用范围。历史按当时批准冻结追溯。初始 Excel 仅追溯，禁止据其判错、覆盖、回填或重导解阻。逐件核对设计加工要求、材料关系、路线版本、实际经过与汇合，缺证拒绝回退至产品工艺。分列历史复现、现行有效数据、企业最新要求三组证据。开发前逐项附公司、环境、来源、时点、有效版本及冲突反例，未证不得放行。


### 第十阶段订单运作与技术数据检查（上位38.7.11）

启动时核订单主线、部件级原净需求切口、厚度五例、旧资料失效、同批次成员和授权。禁止新增库存或厚度排产前提。验证分撤全撤、重排、旧版、同号及防重复，假定齐套不得充发领。


### 复杂订单派前及双清单预检（上位38.7.12）

开发、模拟、上线前核原功能和已批范围、分支依据、派前十五项、九处恢复依据、两份清单永久编号及未结继承。检查每一有效工序的人员和交接资格，分清跟单替岗与执行人改派。原缺陷禁止转入后续新增计划，未批新增不得实施。交付对照同单同库有效版本、拒绝与恢复证据。


### 企业管理依据预检（上位38.7.13）

开发、维护、模拟、交接和上线测试先核原模块、业务时点有效属性、原始记录、批准版本、修改依据和最新企业裁决。记录环境、适用范围、事实出处及分歧，排除初始 Excel 作为现行标准。提请核定前按缺资料、有效依据矛盾、与企业最新裁决冲突、新决定四类逐条筛选。已有明确依据不得重复询问。
