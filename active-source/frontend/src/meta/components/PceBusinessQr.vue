<template>
  <details v-if="target && number" class="business-qr" @toggle="open = $event.target.open">
    <summary>{{ target.label }}二维码</summary>
    <div v-if="open" class="business-qr-body">
      <strong>{{ target.label }} {{ number }}</strong>
      <img v-if="qrImage" :src="qrImage" :alt="target.label + ' ' + number + ' 的二维码'" width="212" height="212">
      <p v-else role="alert">暂时无法生成二维码，可通过单据链接打开。</p>
      <p v-if="localOnly">此地址仅本机可用。用手机可访问的测试地址打开同一单据后再打印。</p>
      <div class="business-qr-actions">
        <router-link :to="target.to">{{ number }}</router-link>
        <button type="button" :disabled="!qrImage" @click="printLabel">打印二维码</button>
      </div>
      <p v-if="printError" role="alert">{{ printError }}</p>
    </div>
  </details>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { businessQrImage, businessQrLocation } from '@/meta/runtime/businessQrLocation.js'

const props = defineProps({
  type: { type: String, required: true },
  id: { type: [String, Number], required: true },
  number: { type: String, required: true },
  contextId: { type: [String, Number], default: null },
})
const router = useRouter()
const open = ref(false)
const printError = ref('')
const target = computed(() => businessQrLocation(props.type, props.id, props.contextId))
const localOnly = ['localhost', '127.0.0.1', '[::1]'].includes(window.location.hostname)
const qrImage = computed(() => {
  if (!open.value || !target.value) return ''
  const url = new URL(router.resolve(target.value.to).href, window.location.origin).href
  try {
    return businessQrImage(url)
  } catch {
    return ''
  }
})

function printLabel() {
  printError.value = ''
  const printWindow = window.open('', '_blank', 'width=440,height=480')
  if (!printWindow) {
    printError.value = '浏览器拦截了打印窗口，请允许弹出窗口后重试。'
    return
  }
  printWindow.opener = null
  const doc = printWindow.document
  const title = target.value.label + ' ' + props.number
  doc.title = title
  doc.body.style.cssText = 'margin:24px;text-align:center;font:16px sans-serif;color:#000;background:#fff'
  const heading = doc.createElement('h1')
  heading.style.cssText = 'font-size:18px;overflow-wrap:anywhere'
  heading.textContent = title
  const image = doc.createElement('img')
  image.width = 226
  image.height = 226
  image.alt = title
  image.style.imageRendering = 'pixelated'
  image.addEventListener('load', () => { printWindow.focus(); printWindow.print() }, { once: true })
  image.addEventListener('error', () => { printError.value = '打印窗口未能读取二维码，请重新打开二维码。' }, { once: true })
  doc.body.append(heading, image)
  image.src = qrImage.value
}
</script>

<style scoped>
.business-qr { margin: .5rem 0; }
.business-qr summary { cursor: pointer; width: fit-content; padding: .35rem .1rem; }
.business-qr-body { display: grid; justify-items: start; gap: .5rem; max-width: 26rem; overflow-wrap: anywhere; }
.business-qr-body img { display: block; width: min(212px, 100%); height: auto; background: #fff; image-rendering: pixelated; }
.business-qr-actions { display: flex; align-items: center; flex-wrap: wrap; gap: .75rem; }
.business-qr-actions button { min-height: 40px; }
</style>
