import * as THREE from 'three';
import { CHARACTER_CONFIGS, SPAWN_POINT } from '../world/worldData.js';

const WORLD_UP = new THREE.Vector3(0, 1, 0);
const _tmpForward = new THREE.Vector3();
const _tmpRight = new THREE.Vector3();
const _tmpVec = new THREE.Vector3();
const _tmpQuat = new THREE.Quaternion();
const _tmpMat = new THREE.Matrix4();

const FLIP_TRICKS = {
  volt: [
    { name: 'KICKFLIP', style: 'kickflip', pts: 250 },
    { name: '360 SHUVIT', style: 'shuvit', pts: 300 },
    { name: 'SPIN KICK', style: 'spinkick', pts: 400 },
    { name: 'HEELFLIP', style: 'heelflip', pts: 250 },
    { name: 'RIFT VARIAL', style: 'varial', pts: 350 },
  ],
  aero: [
    { name: 'KICKFLIP', style: 'kickflip', pts: 250 },
    { name: 'TAIL WHIP FLIP', style: 'spinkick', pts: 400 },
    { name: '360 SHUVIT', style: 'shuvit', pts: 300 },
    { name: 'HEELFLIP', style: 'heelflip', pts: 250 },
    { name: 'JET VARIAL', style: 'varial', pts: 350 },
  ],
};

const GRAB_TRICKS = {
  volt: [
    { name: 'METHOD GRAB', style: 'grab', pts: 300 },
    { name: 'INDY GRAB', style: 'grab', pts: 280 },
    { name: 'RIFT 360', style: 'spin360', pts: 420 },
    { name: 'BOOM GRAB', style: 'grab', pts: 350 },
  ],
  aero: [
    { name: 'TAILSPIN 360', style: 'spin360', pts: 420 },
    { name: 'SOLAR METHOD', style: 'grab', pts: 320 },
    { name: 'JET INDY', style: 'grab', pts: 300 },
    { name: 'SKY GRAB', style: 'grab', pts: 340 },
  ],
};

export class SkatePhysics {
  constructor(colliderWorld, railSystem) {
    this.colliderWorld = colliderWorld;
    this.railSystem = railSystem;

    this.characterId = 'volt';
    this.config = CHARACTER_CONFIGS.volt;

    // Core kinematics
    this.position = new THREE.Vector3(...SPAWN_POINT.position);
    this.velocity = new THREE.Vector3();
    this.yaw = SPAWN_POINT.yaw;
    this.surfaceNormal = new THREE.Vector3(0, 1, 0);
    this.quaternion = new THREE.Quaternion();
    this.speed = 0;

    // State machine
    this.mode = 'airborne'; // 'grounded' | 'airborne' | 'grinding' | 'homing'
    this.grounded = false;
    this.grinding = false;
    this.boosting = false;
    this.gliding = false;
    this.stomping = false;
    this.crouching = false;

    // Timers & abilities
    this.coyoteTimer = 0;
    this.ollieGraceTimer = 0;
    this.airTime = 0;
    this.doubleJumpUsed = false;
    this.glideRemaining = this.config.glideDuration || 2.5;
    this.boostEnergy = 100;
    this.landCompression = 0;
    this.pushPhase = 0;
    this.steerSmoothed = 0;

    // Grind state
    this.activeRail = null;
    this.railU = 0;
    this.railDir = 1; // +1 or -1 along spline
    this.railSpeed = 0;
    this.railBalance = 0;
    this.lastRailId = null;
    this.railCooldown = 0;
    this.grindPointsTimer = 0;
    this.grindSparkTimer = 0;

    // Homing state (Volt)
    this.homingTarget = null;
    this.homingStartPos = new THREE.Vector3();
    this.homingProgress = 0;
    this.homingLockedRail = null;

    // Active trick animation state
    this.activeTrick = null; // { name, style, elapsed, duration }
    this.trickCooldown = 0;
    this.flipIndex = 0;
    this.grabIndex = 0;

    // Score & Combo state
    this.score = 0;
    this.comboPoints = 0;
    this.comboMultiplier = 0;
    this.comboTimer = 0;
    this.lastTrickCallout = '';
    this.comboHistory = [];

    // Event callbacks (set by controller/main)
    this.events = {
      onOllie: null,
      onLand: null,
      onGrindStart: null,
      onGrindSpark: null,
      onTrick: null,
      onBoostStart: null,
      onStompImpact: null,
      onComboBanked: null,
      onHomingSnap: null,
    };

    this._syncQuaternion();
  }

  setCharacter(characterId) {
    if (!CHARACTER_CONFIGS[characterId]) return;
    this.characterId = characterId;
    this.config = CHARACTER_CONFIGS[characterId];
    this.glideRemaining = this.config.glideDuration || 2.5;
    if (characterId === 'volt') {
      this.gliding = false;
    }
  }

