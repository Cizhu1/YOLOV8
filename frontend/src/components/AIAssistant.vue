<template>
  <div class="ai-assistant">
    <transition name="assistant-panel">
      <section v-if="visible" class="chat-panel" aria-label="口罩检测AI助手">
        <header class="chat-header">
          <div>
            <strong>口罩检测 AI 助手</strong>
            <span>{{ sending ? '正在分析' : '在线辅助' }}</span>
          </div>
          <button class="icon-btn" type="button" aria-label="关闭AI助手" @click="visible = false">×</button>
        </header>

        <div ref="bodyRef" class="chat-body">
          <div
            v-for="(msg, index) in messages"
            :key="index"
            class="message-row"
            :class="msg.role"
          >
            <div class="message-bubble">
              <span>{{ msg.content }}</span>
            </div>
          </div>
        </div>

        <form class="chat-input" @submit.prevent="send">
          <input
            v-model="question"
            :disabled="sending"
            placeholder="例如：实时检测打不开怎么办？"
            autocomplete="off"
          />
          <button type="submit" :disabled="sending || !question.trim()">
            {{ sending ? '...' : '发送' }}
          </button>
        </form>
      </section>
    </transition>

    <button
      class="float-btn"
      type="button"
      :aria-expanded="visible"
      aria-label="打开口罩检测AI助手"
      @click="visible = !visible"
    >
      智能助手
    </button>
  </div>
</template>

<script setup>
import { computed, nextTick, ref } from 'vue'
import { useRoute } from 'vue-router'
import { askAssistant } from '../api/assistant'

const route = useRoute()
const visible = ref(false)
const sending = ref(false)
const question = ref('')
const bodyRef = ref(null)
const messages = ref([
  {
    role: 'assistant',
    content: '你好，我是口罩检测系统 AI 助手，可以帮助你解释检测结果、处理告警和排查系统问题。'
  }
])

const pageMap = {
  '/dashboard': '首页统计',
  '/detect': '图片检测',
  '/realtime': '实时检测',
  '/records': '检测记录',
  '/alerts': '告警记录',
  '/stats': '统计分析',
  '/devices': '设备管理',
  '/system': '系统管理',
  '/profile': '个人中心',
  '/admin/users': '用户管理',
  '/login': '登录',
  '/register': '注册'
}

const context = computed(() => {
  const user = JSON.parse(localStorage.getItem('user') || '{}')
  const role = user.role || '未登录'
  const page = pageMap[route.path] || route.path
  return `当前页面：${page}；当前用户角色：${role}`
})

const scrollToBottom = async () => {
  await nextTick()
  if (bodyRef.value) {
    bodyRef.value.scrollTop = bodyRef.value.scrollHeight
  }
}

const send = async () => {
  const text = question.value.trim()
  if (!text || sending.value) return

  messages.value.push({ role: 'user', content: text })
  question.value = ''
  sending.value = true
  await scrollToBottom()

  try {
    const res = await askAssistant(text, context.value)
    messages.value.push({
      role: 'assistant',
      content: res.data?.data?.answer || 'AI助手没有返回有效内容。'
    })
  } catch (error) {
    messages.value.push({
      role: 'assistant',
      content: error?.response?.data?.message || 'AI助手暂时无法连接，请检查后端服务和 DeepSeek API Key 是否配置正确。'
    })
  } finally {
    sending.value = false
    await scrollToBottom()
  }
}
</script>

<style scoped>
.ai-assistant {
  position: fixed;
  right: 24px;
  bottom: 24px;
  z-index: 999;
  font-family: inherit;
}

.float-btn {
  min-width: 112px;
  height: 46px;
  padding: 0 18px;
  border: 0;
  border-radius: 8px;
  color: #fff;
  background: linear-gradient(135deg, #1683ff, #0b62bd);
  box-shadow: 0 12px 24px rgba(22, 131, 255, 0.24);
  cursor: pointer;
  font-weight: 800;
  letter-spacing: 0;
  white-space: nowrap;
}

.chat-panel {
  width: min(380px, calc(100vw - 32px));
  height: min(520px, calc(100vh - 120px));
  margin-bottom: 14px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  background: #fff;
  border: 1px solid #e4ecf7;
  border-radius: 8px;
  box-shadow: 0 18px 44px rgba(20, 45, 82, 0.16);
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  color: #fff;
  border-bottom: 1px solid rgba(255, 255, 255, 0.14);
  background: linear-gradient(135deg, #1683ff, #0b62bd);
}

.chat-header div {
  display: grid;
  gap: 3px;
}

.chat-header strong {
  font-size: 15px;
}

.chat-header span {
  color: rgba(236, 246, 255, 0.78);
  font-size: 12px;
}

.icon-btn {
  width: 32px;
  height: 32px;
  border: 0;
  border-radius: 8px;
  color: #fff;
  background: transparent;
  cursor: pointer;
  font-size: 24px;
  line-height: 1;
}

.icon-btn:hover {
  background: rgba(255, 255, 255, 0.16);
}

.chat-body {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
  background: #f3f7fc;
}

.message-row {
  display: flex;
  margin-bottom: 12px;
}

.message-row.user {
  justify-content: flex-end;
}

.message-bubble {
  max-width: 82%;
  padding: 10px 12px;
  border-radius: 8px;
  color: #10213c;
  background: #fff;
  border: 1px solid #e4ecf7;
  box-shadow: 0 6px 18px rgba(20, 45, 82, 0.07);
  font-size: 14px;
  line-height: 1.65;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.message-row.user .message-bubble {
  color: #fff;
  background: #1683ff;
  border-color: #1683ff;
}

.chat-input {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 72px;
  gap: 8px;
  padding: 12px;
  border-top: 1px solid #e5e7eb;
  background: #fff;
}

.chat-input input {
  min-width: 0;
  height: 40px;
  padding: 0 12px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  outline: none;
  font: inherit;
}

.chat-input input:focus {
  border-color: #1683ff;
  box-shadow: 0 0 0 3px rgba(22, 131, 255, 0.14);
}

.chat-input button {
  height: 40px;
  border: 0;
  border-radius: 6px;
  color: #fff;
  background: linear-gradient(135deg, #1683ff, #0b62bd);
  cursor: pointer;
  font-weight: 700;
}

.chat-input button:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}

.assistant-panel-enter-active,
.assistant-panel-leave-active {
  transition: opacity 0.18s ease, transform 0.18s ease;
}

.assistant-panel-enter-from,
.assistant-panel-leave-to {
  opacity: 0;
  transform: translateY(10px);
}

@media (max-width: 560px) {
  .ai-assistant {
    right: 16px;
    bottom: 16px;
  }

  .chat-panel {
    height: min(500px, calc(100vh - 96px));
  }
}
</style>
