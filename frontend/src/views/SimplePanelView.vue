<template>
  <div class="simple-page">
    <div class="simple-hero">
      <div>
        <h2>{{ title }}</h2>
        <p>{{ description }}</p>
      </div>
      <span>{{ badge }}</span>
    </div>

    <div class="simple-grid">
      <article v-for="item in cards" :key="item.label" class="simple-card">
        <strong>{{ item.value }}</strong>
        <span>{{ item.label }}</span>
        <p>{{ item.desc }}</p>
      </article>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const title = computed(() => route.meta.title || '功能中心')

const pageConfig = {
  设备管理: {
    badge: 'Device',
    description: '集中查看检测点位与设备在线状态，便于管理员维护现场摄像头。',
    cards: [
      { value: '4', label: '接入设备', desc: '大门通道、车间入口、食堂入口等点位。' },
      { value: '3', label: '在线设备', desc: '在线设备可参与实时检测与告警记录。' },
      { value: '1', label: '离线设备', desc: '离线设备需要检查网络或供电状态。' }
    ]
  },
  系统管理: {
    badge: 'System',
    description: '展示系统运行状态、检测服务状态和基础维护信息。',
    cards: [
      { value: '在线', label: '检测服务', desc: 'YOLOv8 推理服务运行正常。' },
      { value: '正常', label: '数据服务', desc: '检测记录与告警日志可正常写入。' },
      { value: '启用', label: '告警提醒', desc: '违规检测后自动进入提醒流程。' }
    ]
  },
  个人中心: {
    badge: 'Profile',
    description: '查看当前账号信息和普通用户检测入口。',
    cards: [
      { value: 'user01', label: '当前账号', desc: '普通用户可进行图片检测与实时检测。' },
      { value: '可用', label: '图片检测', desc: '支持上传图片并生成识别结果。' },
      { value: '可用', label: '实时检测', desc: '支持摄像头画面实时检测。' }
    ]
  }
}

const current = computed(() => pageConfig[title.value] || pageConfig['个人中心'])
const description = computed(() => current.value.description)
const badge = computed(() => current.value.badge)
const cards = computed(() => current.value.cards)
</script>

<style scoped>
.simple-page {
  display: grid;
  gap: 16px;
}

.simple-hero,
.simple-card {
  border: 1px solid #e6edf6;
  border-radius: 8px;
  background: #fff;
  box-shadow: 0 8px 26px rgba(22, 40, 72, 0.07);
}

.simple-hero {
  display: flex;
  justify-content: space-between;
  gap: 18px;
  align-items: center;
  padding: 28px;
}

.simple-hero h2 {
  margin: 0 0 10px;
  color: #10213c;
  font-size: 28px;
}

.simple-hero p {
  max-width: 720px;
  margin: 0;
  color: #63738a;
  line-height: 1.7;
}

.simple-hero span {
  min-width: 88px;
  min-height: 36px;
  display: grid;
  place-items: center;
  border-radius: 999px;
  background: #eaf4ff;
  color: #1683ff;
  font-weight: 900;
}

.simple-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.simple-card {
  padding: 24px;
}

.simple-card strong {
  display: block;
  color: #1683ff;
  font-size: 32px;
  line-height: 1;
}

.simple-card span {
  display: block;
  margin-top: 12px;
  color: #10213c;
  font-weight: 900;
}

.simple-card p {
  margin: 10px 0 0;
  color: #63738a;
  line-height: 1.65;
}

@media (max-width: 900px) {
  .simple-hero,
  .simple-grid {
    grid-template-columns: 1fr;
  }

  .simple-hero {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
