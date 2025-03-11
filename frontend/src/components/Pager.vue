<template>
  <div class="pager">
    <div class="left">
      <span class="info">
        共 <b class="num">{{ total }}</b> 条
        <template v-if="total">· 第 <b class="num">{{ page }}</b> / {{ pages }} 页</template>
      </span>
      <select v-if="showSizes" class="size-sel" :value="pageSize" @change="onSizeChange">
        <option v-for="s in sizes" :key="s" :value="s">{{ s }} 条/页</option>
      </select>
    </div>
    <div class="ctrl">
      <button class="btn btn-sm btn-icon" :disabled="page <= 1" title="上一页" @click="go(page - 1)">
        <Icon name="chevron" :size="14" style="transform: rotate(180deg)" />
      </button>
      <button
        v-for="(p, idx) in pageList"
        :key="p + '-' + idx"
        class="pg"
        :class="{ on: p === page, dots: p === '...' }"
        :disabled="p === '...'"
        @click="p !== '...' && go(p)"
      >
        {{ p }}
      </button>
      <button class="btn btn-sm btn-icon" :disabled="page >= pages" title="下一页" @click="go(page + 1)">
        <Icon name="chevron" :size="14" />
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import Icon from './Icon.vue'

const props = defineProps({
  page: { type: Number, default: 1 },
  pageSize: { type: Number, default: 10 },
  total: { type: Number, default: 0 },
  showSizes: { type: Boolean, default: true },
  sizes: { type: Array, default: () => [10, 20, 50] },
})

const emit = defineEmits(['update:page', 'update:pageSize', 'change'])

const pages = computed(() => Math.max(1, Math.ceil(props.total / props.pageSize)))

const pageList = computed(() => {
  const n = pages.value
  const p = props.page
  if (n <= 7) return Array.from({ length: n }, (_, i) => i + 1)
  if (p <= 4) return [1, 2, 3, 4, 5, '...', n]
  if (p >= n - 3) return [1, '...', n - 4, n - 3, n - 2, n - 1, n]
  return [1, '...', p - 1, p, p + 1, '...', n]
})

function go(p) {
  if (p < 1 || p > pages.value || p === props.page) return
  emit('update:page', p)
  emit('change', { page: p, pageSize: props.pageSize })
}

function onSizeChange(e) {
  const nextSize = Number(e.target.value)
  emit('update:pageSize', nextSize)
  emit('update:page', 1)
  emit('change', { page: 1, pageSize: nextSize })
}
</script>

<style scoped>
.pager {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 16px 4px 2px;
  flex-wrap: wrap;
}
.left {
  display: flex;
  align-items: center;
  gap: 12px;
}
.info {
  font-size: 12.5px;
  color: var(--muted);
}
.info b {
  color: var(--text);
  font-weight: 600;
}
.size-sel {
  height: 28px;
  padding: 0 8px;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: #fff;
  color: var(--text-2);
  font-size: 12px;
  cursor: pointer;
}
.size-sel:focus {
  outline: none;
  border-color: var(--brand);
}
.ctrl {
  display: flex;
  align-items: center;
  gap: 5px;
}
.pg {
  min-width: 30px;
  height: 30px;
  padding: 0 8px;
  border-radius: 8px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--muted);
  cursor: pointer;
  font-size: 12.5px;
  font-family: var(--mono);
  transition: all 0.2s;
}
.pg:hover:not(.dots):not(.on) {
  background: var(--bg-soft);
  border-color: var(--line);
  color: var(--text);
}
.pg.on {
  background: var(--grad-btn);
  color: #fff;
  box-shadow: 0 6px 16px rgba(46, 116, 230, 0.35);
}
.pg.dots {
  cursor: default;
  color: var(--dim);
}
</style>