  teleport(x, y, z, yaw = 0, exitSpeed = 0) {
    this.position.set(x, y, z);
    this.yaw = yaw;
    this.surfaceNormal.set(0, 1, 0);
    this.mode = 'airborne';
    this.grounded = false;
    this.grinding = false;
    this.gliding = false;
    this.stomping = false;
    this.activeRail = null;
    this.homingLockedRail = null;
    this.activeTrick = null;
    this.ollieGraceTimer = 0;
    this.railCooldown = 0.25;

    if (exitSpeed > 0) {
      const fwd = this.getForwardVector(_tmpForward);
      this.velocity.copy(fwd).multiplyScalar(exitSpeed);
      this.velocity.y = 2.0;
    } else {
      this.velocity.set(0, 0, 0);
    }

    // Snap down cleanly if close to a ground surface right underneath
    const snap = this.colliderWorld.raycast(
      new THREE.Vector3(x, y + 1.2, z),
      new THREE.Vector3(0, -1, 0),
      2.6,
      0.01
    );
    if (snap && snap.normal.y > 0.5 && exitSpeed <= 0) {
      this.position.copy(snap.point);
      this.position.y += 0.02;
      this.surfaceNormal.copy(snap.normal);
      this.grounded = true;
      this.mode = 'grounded';
    }

    this.speed = this.velocity.length();
    this._syncQuaternion();
  }

  launchVelocity(vx, vy, vz) {
    this.mode = 'airborne';
    this.grounded = false;
    this.grinding = false;
    this.activeRail = null;
    this.gliding = false;
    this.stomping = false;
    this.doubleJumpUsed = false;
    this.ollieGraceTimer = 0.22;
    this.velocity.set(vx, vy, vz);
    this.speed = this.velocity.length();
  }

  getForwardVector(target = new THREE.Vector3()) {
    return target.set(-Math.sin(this.yaw), 0, -Math.cos(this.yaw)).normalize();
  }

  getRightVector(target = new THREE.Vector3()) {
    return target.set(Math.cos(this.yaw), 0, -Math.sin(this.yaw)).normalize();
  }

  addComboTrick(name, points, style = null) {
    this.comboPoints += points;
    this.comboMultiplier = Math.min(25, this.comboMultiplier + 1);
    this.comboTimer = 2.6;
    this.lastTrickCallout = name;
    this.comboHistory.push(name);
    if (this.comboHistory.length > 5) this.comboHistory.shift();
    this.boostEnergy = Math.min(100, this.boostEnergy + 10);

    if (this.events.onTrick) {
      this.events.onTrick(name, points, this.comboMultiplier, style);
    }
  }

  bankCombo() {
    if (this.comboPoints > 0 && this.comboMultiplier > 0) {
      const banked = Math.round(this.comboPoints * this.comboMultiplier);
      this.score += banked;
      const mult = this.comboMultiplier;
      this.comboPoints = 0;
      this.comboMultiplier = 0;
      this.comboTimer = 0;
      this.comboHistory.length = 0;
      if (this.events.onComboBanked) {
        this.events.onComboBanked(banked, mult);
      }
    }
  }

  triggerFlipTrick() {
    if (this.trickCooldown > 0) return false;
    if (this.grounded && !this.grinding) {
      // Allow quick flatground ollie-flip!
      this._performOllie(0.88);
    }
    const list = FLIP_TRICKS[this.characterId] || FLIP_TRICKS.volt;
    const trick = list[this.flipIndex % list.length];
    this.flipIndex++;

    this.activeTrick = {
      name: trick.name,
      style: trick.style,
      elapsed: 0,
      duration: 0.44,
    };
    this.trickCooldown = 0.38;
    this.addComboTrick(trick.name, trick.pts, trick.style);
    return true;
  }

  triggerGrabTrick() {
    if (this.trickCooldown > 0) return false;
    if (this.grounded && !this.grinding) {
      this._performOllie(0.88);
    }
    const list = GRAB_TRICKS[this.characterId] || GRAB_TRICKS.volt;
    const trick = list[this.grabIndex % list.length];
    this.grabIndex++;

    this.activeTrick = {
      name: trick.name,
      style: trick.style,
      elapsed: 0,
      duration: 0.48,
    };
    this.trickCooldown = 0.42;
    this.addComboTrick(trick.name, trick.pts, trick.style);
    return true;
  }

  forceStartNearestGrind(maxDist = 14) {
    const hit = this.railSystem.findNearestRail(this.position, maxDist, 8, null);
    if (!hit) return false;
    this._attachToRail(hit, true);
    return true;
  }

