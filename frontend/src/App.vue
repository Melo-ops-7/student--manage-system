<template>
  <div class="aurora"><i></i><i></i><i></i></div>
  <div class="grid-bg"></div>
  <div class="noise"></div>

  <AppShell v-if="isShell">
    <RouterView v-slot="{ Component, route }">
      <Transition name="fade" mode="out-in">
        <component :is="Component" :key="route.name" />
      </Transition>
    </RouterView>
  </AppShell>

  <RouterView v-else v-slot="{ Component, route }">
    <Transition name="fade" mode="out-in">
      <component :is="Component" :key="route.name" />
    </Transition>
  </RouterView>

  <ToastHost />
  <ConfirmHost />
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AppShell from '@/layouts/AppShell.vue'
import ToastHost from '@/components/ToastHost.vue'
import ConfirmHost from '@/components/ConfirmHost.vue'

const route = useRoute()
const isShell = computed(() => route.meta.layout === 'shell')
</script>
