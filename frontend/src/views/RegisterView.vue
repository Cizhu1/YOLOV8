<template>
  <div class="register-shell">
    <div class="register-glow register-glow-left"></div>
    <div class="register-glow register-glow-right"></div>

    <div class="register-stage">
      <section class="register-hero">
        <span class="hero-tag">Create Account</span>
        <h1>创建平台账号</h1>
        <p class="hero-copy">
          完成注册后即可进入口罩检测系统，查看历史记录、执行检测任务并参与系统演示。
        </p>

        <div class="hero-list">
          <div>
            <strong>统一账户入口</strong>
            <span>支持管理员和普通用户分角色使用系统。</span>
          </div>
          <div>
            <strong>实时任务协同</strong>
            <span>登录后即可访问检测、监控、记录与告警模块。</span>
          </div>
          <div>
            <strong>过程可追溯</strong>
            <span>所有识别结果和违规事件均可在后台中查看。</span>
          </div>
        </div>
      </section>

      <section class="register-panel">
        <div class="panel-top">
          <p class="panel-kicker">Join The Platform</p>
          <h2>用户注册</h2>
          <p class="panel-copy">填写基础信息后创建新账号，随后即可返回登录页进入系统。</p>
        </div>

        <label class="field">
          <span>用户名</span>
          <input
            v-model="form.username"
            class="input register-input"
            placeholder="请输入用户名"
            autocomplete="username"
            @keyup.enter="register"
          />
        </label>

        <label class="field">
          <span>昵称</span>
          <input
            v-model="form.nickname"
            class="input register-input"
            placeholder="请输入昵称"
            autocomplete="nickname"
            @keyup.enter="register"
          />
        </label>

        <label class="field">
          <span>密码</span>
          <input
            v-model="form.password"
            class="input register-input"
            type="password"
            placeholder="请输入密码"
            autocomplete="new-password"
            @keyup.enter="register"
          />
        </label>

        <p v-if="message" :class="['message-banner', messageType === 'success' ? 'message-success' : 'message-error']">
          {{ message }}
        </p>

        <div class="panel-actions">
          <button class="primary-btn register-submit" :disabled="loading" @click="register">
            {{ loading ? '注册中...' : '创建账号' }}
          </button>
          <router-link class="ghost-link" to="/login">返回登录</router-link>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import request from '../api/request'

const form = reactive({ username: '', nickname: '', password: '' })
const loading = ref(false)
const message = ref('')
const messageType = ref('error')

const register = async () => {
  if (loading.value) return

  message.value = ''
  loading.value = true

  try {
    await request.post('/auth/register', form)
    messageType.value = 'success'
    message.value = '注册成功，正在跳转到登录页...'
    setTimeout(() => {
      window.location.href = '/login'
    }, 900)
  } catch (error) {
    messageType.value = 'error'
    message.value = error?.response?.data?.message || '注册失败，请检查输入信息'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-shell {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  background:
    radial-gradient(circle at top left, rgba(34, 197, 94, 0.18), transparent 30%),
    radial-gradient(circle at bottom right, rgba(59, 130, 246, 0.16), transparent 28%),
    linear-gradient(135deg, #f0fdf4 0%, #eff6ff 42%, #ecfeff 100%);
}

.register-glow {
  position: absolute;
  border-radius: 999px;
  filter: blur(18px);
}

.register-glow-left {
  top: 8%;
  left: -80px;
  width: 240px;
  height: 240px;
  background: rgba(34, 197, 94, 0.2);
}

.register-glow-right {
  right: -90px;
  bottom: 10%;
  width: 280px;
  height: 280px;
  background: rgba(14, 165, 233, 0.18);
}

.register-stage {
  position: relative;
  z-index: 1;
  min-height: 100vh;
  display: grid;
  grid-template-columns: 1fr 460px;
  align-items: center;
  gap: 36px;
  padding: 44px;
}

.register-hero {
  padding: 24px;
}

.hero-tag {
  display: inline-flex;
  align-items: center;
  padding: 8px 14px;
  border-radius: 999px;
  background: rgba(15, 118, 110, 0.1);
  color: #0f766e;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.16em;
  text-transform: uppercase;
}

.register-hero h1 {
  margin: 18px 0 12px;
  font-size: clamp(36px, 5vw, 60px);
  line-height: 1.04;
  color: #10233f;
}

.hero-copy {
  max-width: 560px;
  margin: 0;
  color: #4f647f;
  font-size: 17px;
  line-height: 1.8;
}

.hero-list {
  display: grid;
  gap: 14px;
  margin-top: 28px;
}

.hero-list div {
  padding: 18px 20px;
  border-radius: 22px;
  background: rgba(255, 255, 255, 0.64);
  border: 1px solid rgba(203, 213, 225, 0.7);
  box-shadow: 0 18px 40px rgba(37, 99, 235, 0.08);
}

.hero-list strong,
.hero-list span {
  display: block;
}

.hero-list strong {
  margin-bottom: 6px;
  color: #10233f;
}

.hero-list span {
  color: #5f728d;
  line-height: 1.7;
}

.register-panel {
  padding: 32px 30px 28px;
  border-radius: 30px;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(255, 255, 255, 0.84);
  box-shadow: 0 28px 70px rgba(16, 35, 63, 0.14);
  backdrop-filter: blur(18px);
}

.panel-kicker {
  margin: 0;
  color: #0f766e;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}

.panel-top h2 {
  margin: 8px 0 10px;
  font-size: 34px;
  color: #10233f;
}

.panel-copy {
  margin: 0;
  color: #5f728d;
  line-height: 1.75;
}

.field {
  display: block;
  margin-top: 14px;
}

.field span {
  display: block;
  margin-bottom: 8px;
  color: #334155;
  font-size: 14px;
  font-weight: 600;
}

.register-input {
  min-height: 52px;
  border-radius: 16px;
  background: #f8fbff;
  border: 1px solid #d6dfeb;
}

.register-input:focus {
  border-color: #0f766e;
  box-shadow: 0 0 0 4px rgba(15, 118, 110, 0.1);
}

.message-banner {
  margin: 16px 0 0;
  padding: 12px 14px;
  border-radius: 14px;
  font-size: 14px;
}

.message-success {
  background: #dcfce7;
  color: #166534;
}

.message-error {
  background: #fef2f2;
  color: #b91c1c;
}

.panel-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: 20px;
}

.register-submit {
  min-height: 52px;
  border-radius: 16px;
  background: linear-gradient(135deg, #0f766e, #2563eb);
}

.register-submit:disabled {
  opacity: 0.72;
  cursor: wait;
}

.ghost-link {
  display: inline-flex;
  justify-content: center;
  align-items: center;
  min-height: 50px;
  border: 1px solid #d6dfeb;
  border-radius: 16px;
  color: #10233f;
  font-weight: 700;
  background: #fff;
}

@media (max-width: 980px) {
  .register-stage {
    grid-template-columns: 1fr;
    padding: 28px 20px 36px;
  }
}

@media (max-width: 640px) {
  .register-panel {
    padding: 24px 18px 20px;
    border-radius: 24px;
  }
}
</style>
