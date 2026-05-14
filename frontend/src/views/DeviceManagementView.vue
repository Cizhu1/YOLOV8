<template>
  <div class="device-page">
    <div class="page-header">
      <h2>设备管理</h2>
      <p>管理员可管理接入摄像头。未添加其他摄像头时，系统默认显示本设备摄像头。</p>
    </div>

    <div class="device-summary">
      <div class="card">
        <div class="card-title">设备总数</div>
        <div class="card-value">{{ devices.length }}</div>
      </div>
      <div class="card">
        <div class="card-title">在线设备</div>
        <div class="card-value success">{{ onlineCount }}</div>
      </div>
      <div class="card">
        <div class="card-title">离线设备</div>
        <div class="card-value danger">{{ offlineCount }}</div>
      </div>
    </div>

    <div class="grid-2 device-grid">
      <div class="card">
        <div class="section-head">
          <div>
            <h3>添加摄像头</h3>
            <p>添加后会进入设备列表，可用于首页设备状态展示。</p>
          </div>
          <span class="tag-pill">Device</span>
        </div>

        <div class="device-form">
          <label>
            <span>设备名称</span>
            <input v-model="form.name" class="input" placeholder="例如 大门通道2" />
          </label>
          <label>
            <span>安装位置</span>
            <input v-model="form.location" class="input" placeholder="例如 大门通道2" />
          </label>
          <label>
            <span>摄像头编号</span>
            <input v-model="form.camera_index" class="input" type="number" min="0" />
          </label>
          <p v-if="message" :class="['message-banner', messageType === 'success' ? 'message-success' : 'message-error']">
            {{ message }}
          </p>
          <button class="primary-btn" :disabled="loading" @click="addDevice">
            {{ loading ? '添加中...' : '添加设备' }}
          </button>
        </div>
      </div>

      <div class="card">
        <div class="section-head">
          <div>
            <h3>实时状态</h3>
            <p>列表会自动刷新设备在线状态，也可以手动刷新。</p>
          </div>
          <button class="primary-btn compact-btn" @click="loadDevices">刷新</button>
        </div>

        <div class="status-list">
          <div v-for="device in devices" :key="device.id">
            <span class="device-icon">▣</span>
            <div>
              <strong>{{ device.name }}</strong>
              <small>{{ device.location }} / 摄像头 {{ device.camera_index }}</small>
            </div>
            <i :class="{ offline: !device.online }"></i>
            <b>{{ device.online ? '在线' : '离线' }}</b>
          </div>
        </div>
      </div>
    </div>

    <div class="table-card">
      <div class="table-head">
        <div>
          <h3>设备列表</h3>
          <p>本设备摄像头为默认设备，不能删除；新增设备可删除。</p>
        </div>
      </div>

      <div class="table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>ID</th>
              <th>设备名称</th>
              <th>位置</th>
              <th>编号</th>
              <th>状态</th>
              <th>类型</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="device in devices" :key="device.id">
              <td>#{{ device.id }}</td>
              <td>{{ device.name }}</td>
              <td>{{ device.location }}</td>
              <td>{{ device.camera_index }}</td>
              <td>
                <span :class="['badge', device.online ? 'badge-success' : 'badge-danger']">
                  {{ device.online ? '在线' : '离线' }}
                </span>
              </td>
              <td>{{ device.is_builtin ? '本设备' : '扩展摄像头' }}</td>
              <td>
                <button
                  class="danger-text-btn"
                  :disabled="device.is_builtin"
                  @click="deleteDevice(device)"
                >
                  删除
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import request from '../api/request'

const devices = ref([])
const loading = ref(false)
const message = ref('')
const messageType = ref('success')
const form = reactive({ name: '', location: '', camera_index: 0 })
let refreshTimer = null

const onlineCount = computed(() => devices.value.filter((item) => item.online).length)
const offlineCount = computed(() => devices.value.length - onlineCount.value)

const setMessage = (text, type = 'success') => {
  message.value = text
  messageType.value = type
}

const loadDevices = async () => {
  const { data } = await request.get('/devices/')
  devices.value = data.data
}

const addDevice = async () => {
  if (loading.value) return
  loading.value = true
  try {
    await request.post('/devices/', form)
    setMessage('设备添加成功')
    form.name = ''
    form.location = ''
    form.camera_index = 0
    await loadDevices()
  } catch (error) {
    setMessage(error?.response?.data?.message || '设备添加失败', 'error')
  } finally {
    loading.value = false
  }
}

const deleteDevice = async (device) => {
  if (device.is_builtin) return
  if (!window.confirm(`确认删除设备「${device.name}」吗？`)) return
  await request.delete(`/devices/${device.id}`)
  await loadDevices()
}

onMounted(() => {
  loadDevices()
  refreshTimer = setInterval(loadDevices, 10000)
})

onBeforeUnmount(() => {
  if (refreshTimer) clearInterval(refreshTimer)
})
</script>

<style scoped>
.device-page {
  display: grid;
  gap: 16px;
}

.device-summary {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.device-grid {
  align-items: stretch;
}

.section-head,
.table-head {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  align-items: flex-start;
  margin-bottom: 16px;
}

.section-head h3,
.table-head h3 {
  margin: 0 0 6px;
}

.section-head p,
.table-head p {
  margin: 0;
}

.tag-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 34px;
  padding: 0 12px;
  border-radius: 999px;
  background: #eaf4ff;
  color: #1683ff;
  font-size: 12px;
  font-weight: 900;
}

.device-form {
  display: grid;
  gap: 12px;
}

.device-form label span {
  display: block;
  margin-bottom: 7px;
  color: #40506a;
  font-size: 13px;
  font-weight: 900;
}

.message-banner {
  margin: 0;
  padding: 10px 12px;
  border-radius: 8px;
}

.message-success {
  background: #e8f8ef;
  color: #16a34a;
}

.message-error {
  background: #ffe9e9;
  color: #ff3131;
}

.compact-btn {
  min-height: 36px;
}

.status-list {
  display: grid;
}

.status-list > div {
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 58px;
  border-bottom: 1px solid #e9eef6;
}

.device-icon {
  width: 38px;
  height: 38px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: #eaf4ff;
  color: #1683ff;
  font-size: 20px;
}

.status-list strong,
.status-list small {
  display: block;
}

.status-list small {
  margin-top: 4px;
  color: #63738a;
}

.status-list i {
  width: 10px;
  height: 10px;
  margin-left: auto;
  border-radius: 999px;
  background: #16a34a;
}

.status-list i.offline {
  background: #ff3131;
}

.status-list b {
  color: #16a34a;
}

.status-list i.offline + b {
  color: #ff3131;
}

.table-wrap {
  overflow-x: auto;
}

.danger-text-btn {
  border: none;
  background: transparent;
  color: #ff3131;
  font-weight: 900;
}

.danger-text-btn:disabled {
  color: #aab4c3;
  cursor: not-allowed;
}

@media (max-width: 1080px) {
  .device-summary,
  .device-grid {
    grid-template-columns: 1fr;
  }

  .section-head,
  .table-head {
    flex-direction: column;
  }
}
</style>
