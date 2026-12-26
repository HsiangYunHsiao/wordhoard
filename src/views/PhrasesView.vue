<script setup lang="ts">
import EntryList from '@/components/EntryList.vue'
import { phrases } from '@/data/phrases'
import type { WordTag } from '@/types/word'

const TAGS: WordTag[] = ['迪克遜']
</script>

<template>
  <EntryList :entries="phrases" noun="片語" :tag-options="TAGS" />
</template>
