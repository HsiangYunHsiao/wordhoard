<script setup lang="ts">
import EntryList from '@/components/EntryList.vue'
import { phrases } from '@/data/phrases'
</script>

<template>
  <EntryList :entries="phrases" noun="片語" />
</template>
