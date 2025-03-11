<template>
  <Teleport to="body">
    <Transition name="fade">
      <div v-if="open" class="overlay" @mousedown.self="onSelf">
        <div class="modal" :class="{ wide }" role="dialog" aria-modal="true">
          <div class="modal-h">
            <div>
              <h3>{{ title }}</h3>
              <p v-if="subtitle">{{ subtitle }}</p>
            </div>
            <button class="close-x" type="button" @click="emit('close')">
              <Icon name="close" :size="15" />
            </button>
          </div>
          <div class="modal-b">
            <slot />
          </div>
          <div v-if="$slots.footer" class="modal-f">
            <slot name="footer" />
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { watch, onUnmounted } from 'vue'
import Icon from './Icon.vue'

const props = defineProps({
  open: Boolean,
  title: String,
  subtitle: String,
  wide: Boolean,
  closeOnMask: { type: Boolean, default: true },
})
const emit = defineEmits(['close'])

function onSelf() {
  if (props.closeOnMask) emit('close')
}

function onKey(e) {
  if (e.key === 'Escape' && props.open) emit('close')
}

watch(
  () => props.open,
  (v) => {
    document.body.style.overflow = v ? 'hidden' : ''
    if (v) window.addEventListener('keydown', onKey)
    else window.removeEventListener('keydown', onKey)
  },
  { immediate: true }
)

onUnmounted(() => {
  document.body.style.overflow = ''
  window.removeEventListener('keydown', onKey)
})
</script>
