let audioCtx = null;
let ringSource = null;
let ringInterval = null;

function soundsEnabled() { return localStorage.getItem("leangtalk_sound") !== "off"; }

function getCtx() {
  if (!audioCtx) {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    audioCtx = new AC();
  }
  if (audioCtx.state === "suspended") audioCtx.resume();
  return audioCtx;
}

function beep(freq, duration, type = "sine", gain = 0.15) {
  const ctx = getCtx();
  if (!ctx) return;
  const osc = ctx.createOscillator();
  const g = ctx.createGain();
  osc.type = type;
  osc.frequency.value = freq;
  g.gain.value = gain;
  osc.connect(g);
  g.connect(ctx.destination);
  osc.start();
  g.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + duration);
  osc.stop(ctx.currentTime + duration);
}

export function playNotification() {
  if (!soundsEnabled()) return;
  beep(880, 0.12, "sine", 0.12);
  setTimeout(() => beep(1320, 0.12, "sine", 0.12), 130);
}

export function playMessageSound() {
  if (!soundsEnabled()) return;
  beep(660, 0.08, "sine", 0.08);
}

export function playRingtone() {
  if (!soundsEnabled()) return;
  const ctx = getCtx();
  if (!ctx) return;
  stopRingtone();
  const ring = () => {
    beep(660, 0.4, "sine", 0.18);
    setTimeout(() => beep(660, 0.4, "sine", 0.18), 500);
  };
  ring();
  ringInterval = setInterval(ring, 1800);
}

export function stopRingtone() {
  if (ringInterval) {
    clearInterval(ringInterval);
    ringInterval = null;
  }
}
