<template>
  <div class="login-shell">
    <section class="login-visual">
      <div class="login-visual-shade"></div>
      <div class="login-visual-content">
        <span class="hero-tag">YOLOv8 Safety Monitor</span>
        <h1>口罩检测管理平台</h1>
        <p class="hero-copy">
          面向校园、实验室与生产场景的智能识别入口，集中完成实时检测、违规提醒与历史追溯。
        </p>

        <div class="hero-chips">
          <span>实时识别</span>
          <span>违规预警</span>
          <span>记录留痕</span>
        </div>

        <div class="hero-feature-list">
          <article>
            <span class="feature-icon">
              <img :src="aiIconUrl" alt="" />
            </span>
            <div>
              <strong>智能识别</strong>
              <p>识别佩戴、未佩戴与不规范佩戴状态</p>
            </div>
          </article>
          <article>
            <span class="feature-icon">
              <img :src="realtimeIconUrl" alt="" />
            </span>
            <div>
              <strong>实时监控</strong>
              <p>统一接入图片、视频与实时摄像头检测</p>
            </div>
          </article>
          <article>
            <span class="feature-icon">
              <img :src="recordIconUrl" alt="" />
            </span>
            <div>
              <strong>记录留痕</strong>
              <p>自动归档告警日志与检测记录</p>
            </div>
          </article>
          <article>
            <span class="feature-icon">
              <img :src="roleIconUrl" alt="" />
            </span>
            <div>
              <strong>分角色使用</strong>
              <p>支持管理员与普通用户分角色使用</p>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="login-panel-wrap">
      <div class="login-panel">
        <div class="brand-line">
          <span class="brand-mark">
            <img :src="maskLogoUrl" alt="" />
          </span>
          <span>口罩检测管理平台</span>
        </div>

        <div class="panel-top">
          <p class="panel-kicker">Welcome Back</p>
          <h2>登录系统</h2>
          <p class="panel-copy">输入账号信息后进入控制台，查看检测、预警与历史数据。</p>
        </div>

        <label class="field">
          <span>用户名</span>
          <input
            v-model="form.username"
            class="input login-input"
            placeholder="请输入用户名"
            autocomplete="username"
            @keyup.enter="login"
          />
        </label>

        <label class="field">
          <span>密码</span>
          <input
            v-model="form.password"
            class="input login-input"
            type="password"
            placeholder="请输入密码"
            autocomplete="current-password"
            @keyup.enter="login"
          />
        </label>

        <div class="demo-tip">
          <span>演示账号</span>
          <strong>admin / Admin123</strong>
        </div>

        <p v-if="errorMessage" class="error-banner">{{ errorMessage }}</p>

        <div class="panel-actions">
          <button class="primary-btn login-submit" :disabled="loading" @click="login">
            {{ loading ? '登录中...' : '进入平台' }}
          </button>
          <router-link class="ghost-link" to="/register">创建账号</router-link>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import request from '../api/request'
import aiIconUrl from '../../AI.png'
import realtimeIconUrl from '../../实时监控.png'
import recordIconUrl from '../../记录留痕.png'
import roleIconUrl from '../../分角色模式.png'
import maskLogoUrl from '../../戴口罩.png'

const loading = ref(false)
const errorMessage = ref('')
const form = reactive({ username: 'admin', password: 'Admin123' })

