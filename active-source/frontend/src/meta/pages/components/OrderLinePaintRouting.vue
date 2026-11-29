<template>
  <section class="line-facts" :aria-label="heading" data-acceptance-id="order-line-paint-routing">
    <h3>{{ heading }}</h3>
    <p v-if="status === 'loading'" role="status">正在读取本单油漆与冻结路线…</p>
    <p v-else-if="status === 'failed'" role="alert">{{ error }}</p>
    <p v-else-if="status === 'ready' && !lines.length">本单暂无可显示的订单行依据。</p>

    <article v-for="line in lines" :key="line.salesOrderItemId" class="line-card">
      <h4>第 {{ line.lineNo }} 行 · {{ line.productName }}</h4>
      <template v-if="mode !== 'routing'">
        <dl class="paint-summary">
          <div><dt>产品工艺类型</dt><dd>{{ paintText(line.productProcess) }}</dd></div>
          <div><dt>产品层正式油漆分类</dt><dd>{{ productPaintSummary(line.components) }}</dd></div>
          <div><dt>独立部件油漆依据</dt><dd>{{ independentPaintSummary(line.components) }}</dd></div>
        </dl>
        <details v-if="line.components?.length">
          <summary>查看原表与部件依据（{{ line.components.length }} 项）</summary>
          <dl v-for="part in line.components" :key="part.designItemId" class="part-facts">
            <div class="part-name">
              <dt>部件</dt><dd>{{ part.name }} · 设计 {{ part.designItemId }}</dd>
            </div>
            <div>
              <dt>原表工艺文字</dt>
              <dd>{{ part.rawPaint?.text || part.rawPaint?.statusLabel || '未提供' }}</dd>
              <dd v-if="part.rawPaint?.sheet || part.rawPaint?.sourcePosition" class="reference">
                {{ [part.rawPaint.sheet, part.rawPaint.sourcePosition].filter(Boolean).join(' · ') }}
              </dd>
            </div>
            <div>
              <dt>产品层正式油漆分类</dt><dd>{{ paintText(part.productPaint) }}</dd>
              <dd v-if="part.productPaint?.classificationFacts?.length" class="reference">
                分类事实 {{ classificationIds(part.productPaint) }}
              </dd>
            </div>
            <div>
              <dt>独立部件正式油漆</dt><dd>{{ paintText(part.componentPaint) }}</dd>
              <dd v-if="part.componentPaint?.basis" class="reference">
                设计修订 {{ part.componentPaint.basis.designRevisionId }} · 基线对象 {{ part.componentPaint.basis.baselineItemId }}
                <template v-if="part.componentPaint.classificationFacts?.length"> · 分类事实 {{ classificationIds(part.componentPaint) }}</template>
              </dd>
            </div>
          </dl>
        </details>
      </template>

      <template v-if="mode !== 'paint'">
        <dl class="route-summary">
          <div>
            <dt>候选路线</dt>
            <dd v-if="line.candidateRouting?.routingId">{{ routeText(line.candidateRouting) }}</dd>
            <dd>{{ line.candidateRouting?.statusLabel || '未提供' }}</dd>
          </div>
          <div>
            <dt>实际冻结路线与版本</dt>
            <dd v-if="line.frozenRouting?.routingVersionId">
              {{ routeText(line.frozenRouting) }} · 冻结版本 {{ line.frozenRouting.routingVersionId }}
              （{{ versionName(line.frozenRouting.routingVersionName) }}，修订 {{ line.frozenRouting.routingRevision }}）
            </dd>
            <dd>{{ line.frozenRouting?.statusLabel || '未提供' }}</dd>
            <dd v-if="line.frozenRouting?.engineeringDocumentVersionId" class="reference">
              工程实例 {{ line.frozenRouting.orderEngineeringInstanceId }} · 已发布工程资料版本 {{ line.frozenRouting.engineeringDocumentVersionId }} · 制造输出 {{ line.frozenRouting.manufacturingOutputId }}
            </dd>
          </div>
        </dl>
        <details v-if="line.frozenRouting?.steps?.length">
          <summary>查看冻结工序（{{ line.frozenRouting.steps.length }} 道）</summary>
          <ul class="frozen-steps">
            <li v-for="step in line.frozenRouting.steps" :key="step.routingStepId">
              {{ step.sequence }}. {{ step.operationName }}
            </li>
          </ul>
        </details>
      </template>
    </article>
  </section>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  facts: Object,
  status: String,
  error: String,
  mode: { type: String, default: 'both' },
  orderItems: Array,
})

const heading = computed(() => ({
  paint: '订单行油漆工艺及依据',
  routing: '订单行路线与冻结工序',
  both: '本单油漆依据及冻结路线',
})[props.mode])

const lines = computed(() => {
  const result = props.facts?.lines || []
  if (!props.orderItems) return result
  const orderItemIds = new Set(props.orderItems.map(item => item.id))
  return result.filter(line => orderItemIds.has(line.salesOrderItemId))
})

function paintText(value) {
  return [value?.code, value?.name].filter(Boolean).join(' · ') || value?.statusLabel || '未提供'
}

function productPaintSummary(parts = []) {
  return [...new Set(parts.map(part => paintText(part.productPaint)))].join('；') || '未提供'
}

function independentPaintSummary(parts = []) {
  const confirmed = parts.filter(part => part.componentPaint?.statusCode === 'CONFIRMED')
  if (confirmed.length) {
    return confirmed.map(part => [part.name + '（设计 ' + part.designItemId + '）', paintText(part.componentPaint)].join('：')).join('；')
  }
  return [...new Set(parts.map(part => paintText(part.componentPaint)))].join('；') || '未提供'
}

function classificationIds(paint) {
  return paint.classificationFacts.map(fact => fact.factId).join('、')
}

function routeText(route) {
  return [route.routingCode, route.routingName, '路线 ' + route.routingId].filter(Boolean).join(' · ')
}

function versionName(name) {
  return name === 'SYSTEM_INITIAL_VERSION' ? '系统初始版本' : name || '版本名未提供'
}
</script>

<style scoped>
.line-facts { display: grid; gap: 12px; margin-block: 16px; }
.line-facts h3, .line-card h4 { margin: 0; }
.line-card { display: grid; gap: 10px; border: 1px solid #dce4ed; border-radius: 8px; padding: 12px; }
.paint-summary, .route-summary, .part-facts { display: grid; gap: 12px; margin: 0; }
.paint-summary { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.route-summary { grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); }
.part-facts { grid-template-columns: repeat(4, minmax(0, 1fr)); border-top: 1px solid #e6ecf2; padding-block: 8px; }
.line-card dt, .reference { color: #475569; }
.line-card dd { margin: 2px 0 0; overflow-wrap: anywhere; }
.reference { font-size: 0.875em; }
.line-card summary { color: #245391; cursor: pointer; }
.frozen-steps { list-style: none; padding: 0; margin: 8px 0 0; }
@media (max-width: 720px) {
  .paint-summary, .route-summary, .part-facts { grid-template-columns: 1fr; }
}
</style>

