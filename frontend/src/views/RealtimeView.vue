<template>
  <div>
    <div class="page-header">
      <h2>实时摄像头检测</h2>
      <p>使用浏览器直接打开摄像头，并将画面逐帧发送到后端进行识别，兼顾稳定性与实时检测效果。</p>
    </div>

    <div class="grid-2 realtime-grid">
      <div class="card realtime-panel">
        <div class="section-head">
          <div>
            <h3>监控控制台</h3>
            <p>浏览器会申请摄像头权限，授权后自动进行逐帧识别。</p>
          </div>
          <span class="section-tag">Live</span>
        </div>

        <div class="realtime-status">
          <span :class="['status-pill', running ? 'status-pill-live' : 'status-pill-idle']">
            {{ running ? '检测进行中' : '待启动' }}
          </span>
          <p>{{ running ? '摄像头已启动，后端正在持续处理浏览器采集的画面。' : '点击开始实时检测后，浏览器会请求摄像头权限。' }}</p>
          <p v-if="message" :class="['stream-message', `stream-message-${messageType}`]">{{ message }}</p>
        </div>

        <div class="form-row">
          <button class="primary-btn" :disabled="loading" @click="startRealtimeDetect">
            {{ loading ? '启动中...' : '开始实时检测' }}
          </button>
          <button class="danger-btn" @click="stopRealtimeDetect">停止实时检测</button>
        </div>

        <div class="voice-box">
          <div>
            <strong>语音提醒</strong>
            <span>{{ voiceAlert.statusText }}</span>
            <small v-if="voiceAlert.lastAnnouncement">最近播报：{{ voiceAlert.lastAnnouncement }}</small>
          </div>
          <button
            class="voice-toggle"
            :class="{ 'voice-toggle-active': voiceAlert.enabled && voiceAlert.supported }"
            :disabled="!voiceAlert.supported"
            @click="voiceAlert.toggleEnabled()"
          >
            {{ voiceAlert.enabled ? '已开启' : '已关闭' }}
          </button>
        </div>

        <div class="tips-box">
          <strong>使用提示</strong>
          <span>首次使用时请允许浏览器访问摄像头。若是远程访问，请在打开页面的那台电脑上授权摄像头权限。语音播报依赖当前浏览器的语音能力，建议先点击一次“开始实时检测”激活页面交互。</span>
        </div>

        <div v-if="lastStats" class="stats-box">
          <h4>当前帧统计</h4>
          <div class="stats-grid">
            <div><strong>总人数</strong><span>{{ lastStats.total_count }}</span></div>
            <div><strong>规范佩戴</strong><span>{{ lastStats.correct_mask }}</span></div>
            <div><strong>未佩戴</strong><span>{{ lastStats.no_mask }}</span></div>
            <div><strong>不规范佩戴</strong><span>{{ lastStats.improper_mask }}</span></div>
          </div>
        </div>
      </div>

      <div class="card realtime-screen">
        <div class="section-head">
          <div>
            <h3>实时画面</h3>
            <p>左侧原始画面来自浏览器摄像头，右侧是后端返回的识别结果。</p>
          </div>
          <span class="section-tag section-tag-dark">Monitor</span>
        </div>

        <div class="monitor-grid">
          <div class="monitor-box">
            <div class="monitor-title">原始画面</div>
            <video ref="videoRef" class="camera-video" autoplay playsinline muted></video>
          </div>

          <div class="monitor-box">
            <div class="monitor-title">识别结果</div>
            <img v-if="resultImageUrl" class="result-image" :src="resultImageUrl" alt="result frame" />
            <div v-else class="empty-screen">
              <strong>尚未生成识别结果</strong>
              <span>启动后会在这里显示后端返回的检测画面。</span>
            </div>
          </div>
        </div>

        <canvas ref="captureCanvasRef" class="hidden-canvas"></canvas>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onBeforeUnmount, ref } from 'vue'
import request from '../api/request'
import { useVoiceAlert } from '../composables/useVoiceAlert'

const videoRef = ref(null)
const captureCanvasRef = ref(null)
const running = ref(false)
const loading = ref(false)
const message = ref('')
const messageType = ref('idle')
const resultImageUrl = ref('')
const lastStats = ref(null)
const REALTIME_CAPTURE = {
  maxWidth: 640,
  maxHeight: 480,
  jpegQuality: 0.72,
  targetGapMs: 220,
  retryDelayMs: 180
}

