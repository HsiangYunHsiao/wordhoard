import { computed, onMounted, onUnmounted, ref, type Ref } from 'vue'

const OVERSCAN = 8

/** 固定列高的虛擬捲動：只渲染看得到的部分 */
export function useVirtualList<T>(items: Ref<T[]>, rowHeight: Ref<number>) {
  const container = ref<HTMLElement | null>(null)
  const scrollTop = ref(0)
  const viewHeight = ref(0)
  let observer: ResizeObserver | undefined

  const start = computed(() =>
    Math.max(0, Math.floor(scrollTop.value / rowHeight.value) - OVERSCAN),
  )
  const visible = computed(() => {
    const count = Math.ceil(viewHeight.value / rowHeight.value) + OVERSCAN * 2
    return items.value.slice(start.value, start.value + count)
  })
  const totalHeight = computed(() => items.value.length * rowHeight.value)
  const offset = computed(() => start.value * rowHeight.value)

  function onScroll() {
    scrollTop.value = container.value?.scrollTop ?? 0
  }

  function scrollToTop() {
    if (container.value) container.value.scrollTop = 0
    scrollTop.value = 0
  }

  onMounted(() => {
    if (!container.value) return
    observer = new ResizeObserver(([entry]) => {
      viewHeight.value = entry?.contentRect.height ?? 0
    })
    observer.observe(container.value)
  })
  onUnmounted(() => observer?.disconnect())

  return { container, visible, totalHeight, offset, onScroll, scrollToTop }
}
