import { LANDMARKS, CHARACTER_CONFIGS } from '../world/worldData.js';

export class GameHUD {
  constructor(rootEl, callbacks = {}) {
    this.root = rootEl;
    this.callbacks = callbacks;

    this.controlsVisible = false; // starts collapsed so hero vista is crisp & uncluttered; H toggles!
    this.zoneTimer = null;
    this.toastTimer = null;
    this.comboPopTimer = null;
    this.splashDismissed = false;

    this._renderDOM();
  }

  _renderDOM() {
    const shortNames = {
      plaza: 'Plaza',
      manor: 'Manor',
      dome: 'Dome',
      highway: 'Highway',
      overpass: 'Overpass',
    };
    const landmarkButtons = LANDMARKS.map(
      (lm) =>
        `<button class="lm-btn" data-lm="${lm.key}" title="Warp to ${lm.name}"><span>${lm.key}</span>${shortNames[lm.id] || lm.name}</button>`
    ).join('');

    this.root.innerHTML = `
      <div class="hud-chrome">
        <!-- TOP LEFT -->
        <div class="hud-top-left">
          <div class="sk8-panel char-badge" id="hud-char-badge">
            <div class="char-orb" id="hud-char-orb">V</div>
            <div class="char-meta">
              <div class="char-name-row">
                <span class="char-name" id="hud-char-name">VOLT</span>
                <span class="char-swap-hint">[C] SWAP</span>
              </div>
              <span class="char-ability" id="hud-char-ability">HOMING RAIL-SNAP // BOUNCE STOMP</span>
            </div>
          </div>

          <div class="stats-row">
            <div class="sk8-panel score-box">
              <div class="stat-label">SCORE</div>
              <div class="score-value" id="hud-score">0</div>
            </div>
            <div class="sk8-panel collect-box">
              <div class="collect-item">
                <span class="stat-label">RINGS</span>
                <span class="collect-count rings" id="hud-rings">0 / 0</span>
              </div>
              <div class="collect-item">
                <span class="stat-label">SHARDS</span>
                <span class="collect-count shards" id="hud-shards">0 / 0</span>
              </div>
            </div>
          </div>
        </div>

        <!-- TOP CENTER -->
        <div class="hud-top-center">
          <div class="sk8-panel zone-toast" id="hud-zone-toast">
            <div class="zone-title" id="hud-zone-title">INCURSION SEAM</div>
            <div class="zone-sub" id="hud-zone-sub">COLLIDING REALITIES</div>
          </div>

          <div class="sk8-panel combo-banner" id="hud-combo-banner">
            <div class="combo-math" id="hud-combo-math">0 <span class="mult">×1</span></div>
            <div class="combo-trick" id="hud-combo-trick">KICKFLIP</div>
          </div>

          <div class="sk8-panel action-toast" id="hud-action-toast">RIFT WARP</div>
        </div>

        <!-- TOP RIGHT: Compact Utilities Only (zero overlap with Top-Center!) -->
        <div class="hud-top-right">
          <div class="util-row">
            <button class="sk8-panel util-btn" id="hud-btn-controls">[H] CONTROLS</button>
            <button class="sk8-panel util-btn" id="hud-btn-mute">[M] SFX: ON</button>
          </div>
        </div>

        <!-- BOTTOM CENTER: Sleek Landmark Warp Bar -->
        <div class="hud-bottom-center">
          <div class="sk8-panel landmark-bar" id="hud-landmarks">
            ${landmarkButtons}
          </div>
        </div>

        <!-- BOTTOM LEFT -->
        <div class="hud-bottom-left collapsed" id="hud-controls">
          <div class="sk8-panel controls-card">
            <div class="controls-header">SKATE &amp; KINETIC CONTROLS</div>
            <div class="ctrl-grid">
              <span class="ctrl-key">W A S D</span><span class="ctrl-desc">Carve, Pump &amp; Steer</span>
              <span class="ctrl-key">SPACE</span><span class="ctrl-desc">Ollie / Mid-Air Homing Snap or Glide</span>
              <span class="ctrl-key">SHIFT</span><span class="ctrl-desc">Light-Speed Dash Boost</span>
              <span class="ctrl-key">J / K</span><span class="ctrl-desc">Flip Tricks &amp; Grab Tricks</span>
              <span class="ctrl-key">E</span><span class="ctrl-desc">Rail Grind (Auto-Snap Airborne)</span>
              <span class="ctrl-key">Q / CTRL</span><span class="ctrl-desc">Mid-Air Bounce Stomp Slam</span>
              <span class="ctrl-key">C / TAB</span><span class="ctrl-desc">Swap VOLT &lt;-&gt; AERO</span>
              <span class="ctrl-key">1 - 5 / R</span><span class="ctrl-desc">Landmark Warp / Reset Spawn</span>
              <span class="ctrl-key">P / H / M</span><span class="ctrl-desc">Photo Orbit / Controls / Mute</span>
            </div>
          </div>
        </div>

        <!-- BOTTOM RIGHT -->
        <div class="hud-bottom-right">
          <div class="homing-pill" id="hud-homing-pill">SPACE // HOMING RAIL-SNAP</div>
          <div class="sk8-panel speed-cluster" id="hud-speed-cluster">
            <div class="speed-top">
              <div>
                <span class="speed-num" id="hud-speed">0</span>
                <span class="speed-unit">KM/H</span>
              </div>
              <span class="state-tag" id="hud-state-tag">CRUISING</span>
            </div>
            <div class="boost-label-row">
              <span>LIGHT-SPEED BOOST</span>
              <span id="hud-boost-pct">100%</span>
            </div>
            <div class="boost-track">
              <div class="boost-fill" id="hud-boost-fill"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- LOADING / TITLE SPLASH OVERLAY -->
      <div class="splash-overlay" id="hud-splash">
        <div class="splash-card">
          <div class="splash-kicker">COLLIDING REALITIES SKATE ARENA</div>
          <div class="splash-title">SK8R: INCURSION POINT</div>
          <div class="splash-sub">Gothic X-Manor meets Solar Utopia across the Blazing Incursion Seam</div>
          <div class="splash-progress-wrap">
            <div class="splash-progress-track">
              <div class="splash-progress-fill" id="splash-fill"></div>
            </div>
            <div class="splash-status" id="splash-status">INITIALIZING REALITIES...</div>
          </div>
          <button class="splash-cta" id="splash-cta">DROP IN</button>
        </div>
      </div>
    `;

    // Cache DOM refs
    this.el = {
      charBadge: this.root.querySelector('#hud-char-badge'),
      charOrb: this.root.querySelector('#hud-char-orb'),
      charName: this.root.querySelector('#hud-char-name'),
      charAbility: this.root.querySelector('#hud-char-ability'),
      score: this.root.querySelector('#hud-score'),
      rings: this.root.querySelector('#hud-rings'),
      shards: this.root.querySelector('#hud-shards'),
      zoneToast: this.root.querySelector('#hud-zone-toast'),
      zoneTitle: this.root.querySelector('#hud-zone-title'),
      zoneSub: this.root.querySelector('#hud-zone-sub'),
      comboBanner: this.root.querySelector('#hud-combo-banner'),
      comboMath: this.root.querySelector('#hud-combo-math'),
      comboTrick: this.root.querySelector('#hud-combo-trick'),
      actionToast: this.root.querySelector('#hud-action-toast'),
      controls: this.root.querySelector('#hud-controls'),
      btnControls: this.root.querySelector('#hud-btn-controls'),
      btnMute: this.root.querySelector('#hud-btn-mute'),
      homingPill: this.root.querySelector('#hud-homing-pill'),
      speedCluster: this.root.querySelector('#hud-speed-cluster'),
      speed: this.root.querySelector('#hud-speed'),
      stateTag: this.root.querySelector('#hud-state-tag'),
      boostPct: this.root.querySelector('#hud-boost-pct'),
      boostFill: this.root.querySelector('#hud-boost-fill'),
      splash: this.root.querySelector('#hud-splash'),
      splashFill: this.root.querySelector('#splash-fill'),
      splashStatus: this.root.querySelector('#splash-status'),
      splashCta: this.root.querySelector('#splash-cta'),
    };

    // Interactive HUD buttons
    this.root.querySelectorAll('.lm-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const key = btn.getAttribute('data-lm');
        this.callbacks.onLandmarkClick?.(key);
      });
    });

    this.el.btnControls.addEventListener('click', () => this.toggleControls());
    this.el.btnMute.addEventListener('click', () => this.callbacks.onMuteClick?.());
    this.el.splashCta.addEventListener('click', () => this.dismissSplash());

    this.setCharacter(CHARACTER_CONFIGS.volt);
  }

  setLoadingProgress(ratio, label) {
    const pct = Math.max(4, Math.min(100, Math.round(ratio * 100)));
    this.el.splashFill.style.width = `${pct}%`;
    this.el.splashStatus.textContent = label ? `STREAMING ${label} (${pct}%)` : `LOADING ${pct}%`;
  }

  markLoaded() {
    this.el.splashFill.style.width = '100%';
    this.el.splashStatus.textContent = 'INCURSION POINT READY';
    this.el.splashCta.classList.add('ready');

    // Auto-fade seamlessly into the live 3D world after a brief cinematic beat
    setTimeout(() => {
      this.dismissSplash();
    }, 550);
  }

  dismissSplash() {
    if (this.splashDismissed) return;
    this.splashDismissed = true;
    this.el.splash.classList.add('dismissed');
    this.showZoneToast('INCURSION SEAM', 'COLLIDING REALITIES', '#ffcf54');
  }

  setVisible(visible) {
    this.root.classList.toggle('hud-hidden', !visible);
  }

  toggleControls() {
    this.controlsVisible = !this.controlsVisible;
    this.el.controls.classList.toggle('collapsed', !this.controlsVisible);
  }

  setMuted(muted) {
    this.el.btnMute.textContent = muted ? '[M] SFX: OFF' : '[M] SFX: ON';
  }

  setCharacter(cfg) {
    const isAero = cfg.id === 'aero';
    this.el.charBadge.classList.toggle('aero', isAero);
    this.el.charOrb.textContent = isAero ? 'A' : 'V';
    this.el.charName.textContent = cfg.displayName;
    this.el.charAbility.textContent = `${cfg.airAbilityName} // ${cfg.specialAbilityName}`;
  }

  showZoneToast(title, subtitle = '', accent = '#ffcf54') {
    this.el.zoneTitle.textContent = title;
    this.el.zoneSub.textContent = subtitle;
    this.el.zoneToast.style.borderBottomColor = accent;
    this.el.zoneToast.classList.add('visible');

    clearTimeout(this.zoneTimer);
    this.zoneTimer = setTimeout(() => {
      this.el.zoneToast.classList.remove('visible');
    }, 2800);
  }

  showToast(text, accent = '#38f2ff') {
    this.el.actionToast.textContent = text;
    this.el.actionToast.style.color = accent;
    this.el.actionToast.classList.add('visible');

    clearTimeout(this.toastTimer);
    this.toastTimer = setTimeout(() => {
      this.el.actionToast.classList.remove('visible');
    }, 1800);
  }

  showTrickCallout(name, _pts, _mult) {
    this.el.comboTrick.textContent = name;
    this.el.comboBanner.classList.add('active', 'pop');
    clearTimeout(this.comboPopTimer);
    this.comboPopTimer = setTimeout(() => {
      this.el.comboBanner.classList.remove('pop');
    }, 160);
  }

  showComboBanked(banked, mult) {
    this.showToast(`COMBO LANDED! +${banked.toLocaleString()} (×${mult})`, '#ffcf54');
  }

  update(playerState, collectibles) {
    // Speed in arcade km/h feel (m/s * 3.6)
    const kmh = Math.round(playerState.speed * 3.6);
    this.el.speed.textContent = String(kmh);
    this.el.speedCluster.classList.toggle('boosting', playerState.boosting);

    let stateLabel = 'CRUISING';
    if (playerState.grinding) stateLabel = 'RAIL GRIND';
    else if (playerState.gliding) stateLabel = 'TWIN-TAIL GLIDE';
    else if (playerState.boosting) stateLabel = 'LIGHT-SPEED DASH';
    else if (!playerState.grounded) stateLabel = 'AIRBORNE';
    this.el.stateTag.textContent = stateLabel;

    const boostPct = Math.round(playerState.boostEnergy);
    this.el.boostPct.textContent = `${boostPct}%`;
    this.el.boostFill.style.width = `${boostPct}%`;

    this.el.homingPill.classList.toggle('active', playerState.hasHomingTarget);

    this.el.score.textContent = playerState.score.toLocaleString();
    this.el.rings.textContent = `${collectibles.ringsCollected} / ${collectibles.totalRings}`;
    this.el.shards.textContent = `${collectibles.shardsCollected} / ${collectibles.totalShards}`;

    if (playerState.combo > 0 && playerState.comboPoints > 0) {
      this.el.comboBanner.classList.add('active');
      this.el.comboMath.innerHTML = `${Math.round(playerState.comboPoints).toLocaleString()} <span class="mult">×${playerState.combo}</span>`;
    } else {
      this.el.comboBanner.classList.remove('active');
    }
  }
}
