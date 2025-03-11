<template>
  <div class="login">
    <div class="lg-card" :class="{ shake }">
      <!-- 左侧品牌栏 -->
      <section class="lg-brand">
        <div class="lg-brand-top">
          <img src="/brand/logo-mark-light.svg" alt="系统标志" class="lg-mark" />
          <span class="lg-brand-txt">
            <b>学生管理信息系统</b>
            <i>STUDENT MGMT SYSTEM</i>
          </span>
        </div>

        <div class="lg-brand-mid">
          <h1>学员全生命周期<br />一屏掌握</h1>
          <p>学员档案、班级师资、考核成绩、就业去向，四个环节在同一个系统里流转。</p>
        </div>

        <ul class="lg-feats">
          <li v-for="f in feats" :key="f">
            <span class="fi"><Icon name="check" :size="11" :stroke="2.6" /></span>
            {{ f }}
          </li>
        </ul>

        <div class="lg-brand-foot">
          <span class="pulse-dot"></span>
          数据来自后端实时接口
        </div>

        <span class="bar b1"></span>
        <span class="bar b2"></span>
      </section>

      <!-- 右侧表单 -->
      <section class="lg-form">
        <div class="lg-head">
          <span class="mono-label">SYSTEM LOGIN</span>
          <h2>登录系统</h2>
          <p>请输入管理员账号，验证通过后进入控制台</p>
        </div>

        <form class="lg-body" @submit.prevent="submit">
          <label class="lg-field" :class="{ bad: error && !form.username }">
            <span class="fl">用户名</span>
            <div class="lg-input">
              <Icon name="user" :size="16" class="ic" />
              <input
                ref="userRef"
                v-model="form.username"
                type="text"
                autocomplete="username"
                placeholder="请输入用户名"
                spellcheck="false"
                @input="error = ''"
              />
              <button v-if="form.username" type="button" class="clear" @click="form.username = ''">
                <Icon name="close" :size="12" />
              </button>
            </div>
          </label>

          <label class="lg-field" :class="{ bad: error && form.username && !form.password }">
            <span class="fl">密码</span>
            <div class="lg-input">
              <Icon name="lock" :size="16" class="ic" />
              <input
                v-model="form.password"
                :type="showPwd ? 'text' : 'password'"
                autocomplete="current-password"
                placeholder="请输入密码"
                @input="error = ''"
              />
              <button type="button" class="eye" :title="showPwd ? '隐藏密码' : '显示密码'" @click="showPwd = !showPwd">
                <Icon :name="showPwd ? 'eyeOff' : 'eye'" :size="16" />
              </button>
            </div>
          </label>

          <div class="lg-row">
            <label class="lg-check">
              <input v-model="remember" type="checkbox" />
              <span>记住登录状态</span>
            </label>
            <span class="lg-muted">忘记密码请联系管理员</span>
          </div>

          <Transition name="fade">
            <p v-if="error" class="lg-err"><Icon name="alert" :size="14" /> {{ error }}</p>
          </Transition>

          <button class="lg-btn" type="submit" :disabled="loading">
            <span v-if="loading" class="lg-spin"></span>
            <span>{{ loading ? '正在验证…' : '登 录' }}</span>
            <Icon v-if="!loading" name="arrow" :size="16" />
          </button>
        </form>

        <div class="lg-foot">
          <span>© 2026 学生管理信息系统</span>
          <span class="mono-label">v2.0 · JWT</span>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import Icon from '@/components/Icon.vue'
import { useAuthStore } from '@/stores/auth'
import { toast } from '@/utils/toast'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const form = reactive({ username: '', password: '' })
const error = ref('')
const loading = ref(false)
const showPwd = ref(false)
const remember = ref(true)
const shake = ref(false)
const userRef = ref(null)

const feats = ['学员档案与在读状态', '班级师资与班容配置', '考核成绩与达标分析', '就业进度与薪资去向']

function nextPath() {
  const r = route.query.redirect
  return typeof r === 'string' && r.startsWith('/') && !r.startsWith('/login') ? r : '/'
}

function fail(msg) {
  error.value = msg
  shake.value = false
  nextTick(() => {
    shake.value = true
    setTimeout(() => (shake.value = false), 480)
  })
}

