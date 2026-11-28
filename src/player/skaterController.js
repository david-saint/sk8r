import * as THREE from 'three';
import { CHARACTER_CONFIGS, LANDMARKS, SPAWN_POINT, getZoneInfo } from '../world/worldData.js';
import { SkatePhysics } from '../physics/skatePhysics.js';
import { SkaterAnimator } from './skaterAnimator.js';

const _camDesiredPos = new THREE.Vector3();
const _camDesiredTarget = new THREE.Vector3();
const _fwd = new THREE.Vector3();

export class SkaterController {
  constructor(scene, camera, colliderWorld, railSystem, fxSystem, soundEngine, hud) {
    this.scene = scene;
    this.camera = camera;
    this.colliderWorld = colliderWorld;
    this.railSystem = railSystem;
    this.fx = fxSystem;
    this.sound = soundEngine;
    this.hud = hud;

    this.physics = new SkatePhysics(colliderWorld, railSystem);
    this.animator = new SkaterAnimator();

    // Scene hierarchy for skater + skateboard
    this.root = new THREE.Group();
    this.root.name = 'PlayerSkaterRoot';
    this.scene.add(this.root);

    this.boardMount = new THREE.Group();
    this.boardMount.name = 'BoardMount';
    this.skaterMount = new THREE.Group();
    this.skaterMount.name = 'SkaterMount';
    this.root.add(this.boardMount, this.skaterMount);

    this.characters = null;
    this.activeCharacterId = 'volt';

    // 3D Cyan Homing Rail-Snap Reticle (Sonic Homing Attack visual!)
    this.homingReticle = this._createHomingReticle();
    this.scene.add(this.homingReticle);

    // Camera state (hero low-angle framing showing Volt, Citadel crown, Sky Fissure & dual portals!)
    this.camPos = new THREE.Vector3(SPAWN_POINT.position[0], SPAWN_POINT.position[1] + 2.5, SPAWN_POINT.position[2] + 6.6);
    this.camTarget = new THREE.Vector3(SPAWN_POINT.position[0], SPAWN_POINT.position[1] + 2.35, SPAWN_POINT.position[2] - 6);
    this.camShake = 0;
    this.photoMode = false;
    this.photoAngle = 0;
    this.photoRadius = 7.5;
    this.photoHeight = 2.8;
    this.manualCameraOverride = null; // { pos: Vector3, target: Vector3 } for debug API

    // Mouse drag orbit offset
    this.orbitYawOffset = 0;
    this.orbitPitchOffset = 0;
    this.isDragging = false;
    this.lastMouseX = 0;
    this.lastMouseY = 0;

    // Input state
    this.keys = new Set();
    this.justPressed = new Set();

    // Zone tracking
    this.currentZoneInfo = getZoneInfo(this.physics.position);

    this._bindPhysicsEvents();
    this._bindInputListeners();
  }

  _createHomingReticle() {
    const grp = new THREE.Group();
    grp.visible = false;

    const ringGeo = new THREE.RingGeometry(0.42, 0.56, 4);
    const ringMat = new THREE.MeshBasicMaterial({
      color: new THREE.Color(0x38f2ff).multiplyScalar(1.6),
      side: THREE.DoubleSide,
      transparent: true,
      opacity: 0.92,
      depthTest: false,
    });
    const outer = new THREE.Mesh(ringGeo, ringMat);

    const innerGeo = new THREE.RingGeometry(0.18, 0.26, 16);
    const inner = new THREE.Mesh(innerGeo, ringMat);
    grp.add(outer, inner);
    grp.renderOrder = 999;
    return grp;
  }

