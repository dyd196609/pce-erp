import { ref, shallowRef } from 'vue'

export function useOrderPaintRouting() {
  const facts = shallowRef(null)
  const status = ref('idle')
  const error = ref('')
  let generation = 0

  function clear() {
    generation += 1
    facts.value = null
    status.value = 'idle'
    error.value = ''
  }

  async function read(request, { orderNo, orderId }) {
    clear()
    const current = generation
    status.value = 'loading'
    try {
      const response = await request()
      if (current !== generation) return
      if (!response?.success) {
        throw new Error(response?.error?.message || '油漆与冻结路线读取失败。')
      }
      const result = response.data?.paintRouting
      if (result?.contractVersion !== 'PCE-ORDER-LINE-PAINT-ROUTING-V1' ||
          result.orderNo !== orderNo || (orderId != null && result.salesOrderId !== orderId) ||
          !Array.isArray(result.lines)) {
        throw new Error('油漆与冻结路线的读取结果与当前订单不一致。')
      }
      facts.value = result
      status.value = 'ready'
    } catch (cause) {
      if (current !== generation) return
      error.value = cause?.message || '油漆与冻结路线读取失败。'
      status.value = 'failed'
    }
  }

  return { facts, status, error, clear, read }
}

