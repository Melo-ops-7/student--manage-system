<template>
  <div class="dt">
    <div class="table-wrap">
      <table class="data">
        <thead>
          <tr>
            <th
              v-for="c in columns"
              :key="c.key"
              :style="thStyle(c)"
              :class="[c.align, { sortable: c.sortable, sorted: sortBy && (c.sortKey || c.key) === sortBy }]"
              @click="c.sortable && onSort(c)"
            >
              <span class="th-inner">
                <span>{{ c.label }}</span>
                <span v-if="c.sortable" class="sort-ind" aria-hidden="true">
                  <i :class="{ on: isSort(c, 'asc') }">▲</i>
                  <i :class="{ on: isSort(c, 'desc') }">▼</i>
                </span>
              </span>
            </th>
          </tr>
        </thead>
        <tbody v-if="loading">
          <tr v-for="n in skeletonRows" :key="'sk' + n">
            <td v-for="c in columns" :key="c.key">
              <div class="sk" :style="{ height: '14px', width: (55 + ((n * 7 + c.key.length * 5) % 40)) + '%' }"></div>
            </td>
          </tr>
        </tbody>
        <tbody v-else-if="rows.length">
          <tr v-for="(row, i) in rows" :key="resolveKey(row, i)" @click="emit('row', row)">
            <td
              v-for="c in columns"
              :key="c.key"
              :class="[c.align, c.strong ? 'strong' : '']"
              :style="c.width ? { minWidth: c.width } : null"
            >
              <slot :name="'cell-' + c.key" :row="row" :value="row[c.key]" :index="i">
                {{ row[c.key] ?? '—' }}
              </slot>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="!loading && !rows.length" class="empty">
      <div class="empty-art"><Icon name="search" :size="26" /></div>
      <div>
        <div style="color: var(--text-2); margin-bottom: 4px">{{ emptyTitle }}</div>
        <div style="font-size: 12.5px">{{ emptyHint }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import Icon from './Icon.vue'

const props = defineProps({
  columns: { type: Array, required: true },
  rows: { type: Array, default: () => [] },
  loading: Boolean,
  rowKey: { type: [String, Function], default: 'id' },
  sortBy: { type: String, default: '' },
  sortOrder: { type: String, default: 'desc' },
  emptyTitle: { type: String, default: '没有匹配的数据' },
  emptyHint: { type: String, default: '换个筛选条件试试，或者先新增一条记录' },
  skeletonRows: { type: Number, default: 6 },
})

const emit = defineEmits(['row', 'sort'])

function thStyle(c) {
  return c.width ? { width: c.width, minWidth: c.width } : null
}

function resolveKey(row, index) {
  if (typeof props.rowKey === 'function') return props.rowKey(row, index)
  if (props.rowKey && row && row[props.rowKey] !== undefined && row[props.rowKey] !== null) {
    return row[props.rowKey]
  }
  return index
}

function isSort(c, dir) {
  return props.sortBy === (c.sortKey || c.key) && props.sortOrder === dir
}

function onSort(c) {
  const key = c.sortKey || c.key
  const nextOrder = props.sortBy === key && props.sortOrder === 'desc' ? 'asc' : 'desc'
  emit('sort', { orderBy: key, order: nextOrder })
}
</script>

<style scoped>
th.sortable {
  cursor: pointer;
  user-select: none;
  transition: color 0.18s;
}
th.sortable:hover,
th.sorted {
  color: var(--brand);
}
.th-inner {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.sort-ind {
  display: inline-flex;
  flex-direction: column;
  line-height: 0.72;
  font-size: 8px;
  color: var(--line-2);
}
.sort-ind i {
  font-style: normal;
  transition: color 0.15s;
}
.sort-ind i.on {
  color: var(--brand);
}
</style>
