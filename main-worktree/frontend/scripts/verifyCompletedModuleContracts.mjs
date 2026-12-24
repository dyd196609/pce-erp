import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { COMPLETED_MODULE_CONTRACTS, COMPLETED_MODULE_LIFECYCLE } from '../src/meta/governance/completedModuleFreezeContractV1.js'

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const read = (relative) => fs.readFileSync(path.join(root, relative), 'utf8')
const assert = (condition, message) => { if (!condition) throw new Error(message) }
const source = {
  qms: read('src/meta/pages/QmsPage.vue'), receipt: read('src/meta/pages/PurchaseReceivePage.vue'),
  payable: read('src/meta/pages/PayableCheckPage.vue'), settlement: read('src/meta/pages/SupplierSettlementPage.vue'),
  inventory: read('src/meta/pages/FormalExecutionPage.vue'), api: read('src/api/formalExecution.js'),
  menu: read('src/meta/enterprise-os/enterpriseOSModel.js'), router: read('src/router/index.js'),
  trace: read('src/meta/schema/scm/scmStandardPageContract.js'),
  purchaseRequest: read('src/meta/pages/ScmPurchaseRequestPage.vue'),
  processNavigation: read('src/meta/process/processNodeNavigation.js'),
  processRegistry: read('src/meta/process/scmPurchaseProcessCenterRegistryV11428101.js'),
  backend: read('../backend/procurement/inventory_facts_api.py'),
  scmBackend: read('../backend/procurement/scm_page_facts.py'),
  migration: read('../backend/procurement/migrations/0028_completed_module_read_permissions.py'),
}

assert(COMPLETED_MODULE_LIFECYCLE === 'ACCEPTANCE_PENDING', 'Contract must remain acceptance pending before manual PASS')
assert(COMPLETED_MODULE_CONTRACTS.length === 12, 'Completed module contract must cover 12 candidates')
const gate = process.argv.find((arg) => arg.startsWith('--gate='))?.split('=')[1] || 'all'
const checks = {
  storage() {
    assert(source.qms.includes('formalExecutionApi.qualityFacts()'), 'QMS formal API binding missing')
    assert(!source.qms.includes('inspections.value = listIncomingInspections()'), 'QMS fell back to localStorage authority')
    assert(source.receipt.includes('formalExecutionApi.purchaseReceiptFacts()'), 'Receipt formal API binding missing')
    assert(source.receipt.includes("draftAuthority: 'DRAFT_ALLOWED'"), 'Browser drafts are not explicitly classified')
    assert(source.payable.includes('formalExecutionApi.payableCheckFacts()'), 'Payable Check formal API binding missing')
    assert(!source.payable.includes('payableChecks.value = listPayableChecks()'), 'Payable Check fell back to localStorage authority')
    assert(source.settlement.includes('formalExecutionApi.payableCheckFacts()'), 'Supplier Settlement formal API binding missing')
    assert(!source.settlement.includes('supplierSettlementStore.js'), 'Supplier Settlement fell back to localStorage authority')
    assert(!source.settlement.includes('localStorage.'), 'Supplier Settlement reads browser business storage')
  },
  data() {
    for (const token of ['formal-inventory-facts', 'formal-quality-facts', 'formal-purchase-receipt-facts', 'formal-payable-check-facts']) assert(source.api.includes(token), `API binding missing: ${token}`)
    for (const contract of COMPLETED_MODULE_CONTRACTS) assert(contract.primaryBusinessIdentity && contract.api && contract.pageComponent, `Incomplete contract: ${contract.businessObject}`)
    const purchaseRequest = COMPLETED_MODULE_CONTRACTS.find(contract => contract.businessObject === 'PurchaseRequest')
    assert(purchaseRequest?.api === '/api/procurement/scm-page-facts/purchase-request/', 'Purchase Request formal facts API missing')
    assert(purchaseRequest?.pageComponent === 'ScmPurchaseRequestPage.vue', 'Purchase Request formal page missing')
    assert(source.purchaseRequest.includes('PceEnterpriseListTable') && source.purchaseRequest.includes("pageCode:'purchase-request'"), 'Purchase Request visible formal table/API runtime binding missing')
    assert(source.scmBackend.includes('facts["itemCount"] = PurchaseRequestItem.objects.count()'), 'Purchase Request item count authority missing')
  },
  menu() {
    const required = [['采购申请','/scm/purchase-request'],['来料检验','/qms/incoming-inspections'],['采购收货预备','/wms/purchase-receives'],['采购应付预备','/finance/payable-prepares'],['供应商结算','/scm/supplier-settlements'],['采购对账','/scm/purchase-reconciliations'],['库存余额','/wms/inventory-balances'],['采购应付核对','/finance/payable-checks']]
    for (const [name, route] of required) {
      assert(source.menu.includes(`label: '${name}'`) && source.menu.includes(`path: '${route}'`), `Menu missing: ${name}`)
      assert(source.router.includes(route.slice(1)), `Route missing: ${route}`)
    }
    assert(source.menu.includes("requiredPermission: 'navigation.supplier_procurement.read'"), 'Menu permission projection missing')
    assert(source.router.includes("path: 'scm/purchase-requests'") && source.router.includes("redirect: '/scm/purchase-request'"), 'Legacy Purchase Request entry does not converge')
    assert(source.processRegistry.includes("['purchase-request', '采购申请', 'purchase-request', '/scm/purchase-request'"), 'Process-center Purchase Request entry missing')
    assert(source.processNavigation.includes("locationLike?.origin") && !source.processNavigation.includes('5183'), 'New-tab runtime origin resolver is not governed')
  },
  permission() {
    assert(source.backend.includes('_authorize(request, INVENTORY_READ_PERMISSION)'), 'Inventory read permission mapping missing')
    assert(!source.backend.includes('_authorize(request, "warehouse.purchase.putaway")'), 'Inventory read remains coupled to putaway')
    for (const code of ['warehouse.inventory.read','warehouse.inventory_transaction.read','procurement.receipt.read','quality.purchase_inspection.read','navigation.supplier_procurement.read','finance.payable_check.read']) assert(source.migration.includes(code), `Permission registration missing: ${code}`)
    assert(source.backend.includes('permission_classes = [permissions.IsAuthenticated]'), 'Authenticated boundary missing')
  },
  trace() {
    assert(source.trace.includes("businessObject: 'InventoryBalance'"), 'Inventory authority is not InventoryBalance')
    assert(source.trace.includes("sourceObjectType: 'WarehouseInbound', targetObjectType: null"), 'Stale reconciliation trace remains')
    assert(source.inventory.includes('暂无正式业务追踪关系'), 'Formal empty trace state missing')
    assert(source.trace.includes("traceAuthority: 'SCM Standard Page Facts API'"), 'Purchase Request trace authority missing')
    assert(!source.trace.includes("sourceObjectType: 'PDEManufacturingInput', targetObjectType: 'PurchaseInquiry'"), 'Static Purchase Request trace remains')
  },
}
const selected = gate === 'all' ? Object.entries(checks) : [[gate, checks[gate]]]
assert(selected.every(([, fn]) => typeof fn === 'function'), `Unknown gate: ${gate}`)
for (const [name, fn] of selected) { fn(); console.log(`COMPLETED MODULE ${name.toUpperCase()} GATE = PASS`) }

