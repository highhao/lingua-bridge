<script setup>
import { computed, ref, watch } from 'vue';
import { callCaptions } from '../domain/captions.js';

const props = defineProps({ send: Object, receive: Object });
const original = ref(false);
const box = ref();
const rows = computed(() => callCaptions(props.send, props.receive, original.value));
watch(rows, () => {
  box.value?.querySelectorAll('p').forEach(row => { row.scrollTop = row.scrollHeight; });
}, { flush: 'post' });
</script>

<template>
  <section ref="box" class="panel captions" aria-label="通話字幕">
    <button v-for="mode in [false,true]" :key="String(mode)" class="link" :aria-pressed="original === mode" @click="original = mode">
      {{ mode ? '原文' : '繁中字幕' }}
    </button>
    <template v-for="row in rows" :key="row.label">
      <strong>{{ row.label }}</strong>
      <p>{{ row.text || '尚無字幕' }}</p>
    </template>
  </section>
</template>
