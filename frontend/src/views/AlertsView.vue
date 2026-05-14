<template>
  <div>
    <div class="page-header">
      <h2>告警日志</h2>
      <p>系统会自动记录违规事件与对应快照，便于管理员追踪高风险行为和展示预警能力。</p>
    </div>

    <div class="alert-summary">
      <div class="card">
        <div class="card-title">告警总数</div>
        <div class="card-value">{{ alerts.length }}</div>
      </div>
      <div class="card">
        <div class="card-title">高危告警</div>
        <div class="card-value danger">{{ dangerCount }}</div>
      </div>
      <div class="card">
        <div class="card-title">一般告警</div>
        <div class="card-value warning">{{ warningCount }}</div>
      </div>
    </div>

    <div class="table-card">
      <div class="table-head">
        <div>
          <h3>违规事件明细</h3>
          <p>包含告警级别、说明内容、快照链接与事件时间。</p>
        </div>
        <span class="tag-pill">Alert Center</span>
      </div>

      <div v-if="alerts.length" class="table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>ID</th>
              <th>级别</th>
              <th>告警内容</th>
              <th>快照</th>
              <th>时间</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in alerts" :key="item.id">
              <td>#{{ item.id }}</td>
              <td>
                <span :class="['badge', item.alert_level === 'danger' ? 'badge-danger' : 'badge-warning']">
                  {{ item.alert_level }}
                </span>
              </td>
              <td class="message-cell">{{ item.message }}</td>
              <td>
                <a v-if="item.snapshot_path" class="snapshot-link" :href="item.snapshot_path" target="_blank">查看快照</a>
                <span v-else class="muted-text">无</span>
              </td>
              <td>{{ item.created_at }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-else class="empty-panel">
        <strong>当前暂无告警日志</strong>
        <span>系统检测到违规事件后，会自动在这里生成记录与快照入口。</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import request from '../api/request'

const alerts = ref([])

const dangerCount = computed(() => alerts.value.filter((item) => item.alert_level === 'danger').length)
const warningCount = computed(() => alerts.value.filter((item) => item.alert_level !== 'danger').length)

const loadData = async () => {
  const { data } = await request.get('/alerts/')
  alerts.value = data.data
}

onMounted(loadData)
</script>

<style scoped>
.alert-summary {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 18px;
}

.table-head {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  margin-bottom: 16px;
}

.table-head h3 {
  margin: 0 0 6px;
}

.table-head p {
  margin: 0;
}

.tag-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 38px;
  padding: 0 14px;
  border-radius: 999px;
  background: #fee2e2;
  color: #b91c1c;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.table-wrap {
  overflow-x: auto;
}

.message-cell {
  max-width: 360px;
  word-break: break-word;
}

.snapshot-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 34px;
  padding: 0 12px;
  border-radius: 999px;
  background: #eef5ff;
  color: #2563eb;
  font-weight: 700;
}

.muted-text {
  color: #94a3b8;
}

.empty-panel {
  padding: 34px 20px;
  text-align: center;
  border-radius: 20px;
  background: linear-gradient(135deg, #fff7ed, #fff1f2);
}

.empty-panel strong,
.empty-panel span {
  display: block;
}

.empty-panel strong {
  margin-bottom: 8px;
}

.empty-panel span {
  color: #5f728d;
  line-height: 1.7;
}

@media (max-width: 1080px) {
  .alert-summary {
    grid-template-columns: 1fr;
  }

  .table-head {
    flex-direction: column;
  }
}
</style>