  _performOllie(scale = 1.0) {
    const impulse = this.config.ollieImpulse * scale;
    // Pop perpendicular to slope mixed strongly with world up so ramps launch nicely
    const popDir = _tmpVec.copy(this.surfaceNormal).lerp(WORLD_UP, 0.72).normalize();
    this.velocity.addScaledVector(popDir, impulse);
    if (this.velocity.y < impulse * 0.82) {
      this.velocity.y = impulse * 0.92;
    }

    this.mode = 'airborne';
    this.grounded = false;
    this.grinding = false;
    this.activeRail = null;
    this.coyoteTimer = 0;
    this.ollieGraceTimer = 0.16;
    this.airTime = 0;
    this.doubleJumpUsed = false;
    this.glideRemaining = this.config.glideDuration || 2.5;
    this.landCompression = -0.15;

    if (this.events.onOllie) {
      this.events.onOllie(this.position);
    }
  }

  _attachToRail(hit, bonusSnap = false) {
    this.mode = 'grinding';
    this.grounded = false;
    this.grinding = true;
    this.gliding = false;
    this.stomping = false;
    this.doubleJumpUsed = false;
    this.glideRemaining = this.config.glideDuration || 2.5;

    this.activeRail = hit.rail;
    this.railU = hit.u;
    this.lastRailId = hit.rail.id;
    this.railBalance = 0;
    this.grindPointsTimer = 0;
    this.grindSparkTimer = 0;

    // Pick grind direction aligned with current horizontal velocity or facing
    const fwd = this.getForwardVector(_tmpForward);
    const refDir = this.velocity.lengthSq() > 4 ? _tmpVec.copy(this.velocity).normalize() : fwd;
    this.railDir = refDir.dot(hit.tangent) >= 0 ? 1 : -1;

    const currentHorizSpeed = Math.hypot(this.velocity.x, this.velocity.z);
    this.railSpeed = Math.max(15.5, Math.min(this.config.boostSpeed + 4, currentHorizSpeed * 1.08));

    this.position.copy(hit.point);
    this.position.y += 0.08;
    this.surfaceNormal.set(0, 1, 0);

    const travelTan = _tmpVec.copy(hit.tangent).multiplyScalar(this.railDir);
    this.yaw = Math.atan2(-travelTan.x, -travelTan.z);
    this.velocity.copy(travelTan).multiplyScalar(this.railSpeed);

    const grindLabel = bonusSnap ? `HOMING RAIL-SNAP // ${hit.rail.name}` : `KINETIC GRIND // ${hit.rail.name}`;
    this.addComboTrick(grindLabel, bonusSnap ? 450 : 200, 'grind');

    if (this.events.onGrindStart) {
      this.events.onGrindStart(hit.rail, this.position, bonusSnap);
    }
  }

