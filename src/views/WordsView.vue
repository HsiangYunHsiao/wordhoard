<script setup lang="ts">
import EntryList from '@/components/EntryList.vue'
import { words } from '@/data/words'
</script>

<template>
  <EntryList :entries="words" noun="單字" />
</template>