let mediaStream = null
let frameTimer = null
let processing = false
const voiceAlert = useVoiceAlert({ cooldownMs: 8000, changeMinGapMs: 2500 })

const scheduleNextFrame = (delay = 0) => {
  if (frameTimer) clearTimeout(frameTimer)
  frameTimer = setTimeout(() => {
    frameTimer = null
    detectCurrentFrame()
  }, delay)
}

const ensureCaptureCanvas = () => {
  if (!videoRef.value || !captureCanvasRef.value) return null
  if (videoRef.value.videoWidth === 0 || videoRef.value.videoHeight === 0) return null

  const scale = Math.min(
    1,
    REALTIME_CAPTURE.maxWidth / videoRef.value.videoWidth,
    REALTIME_CAPTURE.maxHeight / videoRef.value.videoHeight
  )
  const width = Math.max(1, Math.round(videoRef.value.videoWidth * scale))
  const height = Math.max(1, Math.round(videoRef.value.videoHeight * scale))
  const canvas = captureCanvasRef.value

  if (canvas.width !== width || canvas.height !== height) {
    canvas.width = width
    canvas.height = height
  }

  return canvas
}

const detectCurrentFrame = async () => {
  if (!running.value) return
  if (processing) {
    scheduleNextFrame(REALTIME_CAPTURE.retryDelayMs)
    return
  }

  const canvas = ensureCaptureCanvas()
  if (!canvas || !videoRef.value) {
    scheduleNextFrame(REALTIME_CAPTURE.retryDelayMs)
    return
  }

  processing = true
  const startedAt = performance.now()
  try {
    const ctx = canvas.getContext('2d', { alpha: false })
    ctx.drawImage(videoRef.value, 0, 0, canvas.width, canvas.height)

    const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/jpeg', REALTIME_CAPTURE.jpegQuality))
    if (!blob) throw new Error('摄像头画面采集失败')

    const formData = new FormData()
    formData.append('frame', blob, 'frame.jpg')

    const { data } = await request.post('/detect/frame', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    resultImageUrl.value = data.data.image_base64
    lastStats.value = data.data.stats
    voiceAlert.announceViolation(lastStats.value)
    message.value = '实时检测运行中'
    messageType.value = 'success'
  } catch (error) {
    message.value = error?.response?.data?.message || error?.message || '实时检测失败'
    messageType.value = 'error'
  } finally {
    processing = false
    if (running.value) {
      const elapsed = performance.now() - startedAt
      scheduleNextFrame(Math.max(0, REALTIME_CAPTURE.targetGapMs - elapsed))
    }
  }
}

const startLoop = () => {
  scheduleNextFrame()
}

const stopLoop = () => {
  if (frameTimer) {
    clearTimeout(frameTimer)
    frameTimer = null
  }
}

const stopMediaTracks = () => {
  if (mediaStream) {
    mediaStream.getTracks().forEach((track) => track.stop())
    mediaStream = null
  }
}

const startRealtimeDetect = async () => {
  if (loading.value || running.value) return

  loading.value = true
  message.value = ''
  messageType.value = 'idle'

  try {
    if (!window.isSecureContext || !navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      const currentOrigin = window.location.origin
      throw new Error(
        `当前页面无法调用浏览器摄像头。请使用 HTTPS，或直接在本机通过 http://127.0.0.1:5000 访问。当前地址：${currentOrigin}`
      )
    }

    mediaStream = await navigator.mediaDevices.getUserMedia({
      video: { width: { ideal: 640 }, height: { ideal: 480 }, frameRate: { ideal: 24, max: 24 } },
      audio: false
    })

    videoRef.value.srcObject = mediaStream
    await videoRef.value.play()

    running.value = true
    message.value = '摄像头启动成功，正在进行逐帧检测...'
    messageType.value = 'success'
    startLoop()
  } catch (error) {
    stopMediaTracks()
    message.value = error?.message || '无法打开浏览器摄像头，请检查权限设置'
    messageType.value = 'error'
  } finally {
    loading.value = false
  }
}

const stopRealtimeDetect = async () => {
  running.value = false
  stopLoop()
  stopMediaTracks()
  voiceAlert.stop()
  resultImageUrl.value = ''
  lastStats.value = null
  message.value = '实时检测已停止'
  messageType.value = 'idle'

  const token = localStorage.getItem('token')
  await fetch('/api/detect/camera/stop', {
    method: 'POST',
    headers: token ? { Authorization: `Bearer ${token}` } : {}
  })
}

onBeforeUnmount(() => {
  stopLoop()
  stopMediaTracks()
  voiceAlert.stop()
})
</script>

<style scoped>
.realtime-grid {
  margin-top: 18px;
}

.realtime-panel,
.realtime-screen {
  min-height: 420px;
}

.section-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 16px;
}