  step(dt, input) {
    const safeDt = Math.min(dt, 0.05);

    // Update timers
    if (this.ollieGraceTimer > 0) this.ollieGraceTimer = Math.max(0, this.ollieGraceTimer - safeDt);
    if (this.railCooldown > 0) this.railCooldown = Math.max(0, this.railCooldown - safeDt);
    if (this.trickCooldown > 0) this.trickCooldown = Math.max(0, this.trickCooldown - safeDt);
    if (this.coyoteTimer > 0) this.coyoteTimer = Math.max(0, this.coyoteTimer - safeDt);

    // Decay landing spring
    this.landCompression *= Math.exp(-12 * safeDt);

    // Active trick progress
    if (this.activeTrick) {
      this.activeTrick.elapsed += safeDt;
      if (this.activeTrick.elapsed >= this.activeTrick.duration) {
        this.activeTrick = null;
      }
    }

    // Combo decay only while grounded and not grinding
    if (this.comboMultiplier > 0 && this.grounded && !this.grinding) {
      this.comboTimer -= safeDt;
      if (this.comboTimer <= 0) {
        this.bankCombo();
      }
    }

    // Trick buttons
    if (input.flipPressed) {
      this.triggerFlipTrick();
    }
    if (input.grabPressed) {
      this.triggerGrabTrick();
    }

    // Boost energy management
    const wasBoosting = this.boosting;
    const wantsBoost = input.boost && this.boostEnergy > 1.5;
    this.boosting = wantsBoost;
    if (this.boosting) {
      this.boostEnergy = Math.max(0, this.boostEnergy - 22 * safeDt);
      if (!wasBoosting && this.events.onBoostStart) {
        this.events.onBoostStart(this.position);
      }
    } else {
      const regenRate = this.grinding ? 18 : this.grounded ? 11 : 6;
      this.boostEnergy = Math.min(100, this.boostEnergy + regenRate * safeDt);
    }

    // Smooth steer input for animation
    const steerTarget = (input.left ? 1 : 0) - (input.right ? 1 : 0);
    this.steerSmoothed = THREE.MathUtils.lerp(this.steerSmoothed, steerTarget, 1 - Math.exp(-12 * safeDt));

    // Update Volt Homing Target detection when airborne
    if (this.mode === 'airborne' && this.characterId === 'volt') {
      const fwd = this.getForwardVector(_tmpForward);
      const excludeId = this.railCooldown > 0 ? this.lastRailId : null;
      this.homingTarget = this.railSystem.findHomingTarget(
        this.position,
        fwd,
        this.config.homingRange,
        excludeId
      );
    } else {
      this.homingTarget = null;
    }

    // Substep physics movement so high-speed Light-Speed Dash (~48 m/s) NEVER tunnels
    // through thin single-skinned curved bowl walls, quarterpipes, or ramps!
    const estSpeed = Math.max(
      this.velocity.length(),
      this.boosting ? this.config.boostSpeed : 0
    );
    const steps =
      this.mode === 'grounded' || this.mode === 'airborne'
        ? Math.min(10, Math.max(1, Math.ceil((estSpeed * safeDt) / 0.3)))
        : 1;
    const subDt = safeDt / steps;

    for (let s = 0; s < steps; s++) {
      const subInput =
        s === 0
          ? input
          : {
              ...input,
              jumpPressed: false,
              flipPressed: false,
              grabPressed: false,
              grindPressed: false,
              stompPressed: false,
            };

      if (this.mode === 'homing') {
        this._stepHoming(subDt);
      } else if (this.mode === 'grinding') {
        this._stepGrinding(subDt, subInput);
      } else if (this.mode === 'grounded') {
        this._stepGrounded(subDt, subInput);
      } else {
        this._stepAirborne(subDt, subInput);
      }
    }

    // World safety boundary & under-world recovery guard
    const limit = 114;
    if (this.position.x < -limit) {
      this.position.x = -limit;
      if (this.velocity.x < 0) this.velocity.x *= -0.3;
    } else if (this.position.x > limit) {
      this.position.x = limit;
      if (this.velocity.x > 0) this.velocity.x *= -0.3;
    }
    if (this.position.z < -limit) {
      this.position.z = -limit;
      if (this.velocity.z < 0) this.velocity.z *= -0.3;
    } else if (this.position.z > limit) {
      this.position.z = limit;
      if (this.velocity.z > 0) this.velocity.z *= -0.3;
    }

    // Never allow skater beneath the ground deck (only Sunken Bowl at (0,0,16) r=12m goes below Y=0 down to -2.8m)
    const distFromBowlCenter = Math.hypot(this.position.x, this.position.z - 16);
    const underWorld =
      this.position.y < -3.3 ||
      (this.position.y < -0.35 && distFromBowlCenter > 12.35);

    if (underWorld) {
      const recover = this.colliderWorld.raycast(
        new THREE.Vector3(this.position.x, 12.0, this.position.z),
        new THREE.Vector3(0, -1, 0),
        20.0,
        0.01
      );
      if (recover) {
        this.position.copy(recover.point);
        this.position.y += 0.06;
        this.surfaceNormal.copy(recover.normal);
        this.velocity.y = Math.max(0, this.velocity.y);
        this.mode = 'grounded';
        this.grounded = true;
      } else {
        this.teleport(...SPAWN_POINT.position, SPAWN_POINT.yaw, 0);
      }
    }

    this.speed = this.velocity.length();
    this._syncQuaternion();
  }

  _stepHoming(dt) {
    if (!this.homingLockedRail) {
      this.mode = 'airborne';
      return;
    }
    this.homingProgress += dt / 0.13;
    if (this.homingProgress >= 1) {
      const target = this.homingLockedRail;
      this.homingLockedRail = null;
      this._attachToRail(target, true);
      return;
    }
    const ease = 1 - Math.pow(1 - this.homingProgress, 2);
    this.position.lerpVectors(this.homingStartPos, this.homingLockedRail.point, ease);
    this.position.y += Math.sin(this.homingProgress * Math.PI) * 0.4;
  }

