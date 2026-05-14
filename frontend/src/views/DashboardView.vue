<template>
  <div class="dashboard-page" :class="{ 'dashboard-admin': isAdmin }">
    <div class="metric-strip">
      <article v-for="item in metricCards" :key="item.label" class="metric-card">
        <span class="metric-icon" :class="`metric-icon-${item.tone}`">
          <img v-if="item.iconImage" :src="item.iconImage" alt="" />
          <template v-else>{{ item.icon }}</template>
        </span>
        <div>
          <p>{{ item.label }}</p>
          <strong>{{ item.value }}<small>{{ item.unit }}</small></strong>
          <span>{{ item.caption }}</span>
        </div>
      </article>
    </div>

    <div class="dashboard-grid" :class="isAdmin ? 'admin-layout' : 'user-layout'">
      <section v-if="!isAdmin" class="panel quick-panel">
        <div class="panel-head"><h3>快速开始</h3></div>
        <router-link class="quick-card quick-image" to="/detect">
          <span>▧</span>
          <div>
            <strong>图片检测</strong>
            <p>上传图片，检测口罩佩戴情况</p>
          </div>
          <b>›</b>
        </router-link>
        <router-link class="quick-card quick-live" to="/realtime">
          <span>▣</span>
          <div>
            <strong>实时检测</strong>
            <p>开启摄像头，实时检测口罩佩戴</p>
          </div>
          <b>›</b>
        </router-link>
      </section>

      <section class="panel live-panel">
        <div class="panel-head">
          <h3>实时检测画面</h3>
          <div class="camera-state">
            <span>摄像头：{{ activeDeviceName }}</span>
            <i :class="{ offline: !running }"></i>
            <strong>{{ running ? '检测中' : '未启动' }}</strong>
          </div>
        </div>

        <div class="monitor-frame">
          <img
            v-if="!running || resultImageUrl"
            :key="running && resultImageUrl ? resultImageUrl : placeholderImageUrl"
            :class="{ 'placeholder-slide': !running }"
            :src="running && resultImageUrl ? resultImageUrl : placeholderImageUrl"
            alt="实时检测画面"
          />
          <video
            v-show="running && !resultImageUrl"
            ref="videoRef"
            class="monitor-video"
            autoplay
            playsinline
            muted
          ></video>
          <div v-if="!running" class="placeholder-note">
            <strong>未开启实时检测</strong>
            <span>点击开始后将调用本机摄像头，此占位图不会参与检测。</span>
          </div>
          <canvas ref="canvasRef" class="hidden-canvas"></canvas>
        </div>

        <div class="monitor-meta">
          <span><i :class="{ offline: !running }"></i>{{ running ? '检测中...' : '待启动' }}</span>
          <span>FPS：{{ fps }}</span>
          <span>检测人数：{{ liveStats.total_count }}</span>
          <span>违规人数：<b>{{ violationCount }}</b></span>
          <span>时间：{{ nowText }}</span>
        </div>

        <p v-if="cameraMessage" class="camera-message">{{ cameraMessage }}</p>
        <div class="live-actions">
          <button class="primary-btn" :disabled="cameraLoading || running" @click="startRealtimeDetect">
            {{ cameraLoading ? '启动中...' : '开始实时检测' }}
          </button>
          <button class="danger-btn" :disabled="!running" @click="stopRealtimeDetect">停止实时检测</button>
        </div>
      </section>

      <section class="panel chart-panel">
        <div class="panel-head">
          <h3>{{ isAdmin ? '今日告警趋势' : '最近7天检测趋势' }}</h3>
        </div>
        <div ref="trendRef" class="chart-box"></div>
      </section>

      <section class="panel table-panel">
        <div class="panel-head">
          <h3>{{ isAdmin ? '最新告警记录' : '最近检测记录' }}</h3>
          <button class="more-btn" @click="loadData">刷新 ›</button>
        </div>
        <table class="dashboard-table">
          <thead>
            <tr v-if="isAdmin">
              <th>时间</th>
              <th>类型</th>
              <th>位置</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
            <tr v-else>
              <th>时间</th>
              <th>类型</th>
              <th>来源</th>
              <th>耗时</th>
              <th>结果</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isAdmin">
              <tr v-for="item in adminAlertRows" :key="item.id">
                <td>{{ item.time }}</td>
                <td><span :class="['result-tag', item.tone]">{{ item.type }}</span></td>
                <td>{{ item.location }}</td>
                <td><span class="pending-tag">未处理</span></td>
                <td>
                  <a v-if="item.snapshot_path" class="table-icon-btn" :href="item.snapshot_path" target="_blank">▧</a>
                  <span v-else class="muted-text">无</span>
                </td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="item in recordRows" :key="item.id">
                <td><span class="media-icon">▧</span>{{ item.time }}</td>
                <td>{{ item.kind }}</td>
                <td>{{ item.source }}</td>
                <td>{{ item.cost }}</td>
                <td><span :class="['result-tag', item.tone]">{{ item.result }}</span></td>
                <td>
                  <a v-if="item.result_path" class="table-icon-btn" :href="normalizeMediaUrl(item.result_path)" target="_blank">◎</a>
                  <span v-else class="muted-text">无</span>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
        <div v-if="(isAdmin ? adminAlertRows : recordRows).length === 0" class="empty-inline">暂无同步数据</div>
      </section>

      <section class="panel donut-panel">
        <div class="panel-head">
          <h3>{{ isAdmin ? '违规类型占比' : '检测结果占比' }}</h3>
        </div>
        <div class="donut-wrap">
          <div ref="donutRef" class="donut-box"></div>
          <div class="legend-list">
            <span><i class="green"></i>正常佩戴 <b>{{ ratio.correct }}%</b></span>
            <span><i class="red"></i>未佩戴 <b>{{ ratio.noMask }}%</b></span>
            <span><i class="orange"></i>不规范佩戴 <b>{{ ratio.improper }}%</b></span>
          </div>
        </div>
      </section>

      <section v-if="isAdmin" class="panel device-panel">
        <div class="panel-head">
          <h3>设备状态</h3>
          <router-link class="more-btn" to="/devices">更多 ›</router-link>
        </div>
        <div class="device-list">
          <div v-for="device in devices" :key="device.id">
            <span>▣</span>
            <strong>{{ device.name }}</strong>
            <i :class="{ offline: !device.online }"></i>
            <b>{{ device.online ? '在线' : '离线' }}</b>
          </div>
        </div>
      </section>

      <section v-else class="panel message-panel">
        <div class="panel-head">
          <h3>消息提醒</h3>
          <router-link class="more-btn" to="/alerts">更多 ›</router-link>
        </div>
        <div class="message-list">
          <div v-for="item in messageRows" :key="item.id">
            <span :class="item.tone">!</span>
            <div>
              <strong>{{ item.text }}</strong>
              <p>{{ item.time }}</p>
            </div>
            <b>未处理</b>
          </div>
        </div>
        <div v-if="messageRows.length === 0" class="empty-inline">暂无消息提醒</div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import * as echarts from 'echarts'
