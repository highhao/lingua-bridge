<script setup>
import { defineAsyncComponent, ref } from 'vue';
import GeminiPreview from './components/GeminiPreview.vue';
import QuickListen from './components/QuickListen.vue';

const mode = ref('');
const diagnostics = location.hash === '#tools';
const Tools = defineAsyncComponent(() => import('./components/Diagnostics.vue'));
</script>

<template>
  <main class="shell">
    <header><span class="logo" aria-hidden="true">〽</span> Lingua Bridge</header>
    <Tools v-if="diagnostics" />
    <template v-else>
      <p class="tagline">你說中文，對方聽英文。對方說英文，你聽中文。</p>
      <section v-if="!mode" class="panel">
        <h1>你想怎麼使用？</h1><p class="muted">兩種方式都需要網路，語音會送至 Google 翻譯。</p>
        <button class="choice" @click="mode = 'listen'">
          本機試聽 <span>說一句話，在自己的耳機聽譯音。免裝音訊驅動。</span>
        </button>
        <button class="choice secondary" @click="mode = 'meet'">
          搭配 Google Meet 通話 <span>讓對方聽見英文譯音。需安裝 VB-CABLE。</span>
        </button>
      </section>
      <QuickListen v-else-if="mode === 'listen'" @meet="mode = 'meet'" />
      <GeminiPreview v-else />
      <button v-if="mode" class="link" @click="mode = ''">← 停止並回到選擇畫面</button>
      <footer>Windows · Google Meet 一對一語音翻譯</footer>
    </template>
  </main>
</template>

<style>
*{box-sizing:border-box}
body{margin:0;background:linear-gradient(145deg,#e0efe7,#f9f6ee);min-height:100vh;color:#193d34;font:16px/1.65 system-ui,"Microsoft JhengHei",sans-serif}
.shell{max-width:730px;padding:clamp(18px,5vw,60px) 16px 24px;margin:auto}
header{font-size:1.35rem;font-weight:800;display:flex;align-items:center;gap:10px}
.logo{background:#17604e;color:#fff;width:38px;text-align:center;border-radius:12px}
.tagline{margin:16px 0 24px}
.panel{background:#fffefa;border:1px solid #dce4db;border-radius:24px;padding:clamp(20px,5vw,42px);box-shadow:0 12px 48px #2145350a}
.steps{display:flex;list-style:none;gap:6px;padding:0;margin:0 0 32px;color:#5b716a;font-size:.9rem}
.steps li{display:flex;align-items:center;gap:7px;flex:1;white-space:nowrap}
.steps li+li:before{content:"";height:1px;flex:1;background:#d8dfdb}
.steps li:first-child{flex:none}
.steps span{display:grid;place-items:center;background:#e8eee9;width:28px;height:28px;border-radius:50%}
.steps [aria-current],.done{color:#185b49;font-weight:700}
.steps [aria-current] span{background:#185b49;color:white}
h1{font-size:clamp(1.28rem,4vw,1.8rem);line-height:1.4;margin:0 0 16px}
button,select{font:inherit;border:1px solid #bad0c6;border-radius:12px;padding:12px 16px;max-width:100%}
select{display:block;width:100%;margin:18px 0;color:inherit;background:white}
button{background:#185b49;color:#fff;cursor:pointer;font-weight:650;margin:6px 10px 0 0}
button:hover{filter:brightness(.93)}
button:disabled{opacity:.56;cursor:wait}
button:focus-visible,select:focus-visible{outline:3px solid #ca7037;outline-offset:3px}
.choice{display:block;width:100%;margin:14px 0 0;text-align:left;padding:18px;font-size:1.1rem}
.choice span{display:block;font-size:.92rem;font-weight:400;margin-top:4px}
details{margin-bottom:16px}
summary{cursor:pointer}
.secondary{background:#eff6f2;color:#185b49}
.stop{background:#983d31}
.muted,footer{color:#556d63;font-size:.9rem}
footer{text-align:center;margin:24px auto}
.links{display:flex;flex-wrap:wrap;gap:10px}
.link,a{color:#146350}
.link{background:none;border:none;font-size:.92rem;padding:10px 0 0;margin-right:12px}
[role=alert]{background:#fff1e7;color:#863c1c;padding:12px;border-radius:12px}
.route button.secondary{width:auto;margin:0;padding:10px;flex-shrink:0}
.route{display:flex;align-items:center;gap:6px;justify-content:space-between;padding:12px 0;border-top:1px solid #dce4db}
.captions{margin-top:16px;padding-top:15px}
.captions [aria-pressed=true]{border-bottom:3px solid;border-radius:0}
.captions strong{display:block;margin-top:14px;color:#52766b;font-size:.88rem}
.captions p{white-space:pre-wrap;overflow-wrap:anywhere;max-height:8rem;overflow:auto;margin:0}
@media(max-width:520px){
  .steps{font-size:.79rem;gap:3px}
  .steps li{gap:4px}
  .steps span{width:22px;height:22px}
  button:not(.link){width:100%;margin-right:0}
}
</style>