const login = async () => {
  if (loading.value) return

  errorMessage.value = ''
  loading.value = true

  try {
    const { data } = await request.post('/auth/login', form)
    localStorage.setItem('token', data.data.token)
    localStorage.setItem('user', JSON.stringify(data.data.user))
    window.location.href = '/dashboard'
  } catch (error) {
    errorMessage.value = error?.response?.data?.message || '登录失败，请检查用户名和密码'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-shell {
  min-height: 100vh;
  display: grid;
  grid-template-columns: minmax(0, 1fr) 430px;
  background:
    linear-gradient(90deg, rgba(2, 24, 54, 0.04) 0%, rgba(242, 247, 253, 0.16) 56%, rgba(242, 247, 253, 0.58) 100%),
    url('../../../backend/系统界面图.png') center center / cover no-repeat;
  background-attachment: fixed;
  color: #10213c;
}

.login-visual {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  background: transparent;
}

.login-visual-shade {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(circle at 18% 12%, rgba(38, 150, 255, 0.12), transparent 30%),
    linear-gradient(90deg, rgba(2, 28, 56, 0.5) 0%, rgba(4, 38, 75, 0.28) 46%, rgba(4, 38, 75, 0.04) 100%),
    linear-gradient(180deg, rgba(3, 16, 35, 0.02) 0%, rgba(2, 18, 38, 0.12) 100%);
}

.login-visual-content {
  position: relative;
  z-index: 1;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
  max-width: 760px;
  padding: 64px 72px;
  color: #fff;
  animation: rise-in 0.55s ease-out both;
}

.hero-tag {
  display: inline-flex;
  align-items: center;
  width: fit-content;
  padding: 8px 14px;
  border-radius: 999px;
  background: rgba(22, 131, 255, 0.18);
  border: 1px solid rgba(158, 210, 255, 0.36);
  color: rgba(255, 255, 255, 0.92);
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0;
  text-transform: uppercase;
  backdrop-filter: blur(8px);
}

.login-visual h1 {
  max-width: 700px;
  margin: 22px 0 14px;
  font-size: clamp(48px, 5.6vw, 74px);
  line-height: 1.08;
  font-weight: 800;
  letter-spacing: 0;
  text-shadow: 0 12px 34px rgba(0, 0, 0, 0.28);
}

.hero-copy {
  max-width: 640px;
  margin: 0;
  color: rgba(255, 255, 255, 0.82);
  font-size: 19px;
  line-height: 1.8;
}

.hero-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 28px;
}

.hero-chips span {
  min-height: 38px;
  display: inline-flex;
  align-items: center;
  padding: 0 14px;
  border-radius: 999px;
  background: rgba(22, 131, 255, 0.18);
  border: 1px solid rgba(158, 210, 255, 0.28);
  color: rgba(255, 255, 255, 0.9);
  font-size: 14px;
  font-weight: 700;
  backdrop-filter: blur(8px);
}

.hero-feature-list {
  display: grid;
  gap: 14px;
  width: min(100%, 560px);
  margin-top: 34px;
}

.hero-feature-list article {
  display: flex;
  gap: 14px;
  align-items: flex-start;
  padding: 16px 18px;
  border-radius: 8px;
  background: rgba(4, 38, 75, 0.58);
  border: 1px solid rgba(158, 210, 255, 0.2);
  box-shadow: 0 18px 42px rgba(3, 16, 35, 0.22);
  backdrop-filter: blur(8px);
}

.feature-icon {
  flex: 0 0 42px;
  height: 42px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: linear-gradient(135deg, rgba(232, 246, 255, 0.98), rgba(182, 221, 255, 0.94));
  color: #086ef5;
  font-size: 14px;
  font-weight: 800;
}

.feature-icon img {
  width: 28px;
  height: 28px;
  object-fit: contain;
  display: block;
}

.hero-feature-list strong,
.hero-feature-list p {
  display: block;
  margin: 0;
}

.hero-feature-list strong {
  color: #fff;
  font-size: 19px;
}

.hero-feature-list p {
  margin-top: 5px;
  color: rgba(255, 255, 255, 0.76);
  font-size: 16px;
  line-height: 1.6;
}

.login-panel-wrap {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 48px 44px;
  background:
    radial-gradient(circle at 85% 12%, rgba(22, 131, 255, 0.08), transparent 34%),
    rgba(247, 250, 255, 0.74);
  border-left: 1px solid rgba(228, 236, 247, 0.72);
  backdrop-filter: blur(6px);
}

.login-panel {
  width: 100%;
  animation: rise-in 0.55s ease-out 0.08s both;
}

.brand-line {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 42px;
  color: #10213c;
  font-size: 16px;
  font-weight: 800;
}

.brand-mark {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: linear-gradient(135deg, #42b7ff, #086ef5);
  color: #fff;
  font-size: 17px;
  font-weight: 900;
}

.brand-mark img {
  width: 24px;
  height: 24px;
  object-fit: contain;
  display: block;
}

.panel-kicker {
  margin: 0;
  color: #1683ff;
  font-size: 13px;
  font-weight: 800;
  letter-spacing: 0;
  text-transform: uppercase;
}

.panel-top h2 {
  margin: 10px 0 10px;
  color: #10213c;
  font-size: 38px;
  line-height: 1.12;
}

.panel-copy {
  margin: 0;
  color: #63738a;
  font-size: 16px;
  line-height: 1.72;
}

.field {
  display: block;
  margin-top: 14px;
}

.field span {
  display: block;
  margin-bottom: 8px;
  color: #10213c;
  font-size: 15px;
  font-weight: 700;
}

.login-input {
  min-height: 56px;
  border: 1px solid #dbe6f4;
  border-radius: 8px;
  padding: 0 15px;
  background: #fff;
  font-size: 16px;
  transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
}

.login-input:focus {
  border-color: #1683ff;
  box-shadow: 0 0 0 4px rgba(22, 131, 255, 0.12);
  transform: translateY(-1px);
}

.demo-tip {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin: 18px 0 0;
  padding: 13px 14px;
  border-radius: 8px;
  background: #eaf4ff;
  color: #10213c;
  border: 1px solid #d8eaff;
}

.demo-tip span {
  color: #63738a;
  font-size: 14px;
}

.demo-tip strong {
  font-size: 15px;
}

.error-banner {
  margin: 16px 0 0;
  padding: 12px 14px;
  border-radius: 8px;
  background: #fef2f2;
  color: #b91c1c;
  font-size: 14px;
}

.panel-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: 22px;
}

.login-submit {
  min-height: 52px;
  border-radius: 8px;
  background: linear-gradient(135deg, #1683ff, #0b62bd);
  box-shadow: 0 14px 28px rgba(22, 131, 255, 0.2);
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 0;
}

.login-submit:disabled {
  opacity: 0.72;
  cursor: wait;
}

.ghost-link {
  display: inline-flex;
  justify-content: center;
  align-items: center;
  min-height: 50px;
  border: 1px solid #dbe6f4;
  border-radius: 8px;
  color: #1683ff;
  font-size: 15px;
  font-weight: 600;
  transition: background-color 0.2s ease, border-color 0.2s ease;
}

.ghost-link:hover {
  background: #eaf4ff;
  border-color: rgba(22, 131, 255, 0.32);
}

@keyframes rise-in {
  from {
    opacity: 0;
    transform: translateY(16px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (max-width: 980px) {
  .login-shell {
    grid-template-columns: 1fr;
  }

  .login-visual,
  .login-visual-content,
  .login-panel-wrap {
    min-height: auto;
  }

  .login-visual-content {
    padding: 48px 28px;
  }

  .login-panel-wrap {
    padding: 34px 24px 44px;
  }
}

@media (max-width: 640px) {
  .login-visual-content {
    padding: 38px 20px;
  }

  .login-visual h1 {
    font-size: 40px;
  }

  .demo-tip {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
