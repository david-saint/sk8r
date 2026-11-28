/**
 * Procedural Web Audio Synthesizer for SK8R: INCURSION POINT
 * Zero external audio assets; auto-unlocks safely on first user gesture.
 */

export function createSoundEngine() {
  let ctx = null;
  let masterGain = null;
  let compressor = null;
  let noiseBuffer = null;

  // Continuous sound nodes (rolling & grinding)
  let rollGain = null;
  let rollFilter = null;
  let rollSubOsc = null;
  let rollSubGain = null;

  let grindGain = null;
  let grindMetalFilter = null;
  let grindSizzleFilter = null;
  let grindSizzleGain = null;
  let grindOsc = null;
  let grindOscGain = null;

  let muted = false;
  let initialized = false;
  let disposed = false;

  const MASTER_LEVEL = 0.55;

  function createNoiseBuffer(audioCtx) {
    const sampleRate = audioCtx.sampleRate;
    const length = sampleRate * 2;
    const buffer = audioCtx.createBuffer(1, length, sampleRate);
    const data = buffer.getChannelData(0);
    // Slightly warm pink-ish noise blend for realistic skate concrete & sparks
    let b0 = 0;
    let b1 = 0;
    let b2 = 0;
    for (let i = 0; i < length; i++) {
      const white = Math.random() * 2 - 1;
      b0 = 0.997 * b0 + white * 0.029;
      b1 = 0.985 * b1 + white * 0.032;
      b2 = 0.950 * b2 + white * 0.048;
      data[i] = Math.max(-1, Math.min(1, (b0 + b1 + b2 + white * 0.45) * 0.65));
    }
    return buffer;
  }

  function initAudioGraph() {
    if (initialized || disposed) return Boolean(ctx);
    const AudioCtx =
      typeof window !== 'undefined' ? window.AudioContext || window.webkitAudioContext : null;
    if (!AudioCtx) return false;

    try {
      ctx = new AudioCtx();
    } catch {
      return false;
    }

    compressor = ctx.createDynamicsCompressor();
    compressor.threshold.value = -14;
    compressor.knee.value = 18;
    compressor.ratio.value = 6;
    compressor.attack.value = 0.004;
    compressor.release.value = 0.16;

    masterGain = ctx.createGain();
    masterGain.gain.value = muted ? 0 : MASTER_LEVEL;
    masterGain.connect(compressor);
    compressor.connect(ctx.destination);

    noiseBuffer = createNoiseBuffer(ctx);

    // --- Continuous Urethane Rolling Loop ---
    const rollSrc = ctx.createBufferSource();
    rollSrc.buffer = noiseBuffer;
    rollSrc.loop = true;

    rollFilter = ctx.createBiquadFilter();
    rollFilter.type = 'bandpass';
    rollFilter.frequency.value = 260;
    rollFilter.Q.value = 0.85;

    rollGain = ctx.createGain();
    rollGain.gain.value = 0.0001;

    rollSrc.connect(rollFilter);
    rollFilter.connect(rollGain);
    rollGain.connect(masterGain);
    rollSrc.start();

    rollSubOsc = ctx.createOscillator();
    rollSubOsc.type = 'triangle';
    rollSubOsc.frequency.value = 55;

    rollSubGain = ctx.createGain();
    rollSubGain.gain.value = 0.0001;
    rollSubOsc.connect(rollSubGain);
    rollSubGain.connect(masterGain);
    rollSubOsc.start();

    // --- Continuous Metallic Rail Grind Loop ---
    const grindSrc = ctx.createBufferSource();
    grindSrc.buffer = noiseBuffer;
    grindSrc.loop = true;

    grindMetalFilter = ctx.createBiquadFilter();
    grindMetalFilter.type = 'bandpass';
    grindMetalFilter.frequency.value = 1650;
    grindMetalFilter.Q.value = 6.5;

    grindGain = ctx.createGain();
    grindGain.gain.value = 0.0001;

    grindSrc.connect(grindMetalFilter);
    grindMetalFilter.connect(grindGain);
    grindGain.connect(masterGain);

    // Spark sizzle branch
    grindSizzleFilter = ctx.createBiquadFilter();
    grindSizzleFilter.type = 'highpass';
    grindSizzleFilter.frequency.value = 4600;

    grindSizzleGain = ctx.createGain();
    grindSizzleGain.gain.value = 0.0001;
    grindSrc.connect(grindSizzleFilter);
    grindSizzleFilter.connect(grindSizzleGain);
    grindSizzleGain.connect(masterGain);
    grindSrc.start();

    // Resonant metallic rail hum
    grindOsc = ctx.createOscillator();
    grindOsc.type = 'sawtooth';
    grindOsc.frequency.value = 680;
    const grindOscFilter = ctx.createBiquadFilter();
    grindOscFilter.type = 'bandpass';
    grindOscFilter.frequency.value = 1950;
    grindOscFilter.Q.value = 4.2;
    grindOscGain = ctx.createGain();
    grindOscGain.gain.value = 0.0001;
    grindOsc.connect(grindOscFilter);
    grindOscFilter.connect(grindOscGain);
    grindOscGain.connect(masterGain);
    grindOsc.start();

    initialized = true;
    return true;
  }

  function unlock() {
    if (disposed) return false;
    if (!initialized && !initAudioGraph()) return false;
    if (ctx && ctx.state === 'suspended') {
      ctx.resume().catch(() => {});
    }
    return Boolean(ctx && ctx.state === 'running');
  }

  // Safely auto-unlock on first user gesture
  const onFirstGesture = () => {
    unlock();
    if (ctx && ctx.state === 'running' && typeof window !== 'undefined') {
      window.removeEventListener('pointerdown', onFirstGesture);
      window.removeEventListener('keydown', onFirstGesture);
      window.removeEventListener('touchstart', onFirstGesture);
    }
  };

  if (typeof window !== 'undefined') {
    window.addEventListener('pointerdown', onFirstGesture, { passive: true });
    window.addEventListener('keydown', onFirstGesture, { passive: true });
    window.addEventListener('touchstart', onFirstGesture, { passive: true });
  }

  function ready() {
    if (disposed || muted) return false;
    if (!initialized) initAudioGraph();
    if (!ctx) return false;
    if (ctx.state === 'suspended') {
      ctx.resume().catch(() => {});
      return false;
    }
    return true;
  }

  // ---------------------------------------------------------------------------
  // 1. CONTINUOUS ROLLING RUMBLE
  // ---------------------------------------------------------------------------
  function updateRolling(speed = 0, grounded = false) {
    if (!initialized || !ctx || disposed) return;
    const now = ctx.currentTime;
    const s = Math.max(0, Math.min(speed || 0, 50));
    if (!grounded || s < 0.4 || muted || ctx.state !== 'running') {
      rollGain.gain.setTargetAtTime(0.0001, now, 0.05);
      rollSubGain.gain.setTargetAtTime(0.0001, now, 0.05);
      return;
    }

    const norm = Math.min(1, s / 26);
    const targetGain = 0.025 + norm * 0.14;
    const targetFreq = 180 + norm * 620;
    const subFreq = 42 + norm * 88;
    const subGain = 0.015 + norm * 0.045;

    rollGain.gain.setTargetAtTime(targetGain, now, 0.06);
    rollFilter.frequency.setTargetAtTime(targetFreq, now, 0.06);
    rollSubOsc.frequency.setTargetAtTime(subFreq, now, 0.06);
    rollSubGain.gain.setTargetAtTime(subGain, now, 0.06);
  }

  // ---------------------------------------------------------------------------
  // 2. CONTINUOUS METALLIC GRIND RING & SIZZLE
  // ---------------------------------------------------------------------------
  function updateGrind(active = false, speed = 0) {
    if (!initialized || !ctx || disposed) return;
    const now = ctx.currentTime;
    if (!active || muted || ctx.state !== 'running') {
      grindGain.gain.setTargetAtTime(0.0001, now, 0.035);
      grindSizzleGain.gain.setTargetAtTime(0.0001, now, 0.035);
      grindOscGain.gain.setTargetAtTime(0.0001, now, 0.035);
      return;
    }

    const norm = Math.min(1, Math.max(0.15, (speed || 10) / 28));
    grindGain.gain.setTargetAtTime(0.12 + norm * 0.14, now, 0.04);
    grindMetalFilter.frequency.setTargetAtTime(1350 + norm * 1400, now, 0.05);
    grindSizzleGain.gain.setTargetAtTime(0.06 + norm * 0.11, now, 0.04);
    grindOsc.frequency.setTargetAtTime(520 + norm * 420, now, 0.05);
    grindOscGain.gain.setTargetAtTime(0.032 + norm * 0.04, now, 0.04);
  }

  // ---------------------------------------------------------------------------
  // 3. OLLIE — Snappy Wooden Tail Pop + Kinetic Lift
  // ---------------------------------------------------------------------------
  function playOllie() {
    if (!ready()) return;
    const now = ctx.currentTime;

    // Crisp wooden tail crack (bandpass noise burst)
    const src = ctx.createBufferSource();
    src.buffer = noiseBuffer;
    const filt = ctx.createBiquadFilter();
    filt.type = 'bandpass';
    filt.frequency.setValueAtTime(1150, now);
    filt.frequency.exponentialRampToValueAtTime(340, now + 0.085);
    filt.Q.value = 1.6;
    const nGain = ctx.createGain();
    nGain.gain.setValueAtTime(0.38, now);
    nGain.gain.exponentialRampToValueAtTime(0.001, now + 0.095);
    src.connect(filt);
    filt.connect(nGain);
    nGain.connect(masterGain);
    src.start(now);
    src.stop(now + 0.11);

    // Snappy resonant deck pop body
    const osc = ctx.createOscillator();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(290, now);
    osc.frequency.exponentialRampToValueAtTime(115, now + 0.075);
    const oGain = ctx.createGain();
    oGain.gain.setValueAtTime(0.28, now);
    oGain.gain.exponentialRampToValueAtTime(0.001, now + 0.09);
    osc.connect(oGain);
    oGain.connect(masterGain);
    osc.start(now);
    osc.stop(now + 0.1);

    // Subtle upward kinetic lift sweep
    const lift = ctx.createOscillator();
    lift.type = 'sine';
    lift.frequency.setValueAtTime(340, now + 0.01);
    lift.frequency.exponentialRampToValueAtTime(760, now + 0.12);
    const lGain = ctx.createGain();
    lGain.gain.setValueAtTime(0.07, now + 0.01);
    lGain.gain.exponentialRampToValueAtTime(0.001, now + 0.13);
    lift.connect(lGain);
    lGain.connect(masterGain);
    lift.start(now + 0.01);
    lift.stop(now + 0.14);
  }

  // ---------------------------------------------------------------------------
  // 4. LANDING — Punchy Urethane/Concrete Impact Thud
  // ---------------------------------------------------------------------------
  function playLand(impactSpeed = 8) {
    if (!ready()) return;
    const now = ctx.currentTime;
    const intensity = Math.max(0.25, Math.min(1.0, (Math.abs(impactSpeed) || 6) / 18));

    // Low bass impact punch
    const osc = ctx.createOscillator();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(115 + intensity * 45, now);
    osc.frequency.exponentialRampToValueAtTime(34, now + 0.12);
    const oGain = ctx.createGain();
    oGain.gain.setValueAtTime(0.32 * intensity, now);
    oGain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
    osc.connect(oGain);
    oGain.connect(masterGain);
    osc.start(now);
    osc.stop(now + 0.15);

    // Crisp wheel slap
    const src = ctx.createBufferSource();
    src.buffer = noiseBuffer;
    const filt = ctx.createBiquadFilter();
    filt.type = 'lowpass';
    filt.frequency.setValueAtTime(750 + intensity * 1200, now);
    filt.frequency.exponentialRampToValueAtTime(180, now + 0.08);
    const nGain = ctx.createGain();
    nGain.gain.setValueAtTime(0.28 * intensity, now);
    nGain.gain.exponentialRampToValueAtTime(0.001, now + 0.09);
    src.connect(filt);
    filt.connect(nGain);
    nGain.connect(masterGain);
    src.start(now);
    src.stop(now + 0.1);
  }

  // ---------------------------------------------------------------------------
  // 5. TRICK — Rising Energetic Synth Flourish (Scales with Combo!)
  // ---------------------------------------------------------------------------
  function playTrick(comboCount = 1) {
    if (!ready()) return;
    const now = ctx.currentTime;
    const step = Math.min(Math.max((comboCount || 1) - 1, 0), 10);
    // Pentatonic pitch climb
    const semitones = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24][step];
    const baseFreq = 392 * Math.pow(2, semitones / 12); // G4 root climbing up
    const arpRatios = [1.0, 1.25, 1.5, 2.0];

    for (let i = 0; i < arpRatios.length; i++) {
      const t0 = now + i * 0.036;
      const osc = ctx.createOscillator();
      osc.type = i === arpRatios.length - 1 ? 'sine' : 'triangle';
      osc.frequency.setValueAtTime(baseFreq * arpRatios[i], t0);

      const gain = ctx.createGain();
      gain.gain.setValueAtTime(0.001, t0);
      gain.gain.linearRampToValueAtTime(0.14 - i * 0.015, t0 + 0.012);
      gain.gain.exponentialRampToValueAtTime(0.001, t0 + 0.19);

      osc.connect(gain);
      gain.connect(masterGain);
      osc.start(t0);
      osc.stop(t0 + 0.21);
    }
  }

  // ---------------------------------------------------------------------------
  // 6. BOOST — Sonic-Style Light-Speed Dash Whoosh + Chord Shimmer
  // ---------------------------------------------------------------------------
  function playBoost() {
    if (!ready()) return;
    const now = ctx.currentTime;

    // Kinetic air-jet bandpass whoosh
    const src = ctx.createBufferSource();
    src.buffer = noiseBuffer;
    const filt = ctx.createBiquadFilter();
    filt.type = 'bandpass';
    filt.Q.value = 2.2;
    filt.frequency.setValueAtTime(320, now);
    filt.frequency.exponentialRampToValueAtTime(3400, now + 0.14);
    filt.frequency.exponentialRampToValueAtTime(900, now + 0.44);

    const nGain = ctx.createGain();
    nGain.gain.setValueAtTime(0.001, now);
    nGain.gain.linearRampToValueAtTime(0.32, now + 0.05);
    nGain.gain.exponentialRampToValueAtTime(0.001, now + 0.46);
    src.connect(filt);
    filt.connect(nGain);
    nGain.connect(masterGain);
    src.start(now);
    src.stop(now + 0.48);

    // Radiant speed-chord shimmer (E5 + B5 + G#6)
    const freqs = [659.25, 987.77, 1318.5];
    for (let i = 0; i < freqs.length; i++) {
      const osc = ctx.createOscillator();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(freqs[i] * 0.72, now);
      osc.frequency.exponentialRampToValueAtTime(freqs[i], now + 0.09);

      const lp = ctx.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.setValueAtTime(2800, now);
      lp.frequency.exponentialRampToValueAtTime(900, now + 0.36);

      const g = ctx.createGain();
      g.gain.setValueAtTime(0.001, now);
      g.gain.linearRampToValueAtTime(0.075, now + 0.03);
      g.gain.exponentialRampToValueAtTime(0.001, now + 0.38);

      osc.connect(lp);
      lp.connect(g);
      g.connect(masterGain);
      osc.start(now);
      osc.stop(now + 0.4);
    }
  }

  // ---------------------------------------------------------------------------
  // 7. RING PICKUP — Iconic Sparkling Crystalline Chime!
  // ---------------------------------------------------------------------------
  function playRingPickup(pitchStep = 0) {
    if (!ready()) return;
    const now = ctx.currentTime;
    const step = Math.min(Math.max(pitchStep || 0, 0), 12);
    const mult = Math.pow(2, step / 24); // Subtle sparkling climb on rapid ring chains

    // Two-tone crystalline shimmer (B5 -> E6 + glassy overtone)
    const notes = [
      { f: 987.77 * mult, t: 0.0,   dur: 0.22, vol: 0.16 },
      { f: 1318.51 * mult, t: 0.055, dur: 0.36, vol: 0.19 },
      { f: 2637.02 * mult, t: 0.055, dur: 0.26, vol: 0.08 },
    ];

    for (const n of notes) {
      const t0 = now + n.t;
      const osc = ctx.createOscillator();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(n.f, t0);

      const g = ctx.createGain();
      g.gain.setValueAtTime(0.001, t0);
      g.gain.linearRampToValueAtTime(n.vol, t0 + 0.008);
      g.gain.exponentialRampToValueAtTime(0.0008, t0 + n.dur);

      osc.connect(g);
      g.connect(masterGain);
      osc.start(t0);
      osc.stop(t0 + n.dur + 0.02);
    }
  }

  // ---------------------------------------------------------------------------
  // 8. WARP — Deep Nightcrawler *BAMF!* Bass Implosion + Cosmic Shimmer
  // ---------------------------------------------------------------------------
  function playWarp() {
    if (!ready()) return;
    const now = ctx.currentTime;

    // 1. Sub-bass implosion thump ("BAMF!")
    const sub = ctx.createOscillator();
    sub.type = 'sine';
    sub.frequency.setValueAtTime(145, now);
    sub.frequency.exponentialRampToValueAtTime(32, now + 0.24);
    const subG = ctx.createGain();
    subG.gain.setValueAtTime(0.45, now);
    subG.gain.exponentialRampToValueAtTime(0.001, now + 0.28);
    sub.connect(subG);
    subG.connect(masterGain);
    sub.start(now);
    sub.stop(now + 0.30);

    // 2. Dimensional brimstone smoke puff
    const src = ctx.createBufferSource();
    src.buffer = noiseBuffer;
    const bp = ctx.createBiquadFilter();
    bp.type = 'bandpass';
    bp.Q.value = 1.4;
    bp.frequency.setValueAtTime(950, now);
    bp.frequency.exponentialRampToValueAtTime(220, now + 0.32);
    const nG = ctx.createGain();
    nG.gain.setValueAtTime(0.36, now);
    nG.gain.exponentialRampToValueAtTime(0.001, now + 0.36);
    src.connect(bp);
    bp.connect(nG);
    nG.connect(masterGain);
    src.start(now);
    src.stop(now + 0.38);

    // 3. Ethereal violet-gold dimensional shimmer
    const shimmerFreqs = [523.25, 783.99, 1174.66];
    for (let i = 0; i < shimmerFreqs.length; i++) {
      const osc = ctx.createOscillator();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(shimmerFreqs[i] * 1.15, now + 0.02);
      osc.frequency.exponentialRampToValueAtTime(shimmerFreqs[i], now + 0.38);
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.001, now + 0.02);
      g.gain.linearRampToValueAtTime(0.08, now + 0.06);
      g.gain.exponentialRampToValueAtTime(0.001, now + 0.42);
      osc.connect(g);
      g.connect(masterGain);
      osc.start(now + 0.02);
      osc.stop(now + 0.44);
    }
  }

  // ---------------------------------------------------------------------------
  // 9. STOMP — Kinetic Bounce Shockwave Slam
  // ---------------------------------------------------------------------------
  function playStomp() {
    if (!ready()) return;
    const now = ctx.currentTime;

    const osc = ctx.createOscillator();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(190, now);
    osc.frequency.exponentialRampToValueAtTime(28, now + 0.22);
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.5, now);
    g.gain.exponentialRampToValueAtTime(0.001, now + 0.25);
    osc.connect(g);
    g.connect(masterGain);
    osc.start(now);
    osc.stop(now + 0.27);

    // Metallic shockwave punch
    const ring = ctx.createOscillator();
    ring.type = 'square';
    ring.frequency.setValueAtTime(420, now);
    ring.frequency.exponentialRampToValueAtTime(140, now + 0.14);
    const lp = ctx.createBiquadFilter();
    lp.type = 'lowpass';
    lp.frequency.value = 1200;
    const rG = ctx.createGain();
    rG.gain.setValueAtTime(0.14, now);
    rG.gain.exponentialRampToValueAtTime(0.001, now + 0.16);
    ring.connect(lp);
    lp.connect(rG);
    rG.connect(masterGain);
    ring.start(now);
    ring.stop(now + 0.18);

    // Impact crunch burst
    const src = ctx.createBufferSource();
    src.buffer = noiseBuffer;
    const nF = ctx.createBiquadFilter();
    nF.type = 'lowpass';
    nF.frequency.setValueAtTime(1600, now);
    nF.frequency.exponentialRampToValueAtTime(200, now + 0.16);
    const nG = ctx.createGain();
    nG.gain.setValueAtTime(0.32, now);
    nG.gain.exponentialRampToValueAtTime(0.001, now + 0.18);
    src.connect(nF);
    nF.connect(nG);
    nG.connect(masterGain);
    src.start(now);
    src.stop(now + 0.2);
  }

  // ---------------------------------------------------------------------------
  // 10. MUTE CONTROLS & CLEANUP
  // ---------------------------------------------------------------------------
  function setMuted(nextMuted) {
    muted = Boolean(nextMuted);
    if (masterGain && ctx) {
      const now = ctx.currentTime;
      masterGain.gain.setTargetAtTime(muted ? 0 : MASTER_LEVEL, now, 0.02);
    }
    return muted;
  }

  function toggleMute() {
    return setMuted(!muted);
  }

  function isMuted() {
    return muted;
  }

  function dispose() {
    disposed = true;
    if (typeof window !== 'undefined') {
      window.removeEventListener('pointerdown', onFirstGesture);
      window.removeEventListener('keydown', onFirstGesture);
      window.removeEventListener('touchstart', onFirstGesture);
    }
    if (ctx) {
      ctx.close().catch(() => {});
      ctx = null;
    }
  }

  return {
    unlock,
    updateRolling,
    playOllie,
    playLand,
    updateGrind,
    playTrick,
    playBoost,
    playRingPickup,
    playWarp,
    playStomp,
    toggleMute,
    setMuted,
    isMuted,
    dispose,
  };
}