// PCE-ERP-DEVELOPMENT-RESPONSIBILITY-STANDARD-V1.0
if (gate === 'all' || process.argv.some(a => a.startsWith('--responsibility='))) {
  const id = 'PCE-ERP-DEVELOPMENT-RESPONSIBILITY-STANDARD-V1.0'
  const guide = 'docs/governance/PCE CODEX开发指令规范管理V1.2.md'
  const standard = read('../' + guide).split('## 38. 企业业务责任与授权一致性')[1] || ''
  assert(standard.includes(id) && standard.includes('部门 → 责任岗位 → 岗位职责 → 实际员工 → 登录账号 → 角色及权限') &&
    standard.includes('暂停对应实际提交') && standard.includes('FINAL／CONSOLIDATED') && standard.includes('14. 异常处理方法'), 'Missing responsibility standard or handoff')
  for (const ref of ['AGENTS.md','docs/governance/PCE_TWO_THEME_COLLABORATION.md',
    'docs/governance/PCE 已开发模块固化与变更保护规范 V1.0.md','docs/governance/COMPLETED_MODULE_PROTECTION_PREFLIGHT_V1.md','docs/standards/PCE-WEB-ACCEPTANCE-V1.1.md']) {
    const content = read('../' + ref)
    assert(content.includes(id) && content.includes('第38节') && content.includes('V1.2.md'), 'Missing responsibility reference ' + ref)
  }
  const evidence = process.argv.find(a => a.startsWith('--responsibility='))
  if (evidence) {
    const rows = JSON.parse(fs.readFileSync(evidence.slice('--responsibility='.length),'utf8'))
    assert(Array.isArray(rows) && rows.length, 'Evidence required')
    for (const row of rows) {
      assert(row && row.action && row.company && row.object && row.checkedAt && Array.isArray(row.gaps) && row.gaps.every(g => /^[A-G]$/.test(g)) && typeof row.submit === 'boolean', 'Scope or gaps missing')
      for (const key of ['department','position','person','authorization']) {
        const check = row[key]
        assert(check && typeof check.source === 'string' && check.source.trim() && typeof check.verified === 'boolean', 'Missing ' + key)
        if (row.submit) assert(check.verified && check.value && String(check.value).trim(), 'Unverified ' + key)
      }
      if (row.submit) assert(!row.gaps.length && row.employeeNo && row.account && row.duty && row.dataScope && row.eligible === true, 'Submission must remain on hold')
    }
  }
  console.log('RESPONSIBILITY STANDARD V1.0 references checked' + (evidence ? ' with evidence' : ' only'))
}

