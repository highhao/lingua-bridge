<script setup>
import { computed, ref, watch } from 'vue';
import { callCaptions } from '../domain/captions.js';

const props = defineProps({ send: Object, receive: Object, preview: Object });
const original = ref(false);
const box = ref();
const translationLabel = computed(() => props.preview?.direction === 'OUTBOUND' ? '英文字幕' : '繁中字幕');
const rows = computed(() => {
  if (!props.preview) return callCaptions(props.send, props.receive, original.value);
  const { originalDisplay, translatedDisplay, hint } = props.preview;
  return [{ label: '我', text: original.value ? originalDisplay : translatedDisplay, hint }];
});

watch(rows, () => {
  box.value?.querySelectorAll('p').forEach(row => {
    if (row.dataset.paused !== 'true') row.scrollTop = row.scrollHeight;
  });
}, { flush: 'post' });

function trackScroll({ target }) {
  target.dataset.paused = String(target.scrollHeight - target.scrollTop - target.clientHeight > 24);
}
</script>

<template>
  <section ref="box" class="panel captions" :aria-label="preview ? '試聽字幕' : '通話字幕'">
    <div class="views" role="group" aria-label="字幕語言">
      <button v-for="mode in [false, true]" :key="String(mode)" :aria-pressed="original === mode"
              @click="original = mode">{{ mode ? '原文' : translationLabel }}</button>
    </div>
    <article v-for="row in rows" :key="row.label + original">
      <h2>{{ row.label }} <small>{{ row.label === '我' ? '麥克風' : 'Meet 分頁' }}</small>
        <meter v-if="row.label === '我'" min="0" max="100" :value="(preview || send).audioLevel"
               aria-label="麥克風收音強度" title="保持安靜時，若音量隨對方說話起伏，請檢查耳機和麥克風。" />
      </h2>
      <div v-if="row.hint" role="status" class="muted">{{ row.hint }}</div>
      <p tabindex="0" @scroll="trackScroll">{{ row.text || '尚無字幕' }}</p>
    </article>
  </section>
</template>

<style scoped>
.views { display: flex; gap: 4px; padding: 4px; background: #eaf2ee; border-radius: 14px; }
.views button { flex: 1; margin: 0; padding: 9px 4px; border: 0; background: transparent; color: #285946; }
.views button[aria-pressed=true] { background: #185b49; color: white; border: 0; border-radius: 10px; }
article { background: #eff6f2; margin-top: 14px; padding: 14px 16px; border-radius: 14px; }
article:last-child { background: #f6f2ea; }
h2 { display: flex; align-items: baseline; gap: 10px; margin: 0 0 6px; font-size: 1rem; }
meter { margin-left: auto; width: 30%; max-width: 96px; }
small { font-weight: 400; color: #53665e; }
.captions p { line-height: 1.85; max-height: 10rem; padding-right: 6px; }
</style>