async function submit() {
  if (loading.value) return
  error.value = ''
  if (!form.username.trim()) return fail('请输入用户名')
  if (!form.password) return fail('请输入密码')

  loading.value = true
  try {
    await auth.login(form.username, form.password, remember.value)
    toast.ok(`欢迎回来，${auth.username}`)
    router.replace(nextPath())
  } catch (e) {
    fail(e.readableMessage || '登录失败，请检查账号密码或后端状态')
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  if (auth.isAuthenticated && (await auth.ensureVerified())) {
    router.replace(nextPath())
    return
  }
  nextTick(() => userRef.value?.focus())
})
</script>

<style scoped>
.login {
  position: relative;
  z-index: 2;
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 40px 24px;
}

.lg-card {
  width: min(980px, 100%);
  display: grid;
  grid-template-columns: 1.02fr 1fr;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 24px;
  overflow: hidden;
  box-shadow: 0 2px 6px rgba(16, 42, 80, 0.05), 0 40px 80px -36px rgba(16, 42, 80, 0.34);
}

/* ---------- 左：品牌 ---------- */
.lg-brand {
  position: relative;
  padding: 40px 38px 34px;
  display: flex;
  flex-direction: column;
  color: #fff;
  background:
    radial-gradient(120% 90% at 8% 0%, rgba(255, 255, 255, 0.22), transparent 55%),
    linear-gradient(158deg, #2e74e6 0%, #1c56c4 58%, #1a3f9e 100%);
  overflow: hidden;
}
.bar {
  position: absolute;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.16);
  pointer-events: none;
}
.b1 {
  width: 300px;
  height: 300px;
  right: -150px;
  top: -120px;
}
.b2 {
  width: 180px;
  height: 180px;
  right: -70px;
  top: -58px;
  background: rgba(255, 255, 255, 0.05);
}

.lg-brand-top {
  display: flex;
  align-items: center;
  gap: 11px;
  position: relative;
  z-index: 1;
}
.lg-mark {
  height: 34px;
  width: auto;
}
.lg-brand-txt {
  display: flex;
  flex-direction: column;
  line-height: 1.3;
}
.lg-brand-txt b {
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0.01em;
}
.lg-brand-txt i {
  font-family: var(--mono);
  font-style: normal;
  font-size: 9px;
  letter-spacing: 0.17em;
  color: rgba(255, 255, 255, 0.62);
}

.lg-brand-mid {
  margin-top: auto;
  padding-top: 46px;
  position: relative;
  z-index: 1;
}
.lg-brand-mid h1 {
  font-size: 29px;
  line-height: 1.38;
  letter-spacing: -0.01em;
  font-weight: 600;
}
.lg-brand-mid p {
  margin-top: 12px;
  font-size: 12.8px;
  line-height: 1.75;
  color: rgba(255, 255, 255, 0.76);
  max-width: 330px;
}

.lg-feats {
  list-style: none;
  margin: 26px 0 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 9px;
  position: relative;
  z-index: 1;
}
.lg-feats li {
  display: flex;
  align-items: center;
  gap: 9px;
  font-size: 12.5px;
  color: rgba(255, 255, 255, 0.9);
}
.fi {
  width: 17px;
  height: 17px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: rgba(255, 255, 255, 0.18);
  border: 1px solid rgba(255, 255, 255, 0.28);
  flex-shrink: 0;
}

.lg-brand-foot {
  margin-top: 34px;
  display: flex;
  align-items: center;
  gap: 8px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.16);
  font-size: 11px;
  letter-spacing: 0.04em;
  color: rgba(255, 255, 255, 0.66);
  position: relative;
  z-index: 1;
}
.lg-brand-foot .pulse-dot {
  background: #7ef0c2;
  box-shadow: 0 0 0 3px rgba(126, 240, 194, 0.2);
}
.lg-brand-foot .pulse-dot::after {
  border-color: rgba(126, 240, 194, 0.6);
}

/* ---------- 右：表单 ---------- */
.lg-form {
  display: flex;
  flex-direction: column;
  padding: 40px 40px 22px;
}
.lg-head h2 {
  font-size: 24px;
  letter-spacing: -0.01em;
  margin: 9px 0 6px;
}
.lg-head p {
  font-size: 12.5px;
  color: var(--muted);
}