import { createHash as responsibilityDigest } from 'node:crypto'
// PCE-ERP-RESPONSIBILITY-PERMISSION-MASTER-V1.0
const masterArgument = process.argv.find(x=>x.startsWith('--responsibility-master='))
if (gate === 'all' || masterArgument || process.argv.some(x=>x.startsWith('--responsibility='))) {
  const key = 'PCE-ERP-RESPONSIBILITY-PERMISSION-MASTER-V1.0'
  const master = JSON.parse(read('../docs/governance/completed_module_registry.v1.json')).responsibilityMaster
  const files = ['AGENTS.md','docs/governance/PCE CODEX开发指令规范管理V1.2.md','docs/governance/PCE_TWO_THEME_COLLABORATION.md',
    'docs/governance/PCE 已开发模块固化与变更保护规范 V1.0.md','docs/governance/COMPLETED_MODULE_PROTECTION_PREFLIGHT_V1.md','docs/standards/PCE-WEB-ACCEPTANCE-V1.1.md']
  assert(master?.id===key && master.maintenance==='docs/governance/PCE-ERP业务职责与权限对应总表维护规范V1.0.md' &&
    master.workbook?.endsWith('.xlsx') && /^[0-9a-f]{64}$/.test(master.sha256),'Invalid responsibility master pointer')
  for(const file of files) {
    const content = read('../'+file)
    assert(content.includes(key) && content.includes('38.6'), 'Master reference missing: '+file)
  }
  const policy=read('../'+master.maintenance)
  for(const required of [key,'软件标准层','企业实施配置层','实际运行核查层','岗位培训','职责分离','上线批准','变更原因','暂停对应实际提交']) {
    assert(policy.includes(required),'Master policy incomplete: '+required)
  }
  if(masterArgument){
    const input=fs.readFileSync(masterArgument.slice('--responsibility-master='.length))
    assert(responsibilityDigest('sha256').update(input).digest('hex')===master.sha256,'Responsibility master archive mismatch')
  }
  console.log('RESPONSIBILITY MASTER V1.0 '+(masterArgument?'archive verified':'references only'))
}



// PCE-ERP-ALL-MODULE-POSITION-AUTHORIZATION-V1.0
const positionEvidence = process.argv.find(x=>x.startsWith('--position-authorization='))
if (gate === 'all' || positionEvidence) {
  const policy = JSON.parse(read('../docs/governance/completed_module_registry.v1.json')).positionAuthorization
  const id = 'PCE-ERP-ALL-MODULE-POSITION-AUTHORIZATION-V1.0'
  assert(policy?.id === id && policy.perDocumentGrant === false && policy.section==='38.7','Position policy drift')
  const base = read('../docs/governance/PCE CODEX开发指令规范管理V1.2.md').split('### 38.7 ')[1] || ''
  for(const key of [id,'岗位统一授权','人员按岗继承','业务自动匹配','系统实时核验','严禁逐单授权','职责分离','派生','服务端'])
    assert(base.includes(key),'Missing position policy '+key)
  const docs = ['AGENTS.md','docs/governance/PCE_TWO_THEME_COLLABORATION.md',
    'docs/governance/PCE 已开发模块固化与变更保护规范 V1.0.md','docs/governance/COMPLETED_MODULE_PROTECTION_PREFLIGHT_V1.md',
    'docs/standards/PCE-WEB-ACCEPTANCE-V1.1.md','docs/governance/PCE-ERP业务职责与权限对应总表维护规范V1.0.md']
  if (process.argv.includes('--position-workspace')) docs.push('../AGENTS.md')
  for(const doc of docs){
    const body=read('../'+doc)
    assert(body.includes(id)&&body.includes('38.7')&&body.includes('禁止逐单授权'),'Missing position entry '+doc)
  }
  if(positionEvidence){
    const claims=JSON.parse(fs.readFileSync(positionEvidence.split('=').slice(1).join('='),'utf8'))
    assert(Array.isArray(claims)&&claims.length,'No position evidence')
    for(const v of claims) {
      assert(v.action && v.evidence && v.positionBased===true && v.serverChecked===true && v.perDocumentGrants===0 &&
        v.hardcodedIdentity===false && v.extraApproval===false,'Scope, grant or identity unsafe')
      for(const key of ['otherOrderDenied','revocation','otherEmployee','alternateEntry','separation','history','secondQualifiedOrder'])
        assert(['PASS','PENDING','FAIL'].includes(v[key]) && (v.release===false || v[key]==='PASS'),'Unverified '+key)
      assert(typeof v.release==='boolean','Explicit release scope required')
    }
  }
  console.log('POSITION AUTHORIZATION V1.0 '+(positionEvidence?'checked declarations only':'references only'))
}



