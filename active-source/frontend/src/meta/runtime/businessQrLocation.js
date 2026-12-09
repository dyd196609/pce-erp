import qrcode from '../vendor/qrcode-generator-2.0.4.mjs'

const routes = {
  order: ['/sales/orders', 'orderId', '营销订单'],
  plan: ['/planning/requirements', 'productionPlanId', '生产计划', { section: 'formal-scheduling' }],
  workOrder: ['/planning/requirements', 'workOrderId', '生产工单', { section: 'work-order-reception' }, 'productionPlanId'],
  task: ['/planning/operation-starts', 'taskId', '工序任务'],
  handover: ['/planning/operation-handovers', 'handoverId', '工序交接单', { direction: 'outgoing' }, 'taskId'],
  inbound: ['/planning/finished-goods-handovers', 'transferId', '成品入库单'],
}

const scanAuthenticationPaths = new Set(['/sales/orders', '/planning/requirements'])

export function businessRecordId(value) {
  const id = typeof value === 'number' || typeof value === 'string' ? String(value) : ''
  return /^[1-9]\d*$/.test(id) && Number.isSafeInteger(Number(id)) ? id : null
}

export function businessQrLocation(type, value, contextValue) {
  if (!Object.hasOwn(routes, type)) return null
  const [path, field, label, defaults, contextField] = routes[type]
  const id = businessRecordId(value)
  const contextId = businessRecordId(contextValue)
  if (!id || (contextField && !contextId)) return null
  const query = { ...defaults, [field]: id }
  if (scanAuthenticationPaths.has(path)) query.scan = 'record'
  if (contextField) query[contextField] = contextId
  return { label, to: { path, query } }
}

export function isBusinessQrNavigation(route) {
  return route.query?.scan === 'record' && scanAuthenticationPaths.has(route.path)
}

export function businessQrImage(url) {
  const code = qrcode(0, 'M')
  code.addData(url)
  code.make()
  return code.createDataURL(6, 24)
}