  _stepGrinding(dt, input) {
    const rail = this.activeRail;
    if (!rail) {
      this.mode = 'airborne';
      this.grinding = false;
      return;
    }

    // Pop off rail with Space
    if (input.jumpPressed) {
      this.railCooldown = 0.28;
      const sideKick = this.getRightVector(_tmpRight).multiplyScalar(-this.steerSmoothed * 3.5);
      this.velocity.add(sideKick);
      this._performOllie(1.02);
      return;
    }

    // Accelerate along rail with boost or downhill slope
    const tan = rail.curve.getTangentAt(this.railU).normalize();
    const travelTan = _tmpVec.copy(tan).multiplyScalar(this.railDir);
    const slopeAccel = -travelTan.y * 14.0;
    const minSpeed = this.boosting ? this.config.boostSpeed * 0.9 : 14.5;
    const maxSpeed = this.boosting ? this.config.boostSpeed + 4 : this.config.topSpeed + 4;

    if (this.boosting) {
      this.railSpeed = THREE.MathUtils.lerp(this.railSpeed, maxSpeed, 1 - Math.exp(-5 * dt));
    } else if (input.forward) {
      this.railSpeed += (8.5 + slopeAccel) * dt;
    } else {
      this.railSpeed += slopeAccel * dt;
    }
    this.railSpeed = THREE.MathUtils.clamp(this.railSpeed, minSpeed, maxSpeed);

    // Advance parameter u
    const deltaU = (this.railSpeed * dt * this.railDir) / Math.max(0.5, rail.length);
    let nextU = this.railU + deltaU;

    if (rail.closed) {
      nextU = ((nextU % 1) + 1) % 1;
    } else if (nextU < 0 || nextU > 1) {
      // Smooth exit off end of rail!
      const exitTan = rail.curve.getTangentAt(THREE.MathUtils.clamp(this.railU, 0, 1)).normalize().multiplyScalar(this.railDir);
      this.velocity.copy(exitTan).multiplyScalar(this.railSpeed);
      this.velocity.y = Math.max(this.velocity.y, 2.8);
      this.mode = 'airborne';
      this.grinding = false;
      this.activeRail = null;
      this.railCooldown = 0.28;
      this.ollieGraceTimer = 0.12;
      return;
    }

    this.railU = nextU;
    const pt = rail.curve.getPointAt(this.railU);
    const nextTan = rail.curve.getTangentAt(this.railU).normalize().multiplyScalar(this.railDir);

    this.position.copy(pt);
    this.position.y += 0.08;
    this.velocity.copy(nextTan).multiplyScalar(this.railSpeed);
    this.yaw = Math.atan2(-nextTan.x, -nextTan.z);
    this.surfaceNormal.set(0, 1, 0);

    // Playful balance sway
    this.railBalance = THREE.MathUtils.lerp(
      this.railBalance,
      this.steerSmoothed * 0.45 + Math.sin(performance.now() * 0.008) * 0.12,
      1 - Math.exp(-10 * dt)
    );

    // Drip combo points & emit rail sparks
    this.comboTimer = 2.6;
    this.grindPointsTimer += dt;
    if (this.grindPointsTimer >= 0.22) {
      this.grindPointsTimer = 0;
      this.comboPoints += 45;
    }

    this.grindSparkTimer += dt;
    if (this.grindSparkTimer >= 0.035) {
      this.grindSparkTimer = 0;
      if (this.events.onGrindSpark) {
        this.events.onGrindSpark(this.position, this.velocity, rail.sparkHex);
      }
    }
  }