  _bindPhysicsEvents() {
    this.physics.events.onOllie = (pos) => {
      this.sound?.playOllie?.();
      this.fx?.emitSparks?.(pos, new THREE.Vector3(0, 2, 0), CHARACTER_CONFIGS[this.activeCharacterId].accentHex, 8);
    };

    this.physics.events.onLand = (pos, impact, wasStomp) => {
      this.sound?.playLand?.(impact);
      if (impact > 11 || wasStomp) {
        this.camShake = Math.max(this.camShake, wasStomp ? 0.45 : Math.min(0.28, impact * 0.014));
        this.fx?.emitSparks?.(
          pos,
          new THREE.Vector3(0, 3, 0),
          CHARACTER_CONFIGS[this.activeCharacterId].accentHex,
          wasStomp ? 26 : 12
        );
      }
    };

    this.physics.events.onGrindStart = (rail, pos, bonusSnap) => {
      this.fx?.emitSparks?.(pos, this.physics.velocity, rail.sparkHex, bonusSnap ? 24 : 14);
      if (bonusSnap) {
        this.fx?.emitBamfBurst?.(pos, 0x38f2ff);
        this.camShake = Math.max(this.camShake, 0.22);
      }
    };

    this.physics.events.onGrindSpark = (pos, vel, sparkHex) => {
      this.fx?.emitSparks?.(pos, vel, sparkHex, 4);
    };

    this.physics.events.onTrick = (name, pts, mult) => {
      this.sound?.playTrick?.(mult);
      this.hud?.showTrickCallout?.(name, pts, mult);
    };

    this.physics.events.onBoostStart = () => {
      this.sound?.playBoost?.();
      this.camShake = Math.max(this.camShake, 0.16);
    };

    this.physics.events.onStompImpact = (pos) => {
      this.sound?.playStomp?.();
      this.fx?.emitBamfBurst?.(pos, CHARACTER_CONFIGS[this.activeCharacterId].bamfHex);
      this.hud?.showToast?.(
        this.activeCharacterId === 'volt' ? 'BOUNCE STOMP BOOST!' : 'JET ANKLET SLAM!',
        CHARACTER_CONFIGS[this.activeCharacterId].accentCss
      );
    };

    this.physics.events.onHomingSnap = (fromPos) => {
      this.sound?.playBoost?.();
      this.fx?.emitBamfBurst?.(fromPos, 0x38f2ff);
    };

    this.physics.events.onComboBanked = (banked, mult) => {
      this.hud?.showComboBanked?.(banked, mult);
    };
  }

  _bindInputListeners() {
    window.addEventListener('keydown', (e) => {
      const code = e.code;
      if (['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Tab'].includes(code)) {
        e.preventDefault();
      }

      if (!this.keys.has(code)) {
        this.justPressed.add(code);
        this._handleOneShotKey(code);
      }
      this.keys.add(code);
      this.sound?.unlock?.();
    });

    window.addEventListener('keyup', (e) => {
      this.keys.delete(e.code);
    });

    window.addEventListener('blur', () => {
      this.keys.clear();
      this.justPressed.clear();
      this.isDragging = false;
    });

    window.addEventListener('pointerdown', (e) => {
      this.sound?.unlock?.();
      if (e.target && e.target.id === 'game-canvas') {
        this.isDragging = true;
        this.lastMouseX = e.clientX;
        this.lastMouseY = e.clientY;
      }
    });

    window.addEventListener('pointermove', (e) => {
      if (!this.isDragging) return;
      const dx = e.clientX - this.lastMouseX;
      const dy = e.clientY - this.lastMouseY;
      this.lastMouseX = e.clientX;
      this.lastMouseY = e.clientY;
      if (this.photoMode) {
        this.photoAngle -= dx * 0.008;
        this.photoHeight = THREE.MathUtils.clamp(this.photoHeight + dy * 0.02, 0.8, 18);
      } else {
        this.orbitYawOffset -= dx * 0.006;
        this.orbitPitchOffset = THREE.MathUtils.clamp(this.orbitPitchOffset + dy * 0.004, -0.35, 0.55);
      }
    });

    window.addEventListener('pointerup', () => {
      this.isDragging = false;
    });

    window.addEventListener('wheel', (e) => {
      if (this.photoMode) {
        this.photoRadius = THREE.MathUtils.clamp(this.photoRadius + e.deltaY * 0.01, 2.5, 45);
      }
    });
  }

