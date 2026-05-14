<template>
  <div>
    <div class="page-header">
      <h2>图片 / 视频检测</h2>
      <p>上传素材后自动调用模型进行识别，并生成统计信息、结果文件与可视化对比。</p>
    </div>

    <div class="card upload-card">
      <div class="section-head">
        <div>
          <h3>上传检测文件</h3>
          <p>支持图片和视频两种类型，结果会自动保存到历史记录。</p>
        </div>
        <span class="section-tag section-tag-green">Upload</span>
      </div>

      <div class="file-box">
        <input type="file" accept="image/*,video/*" @change="handleFileChange" />
        <div class="upload-meta">
          <span class="meta-chip">格式: image / video</span>
          <span class="meta-chip">识别引擎: YOLOv8</span>
          <span class="meta-chip" v-if="file">已选择: {{ file.name }}</span>
        </div>
        <div class="voice-box">
          <div>
            <strong>语音提醒</strong>
            <span>{{ voiceAlert.statusText }}</span>
            <small>上传结果出现“未佩戴口罩”或“未规范佩戴口罩”时，会自动播报一次。</small>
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
        <p v-if="errorMessage" class="upload-error">{{ errorMessage }}</p>
        <button class="primary-btn" :disabled="!file || loading" @click="submitDetect">
          {{ loading ? '检测中...' : '开始检测' }}
        </button>
      </div>
    </div>

    <div v-if="result" class="grid-2 detect-summary">
      <div class="card">
        <div class="section-head">
          <div>
            <h3>检测统计</h3>
            <p>识别后自动汇总人员数量与类别分布。</p>
          </div>
          <span class="section-tag">Stats</span>
        </div>

        <div class="stats-list">
          <div><strong>文件类型</strong><span>{{ result.record.file_type }}</span></div>
          <div><strong>总人数</strong><span>{{ result.stats.total_count }}</span></div>
          <div><strong>规范佩戴</strong><span>{{ result.stats.correct_mask }}</span></div>
          <div><strong>未佩戴</strong><span>{{ result.stats.no_mask }}</span></div>
          <div><strong>不规范佩戴</strong><span>{{ result.stats.improper_mask }}</span></div>
          <div><strong>未知类别</strong><span>{{ result.stats.unknown || 0 }}</span></div>
          <div><strong>推理耗时</strong><span>{{ result.stats.inference_time }} ms</span></div>
        </div>
      </div>

      <div class="card">
        <div class="section-head">
          <div>
            <h3>文件信息</h3>
            <p>便于结果归档和后续追踪。</p>
          </div>
          <span class="section-tag section-tag-dark">Record</span>
        </div>

        <div class="stats-list">
          <div><strong>原始文件名</strong><span>{{ result.record.original_name }}</span></div>
          <div><strong>检测时间</strong><span>{{ result.record.created_at }}</span></div>
          <div><strong>记录 ID</strong><span>{{ result.record.id }}</span></div>
        </div>
      </div>
    </div>

    <div v-if="result && result.mode === 'image'" class="compare-box detect-compare">
      <div class="card">
        <h3>原始图片</h3>
        <img :src="sourcePreviewUrl" alt="source" />
      </div>
      <div class="card">
        <h3>检测结果</h3>
        <img :src="resultPreviewUrl" alt="result" />
      </div>
    </div>

    <div v-if="result && result.mode === 'video'" class="compare-box detect-compare">
      <div class="card">
        <h3>原始视频</h3>
        <video class="video-player" controls preload="metadata" :key="sourcePreviewUrl">
          <source :src="sourcePreviewUrl" :type="sourceVideoMimeType" />
          当前浏览器无法播放该视频。
        </video>
      </div>
      <div class="card">
        <h3>检测结果视频</h3>
        <video class="video-player" controls preload="metadata" :key="resultPreviewUrl">
          <source :src="resultPreviewUrl" :type="resultVideoMimeType" />
          当前浏览器无法播放该视频。
        </video>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import request from '../api/request'
import { useVoiceAlert } from '../composables/useVoiceAlert'

const file = ref(null)
const loading = ref(false)
const result = ref(null)
const errorMessage = ref('')
const voiceAlert = useVoiceAlert({ cooldownMs: 3000, changeMinGapMs: 1500 })

