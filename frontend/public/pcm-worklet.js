class PcmWorklet extends AudioWorkletProcessor {
  constructor(options) {
    super();
    this.phase = 0;
    this.frameSize = options?.processorOptions?.fastOutbound ? 1280 : 2560;
    this.buffer = new Float32Array(this.frameSize);
    this.index = 0;
    this.energy = 0;
    this.count = 0;
    this.finished = false;
    this.port.onmessage = ({ data }) => {
      if (data === 'FLUSH' && !this.finished) {
        this.finished = true;
        if (this.index) {
          const audio = this.buffer.slice(0, this.index).buffer;
          this.port.postMessage({ audio, level: Math.sqrt(this.energy / this.count) }, [audio]);
          this.index = 0;
        }
        this.port.postMessage({ flushed: true });
      }
    };
  }
  process(inputs) {
    if (this.finished) return false;
    const channels = inputs[0];
    if (!channels?.length) return true;
    const samples = channels[0];
    // AudioContext must be created at 16 kHz; the browser performs sample-rate conversion.
    for (let i = 0; i < samples.length; i++) {
      this.phase += 16000;
      if (this.phase >= sampleRate) {
        this.phase -= sampleRate;
        let value = 0;
        for (const channel of channels) value += channel[i] || 0;
        value = Math.max(-1, Math.min(1, value / channels.length));
        this.buffer[this.index++] = value;
        this.energy += value * value;
        this.count++;
        if (this.index === this.buffer.length) {
          this.port.postMessage({ audio: this.buffer.buffer, level: Math.sqrt(this.energy / this.count) }, [this.buffer.buffer]);
          this.buffer = new Float32Array(this.frameSize);
          this.index = 0;
          this.energy = 0;
          this.count = 0;
        }
      }
    }
    return true;
  }
}
registerProcessor('pcm-worklet', PcmWorklet);