  _handleOneShotKey(code) {
    // Character swap (C / Tab)
    if (code === 'KeyC' || code === 'Tab') {
      this.setCharacter(this.activeCharacterId === 'volt' ? 'aero' : 'volt', true);
      return;
    }

    // Landmark teleports 1-5
    if (code.startsWith('Digit')) {
      const digit = code.slice(5);
      const lm = LANDMARKS.find((l) => l.key === digit);
      if (lm) {
        this.manualCameraOverride = null;
        this.teleport(lm.position[0], lm.position[1], lm.position[2], lm.yaw);
        this.fx?.emitBamfBurst?.(this.physics.position, 0xb44cff);
        this.sound?.playWarp?.();
        this.hud?.showZoneToast?.(lm.zoneTitle, `TELEPORT // ${lm.name.toUpperCase()}`, '#38f2ff');
      }
      return;
    }

    // Reset spawn (R)
    if (code === 'KeyR') {
      this.manualCameraOverride = null;
      this.photoMode = false;
      this.teleport(...SPAWN_POINT.position, SPAWN_POINT.yaw);
      this.fx?.emitBamfBurst?.(this.physics.position, 0x38f2ff);
      this.sound?.playWarp?.();
      this.hud?.showToast?.('SPAWN RESET', '#38f2ff');
      return;
    }

    // Photo / Free Orbit mode (P)
    if (code === 'KeyP') {
      this.photoMode = !this.photoMode;
      this.manualCameraOverride = null;
      this.photoAngle = this.physics.yaw + Math.PI;
      this.hud?.showToast?.(
        this.photoMode ? 'PHOTO ORBIT MODE (DRAG / SCROLL)' : 'FOLLOW CAM ACTIVE',
        '#ffcf54'
      );
      return;
    }

    // Controls legend toggle (H)
    if (code === 'KeyH') {
      this.hud?.toggleControls?.();
      return;
    }

    // Audio mute toggle (M)
    if (code === 'KeyM') {
      const muted = this.sound?.toggleMute?.();
      this.hud?.setMuted?.(!!muted);
      this.hud?.showToast?.(muted ? 'AUDIO MUTED' : 'AUDIO ACTIVE', '#ffcf54');
    }
  }

  attachCharacters(characterAssets) {
    this.characters = characterAssets;
    this.setCharacter('volt', false);
  }

  setCharacter(characterId, withFx = true) {
    if (!CHARACTER_CONFIGS[characterId]) return;
    this.activeCharacterId = characterId;
    this.physics.setCharacter(characterId);

    if (this.characters && this.characters[characterId]) {
      this.skaterMount.clear();
      this.boardMount.clear();

      const { skater, board } = this.characters[characterId];
      this.skaterMount.add(skater);
      this.boardMount.add(board);

      this.animator.bind(characterId, skater, board, this.skaterMount, this.boardMount);
    }

    const cfg = CHARACTER_CONFIGS[characterId];
    this.hud?.setCharacter?.(cfg);

    if (withFx) {
      this.fx?.emitBamfBurst?.(this.physics.position, cfg.bamfHex);
      this.sound?.playWarp?.();
      this.hud?.showToast?.(`SWAPPED TO ${cfg.displayName} // ${cfg.airAbilityName}`, cfg.accentCss);
    }
  }

  teleport(x, y, z, yaw = 0, exitSpeed = 0) {
    this.physics.teleport(x, y, z, yaw, exitSpeed);
    this.root.position.copy(this.physics.position);
    this.root.quaternion.copy(this.physics.quaternion);
    this.orbitYawOffset = 0;
    this.orbitPitchOffset = 0;

    // Immediately snap camera behind skater so there's zero dizzy swoop across the whole map
    const fwd = this.physics.getForwardVector(_fwd);
    this.camPos.copy(this.physics.position).addScaledVector(fwd, -6.6);
    this.camPos.y += 2.5;
    this.camTarget.copy(this.physics.position).addScaledVector(fwd, 5.5);
    this.camTarget.y += 2.35;
  }

