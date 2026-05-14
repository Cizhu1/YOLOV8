<template>
  <div>
    <div class="page-header">
      <h2>用户管理</h2>
      <p>管理员可查看平台账户列表，用于展示系统权限控制和基础用户信息维护能力。</p>
    </div>

    <div class="user-summary">
      <div class="card">
        <div class="card-title">用户总数</div>
        <div class="card-value">{{ users.length }}</div>
      </div>
      <div class="card">
        <div class="card-title">管理员</div>
        <div class="card-value">{{ adminCount }}</div>
      </div>
      <div class="card">
        <div class="card-title">普通用户</div>
        <div class="card-value">{{ normalCount }}</div>
      </div>
    </div>

    <div class="table-card">
      <div class="table-head">
        <div>
          <h3>系统账户列表</h3>
          <p>展示用户名、昵称、角色和注册时间。</p>
        </div>
        <span class="tag-pill">Admin Only</span>
      </div>

      <div v-if="users.length" class="table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>ID</th>
              <th>用户名</th>
              <th>昵称</th>
              <th>角色</th>
              <th>注册时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in users" :key="item.id">
              <td>#{{ item.id }}</td>
              <td>{{ item.username }}</td>
              <td>
                <input
                  v-model="item.nickname"
                  class="mini-input"
                  :disabled="savingId === item.id"
                />
              </td>
              <td>
                <select v-model="item.role" class="mini-select" :disabled="savingId === item.id">
                  <option value="admin">admin</option>
                  <option value="user">user</option>
                </select>
              </td>
              <td>{{ item.created_at }}</td>
              <td>
                <div class="action-group">
                  <button class="text-primary-btn" :disabled="savingId === item.id" @click="updateUser(item)">
                    保存
                  </button>
                  <button
                    class="text-danger-btn"
                    :disabled="savingId === item.id || item.id === currentUser.id"
                    @click="deleteUser(item)"
                  >
                    删除
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-else class="empty-panel">
        <strong>暂无用户数据</strong>
        <span>如果当前账号没有权限或系统尚未注册新用户，这里会暂时为空。</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import request from '../api/request'

const users = ref([])
const savingId = ref(null)
const currentUser = JSON.parse(localStorage.getItem('user') || '{}')

const adminCount = computed(() => users.value.filter((item) => item.role === 'admin').length)
const normalCount = computed(() => users.value.filter((item) => item.role !== 'admin').length)

const loadData = async () => {
  try {
    const { data } = await request.get('/auth/users')
    users.value = data.data
  } catch (error) {
    users.value = []
  }
}

const updateUser = async (item) => {
  savingId.value = item.id
  try {
    await request.patch(`/auth/users/${item.id}`, {
      nickname: item.nickname,
      role: item.role
    })
    await loadData()
  } finally {
    savingId.value = null
  }
}

const deleteUser = async (item) => {
  if (!window.confirm(`确认删除用户「${item.username}」吗？`)) return
  savingId.value = item.id
  try {
    await request.delete(`/auth/users/${item.id}`)
    await loadData()
  } finally {
    savingId.value = null
  }
}

onMounted(loadData)
</script>

<style scoped>
.user-summary {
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
  background: #e2e8f0;
  color: #334155;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.table-wrap {
  overflow-x: auto;
}

.mini-input,
.mini-select {
  width: 100%;
  min-width: 110px;
  min-height: 34px;
  padding: 0 10px;
  border: 1px solid #dbe5f1;
  border-radius: 8px;
  background: #fff;
}

.action-group {
  display: flex;
  gap: 10px;
  align-items: center;
}

.text-primary-btn,
.text-danger-btn {
  border: none;
  background: transparent;
  font-weight: 900;
}

.text-primary-btn {
  color: #1683ff;
}

.text-danger-btn {
  color: #ff3131;
}

.text-primary-btn:disabled,
.text-danger-btn:disabled {
  color: #aab4c3;
  cursor: not-allowed;
}

.empty-panel {
  padding: 34px 20px;
  text-align: center;
  border-radius: 20px;
  background: linear-gradient(135deg, #f8fbff, #eff6ff);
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
  .user-summary {
    grid-template-columns: 1fr;
  }

  .table-head {
    flex-direction: column;
  }
}
</style>