import request from '../api/request'
import homeImageUrl from '../../../backend/首页图.png'
import homeImageAltUrl from '../../../backend/首页图2.png'
import maskDetectIconUrl from '../../口罩检测.png'
import detectPeopleIconUrl from '../../检测人数.png'
import wearMaskIconUrl from '../../佩戴口罩.png'
import noMaskIconUrl from '../../未佩戴口罩.png'

const user = computed(() => JSON.parse(localStorage.getItem('user') || '{}'))
const isAdmin = computed(() => (user.value.role || '') === 'admin')
const trendRef = ref(null)
const donutRef = ref(null)
const videoRef = ref(null)
const canvasRef = ref(null)
const records = ref([])
const alerts = ref([])
const devices = ref([])
const trendRows = ref([])
const resultImageUrl = ref('')
const placeholderIndex = ref(0)
const running = ref(false)
const cameraLoading = ref(false)
const cameraMessage = ref('')
const fps = ref('0.0')
const nowText = ref(new Date().toLocaleString())
const liveStats = reactive({ total_count: 0, correct_mask: 0, no_mask: 0, improper_mask: 0 })
const REALTIME_CAPTURE = {
  maxWidth: 640,
  maxHeight: 360,
  jpegQuality: 0.72,
  targetGapMs: 260,
  retryDelayMs: 180
}
const overview = reactive({
  total_records: 0,
  total_people: 0,
  correct_count: 0,
  no_mask_count: 0,
  improper_count: 0
})
const today = reactive({
  records: 0,
  people: 0,
  correct_count: 0,
  no_mask_count: 0,
  improper_count: 0,
  record_rate: 0,
  people_rate: 0
})