  setCameraOverride(pos, target) {
    if (!pos || !target) {
      this.manualCameraOverride = null;
      return;
    }
    this.manualCameraOverride = {
      pos: new THREE.Vector3(pos[0], pos[1], pos[2]),
      target: new THREE.Vector3(target[0], target[1], target[2]),
    };
    this.camera.fov = 64;
    this.camera.updateProjectionMatrix();
    this.camera.position.copy(this.manualCameraOverride.pos);
    this.camera.lookAt(this.manualCameraOverride.target);
    this.camera.updateMatrixWorld(true);
  }

  _collectInput() {
    const input = {
      forward: this.keys.has('KeyW') || this.keys.has('ArrowUp'),
      backward: this.keys.has('KeyS') || this.keys.has('ArrowDown'),
      left: this.keys.has('KeyA') || this.keys.has('ArrowLeft'),
      right: this.keys.has('KeyD') || this.keys.has('ArrowRight'),
      jumpHeld: this.keys.has('Space'),
      jumpPressed: this.justPressed.has('Space'),
      boost: this.keys.has('ShiftLeft') || this.keys.has('ShiftRight'),
      flipPressed: this.justPressed.has('KeyJ') || this.justPressed.has('KeyZ'),
      grabPressed: this.justPressed.has('KeyK') || this.justPressed.has('KeyX'),
      grindPressed: this.justPressed.has('KeyE'),
      stompPressed:
        this.justPressed.has('KeyQ') ||
        this.justPressed.has('ControlLeft') ||
        this.justPressed.has('ControlRight'),
    };
    this.justPressed.clear();
    return input;
  }

  update(dt, elapsed, physicsEnabled = true) {
    const input = this._collectInput();

    if (physicsEnabled && !this.photoMode) {
      this.physics.step(dt, input);
    }

    // Sync scene transform
    this.root.position.copy(this.physics.position);
    this.root.quaternion.copy(this.physics.quaternion);

    // Update procedural animation
    this.animator.update(dt, elapsed, this.physics);

    // Update 3D Homing Reticle for Volt
    if (this.physics.homingTarget) {
      this.homingReticle.visible = true;
      this.homingReticle.position.copy(this.physics.homingTarget.point);
      this.homingReticle.position.y += 0.2;
      this.homingReticle.lookAt(this.camera.position);
      this.homingReticle.children[0].rotation.z = elapsed * 4.5;
      const pulse = 1.0 + Math.sin(elapsed * 14) * 0.14;
      this.homingReticle.scale.setScalar(pulse);
    } else {
      this.homingReticle.visible = false;
    }

    // Update audio loops
    this.sound?.updateRolling?.(this.physics.speed, this.physics.grounded);
    this.sound?.updateGrind?.(this.physics.grinding, this.physics.speed);

    // Update boost trail FX
    const cfg = CHARACTER_CONFIGS[this.activeCharacterId];
    this.fx?.updateBoostTrail?.(
      this.physics.position,
      this.physics.quaternion,
      this.physics.boosting || this.physics.gliding,
      cfg.trailHex
    );

    // Zone transition detection
    const nextZone = getZoneInfo(this.physics.position);
    if (nextZone.title !== this.currentZoneInfo.title) {
      this.currentZoneInfo = nextZone;
      this.hud?.showZoneToast?.(nextZone.title, nextZone.subtitle, nextZone.accent);
    }

    // Update camera
    this._updateCamera(dt, elapsed);

    return this.getPlayerState();
  }