const getBackendOrigin = () => {
  const explicitTarget = import.meta.env.VITE_API_PROXY_TARGET
  if (explicitTarget) return explicitTarget.replace(/\/$/, '')

  if (window.location.port === '5173') {
    return 'http://127.0.0.1:5000'
  }

  return window.location.origin
}

const normalizeMediaUrl = (url) => {
  if (!url) return ''

  if (/^data:/i.test(url)) return url

  const normalized = url
    .replace(/^https?:\/\/127\.0\.0\.1:\d+\/app\/static\//i, '/static/')
    .replace(/^https?:\/\/localhost:\d+\/app\/static\//i, '/static/')
    .replace(/^https?:\/\/[^/]+\/app\/static\//i, '/static/')
    .replace(/^https?:\/\/127\.0\.0\.1:\d+\/static\//i, '/static/')
    .replace(/^https?:\/\/localhost:\d+\/static\//i, '/static/')
    .replace(/^https?:\/\/[^/]+\/static\//i, '/static/')

  if (/^https?:\/\//i.test(normalized)) return normalized

  const path = normalized.startsWith('/') ? normalized : `/${normalized}`
  return `${getBackendOrigin()}${path}`
}

const sourcePreviewUrl = computed(() => normalizeMediaUrl(result.value?.record?.source_path || ''))
const resultPreviewUrl = computed(() => normalizeMediaUrl(result.value?.record?.result_path || ''))

const getVideoMimeType = (url) => {
  const cleanUrl = String(url || '').split('?')[0].toLowerCase()
  if (cleanUrl.endsWith('.webm')) return 'video/webm'
  if (cleanUrl.endsWith('.ogg') || cleanUrl.endsWith('.ogv')) return 'video/ogg'
  if (cleanUrl.endsWith('.mov')) return 'video/quicktime'
  if (cleanUrl.endsWith('.avi')) return 'video/x-msvideo'
  if (cleanUrl.endsWith('.mkv')) return 'video/x-matroska'
  return 'video/mp4'
}

const sourceVideoMimeType = computed(() => getVideoMimeType(sourcePreviewUrl.value))
const resultVideoMimeType = computed(() => getVideoMimeType(resultPreviewUrl.value))

const handleFileChange = (event) => {
  file.value = event.target.files[0] || null
  errorMessage.value = ''
}

const submitDetect = async () => {
  if (!file.value || loading.value) return

  loading.value = true
  errorMessage.value = ''

  const formData = new FormData()
  formData.append('file', file.value)

  try {
    const { data } = await request.post('/detect/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    result.value = data.data
    voiceAlert.announceViolation(result.value?.stats, { force: true })
  } catch (error) {
    errorMessage.value = error?.response?.data?.message || '检测失败，请稍后重试'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.upload-card,
.detect-summary,
.detect-compare {
  margin-top: 18px;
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
  min-width: 70px;
  padding: 7px 12px;
  border-radius: 999px;
  background: #e9f2ff;
  color: #2563eb;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.section-tag-green {
  background: #dcfce7;
  color: #15803d;
}

.section-tag-dark {
  background: #e2e8f0;
  color: #334155;
}

.upload-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin: 14px 0;
}

.meta-chip {
  padding: 8px 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.66);
  color: #334155;
  font-size: 13px;
}

.upload-error {
  color: #b91c1c;
}

.voice-box {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: center;
  margin-bottom: 14px;
  padding: 14px 16px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.74);
  border: 1px solid rgba(251, 146, 60, 0.24);
}

.voice-box strong,
.voice-box span,
.voice-box small {
  display: block;
}

.voice-box strong {
  margin-bottom: 6px;
}

.voice-box span,
.voice-box small {
  color: #5f728d;
  line-height: 1.6;
}

.voice-box small {
  margin-top: 4px;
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

.stats-list {
  display: grid;
  gap: 10px;
}

.stats-list div {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  padding: 14px 16px;
  border-radius: 16px;
  background: #f8fbff;
  border: 1px solid #e6eef8;
}

.stats-list strong {
  color: #334155;
}

.stats-list span {
  color: #10233f;
  text-align: right;
  word-break: break-word;
}

@media (max-width: 1080px) {
  .voice-box {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