let trendChart
let donutChart
let mediaStream = null
let frameTimer = null
let tickTimer = null
let placeholderTimer = null
let summaryTimer = null
let processing = false
let lastFrameAt = 0
let lastPersistAt = 0
let loadDataPromise = null

const activeDeviceName = computed(() => devices.value[0]?.name || '本设备摄像头')
const violationCount = computed(() => Number(liveStats.no_mask || 0) + Number(liveStats.improper_mask || 0))
const placeholderImages = [homeImageUrl, homeImageAltUrl]
const placeholderImageUrl = computed(() => placeholderImages[placeholderIndex.value % placeholderImages.length])

const scheduleNextFrame = (delay = 0) => {
  if (frameTimer) clearTimeout(frameTimer)
  frameTimer = setTimeout(() => {
    frameTimer = null
    detectCurrentFrame()
  }, delay)
}

const ensureRealtimeCanvas = () => {
  if (!videoRef.value || !canvasRef.value) return null
  if (!videoRef.value.videoWidth || !videoRef.value.videoHeight) return null

  const scale = Math.min(
    1,
    REALTIME_CAPTURE.maxWidth / videoRef.value.videoWidth,
    REALTIME_CAPTURE.maxHeight / videoRef.value.videoHeight
  )
  const width = Math.max(1, Math.round(videoRef.value.videoWidth * scale))
  const height = Math.max(1, Math.round(videoRef.value.videoHeight * scale))
  const canvas = canvasRef.value

  if (canvas.width !== width || canvas.height !== height) {
    canvas.width = width
    canvas.height = height
  }

  return canvas
}

const displayNumbers = computed(() => {
  return {
    total: isAdmin.value ? today.people : today.records,
    correct: today.correct_count,
    noMask: today.no_mask_count,
    improper: today.improper_count
  }
})

const ratio = computed(() => {
  const total = displayNumbers.value.correct + displayNumbers.value.noMask + displayNumbers.value.improper
  if (!total) return { correct: '0.0', noMask: '0.0', improper: '0.0' }
  return {
    correct: ((displayNumbers.value.correct / total) * 100).toFixed(1),
    noMask: ((displayNumbers.value.noMask / total) * 100).toFixed(1),
    improper: ((displayNumbers.value.improper / total) * 100).toFixed(1)
  }
})

