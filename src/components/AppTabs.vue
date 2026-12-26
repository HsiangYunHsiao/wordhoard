<script setup lang="ts">
import { RouterLink } from 'vue-router'
import { tabs } from '@/router/tabs'
</script>

<template>
  <nav class="tabs">
    <RouterLink v-for="tab in tabs" :key="tab.route.name" :to="{ name: tab.route.name }">
      {{ tab.label }}
    </RouterLink>
  </nav>
</template>

<style scoped>
.tabs {
  display: flex;
  gap: 0.25rem;
}

.tabs a {
  padding: 0.6rem 1.1rem;
  color: var(--color-muted);
  text-decoration: none;
  border-bottom: 2px solid transparent;
}

.tabs a.router-link-active {
  color: var(--color-text);
  border-bottom-color: var(--color-text);
}
</style>