.lg-body {
  margin-top: 26px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  flex: 1;
}

.lg-field {
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.lg-field .fl {
  font-size: 11.5px;
  color: var(--text-2);
  letter-spacing: 0.03em;
  font-weight: 500;
}
.lg-input {
  display: flex;
  align-items: center;
  gap: 9px;
  height: 46px;
  padding: 0 13px;
  border-radius: 12px;
  border: 1px solid var(--line-2);
  background: #fbfdff;
  transition: all 0.2s var(--ease);
}
.lg-input .ic {
  color: #94a6bd;
  flex-shrink: 0;
}
.lg-input input {
  flex: 1;
  min-width: 0;
  border: none;
  outline: none;
  background: transparent;
  font-size: 14px;
  color: var(--text);
  font-family: inherit;
  letter-spacing: 0.01em;
}
.lg-input input::placeholder {
  color: #a9b7c9;
}
.lg-input:focus-within {
  border-color: #9dc2f7;
  background: #fff;
  box-shadow: 0 0 0 3px rgba(46, 116, 230, 0.11);
}
.lg-input:focus-within .ic {
  color: var(--brand);
}
.lg-field.bad .lg-input {
  border-color: #f0b6c1;
  background: #fffafb;
}
.clear,
.eye {
  border: none;
  background: transparent;
  color: #9dadc1;
  cursor: pointer;
  display: grid;
  place-items: center;
  padding: 3px;
  border-radius: 6px;
  transition: all 0.18s var(--ease);
}
.clear:hover,
.eye:hover {
  color: var(--brand);
  background: #eef4fe;
}

.lg-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-top: -2px;
}
.lg-check {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 12px;
  color: var(--text-2);
  cursor: pointer;
  user-select: none;
}
.lg-check input {
  width: 14px;
  height: 14px;
  accent-color: var(--brand);
  cursor: pointer;
}
.lg-muted {
  font-size: 11.5px;
  color: var(--dim);
}

.lg-err {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 9px 12px;
  border-radius: 10px;
  background: #fef2f4;
  border: 1px solid #f7d5db;
  color: #b02139;
  font-size: 12px;
  margin-top: -4px;
}

.lg-btn {
  margin-top: 4px;
  height: 46px;
  border: none;
  border-radius: 12px;
  background: var(--grad-btn);
  color: #fff;
  font-size: 14px;
  font-weight: 500;
  letter-spacing: 0.08em;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  box-shadow: 0 12px 26px -12px rgba(46, 116, 230, 0.75);
  transition: all 0.22s var(--ease);
}
.lg-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #3a80f2, #1c4fbf);
  box-shadow: 0 16px 32px -12px rgba(46, 116, 230, 0.85);
  transform: translateY(-1px);
}
.lg-btn:active:not(:disabled) {
  transform: none;
}
.lg-btn:disabled {
  opacity: 0.75;
  cursor: default;
}
.lg-spin {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  border: 2px solid rgba(255, 255, 255, 0.42);
  border-top-color: #fff;
  animation: spin 0.7s linear infinite;
}
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.lg-foot {
  margin-top: 30px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 10.5px;
  color: var(--dim);
}

.shake {
  animation: shake 0.42s cubic-bezier(0.36, 0.07, 0.19, 0.97);
}
@keyframes shake {
  10%,
  90% {
    transform: translateX(-2px);
  }
  20%,
  80% {
    transform: translateX(4px);
  }
  30%,
  50%,
  70% {
    transform: translateX(-7px);
  }
  40%,
  60% {
    transform: translateX(7px);
  }
}

/* ---------- 响应式 ---------- */
@media (max-width: 900px) {
  .lg-card {
    grid-template-columns: 1fr;
    width: min(440px, 100%);
  }
  .lg-brand {
    padding: 24px 26px;
  }
  .lg-brand-mid,
  .lg-feats,
  .lg-brand-foot {
    display: none;
  }
  .lg-form {
    padding: 26px 26px 18px;
  }
  .lg-head h2 {
    font-size: 21px;
  }
}
@media (max-width: 480px) {
  .login {
    padding: 18px 14px;
  }
  .lg-card {
    border-radius: 18px;
  }
  .lg-row .lg-muted {
    display: none;
  }
}
</style>
