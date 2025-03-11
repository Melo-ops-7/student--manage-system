<template>
  <Teleport to="body">
    <Transition name="fade">
      <div v-if="confirmState.open" class="overlay" @mousedown.self="settleConfirm(false)">
        <div class="confirm-card" role="alertdialog">
          <div class="confirm-icon" :class="{ danger: confirmState.danger }">
            <Icon :name="confirmState.danger ? 'alert' : 'check'" :size="20" />
          </div>
          <h4>{{ confirmState.title }}</h4>
          <p>{{ confirmState.message }}</p>
          <div class="confirm-actions">
            <button class="btn" @click="settleConfirm(false)">取消</button>
            <button class="btn" :class="confirmState.danger ? 'btn-danger' : 'btn-primary'" @click="settleConfirm(true)">
              {{ confirmState.okText }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import Icon from './Icon.vue'
import { confirmState, settleConfirm } from '@/utils/confirm'
</script>

<style scoped>
.confirm-card {
  width: min(400px, 100%);
  padding: 26px 26px 20px;
  border-radius: 22px;
  border: 1px solid var(--line);
  background: #fff;
  box-shadow: 0 26px 60px -26px rgba(16, 42, 80, 0.42);
  text-align: center;
}

.confirm-icon {
  width: 52px;
  height: 52px;
  margin: 0 auto 14px;
  display: grid;
  place-items: center;
  border-radius: 16px;
  background: #eef4fe;
  border: 1px solid #dbe8fa;
  color: var(--brand);
}

.confirm-icon.danger {
  background: #fef2f4;
  border-color: #f7d5db;
  color: var(--danger);
}

h4 {
  font-size: 17px;
  margin-bottom: 8px;
  color: var(--text);
}

p {
  font-size: 13.5px;
  color: var(--muted);
  line-height: 1.7;
}

.confirm-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
  margin-top: 20px;
}

.confirm-actions .btn {
  min-width: 96px;
}
</style>
