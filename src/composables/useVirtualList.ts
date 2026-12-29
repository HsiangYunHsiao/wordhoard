import { computed, onMounted, onUnmounted, ref, type Ref } from 'vue'

const OVERSCAN = 8

/**
 * 虛擬捲動：只渲染看得到的部分。
 * 每列基本高度固定，展開的列再加上 extraHeight 回傳的高度。
 */
export function useVirtualList<T>(
  items: Ref<T[]>,
  rowHeight: Ref<number>,
  extraHeight: Ref<(item: T) => number>,
) {
  const container = ref<HTMLElement | null>(null)
  const scrollTop = ref(0)
  const viewHeight = ref(0)
  let observer: ResizeObserver | undefined

  // 只記錄有展開的列，其餘可直接用乘法算位置
  const expandedRows = computed(() => {
    const rows: { index: number; extra: number }[] = []
    items.value.forEach((item, index) => {
      const extra = extraHeight.value(item)
      if (extra) rows.push({ index, extra })
    })
    return rows
  })

  /** 某個捲動位置上是第幾列 */
  function indexAt(position: number) {
    let added = 0
    for (const { index, extra } of expandedRows.value) {
      const top = index * rowHeight.value + added
      if (position < top) break
      if (position < top + rowHeight.value + extra) return index
      added += extra
    }
    return Math.floor((position - added) / rowHeight.value)
  }

  function topOf(target: number) {
    let top = target * rowHeight.value
    for (const { index, extra } of expandedRows.value) {
      if (index >= target) break
      top += extra
    }
    return top
  }

  const start = computed(() => Math.max(0, indexAt(scrollTop.value) - OVERSCAN))
  const visible = computed(() => {
    const count = Math.ceil(viewHeight.value / rowHeight.value) + OVERSCAN * 2
    return items.value.slice(start.value, start.value + count)
  })
  const totalHeight = computed(() => topOf(items.value.length))
  const offset = computed(() => topOf(start.value))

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