const metricCards = computed(() => {
  const rate = isAdmin.value ? today.people_rate : today.record_rate
  const rateText = `${rate >= 0 ? '↑' : '↓'} ${Math.abs(rate || 0)}%`
  const first = isAdmin.value
    ? { label: '今日检测人数', value: displayNumbers.value.total, unit: '人', caption: `较昨日  ${rateText}`, tone: 'blue', iconImage: detectPeopleIconUrl }
    : { label: '今日检测次数', value: displayNumbers.value.total, unit: '次', caption: `较昨日  ${rateText}`, tone: 'blue', iconImage: detectPeopleIconUrl }

  return [
    first,
    { label: isAdmin.value ? '正常佩戴（人）' : '正常佩戴', value: displayNumbers.value.correct, unit: isAdmin.value ? '' : '人', caption: `占比  ${ratio.value.correct}%`, tone: 'green', iconImage: wearMaskIconUrl },
    { label: isAdmin.value ? '未佩戴（人）' : '未佩戴', value: displayNumbers.value.noMask, unit: isAdmin.value ? '' : '人', caption: `占比  ${ratio.value.noMask}%`, tone: 'orange', iconImage: noMaskIconUrl },
    { label: isAdmin.value ? '不规范佩戴（人）' : '不规范佩戴', value: displayNumbers.value.improper, unit: isAdmin.value ? '' : '人', caption: `占比  ${ratio.value.improper}%`, tone: 'purple', iconImage: maskDetectIconUrl }
  ]
})

const getBackendOrigin = () => {
  const explicitTarget = import.meta.env.VITE_API_PROXY_TARGET
  if (explicitTarget) return explicitTarget.replace(/\/$/, '')
  if (window.location.port === '5173') return 'http://127.0.0.1:5000'
  return window.location.origin
}

const normalizeMediaUrl = (url) => {
  if (!url || /^data:/i.test(url) || /^https?:\/\//i.test(url)) return url || ''
  return `${getBackendOrigin()}${url.startsWith('/') ? url : `/${url}`}`
}

const classifyRecord = (item) => {
  if (Number(item.no_mask_count || 0) > 0) return { result: '未佩戴', tone: 'danger' }
  if (Number(item.improper_count || 0) > 0) return { result: '不规范佩戴', tone: 'warning' }
  if (Number(item.correct_count || 0) > 0) return { result: '正常佩戴', tone: 'success' }
  return { result: '无目标', tone: 'muted' }
}

const recordRows = computed(() => records.value.map((item) => {
  const result = classifyRecord(item)
  const kindMap = { image: '图片检测', video: '视频检测', camera: '实时检测' }
  return {
    id: item.id,
    time: item.created_at,
    kind: kindMap[item.file_type] || item.file_type,
    source: item.file_type === 'camera' ? activeDeviceName.value : item.original_name,
    cost: item.inference_time ? `${item.inference_time} ms` : '-',
    result: result.result,
    tone: result.tone,
    result_path: item.result_path
  }
}))

const adminAlertRows = computed(() => alerts.value.map((item) => {
  const isDanger = item.alert_level === 'danger' || item.alert_type === 'no_mask' || item.message.includes('未佩戴')
  return {
    id: item.id,
    time: item.created_at,
    type: isDanger ? '未佩戴' : '不规范佩戴',
    tone: isDanger ? 'danger' : 'warning',
    location: activeDeviceName.value,
    snapshot_path: item.snapshot_path,
  }
}))

const messageRows = computed(() => adminAlertRows.value.map((item) => ({
  id: item.id,
  text: `${item.location} 检测到${item.type}口罩人员`,
  time: `时间：${item.time}`,
  tone: item.tone
})))

const renderCharts = () => {
  if (trendRef.value) {
    if (!trendChart) trendChart = echarts.init(trendRef.value)
    const labels = trendRows.value.map((item) => item.date)
    trendChart.setOption({
      color: ['#22c55e', '#ff3131', '#f59e0b', '#1683ff'],
      grid: { left: 30, right: 16, top: 42, bottom: 26, containLabel: true },
      legend: {
        top: 0,
        right: 0,
        itemWidth: 18,
        itemHeight: 8,
        textStyle: { color: '#1d2b45' },
        data: ['正常佩戴', '未佩戴', '不规范佩戴', '总数']
      },
      tooltip: { trigger: 'axis' },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: labels,
        axisLine: { lineStyle: { color: '#d9e2ef' } },
        axisLabel: { color: '#667894' }
      },
      yAxis: {
        type: 'value',
        splitLine: { lineStyle: { color: '#e6edf6', type: 'dashed' } },
        axisLabel: { color: '#667894' }
      },
      series: [
        { name: '正常佩戴', type: 'line', smooth: true, symbolSize: 6, data: trendRows.value.map((item) => item.correct_mask || 0) },
        { name: '未佩戴', type: 'line', smooth: true, symbolSize: 6, data: trendRows.value.map((item) => item.no_mask || 0) },
        { name: '不规范佩戴', type: 'line', smooth: true, symbolSize: 6, data: trendRows.value.map((item) => item.improper_mask || 0) },
        { name: '总数', type: 'line', smooth: true, symbolSize: 6, data: trendRows.value.map((item) => item.people || item.records || 0) }
      ]
    })
  }

  if (donutRef.value) {
    if (!donutChart) donutChart = echarts.init(donutRef.value)
    donutChart.setOption({
      color: ['#22c55e', '#ff3131', '#f59e0b'],
      tooltip: { trigger: 'item' },
      series: [
        {
          type: 'pie',
          radius: ['48%', '74%'],
          center: ['50%', '50%'],
          label: { show: false },
          data: [
            { name: '正常佩戴', value: displayNumbers.value.correct },
            { name: '未佩戴', value: displayNumbers.value.noMask },
            { name: '不规范佩戴', value: displayNumbers.value.improper }
          ]
        }
      ]
    })
  }
}

