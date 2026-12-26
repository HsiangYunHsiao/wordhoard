<script setup lang="ts">
import EntryList from '@/components/EntryList.vue'
import { words } from '@/data/words'
import type { WordTag } from '@/types/word'

const TAGS: WordTag[] = ['GEPT', 'SAT', 'TOEIC', 'TOEFL', 'GMAT', 'GRE', '美式']
</script>

<template>
  <EntryList :entries="words" noun="單字" :tag-options="TAGS" />
</template>