  _stepGrounded(dt, input) {
    this.grounded = true;
    this.grinding = false;
    this.gliding = false;
    this.stomping = false;
    this.doubleJumpUsed = false;
    this.glideRemaining = this.config.glideDuration || 2.5;
    this.coyoteTimer = 0.12;

    // Immediate crisp Ollie on Space press
    if (input.jumpPressed) {
      this._performOllie(1.0);
      return;
    }

    // Manual grind snap on E when near low rail/curb
    if (input.grindPressed) {
      const excludeId = this.railCooldown > 0 ? this.lastRailId : null;
      const nearRail = this.railSystem.findNearestRail(this.position, 2.3, 1.8, excludeId);
      if (nearRail) {
        this._attachToRail(nearRail, false);
        return;
      }
    }

    // Steering (snappy responsive carving, tighter at low speed, sweeping at high speed)
    const speedFactor = THREE.MathUtils.clamp(this.speed / 28, 0, 1);
    const turnRate = THREE.MathUtils.lerp(2.75, 1.85, speedFactor);
    const steerInput = (input.left ? 1 : 0) - (input.right ? 1 : 0);
    if (steerInput !== 0) {
      this.yaw += steerInput * turnRate * dt;
    }

    const flatFwd = this.getForwardVector(_tmpForward);
    // Project forward onto current surface tangent plane
    const slopeFwd = flatFwd
      .clone()
      .addScaledVector(this.surfaceNormal, -flatFwd.dot(this.surfaceNormal));
    if (slopeFwd.lengthSq() > 1e-5) slopeFwd.normalize();
    else slopeFwd.copy(flatFwd);

    const slopeRight = _tmpRight.crossVectors(slopeFwd, this.surfaceNormal).normalize();

    // Decompose current velocity into forward & lateral components on surface
    let fwdSpeed = this.velocity.dot(slopeFwd);
    let latSpeed = this.velocity.dot(slopeRight);

    const maxSpd = this.boosting ? this.config.boostSpeed : this.config.topSpeed;
    const accel = this.boosting ? this.config.accel * 1.95 : this.config.accel;

    if (this.boosting) {
      fwdSpeed = THREE.MathUtils.lerp(fwdSpeed, maxSpd, 1 - Math.exp(-4.8 * dt));
      if (fwdSpeed < maxSpd * 0.72) fwdSpeed += accel * dt;
    } else if (input.forward) {
      if (fwdSpeed < maxSpd) {
        fwdSpeed = Math.min(maxSpd, fwdSpeed + accel * dt);
      }
      this.pushPhase += dt * THREE.MathUtils.lerp(6.5, 2.5, speedFactor);
    } else if (input.backward) {
      if (fwdSpeed > 2) {
        fwdSpeed = Math.max(0, fwdSpeed - 38 * dt);
      } else {
        fwdSpeed = Math.max(-10, fwdSpeed - 18 * dt);
      }
    } else {
      // Silky low rolling drag so skateboarding carries momentum across the whole plaza!
      fwdSpeed *= Math.exp(-0.48 * dt);
      if (Math.abs(fwdSpeed) < 0.08) fwdSpeed = 0;
    }

    // Slope gravity pumping (downhill builds juicy speed!)
    const slopeGravity = -20.0 * slopeFwd.y;
    fwdSpeed += slopeGravity * dt;

    // Strong lateral wheel grip so carving tracks crisply around bowls & corners
    latSpeed *= Math.exp(-11.5 * dt);

    // Reconstruct world velocity along surface
    this.velocity
      .copy(slopeFwd)
      .multiplyScalar(fwdSpeed)
      .addScaledVector(slopeRight, latSpeed);

    // Continuous swept forward check + integrate position (blocks tunneling into thin bowl/ramp walls)
    const stepMoveDist = this.velocity.length() * dt;
    if (stepMoveDist > 0.001) {
      const moveDir = _tmpVec.copy(this.velocity).normalize();
      const rayOrigin = this.position.clone().addScaledVector(this.surfaceNormal, 0.42);
      const fwdHit = this.colliderWorld.raycast(rayOrigin, moveDir, stepMoveDist + 0.44, 0.01);
      if (fwdHit && fwdHit.normal.dot(this.velocity) < -0.5) {
        if (fwdHit.normal.y > 0.18 && fwdHit.normal.y <= 0.82) {
          // Redirect smoothly UP curved bowl / quarterpipe transition wall!
          const vn = this.velocity.dot(fwdHit.normal);
          this.velocity.addScaledVector(fwdHit.normal, -vn);
          this.surfaceNormal.lerp(fwdHit.normal, 0.55).normalize();
        } else if (fwdHit.normal.y <= 0.18) {
          // Solid vertical wall: slide velocity along wall tangent before integrating
          const vn = this.velocity.dot(fwdHit.normal);
          if (vn < 0) this.velocity.addScaledVector(fwdHit.normal, -vn * 1.1);
        }
      }
    }

    // Integrate position
    this.position.addScaledVector(this.velocity, dt);

    // Wall / obstacle sphere pushout (centered low at 0.48m so bowl transitions never slip beneath)
    const bodyCenter = _tmpVec.copy(this.position).addScaledVector(this.surfaceNormal, 0.48);
    const col = this.colliderWorld.resolveSphere(bodyCenter, 0.45, true);
    if (col.hit) {
      this.position.add(col.push);
      const vn = this.velocity.dot(col.wallNormal);
      if (vn < 0) {
        this.velocity.addScaledVector(col.wallNormal, -vn * 1.15);
      }
    }

    // Sample ground surface under board
    const ground = this.colliderWorld.sampleSkateSurface(
      this.position,
      this.surfaceNormal,
      slopeFwd,
      slopeRight,
      0.85,
      1.75
    );

    if (ground && ground.hit) {
      // Check if we crested a sharp ramp lip at high upward speed -> natural ramp launch!
      const prevUpward = this.velocity.y;
      const distFromSurface = ground.distance - 0.85;

      if (prevUpward > 7.5 && distFromSurface > 0.32 && ground.normal.y > 0.85) {
        // Launching smoothly off a quarterpipe / kicker lip!
        this.mode = 'airborne';
        this.grounded = false;
        this.ollieGraceTimer = 0.12;
        return;
      }

      // Snap smoothly onto ground surface
      this.position.copy(ground.point);
      this.position.addScaledVector(ground.normal, 0.02);

      // Smoothly align board normal to curved bowls & ramps
      this.surfaceNormal.lerp(ground.normal, 1 - Math.exp(-16 * dt)).normalize();
    } else {
      // Rolled off a ledge / drop-in -> go airborne!
      this.mode = 'airborne';
      this.grounded = false;
      this.airTime = 0;
    }
  }

