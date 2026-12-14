<script setup>
import { onMounted, onUnmounted, ref } from 'vue';

const hidden = ref(false);
const menuOpen = ref(false);
let lastY = 0;

function onScroll() {
  const current = Math.max(0, window.scrollY);
  const delta = current - lastY;
  if (!menuOpen.value && Math.abs(delta) >= 6) {
    hidden.value = current > 100 && delta > 0;
    lastY = current;
  }
}

function closeMenu() {
  menuOpen.value = false;
  hidden.value = false;
}

onMounted(() => window.addEventListener('scroll', onScroll, { passive: true }));
onUnmounted(() => window.removeEventListener('scroll', onScroll));
</script>

<template>
  <header class="site-header" :class="{ 'is-hidden': hidden }" @focusin="hidden = false">
    <div class="header-inner">
      <a class="brand" href="#top" @click="closeMenu">Lingua Bridge <span>語音溝通</span></a>
      <button class="menu-toggle" type="button" :aria-expanded="menuOpen" aria-controls="site-navigation" @click="menuOpen = !menuOpen">
        {{ menuOpen ? '關閉選單' : '開啟選單' }}
      </button>
      <nav id="site-navigation" class="navigation" :class="{ 'is-open': menuOpen }" aria-label="主要導覽">
        <a href="#translate" @click="closeMenu">開始翻譯</a>
        <a href="#tools" @click="closeMenu">測試工具</a>
      </nav>
    </div>
  </header>
</template>

<style scoped>
.site-header{position:sticky;top:0;z-index:20;background:#fff;box-shadow:0 1px 12px #173d3414;transition:transform .22s ease}
.site-header.is-hidden{transform:translateY(-100%)}
.header-inner{max-width:1160px;margin:auto;padding:.85rem 1.5rem;display:flex;justify-content:space-between;align-items:center;gap:1rem}
.brand{font-size:1.25rem;font-weight:800;text-decoration:none;color:#16695d;white-space:nowrap}
.brand span{font-size:.85rem;font-weight:500}.navigation{display:flex;gap:1.4rem;align-items:center}.navigation a{color:inherit;text-decoration:none;padding:.55rem .15rem}.navigation a:hover{text-decoration:underline;text-underline-offset:.35rem}.menu-toggle{display:none}
a:focus-visible,button:focus-visible{outline:3px solid #b86720;outline-offset:3px}
@media(max-width:700px){.header-inner{padding:.8rem 1.1rem;display:grid;grid-template-columns:1fr auto}.menu-toggle{display:block;border:1px solid #176d60;color:#176d60;background:white;border-radius:8px;padding:.6rem .8rem;font:inherit;font-weight:700}.navigation{display:none;grid-column:1/-1;align-items:stretch;flex-direction:column;gap:0}.navigation.is-open{display:flex}.navigation a{padding:.7rem .2rem;text-align:left;border-top:1px solid #e2ece9}}
@media(prefers-reduced-motion:reduce){.site-header{transition:none}}
</style>
