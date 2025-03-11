<template>
  <Teleport to="body">
    <div class="toast-host">
      <TransitionGroup name="toast">
        <div v-for="t in toastState.items" :key="t.id" class="toast" :class="t.type">
          <span class="ti">
            <Icon :name="t.type === 'ok' ? 'check' : t.type === 'err' ? 'alert' : 'spark'" :size="15" />
          </span>
          <span>{{ t.message }}</span>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<script setup>
import Icon from './Icon.vue'
import { toastState } from '@/utils/toast'
</script>

<style scoped>
.ti {
  display: grid;
  place-items: center;
  width: 22px;
  height: 22px;
  border-radius: 7px;
  background: #eef4fe;
  color: var(--brand);
  flex-shrink: 0;
}
.toast-enter-active,
.toast-leave-active {
  transition: all 0.35s var(--ease);
}
.toast-enter-from {
  opacity: 0;
  transform: translateY(-14px) scale(0.96);
}
.toast-leave-to {
  opacity: 0;
  transform: translateY(-8px) scale(0.98);
}
</style>
