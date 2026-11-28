import * as THREE from 'three';

function findNamedNode(root, targetName) {
  if (!root) return null;
  const exact = root.getObjectByName(targetName);
  if (exact) return exact;

  const lower = targetName.toLowerCase();
  let match = null;
  root.traverse((obj) => {
    if (match) return;
    const n = (obj.name || '').toLowerCase();
    if (n === lower || n.startsWith(lower + '_') || n.startsWith(lower + '.')) {
      match = obj;
    }
  });
  return match;
}

function captureBind(node) {
  if (!node) return null;
  if (!node.userData.__sk8rBindPose) {
    node.userData.__sk8rBindPose = {
      pos: node.position.clone(),
      rot: node.rotation.clone(),
      scale: node.scale.clone(),
    };
  }
  const saved = node.userData.__sk8rBindPose;
  return {
    node,
    pos: saved.pos.clone(),
    rot: saved.rot.clone(),
    scale: saved.scale.clone(),
  };
}

export class SkaterAnimator {
  constructor() {
    this.characterId = 'volt';
    this.skaterRig = null;
    this.boardRig = null;
    this.boardMount = null;
    this.skaterMount = null;

    this.wheelAngle = 0;
    this.tailSpinAngle = 0;
    this.deckTopHeight = 0.14;
  }

  bind(characterId, skaterRoot, boardRoot, skaterMount, boardMount) {
    this.characterId = characterId;
    this.skaterMount = skaterMount;
    this.boardMount = boardMount;

    // Plant skater soles flush on the flat grip deck top (Y = 0.140m per character/board spec;
    // upturned nose/tail kicks reach Y = 0.190m so avoid lifting by max.y of the curved deck)
    this.deckTopHeight = 0.14;
    boardRoot.userData.__sk8rDeckHeight = this.deckTopHeight;

    skaterMount.position.set(0, this.deckTopHeight, 0);
    boardMount.position.set(0, 0, 0);

    // Measure local min.y relative to skaterMount (NOT world Y!) so shoes sit flush on deck
    if (!skaterRoot.userData.__sk8rGrounded) {
      skaterRoot.position.set(0, 0, 0);
      skaterMount.updateMatrixWorld(true);
      const mountWorldPos = new THREE.Vector3();
      skaterMount.getWorldPosition(mountWorldPos);
      const skaterBox = new THREE.Box3().setFromObject(skaterRoot);
      const localMinY = skaterBox.min.y - mountWorldPos.y;
      if (Number.isFinite(localMinY) && Math.abs(localMinY) > 0.005 && Math.abs(localMinY) < 0.6) {
        skaterRoot.position.y = -localMinY;
      }
      skaterRoot.userData.__sk8rGrounded = true;
    }

    this.skaterRig = {
      root: captureBind(findNamedNode(skaterRoot, 'Root') || skaterRoot),
      hips: captureBind(findNamedNode(skaterRoot, 'Hips')),
      torso: captureBind(findNamedNode(skaterRoot, 'Torso')),
      head: captureBind(findNamedNode(skaterRoot, 'Head')),
      quills: captureBind(findNamedNode(skaterRoot, 'Quills')),
      armL: captureBind(findNamedNode(skaterRoot, 'ArmL')),
      armR: captureBind(findNamedNode(skaterRoot, 'ArmR')),
      legL: captureBind(findNamedNode(skaterRoot, 'LegL')),
      legR: captureBind(findNamedNode(skaterRoot, 'LegR')),
      tailL: captureBind(findNamedNode(skaterRoot, 'TailL')),
      tailR: captureBind(findNamedNode(skaterRoot, 'TailR')),
    };

    this.boardRig = {
      boardRoot: captureBind(findNamedNode(boardRoot, 'BoardRoot') || boardRoot),
      wheelFL: captureBind(findNamedNode(boardRoot, 'WheelFL')),
      wheelFR: captureBind(findNamedNode(boardRoot, 'WheelFR')),
      wheelRL: captureBind(findNamedNode(boardRoot, 'WheelRL')),
      wheelRR: captureBind(findNamedNode(boardRoot, 'WheelRR')),
    };
  }

