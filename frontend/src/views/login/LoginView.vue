<template>
  <div class="login-page">
    <!-- mesh 渐变光斑背景 -->
    <div class="mesh-bg" aria-hidden="true">
      <span class="blob blob-1"></span>
      <span class="blob blob-2"></span>
      <span class="blob blob-3"></span>
    </div>

    <div class="login-card">
      <div class="login-brand">
        <div class="brand-mark">
          <el-icon :size="26"><Reading /></el-icon>
        </div>
        <h1 class="brand-title">知源</h1>
        <p class="brand-desc">企业知识中枢 · 智能问答与检索</p>
      </div>

      <el-form :model="form" :rules="rules" ref="formRef" @keyup.enter="handleLogin" size="large">
        <el-form-item prop="username">
          <el-input v-model="form.username" placeholder="用户名" :prefix-icon="User" />
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="密码"
            :prefix-icon="Lock"
            show-password
          />
        </el-form-item>
        <el-form-item style="margin-bottom: 0">
          <button class="submit-btn" :disabled="loading" @click.prevent="handleLogin">
            <span v-if="!loading">登 录</span>
            <span v-else class="btn-loading">
              <el-icon class="is-loading"><Loading /></el-icon>登录中
            </span>
          </button>
        </el-form-item>
      </el-form>

      <div class="login-hint">默认账号 admin / admin123</div>
    </div>

    <div class="login-foot">企业私有部署 · 数据不出内网</div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock, Reading, Loading } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()
const formRef = ref(null)
const loading = ref(false)

const form = reactive({
  username: '',
  password: '',
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

async function handleLogin() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    await authStore.login({ username: form.username, password: form.password })
    ElMessage.success('登录成功')
    router.push('/dashboard')
  } catch (err) {
    ElMessage.error(err.response?.data?.detail || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  gap: 22px;
  height: 100vh;
  overflow: hidden;
  background: #f2f2f7;
}

/* ---------- mesh 渐变：三个柔和光斑缓慢漂浮 ---------- */
.mesh-bg {
  position: absolute;
  inset: 0;
  overflow: hidden;
}

.blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.55;
}

.blob-1 {
  width: 460px;
  height: 460px;
  top: -12%;
  left: -6%;
  background: #5ac8fa;
  animation: drift-1 18s var(--ease-ios) infinite alternate;
}

.blob-2 {
  width: 400px;
  height: 400px;
  bottom: -14%;
  right: -6%;
  background: #5856d6;
  animation: drift-2 22s var(--ease-ios) infinite alternate;
}

.blob-3 {
  width: 340px;
  height: 340px;
  top: 42%;
  left: 52%;
  background: #af52de;
  opacity: 0.32;
  animation: drift-3 20s var(--ease-ios) infinite alternate;
}

@keyframes drift-1 {
  to {
    transform: translate(70px, 50px) scale(1.12);
  }
}
@keyframes drift-2 {
  to {
    transform: translate(-60px, -45px) scale(1.15);
  }
}
@keyframes drift-3 {
  to {
    transform: translate(-50px, 60px) scale(0.9);
  }
}

/* ---------- 毛玻璃登录卡 ---------- */
.login-card {
  position: relative;
  z-index: 1;
  width: 380px;
  padding: 36px 34px 28px;
  border-radius: var(--r-3xl);
  background: rgba(255, 255, 255, 0.72);
  -webkit-backdrop-filter: var(--blur-thick);
  backdrop-filter: var(--blur-thick);
  border: 1px solid rgba(255, 255, 255, 0.6);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.12), 0 2px 8px rgba(0, 0, 0, 0.04);
  animation: card-in var(--dur-slow) var(--ease-ios);
}

@keyframes card-in {
  from {
    opacity: 0;
    transform: translateY(16px) scale(0.98);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.login-brand {
  text-align: center;
  margin-bottom: 26px;
}

.brand-mark {
  width: 54px;
  height: 54px;
  margin: 0 auto 14px;
  border-radius: var(--r-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  background: linear-gradient(135deg, #5ac8fa, #007aff 55%, #5856d6);
  box-shadow: 0 8px 22px rgba(0, 122, 255, 0.35);
}

.brand-title {
  margin: 0 0 5px;
  font-size: 27px;
  font-weight: var(--fw-bold);
  letter-spacing: var(--tracking-tight);
  color: var(--label-primary);
}

.brand-desc {
  margin: 0;
  font-size: var(--fs-subhead);
  color: var(--label-secondary);
}

/* 登录页输入框在毛玻璃上需要更实的底色 */
.login-card :deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.7);
  border-radius: var(--r-lg);
}
.login-card :deep(.el-input__wrapper.is-focus) {
  background: #fff;
}

/* 胶囊全宽提交按钮 */
.submit-btn {
  width: 100%;
  height: 44px;
  margin-top: 4px;
  border: none;
  border-radius: var(--r-pill);
  background: linear-gradient(135deg, #0a84ff, #007aff);
  color: #fff;
  font-family: var(--font-sans);
  font-size: var(--fs-title3);
  font-weight: var(--fw-semibold);
  letter-spacing: 1px;
  cursor: pointer;
  box-shadow: 0 6px 18px rgba(0, 122, 255, 0.34);
  transition: transform var(--dur-fast) var(--ease-out-ios),
    box-shadow var(--dur-fast) var(--ease-out-ios), opacity var(--dur-fast) var(--ease-out-ios);
}

.submit-btn:hover:not(:disabled) {
  box-shadow: 0 8px 24px rgba(0, 122, 255, 0.42);
}

.submit-btn:active:not(:disabled) {
  transform: scale(0.97);
}

.submit-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-loading {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  letter-spacing: 0;
  font-size: var(--fs-body);
}

.login-hint {
  margin-top: 18px;
  text-align: center;
  font-size: var(--fs-footnote);
  color: var(--label-tertiary);
}

.login-foot {
  position: relative;
  z-index: 1;
  font-size: var(--fs-footnote);
  color: var(--label-tertiary);
}

@media (max-width: 460px) {
  .login-card {
    width: calc(100vw - 32px);
    padding: 30px 24px 24px;
  }
}
</style>
