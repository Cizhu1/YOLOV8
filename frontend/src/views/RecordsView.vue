<template>
  <div>
    <div class="page-header">
      <h2>检测记录</h2>
      <p>按文件类型筛选历史识别结果，方便展示系统运行效果、汇总统计与后续复盘。</p>
    </div>

    <div class="record-summary">
      <div class="card">
        <div class="card-title">记录总数</div>
        <div class="card-value">{{ records.length }}</div>
      </div>
      <div class="card">
        <div class="card-title">当前筛选</div>
        <div class="card-value filter-value">{{ fileTypeLabel }}</div>
      </div>
      <div class="card">
        <div class="card-title">平均耗时</div>
        <div class="card-value">{{ averageInferenceTime }} ms</div>
      </div>
    </div>

    <div class="table-card">
      <div class="table-head">
        <div>
          <h3>历史检测明细</h3>
          <p>展示每次任务的文件信息、人员统计与推理耗时。</p>
        </div>
        <div class="filter-bar">
          <select class="select filter-select" v-model="fileType" @change="loadData">
            <option value="">全部类型</option>
            <option value="image">图片</option>
            <option value="video">视频</option>
          </select>
        </div>
      </div>

      <div v-if="records.length" class="table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>ID</th>
              <th>文件名</th>
              <th>类型</th>
              <th>总人数</th>
              <th>规范佩戴</th>
              <th>未佩戴</th>
              <th>不规范佩戴</th>
              <th>耗时(ms)</th>
              <th>检测时间</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in records" :key="item.id">
              <td>#{{ item.id }}</td>
              <td class="table-name">{{ item.original_name }}</td>
              <td>
                <span class="badge" :class="item.file_type === 'image' ? 'badge-success' : 'badge-warning'">
                  {{ item.file_type }}
                </span>
              </td>
              <td>{{ item.total_count }}</td>
              <td>{{ item.correct_count }}</td>
              <td>{{ item.no_mask_count }}</td>
              <td>{{ item.improper_count }}</td>
              <td>{{ item.inference_time }}</td>
              <td>{{ item.created_at }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-else class="empty-panel">
        <strong>暂无检测记录</strong>
        <span>当前筛选条件下还没有数据，可以先去“图片 / 视频检测”页面生成记录。</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import request from '../api/request'

const records = ref([])
const fileType = ref('')

const fileTypeLabel = computed(() => {
  if (fileType.value === 'image') return '图片'
  if (fileType.value === 'video') return '视频'
  return '全部'
})

const averageInferenceTime = computed(() => {
  if (!records.value.length) return 0
  const total = records.value.reduce((sum, item) => sum + Number(item.inference_time || 0), 0)
  return Math.round(total / records.value.length)
})

const loadData = async () => {
  const { data } = await request.get('/records/', { params: { file_type: fileType.value } })
  records.value = data.data
}

onMounted(loadData)
</script>

<style scoped>
.record-summary {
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

.filter-bar {
  min-width: 220px;
}

.filter-select {
  min-width: 220px;
}

.filter-value {
  font-size: 28px;
}

.table-wrap {
  overflow-x: auto;
}

.table-name {
  max-width: 260px;
  word-break: break-word;
}

.empty-panel {
  padding: 34px 20px;
  text-align: center;
  border-radius: 20px;
  background: linear-gradient(135deg, #f8fbff, #eef5ff);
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
  .record-summary {
    grid-template-columns: 1fr;
  }

  .table-head {
    flex-direction: column;
  }
}
</style>