  _resetToBind(entry) {
    if (!entry) return;
    entry.node.position.copy(entry.pos);
    entry.node.rotation.copy(entry.rot);
  }

  update(dt, elapsed, physics) {
    if (!this.skaterRig || !this.boardRig) return;

    const r = this.skaterRig;
    const b = this.boardRig;

    // Reset transforms cleanly before composing current frame deltas
    for (const key of Object.keys(r)) this._resetToBind(r[key]);
    for (const key of Object.keys(b)) this._resetToBind(b[key]);

    const speed = physics.speed;
    const speedNorm = THREE.MathUtils.clamp(speed / 30, 0, 1.3);
    const steer = physics.steerSmoothed;
    const comp = physics.landCompression;

    // Reset mount offsets (slight -X centering compensates for forward shoe toe overhang
    // when turned sideways ~57 deg in regular stance so both soles sit dead-center on deck)
    this.boardMount.position.set(0, 0, 0);
    this.boardMount.rotation.set(0, 0, 0);
    this.skaterMount.position.set(-0.036, this.deckTopHeight, 0);
    this.skaterMount.rotation.set(0, 0, 0);

    // 1. Spin skateboard wheels!
    if (physics.grounded || physics.grinding) {
      this.wheelAngle -= (speed / 0.05) * dt;
    } else {
      this.wheelAngle -= (speed / 0.08) * dt * 0.45;
    }
    const wheels = [b.wheelFL, b.wheelFR, b.wheelRL, b.wheelRR];
    for (let i = 0; i < wheels.length; i++) {
      if (wheels[i]) {
        wheels[i].node.rotation.x = wheels[i].rot.x + this.wheelAngle;
      }
    }

    // 2. Authentic Regular Skateboarding Stance (sideways ~57° across deck, head looking down nose!)
    //    Lively idle breathing & gentle weight-shift so characters feel alive even at spawn
    const breath = Math.sin(elapsed * 2.5);
    const weightShift = Math.sin(elapsed * 1.45);

    // Drop hips subtly (~11mm) to compensate leg straddle cosine so both sneaker soles stay 100% flush!
    let hipY = -0.012 - comp * 0.14 + breath * 0.005;
    let hipYaw = -1.0; // -57.3° regular stance: Left foot leads nose (-Z), Right foot over tail (+Z)
    let hipRoll = steer * 0.22 * THREE.MathUtils.clamp(speedNorm, 0.25, 1) + weightShift * 0.03;

    let torsoPitch = -0.15 - speedNorm * 0.15 + breath * 0.025;
    let torsoYaw = 0.16; // natural upper-body open twist toward travel direction
    let torsoRoll = -0.05 + weightShift * 0.025;

    // Counter-rotate head (+48°) so Volt & Aero look confidently straight down the nose (-Z)!
    let headYaw = 0.84;
    let headPitch = 0.09 + speedNorm * 0.08 - breath * 0.02;

    // Cool relaxed skater balance arms (counteracting the ~35° bind A-pose: +Z lowers ArmL, -Z lowers ArmR)
    // Leading front arm (ArmL) relaxed forward toward nose; trailing back arm (ArmR) swept back for balance!
    let armLRoll = 0.16 + steer * 0.14 + weightShift * 0.04;
    let armRRoll = -0.04 + steer * 0.14 - weightShift * 0.04;
    let armLPitch = 0.44 - speedNorm * 0.16 + breath * 0.05;
    let armRPitch = -0.46 - speedNorm * 0.2 - breath * 0.05;
    let armLYaw = -0.22;
    let armRYaw = 0.2;

    // Athletic straddle over front & rear truck bolts (aligned cleanly along board Z-axis)
    let legLRoll = -0.17;
    let legRRoll = 0.17;
    let legLPitch = 0.11 + comp * 0.18;
    let legRPitch = -0.11 - comp * 0.18;

    // 3. Mode-specific animation overlays
    if (physics.grinding) {
      // Iconic Rail Grind Pose — crouched deep sideways boardslide with wide outstretched balance arms!
      const sway = physics.railBalance;
      this.skaterMount.position.x = -0.02;
      hipY = -0.042;
      hipYaw = -1.32; // deep sideways stance across the rail
      torsoYaw = 0.18;
      headYaw = 1.1; // eyes locked straight down the rail!
      hipRoll = sway * 0.36;
      torsoPitch = -0.24;
      torsoRoll = -sway * 0.14;

      // Wide expressive balance arms waving dynamically with grind balance
      armLRoll = -0.82 + sway * 0.42;
      armRRoll = 0.82 + sway * 0.42;
      armLPitch = Math.sin(elapsed * 10.5) * 0.16;
      armRPitch = -Math.sin(elapsed * 10.5) * 0.16;
      armLYaw = 0;
      armRYaw = 0;

      legLRoll = -0.24;
      legRRoll = 0.24;
      legLPitch = 0.06;
      legRPitch = -0.06;

      // Board angled stylishly into a boardslide / 50-50 across rail
      this.boardMount.rotation.y = 0.42;
      this.boardMount.rotation.z = sway * 0.16;
    } else if (physics.gliding && this.characterId === 'aero') {
      // Aero Twin-Tail Helicopter Hover/Glide!
      this.skaterMount.position.x = 0;
      hipY = 0.08;
      hipYaw = -0.25;
      torsoYaw = 0.08;
      headYaw = 0.17;
      torsoPitch = -0.28;
      torsoRoll = 0;
      armLRoll = -0.45;
      armRRoll = 0.45;
      armLPitch = 0.32;
      armRPitch = 0.32;
      armLYaw = 0;
      armRYaw = 0;
      legLRoll = -0.08;
      legRRoll = 0.08;
      legLPitch = -0.26 + Math.sin(elapsed * 7) * 0.08;
      legRPitch = -0.2 - Math.sin(elapsed * 7) * 0.08;
      this.boardMount.rotation.x = 0.16;
    } else if (physics.stomping) {
      // Bounce Stomp Cannonball Dive!
      this.skaterMount.position.x = 0;
      hipY = -0.09;
      hipYaw = -0.35;
      torsoYaw = 0.1;
      headYaw = 0.25;
      torsoPitch = -0.62;
      torsoRoll = 0;
      armLRoll = 0.32;
      armRRoll = -0.32;
      armLPitch = 0.72;
      armRPitch = 0.72;
      legLRoll = -0.08;
      legRRoll = 0.08;
      legLPitch = 0.42;
      legRPitch = 0.42;
      this.boardMount.rotation.x = -0.26;
    } else if (physics.boosting) {
      // Sonic Riders Light-Speed Dash Deep Crouched Aero-Tuck!
      this.skaterMount.position.x = -0.018;
      hipY = -0.055;
      hipYaw = -0.52; // tucked tighter forward into the slipstream
      torsoYaw = 0.12;
      headYaw = 0.38;
      torsoPitch = -0.56;
      torsoRoll = steer * 0.12;
      headPitch = 0.38;

      // Iconic swept-back speedster arms!
      armLRoll = 0.14;
      armRRoll = -0.14;
      armLPitch = -1.2;
      armRPitch = -1.2;
      armLYaw = 0;
      armRYaw = 0;

      legLRoll = -0.22;
      legRRoll = 0.22;
      legLPitch = 0.18;
      legRPitch = -0.18;
      this.boardMount.rotation.z = steer * 0.25;
    } else if (!physics.grounded) {
      // Airborne Ollie / Hang-time stylish skate tuck
      const vyNorm = THREE.MathUtils.clamp(physics.velocity.y / 14, -1, 1);
      hipY = 0.04;
      hipYaw = -0.88;
      torsoYaw = 0.14;
      headYaw = 0.72;
      torsoPitch = -0.26;
      armLRoll = -0.52;
      armRRoll = 0.56;
      armLPitch = 0.28;
      armRPitch = -0.22;
      legLRoll = -0.18;
      legRRoll = 0.18;
      legLPitch = 0.32;
      legRPitch = 0.16;
      this.boardMount.rotation.x = vyNorm * 0.26;
    } else {
      // Grounded carving + expressive push-stroke kicks when accelerating from low/mid speed!
      const isPushing = speed > 0.6 && speed < 17;
      const pushWave = isPushing ? Math.sin(physics.pushPhase * 2.3) : 0;
      const pushBlend = isPushing ? THREE.MathUtils.clamp(1 - (speed - 3) / 14, 0.25, 1) : 0;

      if (isPushing) {
        // Rotate hips slightly forward while kicking back with trailing foot
        hipYaw = THREE.MathUtils.lerp(hipYaw, -0.62, pushBlend * 0.55);
        headYaw = THREE.MathUtils.lerp(headYaw, 0.48, pushBlend * 0.55);
        torsoPitch -= pushBlend * 0.14;
        legRPitch += pushWave * 0.52 * pushBlend;
        legRRoll += Math.max(0, -pushWave) * 0.08 * pushBlend;
        armLPitch += pushWave * 0.38 * pushBlend;
        armRPitch -= pushWave * 0.44 * pushBlend;
      }

      // Expressive speed carving lean & deck tilt
      const carveFactor = THREE.MathUtils.clamp(speedNorm, 0.2, 1);
      torsoRoll += steer * 0.16 * carveFactor;
      this.boardMount.rotation.z = steer * 0.22 * carveFactor;
    }

    // 4. Active Trick 3D Board & Body Animations!
    if (physics.activeTrick) {
      const p = THREE.MathUtils.clamp(
        physics.activeTrick.elapsed / physics.activeTrick.duration,
        0,
        1
      );
      const ease = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
      const arch = Math.sin(p * Math.PI);
      const style = physics.activeTrick.style;

      if (style === 'kickflip') {
        this.boardMount.rotation.z += ease * Math.PI * 2;
        this.boardMount.position.y -= arch * 0.06;
        hipY += arch * 0.14;
        legLPitch += arch * 0.32;
        legRPitch += arch * 0.32;
      } else if (style === 'heelflip') {
        this.boardMount.rotation.z -= ease * Math.PI * 2;
        this.boardMount.position.y -= arch * 0.06;
        hipY += arch * 0.14;
      } else if (style === 'shuvit') {
        this.boardMount.rotation.y += ease * Math.PI * 2;
        hipY += arch * 0.12;
      } else if (style === 'varial') {
        this.boardMount.rotation.z += ease * Math.PI * 2;
        this.boardMount.rotation.y += ease * Math.PI;
        hipY += arch * 0.15;
      } else if (style === 'spinkick' || style === 'spin360') {
        this.skaterMount.rotation.y += ease * Math.PI * 2;
        this.boardMount.rotation.y += ease * Math.PI * 2;
        armLRoll = -0.95;
        armRRoll = 0.95;
        legRPitch = 0.78 * arch;
      } else if (style === 'grab') {
        hipY -= arch * 0.1;
        torsoPitch -= arch * 0.42;
        armRRoll = 0.14;
        armRPitch = 0.92 * arch; // reach down-forward to grab deck rail!
        armLRoll = -1.15 * arch; // style leading arm high skyward!
        this.boardMount.rotation.z += arch * 0.35;
        this.boardMount.rotation.x += arch * 0.25;
      }
    }

    // Apply deltas safely onto bound rig nodes
    if (r.hips) {
      r.hips.node.position.y = r.hips.pos.y + hipY;
      r.hips.node.rotation.y = r.hips.rot.y + hipYaw;
      r.hips.node.rotation.z = r.hips.rot.z + hipRoll;
    }
    if (r.torso) {
      r.torso.node.rotation.x = r.torso.rot.x + torsoPitch;
      r.torso.node.rotation.y = r.torso.rot.y + torsoYaw;
      r.torso.node.rotation.z = r.torso.rot.z + torsoRoll;
    }
    if (r.head) {
      r.head.node.rotation.y = r.head.rot.y + headYaw;
      r.head.node.rotation.x = r.head.rot.x + headPitch;
    }
    if (r.quills) {
      // Dynamic aero flutter on Volt's quills!
      const flutter = Math.sin(elapsed * (9 + speedNorm * 14)) * (0.025 + speedNorm * 0.05);
      r.quills.node.rotation.x = r.quills.rot.x + flutter + (physics.boosting ? 0.14 : 0);
    }
    if (r.armL) {
      r.armL.node.rotation.z = r.armL.rot.z + armLRoll;
      r.armL.node.rotation.x = r.armL.rot.x + armLPitch;
      r.armL.node.rotation.y = r.armL.rot.y + armLYaw;
    }
    if (r.armR) {
      r.armR.node.rotation.z = r.armR.rot.z + armRRoll;
      r.armR.node.rotation.x = r.armR.rot.x + armRPitch;
      r.armR.node.rotation.y = r.armR.rot.y + armRYaw;
    }
    if (r.legL) {
      r.legL.node.rotation.x = r.legL.rot.x + legLPitch;
      r.legL.node.rotation.z = r.legL.rot.z + legLRoll;
    }
    if (r.legR) {
      r.legR.node.rotation.x = r.legR.rot.x + legRPitch;
      r.legR.node.rotation.z = r.legR.rot.z + legRRoll;
    }

    // 5. Aero's iconic Twin Tails (lively idle figure-8 sway, speed flutter, rapid helicopter spin in glide/boost!)
    if (r.tailL || r.tailR) {
      if (physics.gliding) {
        this.tailSpinAngle += dt * 36.0;
        // TailL (-X) and TailR (+X) are already modeled 180° opposed in bind pose
        if (r.tailL) {
          r.tailL.node.rotation.z = r.tailL.rot.z + this.tailSpinAngle;
          r.tailL.node.rotation.x = r.tailL.rot.x + 0.55;
        }
        if (r.tailR) {
          r.tailR.node.rotation.z = r.tailR.rot.z + this.tailSpinAngle;
          r.tailR.node.rotation.x = r.tailR.rot.x + 0.55;
        }
      } else if (physics.boosting) {
        this.tailSpinAngle += dt * 28.0;
        if (r.tailL) {
          r.tailL.node.rotation.z = r.tailL.rot.z + this.tailSpinAngle;
          r.tailL.node.rotation.x = r.tailL.rot.x + 0.24;
        }
        if (r.tailR) {
          r.tailR.node.rotation.z = r.tailR.rot.z + this.tailSpinAngle;
          r.tailR.node.rotation.x = r.tailR.rot.x + 0.24;
        }
      } else {
        const wagFreq = 2.8 + speedNorm * 5.2;
        const wagAmp = 0.14 + speedNorm * 0.16;
        const wagL = Math.sin(elapsed * wagFreq) * wagAmp;
        const wagR = Math.sin(elapsed * wagFreq + 0.55) * wagAmp;
        const bobL = Math.cos(elapsed * (wagFreq * 0.75)) * 0.08;
        const bobR = Math.cos(elapsed * (wagFreq * 0.75) + 0.9) * 0.08;
        if (r.tailL) {
          r.tailL.node.rotation.y = r.tailL.rot.y + wagL;
          r.tailL.node.rotation.x = r.tailL.rot.x + speedNorm * 0.14 + bobL;
        }
        if (r.tailR) {
          r.tailR.node.rotation.y = r.tailR.rot.y - wagR;
          r.tailR.node.rotation.x = r.tailR.rot.x + speedNorm * 0.14 + bobR;
        }
      }
    }
  }
}