  _stepAirborne(dt, input) {
    this.grounded = false;
    this.grinding = false;
    this.airTime += dt;

    // Coyote-time Ollie right after rolling off a ledge
    if (input.jumpPressed && this.coyoteTimer > 0) {
      this._performOllie(1.0);
      return;
    }

    // Character mid-air Space abilities!
    if (this.characterId === 'volt') {
      if (input.jumpPressed && this.airTime > 0.06) {
        // Priority 1: Homing Rail-Snap!
        if (this.homingTarget) {
          this.mode = 'homing';
          this.homingLockedRail = this.homingTarget;
          this.homingStartPos.copy(this.position);
          this.homingProgress = 0;
          this.stomping = false;
          if (this.events.onHomingSnap) {
            this.events.onHomingSnap(this.position, this.homingTarget.point);
          }
          return;
        }
        // Priority 2: Spin-Kick Double-Jump!
        if (!this.doubleJumpUsed) {
          this.doubleJumpUsed = true;
          this.stomping = false;
          this.velocity.y = Math.max(this.velocity.y * 0.35 + 9.2, 9.6);
          const fwd = this.getForwardVector(_tmpForward);
          this.velocity.addScaledVector(fwd, 3.8);
          this.activeTrick = {
            name: 'SPIN KICK JUMP',
            style: 'spinkick',
            elapsed: 0,
            duration: 0.42,
          };
          this.addComboTrick('SPIN KICK DOUBLE-JUMP', 300, 'spinkick');
          if (this.events.onOllie) this.events.onOllie(this.position);
        }
      }
    } else if (this.characterId === 'aero') {
      // Twin-Tail Helicopter Glide while holding Space in mid-air!
      if (input.jumpHeld && this.airTime > 0.12 && this.glideRemaining > 0 && !this.stomping) {
        this.gliding = true;
        this.glideRemaining = Math.max(0, this.glideRemaining - dt);
        if (this.velocity.y < -2.4) {
          this.velocity.y = THREE.MathUtils.lerp(this.velocity.y, -1.6, 1 - Math.exp(-10 * dt));
        }
        // Gentle forward sky-skating propulsion (Jet Anklet!)
        const fwd = this.getForwardVector(_tmpForward);
        const horizSpeed = Math.hypot(this.velocity.x, this.velocity.z);
        if (horizSpeed < 22) {
          this.velocity.addScaledVector(fwd, 14 * dt);
        }
      } else {
        this.gliding = false;
      }
    }

    // Bounce Stomp (Q / Ctrl in mid-air)
    if (input.stompPressed && !this.stomping && this.airTime > 0.08) {
      this.stomping = true;
      this.gliding = false;
      this.velocity.y = -34.0;
      this.addComboTrick(
        this.characterId === 'volt' ? 'BOUNCE STOMP' : 'JET ANKLET SLAM',
        250,
        'stomp'
      );
    }

    // Air steering & gentle forward air-control
    const steerInput = (input.left ? 1 : 0) - (input.right ? 1 : 0);
    if (steerInput !== 0) {
      this.yaw += steerInput * 2.15 * dt;
    }
    const fwd = this.getForwardVector(_tmpForward);
    if (this.boosting) {
      this.velocity.addScaledVector(fwd, 22 * dt);
    } else if (input.forward) {
      this.velocity.addScaledVector(fwd, 8.5 * dt);
    }

    // Clamp max horizontal air speed
    const maxAirHoriz = this.boosting ? this.config.boostSpeed + 4 : this.config.topSpeed + 6;
    const hSpd = Math.hypot(this.velocity.x, this.velocity.z);
    if (hSpd > maxAirHoriz) {
      const k = maxAirHoriz / hSpd;
      this.velocity.x *= k;
      this.velocity.z *= k;
    }

    // Gravity
    const grav = this.gliding ? (this.config.glideGravity || 3.4) : 27.5;
    this.velocity.y -= grav * dt;
    this.velocity.y = Math.max(-48, this.velocity.y);

    // Smoothly return surfaceNormal toward world UP in mid-air
    this.surfaceNormal.lerp(WORLD_UP, 1 - Math.exp(-5 * dt)).normalize();

    // Continuous swept forward check before integrating airborne movement (blocks bowl/wall tunneling!)
    const prevY = this.position.y;
    const airStepDist = this.velocity.length() * dt;
    if (airStepDist > 0.001) {
      const airDir = _tmpVec.copy(this.velocity).normalize();
      const rayOrigin = this.position.clone().addScaledVector(WORLD_UP, 0.45);
      const fwdHit = this.colliderWorld.raycast(rayOrigin, airDir, airStepDist + 0.46, 0.01);
      if (fwdHit && fwdHit.normal.dot(this.velocity) < -0.5) {
        if (fwdHit.normal.y <= 0.65) {
          // Deflect cleanly out of steep curved bowl walls or solid walls without penetrating behind them!
          const vn = this.velocity.dot(fwdHit.normal);
          if (vn < 0) {
            this.velocity.addScaledVector(fwdHit.normal, -vn * 1.08);
          }
          // If hitting a curved bowl/quarterpipe transition at high speed, launch smoothly UP & OUT!
          if (fwdHit.normal.y > 0.18) {
            this.velocity.y = Math.max(this.velocity.y, 9.5);
          }
        }
      }
    }

    this.position.addScaledVector(this.velocity, dt);

    // Check automatic smooth rail snap when descending (or manual E press)
    const excludeId = this.railCooldown > 0 ? this.lastRailId : null;
    if ((this.velocity.y <= 3.0 && this.ollieGraceTimer <= 0) || input.grindPressed) {
      const snapDist = input.grindPressed ? 2.5 : 1.55;
      const railHit = this.railSystem.findNearestRail(this.position, snapDist, 1.55, excludeId);
      if (railHit) {
        this._attachToRail(railHit, false);
        return;
      }
    }

    // Horizontal & bowl-wall obstacle resolution in air (low center 0.48m, radius 0.45m)
    const bodyCenter = _tmpVec.copy(this.position).addScaledVector(WORLD_UP, 0.48);
    const col = this.colliderWorld.resolveSphere(bodyCenter, 0.45, true);
    if (col.hit) {
      this.position.add(col.push);
      const vn = this.velocity.dot(col.wallNormal);
      if (vn < 0) {
        this.velocity.addScaledVector(col.wallNormal, -vn * 1.05);
      }
    }

    // Ground landing detection (sweep from prevY + 0.65 down to current position to guarantee zero tunneling)
    if (this.ollieGraceTimer <= 0 && this.velocity.y <= 1.2) {
      const sweepStartY = Math.max(prevY, this.position.y) + 0.72;
      const sweepDist = sweepStartY - this.position.y + 0.45;
      const hit = this.colliderWorld.raycast(
        new THREE.Vector3(this.position.x, sweepStartY, this.position.z),
        new THREE.Vector3(0, -1, 0),
        sweepDist,
        0.01
      );

      if (hit && hit.normal.y > 0.22) {
        const impactSpeed = Math.abs(this.velocity.y);
        const wasStomping = this.stomping;

        this.position.copy(hit.point);
        this.position.addScaledVector(hit.normal, 0.02);
        this.surfaceNormal.copy(hit.normal);
        this.mode = 'grounded';
        this.grounded = true;
        this.gliding = false;
        this.stomping = false;
        this.activeTrick = null;
        this.landCompression = Math.min(0.45, impactSpeed * 0.022);

        // Project velocity onto landing slope!
        const vn = this.velocity.dot(hit.normal);
        if (vn < 0) {
          this.velocity.addScaledVector(hit.normal, -vn);
        }

        // Bounce Stomp shockwave & massive speed conversion on landing!
        if (wasStomping) {
          const boostDir = this.getForwardVector(_tmpForward);
          // Convert vertical stomp into forward surge!
          this.velocity.addScaledVector(boostDir, 13.5);
          this.boostEnergy = Math.min(100, this.boostEnergy + 22);
          if (this.events.onStompImpact) {
            this.events.onStompImpact(this.position, impactSpeed);
          }
        }

        if (this.events.onLand) {
          this.events.onLand(this.position, impactSpeed, wasStomping);
        }
      }
    }
  }

  _syncQuaternion() {
    // Build orthonormal basis aligned with surfaceNormal (up) and yaw (forward)
    const flatFwd = this.getForwardVector(_tmpForward);
    const up = this.surfaceNormal;
    const right = _tmpRight.crossVectors(flatFwd, up);
    if (right.lengthSq() < 1e-6) {
      right.set(1, 0, 0);
    } else {
      right.normalize();
    }
    const alignedFwd = _tmpVec.crossVectors(up, right).normalize();
    // Three.js local -Z is forward, so basis Z column is -alignedFwd!
    _tmpMat.makeBasis(right, up, alignedFwd.clone().negate());
    this.quaternion.setFromRotationMatrix(_tmpMat);
  }
}
