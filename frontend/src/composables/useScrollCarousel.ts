import { ref, onMounted, onUnmounted } from 'vue'

export function useScrollCarousel(scrollAmount = 320) {
  const containerRef = ref<HTMLElement | null>(null)
  const canScrollLeft = ref(false)
  const canScrollRight = ref(true)

  const prefersReducedMotion = ref(false)

  let mediaQuery: MediaQueryList | null = null

  function updateBoundaries() {
    const el = containerRef.value
    if (!el) return
    canScrollLeft.value = el.scrollLeft > 1
    canScrollRight.value = el.scrollLeft < el.scrollWidth - el.clientWidth - 1
  }

  function onScroll() {
    updateBoundaries()
  }

  function scrollLeft() {
    containerRef.value?.scrollBy({
      left: -scrollAmount,
      behavior: prefersReducedMotion.value ? 'instant' : 'smooth',
    })
  }

  function scrollRight() {
    containerRef.value?.scrollBy({
      left: scrollAmount,
      behavior: prefersReducedMotion.value ? 'instant' : 'smooth',
    })
  }

  function onMotionChange(e: MediaQueryListEvent) {
    prefersReducedMotion.value = e.matches
  }

  onMounted(() => {
    mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)')
    prefersReducedMotion.value = mediaQuery.matches
    mediaQuery.addEventListener('change', onMotionChange)
    updateBoundaries()
  })

  onUnmounted(() => {
    mediaQuery?.removeEventListener('change', onMotionChange)
  })

  return {
    containerRef,
    canScrollLeft,
    canScrollRight,
    scrollLeft,
    scrollRight,
    onScroll,
  }
}