// Read through the existing master. This validates its trace register,
// never business assignment, document authority or a production release.
if (gate === 'all' || process.argv.some(x=>x.startsWith('--trace-register='))) {
  const registry = JSON.parse(read('../docs/governance/completed_module_registry.v1.json'))
  const rule=registry.traceContinuity
  const entry=process.argv.find(x=>x.startsWith('--trace-register='))
  assert(rule?.section==='38.7.4' && rule.repeatEntry===false && rule.historyImmutable===true && rule.sourceKeysRequired===true,'Trace continuity policy missing')
  for (const doc of ['governance/PCE CODEX开发指令规范管理V1.2.md','governance/PCE_TWO_THEME_COLLABORATION.md','governance/PCE 已开发模块固化与变更保护规范 V1.0.md','governance/COMPLETED_MODULE_PROTECTION_PREFLIGHT_V1.md','standards/PCE-WEB-ACCEPTANCE-V1.1.md','governance/PCE-ERP业务职责与权限对应总表维护规范V1.0.md'])
    assert(read('../docs/'+doc).includes('38.7.4'),'Missing trace continuity in '+doc)
  if(entry){
    const archive=JSON.parse(fs.readFileSync(entry.slice('--trace-register='.length),'utf8'))
    const matches=archive.filter(t=>t.name===rule.registerSheet)
    assert(matches.length===1 && rule.fields.length>=13 && JSON.stringify(matches[0].head)===JSON.stringify(rule.fields),'Trace register schema mismatch')
    assert(matches[0].data.length && matches[0].data.every(r=>r.length===rule.fields.length && r.every(v=>String(v??'').trim())),'Incomplete trace record')
    console.log('TRACE register structure checked')
  }else console.log('TRACE continuity references only')
}



// Runtime continuity is checked independently of any specific account or machine.
const runtimeReceipt = process.argv.find(x=>x.startsWith('--runtime-continuity='))
if (gate === 'all' || runtimeReceipt) {
  const rule=JSON.parse(read('../docs/governance/completed_module_registry.v1.json')).runtimeContinuity
  assert(rule?.section==='38.7.5' && rule.explicitApproval===true && rule.replayWrites===false && rule.maxAttempts>0 && rule.maxAttempts<=3,'Invalid runtime continuity contract')
  for (const file of ['governance/PCE CODEX开发指令规范管理V1.2.md','governance/PCE_TWO_THEME_COLLABORATION.md','governance/COMPLETED_MODULE_PROTECTION_PREFLIGHT_V1.md','governance/PCE 已开发模块固化与变更保护规范 V1.0.md','standards/PCE-WEB-ACCEPTANCE-V1.1.md','Deployment Guide.md'])
    assert(read('../docs/'+file).includes('38.7.5'),'Missing continuity reference in '+file)
  if (runtimeReceipt) {
    const ev=JSON.parse(fs.readFileSync(runtimeReceipt.slice('--runtime-continuity='.length),'utf8'))
    assert(Array.isArray(ev.targets)&&ev.targets.length>0,'No approved target')
    const ports=new Set(),ids=new Set()
    for(const item of ev.targets){
      assert(item.id && !ids.has(item.id) && item.approved===true && item.version && item.binding && item.rollback,'Missing approval, identity, binding or rollback')
      ids.add(item.id)
      assert(['workstation','internal-server','customer-server','cloud'].includes(item.mode) && (item.mode==='workstation'||item.unattended===true),'Invalid deployment mode')
      assert(item.ports?.length && item.ports.every(x=>Number.isInteger(x)&&x>0&&x<=65535&&!ports.has(x)&&ports.add(x)),'Invalid or overlapping port')
      assert(item.replayWrites===false && item.autoLogin===false && item.maintenanceStops===true && item.killUnknown===false && Number.isInteger(item.attempts)&&item.attempts>0&&item.attempts<=rule.maxAttempts,'Unsafe recovery policy')
      for(const event of ['restart','resume','overnight']) {
        const test=item[event]
        assert(test && (test.status==='pending' || (test.status==='observed' && test.evidence && test.real===true)), 'Missing real observation or pending state')
        if(ev.longTermAccepted) assert(test.status==='observed','Long-term gate pending')
      }
    }
  }
  console.log('RUNTIME CONTINUITY '+(runtimeReceipt?'policy and evidence declarations checked, not uptime':'references checked only'))
}