const loadData = async () => {
  if (loadDataPromise) return loadDataPromise

  loadDataPromise = (async () => {
    const [{ data: summaryData }, { data: deviceData }] = await Promise.all([
      request.get('/dashboard/summary'),
      request.get('/devices/')
    ])
    Object.assign(overview, summaryData.data.overview || {})
    Object.assign(today, summaryData.data.today || {})
    trendRows.value = summaryData.data.trend || []
    records.value = summaryData.data.latest_records || []
    alerts.value = summaryData.data.latest_alerts || []
    devices.value = deviceData.data || []
    await nextTick()
    renderCharts()
  })()

  try {
    await loadDataPromise
  } finally {
    loadDataPromise = null
  }
}

const detectCurrentFrame = async () => {
  if (!running.value) return
  if (processing) {
    scheduleNextFrame(REALTIME_CAPTURE.retryDelayMs)
    return
  }

  const canvas = ensureRealtimeCanvas()
  if (!canvas || !videoRef.value) {
    scheduleNextFrame(REALTIME_CAPTURE.retryDelayMs)
    return
  }

  processing = true
  const start = performance.now()
  try {
    const ctx = canvas.getContext('2d', { alpha: false })
    ctx.drawImage(videoRef.value, 0, 0, canvas.width, canvas.height)
    const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/jpeg', REALTIME_CAPTURE.jpegQuality))
    if (!blob) throw new Error('摄像头画面采集失败')

    const body = new FormData()
    body.append('frame', blob, 'dashboard-frame.jpg')
    const shouldPersist = Date.now() - lastPersistAt > 5000
    if (shouldPersist) {
      body.append('persist', 'true')
      lastPersistAt = Date.now()
    }

    const { data } = await request.post('/detect/frame', body, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    resultImageUrl.value = data.data.image_base64
    Object.assign(liveStats, data.data.stats || {})
    const elapsed = performance.now() - start
    fps.value = elapsed > 0 ? (1000 / elapsed).toFixed(1) : '0.0'
    nowText.value = new Date().toLocaleString()
    cameraMessage.value = ''
    if (data.data.record) loadData().catch(() => {})
  } catch (error) {
    cameraMessage.value = error?.response?.data?.message || error?.message || '实时检测失败'
  } finally {
    processing = false
    if (running.value) {
      const elapsed = performance.now() - start
      scheduleNextFrame(Math.max(0, REALTIME_CAPTURE.targetGapMs - elapsed))
    }
  }
}

const startRealtimeDetect = async () => {
  if (running.value || cameraLoading.value) return
  cameraLoading.value = true
  cameraMessage.value = ''
  resultImageUrl.value = ''
  try {
    if (!navigator.mediaDevices?.getUserMedia) throw new Error('当前浏览器不支持摄像头调用')
    mediaStream = await navigator.mediaDevices.getUserMedia({
      video: { width: { ideal: 640 }, height: { ideal: 360 }, frameRate: { ideal: 24, max: 24 } },
      audio: false
    })
    videoRef.value.srcObject = mediaStream
    await videoRef.value.play()
    running.value = true
    lastPersistAt = 0
    scheduleNextFrame()
    tickTimer = setInterval(() => {
      nowText.value = new Date().toLocaleString()
    }, 1000)
  } catch (error) {
    cameraMessage.value = error?.message || '无法打开摄像头，请检查权限设置'
  } finally {
    cameraLoading.value = false
  }
}

const stopRealtimeDetect = () => {
  running.value = false
  resultImageUrl.value = ''
  fps.value = '0.0'
  Object.assign(liveStats, { total_count: 0, correct_mask: 0, no_mask: 0, improper_mask: 0 })
  if (frameTimer) clearTimeout(frameTimer)
  if (tickTimer) clearInterval(tickTimer)
  frameTimer = null
  tickTimer = null
  if (mediaStream) {
    mediaStream.getTracks().forEach((track) => track.stop())
    mediaStream = null
  }
}

const startPlaceholderLoop = () => {
  if (placeholderTimer) return
  placeholderTimer = setInterval(() => {
    if (!running.value) {
      placeholderIndex.value = (placeholderIndex.value + 1) % placeholderImages.length
    }
  }, 3600)
}

const handleResize = () => {
  if (trendChart) trendChart.resize()
  if (donutChart) donutChart.resize()
}

onMounted(() => {
  loadData()
  startPlaceholderLoop()
  summaryTimer = setInterval(() => {
    loadData().catch(() => {})
  }, 10000)
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  stopRealtimeDetect()
  if (placeholderTimer) clearInterval(placeholderTimer)
  if (summaryTimer) clearInterval(summaryTimer)
  if (trendChart) trendChart.dispose()
  if (donutChart) donutChart.dispose()
})
</script>

<style scoped>
.dashboard-page {
  display: grid;
  gap: 16px;
}

.metric-strip {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.metric-card {
  display: flex;
  align-items: center;
  gap: 22px;
  min-height: 142px;
  padding: 28px;
  border: 1px solid #e6edf6;
  border-radius: 8px;
  background: #fff;
  box-shadow: 0 8px 26px rgba(22, 40, 72, 0.07);
}

.metric-icon {
  width: 66px;
  height: 66px;
  flex: 0 0 66px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  color: #fff;
  font-size: 24px;
  font-weight: 900;
}

.metric-icon img {
  width: 38px;
  height: 38px;
  object-fit: contain;
  display: block;
}

.metric-icon-blue { background: linear-gradient(135deg, #2b9bff, #006df6); }
.metric-icon-green { background: linear-gradient(135deg, #24d88d, #08a96b); }
.metric-icon-orange { background: linear-gradient(135deg, #ffb21c, #ff8900); }
.metric-icon-purple { background: linear-gradient(135deg, #9c73ff, #7055ed); }

.metric-card p,
.metric-card span {
  margin: 0;
  color: #1d2b45;
  font-weight: 800;
}

.metric-card strong {
  display: block;
  margin: 9px 0 8px;
  color: #10213c;
  font-size: 30px;
  line-height: 1;
}

.metric-card small {
  margin-left: 6px;
  color: #1d2b45;
  font-size: 15px;
}

.metric-card span {
  color: #19b35e;
  font-size: 15px;
}

.dashboard-grid {
  display: grid;
  gap: 16px;
}

.admin-layout {
  grid-template-columns: minmax(0, 1.38fr) minmax(360px, 0.95fr);
  grid-template-areas:
    "live chart"
    "table donut"
    "table device";
}

.user-layout {
  grid-template-columns: minmax(250px, 0.62fr) minmax(360px, 1.08fr) minmax(360px, 1fr);
  grid-template-areas:
    "quick live chart"
    "table table donut"
    "table table message";
}

.panel {
  min-width: 0;
  padding: 18px;
  border: 1px solid #e6edf6;
  border-radius: 8px;
  background: #fff;
  box-shadow: 0 8px 26px rgba(22, 40, 72, 0.07);
}

.live-panel { grid-area: live; }
.chart-panel { grid-area: chart; }
.table-panel { grid-area: table; }
.donut-panel { grid-area: donut; }
.device-panel { grid-area: device; }
.quick-panel { grid-area: quick; }
.message-panel { grid-area: message; }

.panel-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  min-height: 30px;
  margin-bottom: 14px;
}

.panel-head h3 {
  margin: 0;
  color: #10213c;
  font-size: 18px;
}

.camera-state {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #1d2b45;
  font-size: 14px;
}

.camera-state i,
.monitor-meta i,
.device-list i {
  width: 10px;
  height: 10px;
  display: inline-block;
  border-radius: 999px;
  background: #21c267;
}

.camera-state i.offline,
.monitor-meta i.offline,
.device-list i.offline {
  background: #a6b0bf;
}

.camera-state strong {
  color: #14ae5c;
}

.monitor-frame {
  position: relative;
  height: 345px;
  overflow: hidden;
  border-radius: 8px;
  background: #eef4fb;
}

.monitor-frame img,
.monitor-video {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center 48%;
  border-radius: 8px;
}

.placeholder-slide {
  animation: placeholder-fade 0.45s ease both;
}

@keyframes placeholder-fade {
  from {
    opacity: 0.72;
    transform: scale(1.015);
  }

  to {
    opacity: 1;
    transform: scale(1);
  }
}

.placeholder-note {
  position: absolute;
  left: 18px;
  bottom: 18px;
  max-width: 360px;
  padding: 14px 16px;
  border-radius: 8px;
  background: rgba(8, 27, 55, 0.72);
  color: #fff;
}

.placeholder-note strong,
.placeholder-note span {
  display: block;
}

.placeholder-note span {
  margin-top: 6px;
  color: rgba(255, 255, 255, 0.78);
  line-height: 1.5;
}

.hidden-canvas {
  display: none;
}

.monitor-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 22px;
  align-items: center;
  padding: 16px 6px 2px;
  color: #1d2b45;
}

.monitor-meta span {
  display: inline-flex;
  align-items: center;
  gap: 7px;
}

.monitor-meta b {
  color: #ff3131;
}

.camera-message {
  margin: 12px 0 0;
  padding: 10px 12px;
  border-radius: 8px;
  background: #fff4d8;
  color: #9a5a00;
}

.live-actions {
  display: flex;
  gap: 10px;
  margin-top: 14px;
}

.chart-box {
  height: 260px;
}

.donut-wrap {
  display: grid;
  grid-template-columns: 190px minmax(0, 1fr);
  gap: 18px;
  align-items: center;
}

.donut-box {
  height: 170px;
}

.legend-list {
  display: grid;
  gap: 16px;
}

.legend-list span {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #1d2b45;
}

.legend-list i {
  width: 12px;
  height: 12px;
  border-radius: 999px;
}

.legend-list b {
  margin-left: auto;
}

.green { background: #22c55e; }
.red { background: #ff3131; }
.orange { background: #f59e0b; }

.dashboard-table {
  width: 100%;
  border-collapse: collapse;
}

.dashboard-table th,
.dashboard-table td {
  padding: 12px 14px;
  border-bottom: 1px solid #e9eef6;
  color: #1d2b45;
  text-align: left;
}

.dashboard-table th {
  background: #f6f9fe;
  color: #52627a;
  font-weight: 900;
}

.media-icon {
  margin-right: 8px;
  color: #1683ff;
}

.result-tag,
.pending-tag {
  display: inline-flex;
  align-items: center;
  min-height: 30px;
  padding: 0 12px;
  border-radius: 6px;
  font-weight: 900;
}

.success { color: #16a34a; background: #e8f8ef; }
.danger { color: #ff3131; background: #ffe9e9; }
.warning { color: #f59e0b; background: #fff4d8; }
.muted { color: #63738a; background: #eef4fb; }
.pending-tag { color: #ff3131; background: #ffe9e9; }
.muted-text { color: #9aa7b8; }

.table-icon-btn,
.more-btn {
  border: none;
  background: transparent;
  color: #1683ff;
  font-weight: 900;
}

.table-icon-btn {
  font-size: 20px;
}

.device-list,
.message-list {
  display: grid;
}

.device-list div,
.message-list div {
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 48px;
  border-bottom: 1px solid #e9eef6;
  color: #1d2b45;
}

.device-list span {
  color: #33415f;
  font-size: 19px;
}

.device-list strong {
  flex: 1;
  font-weight: 800;
}

.device-list b {
  color: #16a34a;
}

.device-list i.offline + b {
  color: #33415f;
}

.quick-card {
  position: relative;
  display: flex;
  align-items: center;
  gap: 18px;
  min-height: 170px;
  margin-bottom: 14px;
  padding: 22px;
  border: 1px solid #e6edf6;
  border-radius: 8px;
  background: #f7fbff;
}

.quick-card span {
  width: 62px;
  height: 62px;
  display: grid;
  place-items: center;
  border-radius: 18px;
  color: #fff;
  font-size: 26px;
  background: linear-gradient(135deg, #48b8ff, #1479f6);
}

.quick-card strong,
.quick-card p {
  display: block;
  margin: 0;
}

.quick-card strong {
  color: #10213c;
  font-size: 18px;
}

.quick-card p {
  margin-top: 10px;
  color: #52627a;
}

.quick-card b {
  margin-left: auto;
  color: #6f8098;
  font-size: 24px;
}

.quick-live {
  background: #f4fffd;
}

.quick-live span {
  background: linear-gradient(135deg, #23d486, #07aa67);
}

.message-list > div > span {
  width: 28px;
  height: 28px;
  display: grid;
  place-items: center;
  border-radius: 6px;
  color: #fff;
  font-weight: 900;
}

.message-list > div > span.danger { background: #ff3131; }
.message-list > div > span.warning { background: #f59e0b; }

.message-list div div {
  display: block;
  flex: 1;
  min-height: 0;
  border: none;
}

.message-list strong,
.message-list p {
  display: block;
  margin: 0;
}

.message-list p {
  margin-top: 5px;
  color: #7b8aa1;
  font-size: 13px;
}

.message-list b {
  padding: 7px 10px;
  border-radius: 6px;
  background: #ffe9e9;
  color: #ff3131;
  font-size: 13px;
}

.empty-inline {
  padding: 22px;
  color: #63738a;
  text-align: center;
}

@media (max-width: 1280px) {
  .metric-strip {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .admin-layout,
  .user-layout {
    grid-template-columns: 1fr;
    grid-template-areas:
      "quick"
      "live"
      "chart"
      "donut"
      "message"
      "table"
      "device";
  }
}

@media (max-width: 720px) {
  .metric-strip {
    grid-template-columns: 1fr;
  }

  .metric-card,
  .donut-wrap {
    grid-template-columns: 1fr;
  }

  .monitor-frame {
    height: 280px;
  }

  .live-actions {
    flex-direction: column;
  }
}
</style>
