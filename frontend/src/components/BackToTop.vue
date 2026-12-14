<template><button class="back-to-top" type="button" aria-label="回到頁面頂端" title="回到頁面頂端" @click="goTop">↑ <span>TOP</span></button></template>
<script setup>
function goTop() {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  window.scrollTo({ top: 0, behavior: reduced ? 'auto' : 'smooth' });
}
</script>
<style scoped>
.back-to-top { position: fixed; z-index: 15; right: max(1rem, env(safe-area-inset-right)); bottom: max(1rem, env(safe-area-inset-bottom)); min-width: 48px; min-height: 48px; padding: .65rem; border-radius: 50%; box-shadow: 0 3px 12px #0004; }
.back-to-top span { font-size: .65rem; }
</style>
