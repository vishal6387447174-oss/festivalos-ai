"use client";

import React, { useEffect, useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";

export type HumanCategory =
  | "attendee"
  | "volunteer"
  | "organizer"
  | "security"
  | "tech"
  | "hospitality"
  | "speaker"
  | "emergency";

export type CrowdDisplayMode = "individuals" | "density" | "flow";
export type GraphicsQuality = "low" | "medium" | "high" | "ultra";

interface AgentSpec {
  id: number;
  category: HumanCategory;
  behavior: "walk" | "gather" | "converse" | "stationed";
  baseX: number;
  baseZ: number;
  targetX: number;
  targetZ: number;
  rotY: number;
  speed: number;
  phase: number;
  heightScale: number;
  torsoColor: string;
  pantsColor: string;
  skinColor: string;
  hairColor: string;
  badgeColor: string;
  hasBadge: boolean;
}

const ATTENDEE_TOPS = ["#334155", "#475569", "#1e3a5f", "#4b5563", "#57534e", "#3f3f46", "#312e81", "#0f766e", "#7c2d12"];
const PANTS_COLORS = ["#0f172a", "#1e293b", "#27272a", "#334155", "#292524"];
const SKIN_TONES = ["#e8be96", "#d4a373", "#c68642", "#8d5524", "#f1c27d", "#b57c52"];
const HAIR_TONES = ["#18181b", "#27201c", "#3f2c22", "#4a3728", "#0f172a"];

function rolePalette(cat: HumanCategory, idx: number): { torso: string; pants: string; badge: string; hasBadge: boolean } {
  switch (cat) {
    case "volunteer":
      return { torso: "#0891b2", pants: "#0f172a", badge: "#e0f2fe", hasBadge: true };
    case "organizer":
      return { torso: "#1e3a8a", pants: "#0f172a", badge: "#facc15", hasBadge: true };
    case "security":
      return { torso: "#111827", pants: "#090d16", badge: "#fde047", hasBadge: true };
    case "tech":
      return { torso: "#475569", pants: "#18181b", badge: "#38bdf8", hasBadge: true };
    case "hospitality":
      return { torso: "#881337", pants: "#1e293b", badge: "#fda4af", hasBadge: true };
    case "speaker":
      return { torso: "#312e81", pants: "#111827", badge: "#c084fc", hasBadge: true };
    case "emergency":
      return { torso: "#dc2626", pants: "#111827", badge: "#ffffff", hasBadge: true };
    default:
      return {
        torso: ATTENDEE_TOPS[idx % ATTENDEE_TOPS.length],
        pants: PANTS_COLORS[idx % PANTS_COLORS.length],
        badge: "#94a3b8",
        hasBadge: false,
      };
  }
}

export function CrowdHumanSystem({
  venues,
  displayMode = "individuals",
  quality = "high",
}: {
  venues: any[];
  displayMode?: CrowdDisplayMode;
  quality?: GraphicsQuality;
}) {
  const maxAgents = quality === "ultra" ? 320 : quality === "high" ? 230 : quality === "medium" ? 150 : 90;

  const { agents, obstacles } = useMemo(() => {
    const list: AgentSpec[] = [];
    const obs: { minX: number; maxX: number; minZ: number; maxZ: number }[] = [];
    for (const v of venues || []) {
      const [px, , pz] = v.position;
      const [dw, , dd] = v.dimensions;
      obs.push({
        minX: px - dw * 0.54 - 1.4,
        maxX: px + dw * 0.54 + 1.4,
        minZ: pz - dd * 0.54 - 1.4,
        maxZ: pz + dd * 0.54 + 1.4,
      });
    }

    let id = 0;
    const pushAgent = (
      category: HumanCategory,
      behavior: AgentSpec["behavior"],
      bx: number,
      bz: number,
      tx: number,
      tz: number,
      rotY: number
    ) => {
      if (list.length >= maxAgents) return;
      const pal = rolePalette(category, id);
      list.push({
        id,
        category,
        behavior,
        baseX: bx,
        baseZ: bz,
        targetX: tx,
        targetZ: tz,
        rotY,
        speed: 1.05 + (id % 7) * 0.14,
        phase: (id * 1.37) % (Math.PI * 2),
        heightScale: 0.94 + (id % 5) * 0.03,
        torsoColor: pal.torso,
        pantsColor: pal.pants,
        skinColor: SKIN_TONES[id % SKIN_TONES.length],
        hairColor: HAIR_TONES[id % HAIR_TONES.length],
        badgeColor: pal.badge,
        hasBadge: pal.hasBadge,
      });
      id++;
    };

    // 1. Operational Personnel & Gathering Attendees per Venue
    for (const v of venues || []) {
      const [px, , pz] = v.position;
      const [dw, , dd] = v.dimensions;
      const frontZ = pz + dd * 0.5 + 3.2;

      if (v.status !== "open") {
        // Closed venue: Security + Emergency cordons outside entrance
        pushAgent("security", "stationed", px - 2.4, frontZ, px - 2.4, frontZ, 0);
        pushAgent("security", "stationed", px + 2.4, frontZ, px + 2.4, frontZ, 0);
        pushAgent("emergency", "stationed", px, frontZ + 1.6, px, frontZ + 1.6, 0.2);
        continue;
      }

      // Volunteers at entrances
      const volCount = Math.min(4, Math.max(1, v.volunteer_shifts_assigned || 2));
      for (let j = 0; j < volCount; j++) {
        const ox = (j - (volCount - 1) / 2) * 1.8;
        pushAgent("volunteer", "stationed", px + ox, frontZ, px + ox, frontZ, 0);
      }

      // Organizer, Security, Tech, Speaker & Hospitality roles
      pushAgent("organizer", "stationed", px + dw * 0.36, frontZ - 0.5, px + dw * 0.36, frontZ - 0.5, -0.35);
      pushAgent("security", "stationed", px - dw * 0.36, frontZ - 0.5, px - dw * 0.36, frontZ - 0.5, 0.35);
      if (v.is_outdoor) {
        pushAgent("tech", "stationed", px + 2.2, pz + dd * 0.36 + 1.8, px + 2.2, pz + dd * 0.36 + 1.8, Math.PI);
      }
      if ((v.events || []).length > 0) {
        pushAgent("speaker", "converse", px - 1.2, frontZ + 2.2, px - 1.2, frontZ + 2.2, 0.8);
      }

      // Gathering attendees around open venue plaza / stage
      const gatherCount = Math.min(14, Math.max(3, Math.round((v.live_occupancy || 0) / 85)));
      for (let k = 0; k < gatherCount; k++) {
        const ang = (k / gatherCount) * Math.PI * 1.5 - Math.PI * 0.75 + (v.id * 0.2);
        const r = Math.max(dw, dd) * 0.56 + 2.4 + (k % 3) * 1.4;
        const gx = px + Math.sin(ang) * r;
        const gz = pz + Math.cos(ang) * r;
        pushAgent("attendee", v.is_outdoor ? "gather" : "converse", gx, gz, gx, gz, Math.atan2(px - gx, pz - gz));
      }
    }

    // 2. Food Court & Registration Hospitality Staff
    pushAgent("hospitality", "stationed", -12, 16.5, -12, 16.5, 0);
    pushAgent("hospitality", "stationed", -10, 16.5, -10, 16.5, 0);
    pushAgent("hospitality", "stationed", 16, 16.5, 16, 16.5, -0.3);
    pushAgent("emergency", "stationed", 34, -19.5, 34, -19.5, 0.5);

    // 3. Conversation Clusters on Central Plaza
    const clusters: [number, number][] = [[-16, -2], [14, -4], [-4, 15], [8, 12]];
    clusters.forEach(([cx, cz], ci) => {
      for (let m = 0; m < 3; m++) {
        const a = (m / 3) * Math.PI * 2 + ci;
        const px = cx + Math.cos(a) * 1.25;
        const pz = cz + Math.sin(a) * 1.25;
        pushAgent("attendee", "converse", px, pz, px, pz, Math.atan2(cx - px, cz - pz));
      }
    });

    // 4. Pathway Walkers moving naturally along East-West Boulevard & North-South Promenade
    const openVenues = (venues || []).filter((v) => v.status === "open");
    const walkerTargetCount = Math.max(24, maxAgents - list.length);
    for (let w = 0; w < walkerTargetCount && list.length < maxAgents; w++) {
      const onEW = w % 2 === 0;
      const bx = onEW ? -75 + (w * 11) % 150 : -6 + ((w % 3) - 1) * 1.8;
      const bz = onEW ? 2.5 + ((w % 5) - 2) * 1.4 : -58 + (w * 9) % 116;
      const destV = openVenues.length > 0 ? openVenues[w % openVenues.length] : null;
      const tx = onEW ? -bx * 0.85 : (destV ? destV.position[0] : bx);
      const tz = onEW ? bz : -bz * 0.85;
      pushAgent("attendee", "walk", bx, bz, tx, tz, Math.atan2(tx - bx, tz - bz));
    }

    return { agents: list, obstacles: obs };
  }, [venues, maxAgents]);

  // Instanced Mesh Refs for Articulated Human Parts (Grounded at y=0)
  const leftLegRef = useRef<THREE.InstancedMesh>(null);
  const rightLegRef = useRef<THREE.InstancedMesh>(null);
  const torsoRef = useRef<THREE.InstancedMesh>(null);
  const leftArmRef = useRef<THREE.InstancedMesh>(null);
  const rightArmRef = useRef<THREE.InstancedMesh>(null);
  const headRef = useRef<THREE.InstancedMesh>(null);
  const hairRef = useRef<THREE.InstancedMesh>(null);
  const badgeRef = useRef<THREE.InstancedMesh>(null);
  const densityRef = useRef<THREE.InstancedMesh>(null);
  const flowRef = useRef<THREE.InstancedMesh>(null);

  const dummy = useMemo(() => new THREE.Object3D(), []);

  // Initialize per-instance colors once
  useEffect(() => {
    const col = new THREE.Color();
    agents.forEach((a, i) => {
      col.set(a.pantsColor);
      leftLegRef.current?.setColorAt(i, col);
      rightLegRef.current?.setColorAt(i, col);
      col.set(a.torsoColor);
      torsoRef.current?.setColorAt(i, col);
      leftArmRef.current?.setColorAt(i, col);
      rightArmRef.current?.setColorAt(i, col);
      col.set(a.skinColor);
      headRef.current?.setColorAt(i, col);
      col.set(a.hairColor);
      hairRef.current?.setColorAt(i, col);
      col.set(a.badgeColor);
      badgeRef.current?.setColorAt(i, col);
    });
    [leftLegRef, rightLegRef, torsoRef, leftArmRef, rightArmRef, headRef, hairRef, badgeRef].forEach((r) => {
      if (r.current?.instanceColor) r.current.instanceColor.needsUpdate = true;
    });
  }, [agents]);

  // Mutable live positions for smooth walking & obstacle avoidance
  const livePos = useRef<{ x: number; z: number; dir: number; rotY: number }[]>([]);
  useEffect(() => {
    livePos.current = agents.map((a) => ({ x: a.baseX, z: a.baseZ, dir: 1, rotY: a.rotY }));
  }, [agents]);

  useFrame(({ clock }, delta) => {
    const t = clock.getElapsedTime();
    const dt = Math.min(delta, 0.05);

    agents.forEach((a, i) => {
      const st = livePos.current[i];
      if (!st) return;

      let stride = 0;
      if (a.behavior === "walk") {
        const destX = st.dir > 0 ? a.targetX : a.baseX;
        const destZ = st.dir > 0 ? a.targetZ : a.baseZ;
        const dx = destX - st.x;
        const dz = destZ - st.z;
        const dist = Math.hypot(dx, dz);
        if (dist < 1.5) {
          st.dir *= -1;
        } else {
          const nx = st.x + (dx / dist) * a.speed * dt;
          const nz = st.z + (dz / dist) * a.speed * dt;
          // Obstacle avoidance: never step inside venue AABBs
          const blocked = obstacles.some((o) => nx > o.minX && nx < o.maxX && nz > o.minZ && nz < o.maxZ);
          if (!blocked) {
            st.x = nx;
            st.z = nz;
          } else {
            st.dir *= -1;
          }
          st.rotY = Math.atan2(dx, dz);
        }
        stride = Math.sin(t * a.speed * 4.2 + a.phase) * 0.36;
      } else if (a.behavior === "converse") {
        stride = Math.sin(t * 1.4 + a.phase) * 0.04;
      }

      const hs = a.heightScale;

      if (displayMode === "density") {
        dummy.position.set(st.x, 0.9, st.z);
        dummy.rotation.set(0, 0, 0);
        dummy.scale.set(1, 1, 1);
        dummy.updateMatrix();
        densityRef.current?.setMatrixAt(i, dummy.matrix);
        return;
      }

      if (displayMode === "flow") {
        dummy.position.set(st.x, 0.45, st.z);
        dummy.rotation.set(Math.PI / 2, st.rotY, 0);
        dummy.scale.set(1, 1, 1);
        dummy.updateMatrix();
        flowRef.current?.setMatrixAt(i, dummy.matrix);
        return;
      }

      const cosR = Math.cos(st.rotY);
      const sinR = Math.sin(st.rotY);
      const place = (lx: number, ly: number, lz: number, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => {
        dummy.position.set(st.x + lx * cosR + lz * sinR, ly * hs, st.z - lx * sinR + lz * cosR);
        dummy.rotation.set(rx, st.rotY + ry, rz);
        dummy.scale.set(sx * hs, sy * hs, sz * hs);
        dummy.updateMatrix();
      };

      // Left & Right Legs (grounded at y=0, center at 0.43)
      place(-0.1, 0.43, stride * 0.28, stride, 0, 0);
      leftLegRef.current?.setMatrixAt(i, dummy.matrix);
      place(0.1, 0.43, -stride * 0.28, -stride, 0, 0);
      rightLegRef.current?.setMatrixAt(i, dummy.matrix);

      // Anatomical Torso
      place(0, 1.15, 0);
      torsoRef.current?.setMatrixAt(i, dummy.matrix);

      // Left & Right Arms (counter-swinging)
      place(-0.26, 1.13, -stride * 0.25, -stride * 0.85, 0, 0.06);
      leftArmRef.current?.setMatrixAt(i, dummy.matrix);
      place(0.26, 1.13, stride * 0.25, stride * 0.85, 0, -0.06);
      rightArmRef.current?.setMatrixAt(i, dummy.matrix);

      // Head & Hair/Cap
      const headBob = Math.abs(stride) * 0.04;
      place(0, 1.62 + headBob, 0, a.behavior === "converse" ? Math.sin(t * 2 + a.phase) * 0.06 : 0);
      headRef.current?.setMatrixAt(i, dummy.matrix);
      place(0, 1.67 + headBob, -0.015);
      hairRef.current?.setMatrixAt(i, dummy.matrix);

      // ID Badge / Vest Credential on Chest
      if (a.hasBadge) {
        place(0.08, 1.24, 0.13);
      } else {
        place(0, -5, 0, 0, 0, 0, 0.001, 0.001, 0.001);
      }
      badgeRef.current?.setMatrixAt(i, dummy.matrix);
    });

    if (displayMode === "density" && densityRef.current) {
      densityRef.current.instanceMatrix.needsUpdate = true;
      return;
    }
    if (displayMode === "flow" && flowRef.current) {
      flowRef.current.instanceMatrix.needsUpdate = true;
      return;
    }
    [leftLegRef, rightLegRef, torsoRef, leftArmRef, rightArmRef, headRef, hairRef, badgeRef].forEach((r) => {
      if (r.current) r.current.instanceMatrix.needsUpdate = true;
    });
  });

  if (agents.length === 0) return null;

  if (displayMode === "density") {
    return (
      <instancedMesh ref={densityRef} args={[undefined, undefined, agents.length]} frustumCulled>
        <cylinderGeometry args={[0.35, 0.55, 1.6, 12]} />
        <meshStandardMaterial color="#06b6d4" emissive="#0284c7" emissiveIntensity={0.6} transparent opacity={0.75} />
      </instancedMesh>
    );
  }

  if (displayMode === "flow") {
    return (
      <instancedMesh ref={flowRef} args={[undefined, undefined, agents.length]} frustumCulled>
        <coneGeometry args={[0.35, 1.1, 8]} />
        <meshStandardMaterial color="#38bdf8" emissive="#0ea5e9" emissiveIntensity={0.8} />
      </instancedMesh>
    );
  }

  return (
    <group>
      <instancedMesh ref={leftLegRef} args={[undefined, undefined, agents.length]} castShadow frustumCulled>
        <cylinderGeometry args={[0.075, 0.065, 0.86, 8]} />
        <meshStandardMaterial roughness={0.85} />
      </instancedMesh>
      <instancedMesh ref={rightLegRef} args={[undefined, undefined, agents.length]} castShadow frustumCulled>
        <cylinderGeometry args={[0.075, 0.065, 0.86, 8]} />
        <meshStandardMaterial roughness={0.85} />
      </instancedMesh>
      <instancedMesh ref={torsoRef} args={[undefined, undefined, agents.length]} castShadow frustumCulled>
        <cylinderGeometry args={[0.21, 0.16, 0.6, 10]} />
        <meshStandardMaterial roughness={0.72} />
      </instancedMesh>
      <instancedMesh ref={leftArmRef} args={[undefined, undefined, agents.length]} castShadow frustumCulled>
        <cylinderGeometry args={[0.055, 0.045, 0.56, 8]} />
        <meshStandardMaterial roughness={0.75} />
      </instancedMesh>
      <instancedMesh ref={rightArmRef} args={[undefined, undefined, agents.length]} castShadow frustumCulled>
        <cylinderGeometry args={[0.055, 0.045, 0.56, 8]} />
        <meshStandardMaterial roughness={0.75} />
      </instancedMesh>
      <instancedMesh ref={headRef} args={[undefined, undefined, agents.length]} castShadow frustumCulled>
        <sphereGeometry args={[0.135, 12, 12]} />
        <meshStandardMaterial roughness={0.65} />
      </instancedMesh>
      <instancedMesh ref={hairRef} args={[undefined, undefined, agents.length]} frustumCulled>
        <sphereGeometry args={[0.142, 10, 8, 0, Math.PI * 2, 0, Math.PI * 0.58]} />
        <meshStandardMaterial roughness={0.88} />
      </instancedMesh>
      <instancedMesh ref={badgeRef} args={[undefined, undefined, agents.length]} frustumCulled>
        <boxGeometry args={[0.09, 0.12, 0.02]} />
        <meshStandardMaterial roughness={0.25} metalness={0.3} />
      </instancedMesh>
    </group>
  );
}