.section-head h3 {
  margin-bottom: 6px;
}

.section-head p {
  margin: 0;
}

.section-tag {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 72px;
  padding: 7px 12px;
  border-radius: 999px;
  background: #d9f9f5;
  color: #0f766e;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.section-tag-dark {
  background: #e2e8f0;
  color: #334155;
}

.realtime-status {
  margin-bottom: 18px;
}

.realtime-status p {
  margin: 12px 0 0;
}

.stream-message {
  padding: 10px 12px;
  border-radius: 14px;
}

.stream-message-success {
  background: #ecfdf5;
  color: #166534;
}

.stream-message-error {
  background: #fef2f2;
  color: #b91c1c;
}

.stream-message-idle {
  background: #f8fafc;
  color: #475569;
}

.status-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 8px 14px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 800;
}

.status-pill-live {
  background: #dcfce7;
  color: #166534;
}

.status-pill-idle {
  background: #e2e8f0;
  color: #334155;
}

.tips-box {
  margin-top: 18px;
  padding: 16px 18px;
  border-radius: 18px;
  background: linear-gradient(135deg, #eff6ff, #f8fafc);
  border: 1px solid #e2e8f0;
}

.voice-box {
  margin-top: 18px;
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: center;
  padding: 16px 18px;
  border-radius: 18px;
  background: linear-gradient(135deg, #fff7ed, #fffdf6);
  border: 1px solid #fed7aa;
}

.voice-box strong,
.voice-box span,
.voice-box small {
  display: block;
}

.voice-box strong {
  margin-bottom: 6px;
}

.voice-box span {
  color: #9a3412;
  line-height: 1.6;
}

.voice-box small {
  margin-top: 6px;
  color: #7c2d12;
  line-height: 1.5;
}

.voice-toggle {
  min-width: 110px;
  min-height: 42px;
  padding: 0 14px;
  border: none;
  border-radius: 999px;
  background: #e2e8f0;
  color: #334155;
  font-weight: 800;
}

.voice-toggle:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.voice-toggle-active {
  background: linear-gradient(135deg, #fb923c, #ea580c);
  color: #fff;
}

.tips-box strong,
.tips-box span {
  display: block;
}

.tips-box strong {
  margin-bottom: 6px;
}

.tips-box span {
  color: #5f728d;
  line-height: 1.68;
}

.stats-box {
  margin-top: 18px;
  padding: 16px 18px;
  border-radius: 18px;
  background: linear-gradient(135deg, #f8fbff, #eef5ff);
  border: 1px solid #e2e8f0;
}

.stats-box h4 {
  margin: 0 0 12px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.stats-grid div {
  padding: 12px 14px;
  border-radius: 14px;
  background: #fff;
}

.stats-grid strong,
.stats-grid span {
  display: block;
}

.stats-grid strong {
  margin-bottom: 6px;
}

.monitor-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.monitor-box {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.monitor-title {
  color: #334155;
  font-weight: 700;
}

.camera-video,
.result-image {
  width: 100%;
  min-height: 320px;
  object-fit: cover;
  border-radius: 20px;
  background: linear-gradient(135deg, #08111f, #13243f);
}

.empty-screen {
  min-height: 320px;
  display: grid;
  place-items: center;
  text-align: center;
  border-radius: 22px;
  background: linear-gradient(135deg, #08111f, #13243f);
  color: #dbeafe;
}

.empty-screen strong,
.empty-screen span {
  display: block;
}

.empty-screen span {
  margin-top: 8px;
  color: rgba(219, 234, 254, 0.76);
}

.hidden-canvas {
  display: none;
}

@media (max-width: 1080px) {
  .monitor-grid,
  .stats-grid {
    grid-template-columns: 1fr;
  }

  .voice-box {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