  _updateCamera(dt, elapsed) {
    if (this.manualCameraOverride) {
      this.camera.position.copy(this.manualCameraOverride.pos);
      this.camera.lookAt(this.manualCameraOverride.target);
      return;
    }

    if (this.photoMode) {
      if (!this.isDragging) {
        this.photoAngle += dt * 0.28;
      }
      const cx = this.physics.position.x + Math.sin(this.photoAngle) * this.photoRadius;
      const cz = this.physics.position.z + Math.cos(this.photoAngle) * this.photoRadius;
      const cy = this.physics.position.y + this.photoHeight;
      this.camera.position.lerp(new THREE.Vector3(cx, cy, cz), 1 - Math.exp(-8 * dt));
      this.camera.lookAt(
        this.physics.position.x,
        this.physics.position.y + 1.1,
        this.physics.position.z
      );
      return;
    }

    // Gently re-center manual orbit offset while skating forward
    if (!this.isDragging && this.physics.speed > 4) {
      this.orbitYawOffset *= Math.exp(-2.8 * dt);
      this.orbitPitchOffset *= Math.exp(-2.8 * dt);
    }

    const camYaw = this.physics.yaw + this.orbitYawOffset;
    const behindX = Math.sin(camYaw);
    const behindZ = Math.cos(camYaw);

    const speedRatio = THREE.MathUtils.clamp(this.physics.speed / 35, 0, 1);
    const followDist = THREE.MathUtils.lerp(6.4, 7.5, speedRatio) + (this.physics.boosting ? 0.65 : 0);
    const followHeight = THREE.MathUtils.lerp(2.45, 3.05, speedRatio) + this.orbitPitchOffset * 4.5;

    _camDesiredPos.set(
      this.physics.position.x + behindX * followDist,
      this.physics.position.y + followHeight,
      this.physics.position.z + behindZ * followDist
    );

    // Prevent camera from sinking below ground deck
    const camGround = this.colliderWorld.raycast(
      new THREE.Vector3(_camDesiredPos.x, _camDesiredPos.y + 3.0, _camDesiredPos.z),
      new THREE.Vector3(0, -1, 0),
      4.2,
      0.05
    );
    if (camGround && _camDesiredPos.y < camGround.point.y + 0.95) {
      _camDesiredPos.y = camGround.point.y + 0.95;
    }

    _camDesiredTarget.set(
      this.physics.position.x - behindX * 5.4,
      this.physics.position.y + 2.35,
      this.physics.position.z - behindZ * 5.4
    );

    const posLerp = 1 - Math.exp(-9.5 * dt);
    const targetLerp = 1 - Math.exp(-13.0 * dt);
    this.camPos.lerp(_camDesiredPos, posLerp);
    this.camTarget.lerp(_camDesiredTarget, targetLerp);

    // Screen shake decay
    let shakeX = 0;
    let shakeY = 0;
    if (this.camShake > 0.005) {
      shakeX = (Math.sin(elapsed * 57) * 0.6 + Math.cos(elapsed * 89) * 0.4) * this.camShake;
      shakeY = (Math.cos(elapsed * 63) * 0.6 + Math.sin(elapsed * 97) * 0.4) * this.camShake;
      this.camShake *= Math.exp(-11 * dt);
    } else {
      this.camShake = 0;
    }

    this.camera.position.set(this.camPos.x + shakeX, this.camPos.y + shakeY, this.camPos.z);
    this.camera.lookAt(this.camTarget);

    // Dynamic FOV punch during boost & high speed
    const targetFov = 64 + speedRatio * 7 + (this.physics.boosting ? 9 : 0);
    if (Math.abs(this.camera.fov - targetFov) > 0.05) {
      this.camera.fov = THREE.MathUtils.lerp(this.camera.fov, targetFov, 1 - Math.exp(-7 * dt));
      this.camera.updateProjectionMatrix();
    }
  }

  getPlayerState() {
    return {
      position: this.physics.position,
      velocity: this.physics.velocity,
      quaternion: this.physics.quaternion,
      speed: this.physics.speed,
      boosting: this.physics.boosting,
      grinding: this.physics.grinding,
      grounded: this.physics.grounded,
      gliding: this.physics.gliding,
      zone: this.currentZoneInfo.zone,
      zoneTitle: this.currentZoneInfo.title,
      character: this.activeCharacterId,
      combo: this.physics.comboMultiplier,
      score: this.physics.score,
      comboPoints: this.physics.comboPoints,
      boostEnergy: this.physics.boostEnergy,
      hasHomingTarget: !!this.physics.homingTarget,
      yaw: this.physics.yaw,
    };
  }
}
