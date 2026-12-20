"use client";

import * as THREE from "three";

export interface ProceduralPBRTextures {
  asphaltMap: THREE.CanvasTexture;
  paverMap: THREE.CanvasTexture;
  lawnMap: THREE.CanvasTexture;
  curtainWallDay: THREE.CanvasTexture;
  curtainWallNight: THREE.CanvasTexture;
  concreteMap: THREE.CanvasTexture;
}

function makeCanvas(w: number, h: number): [HTMLCanvasElement, CanvasRenderingContext2D] {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const ctx = c.getContext("2d")!;
  return [c, ctx];
}

function finalizeTex(c: HTMLCanvasElement, repeatX: number, repeatY: number): THREE.CanvasTexture {
  const t = new THREE.CanvasTexture(c);
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(repeatX, repeatY);
  t.anisotropy = 8;
  t.colorSpace = THREE.SRGBColorSpace;
  t.needsUpdate = true;
  return t;
}

export function createArchitecturalTextures(): ProceduralPBRTextures {
  // 1. Architectural Travertine / Concrete Plaza Pavers
  const [pc, pctx] = makeCanvas(512, 512);
  pctx.fillStyle = "#5f6874";
  pctx.fillRect(0, 0, 512, 512);
  const tile = 64;
  for (let y = 0; y < 512; y += tile) {
    for (let x = 0; x < 512; x += tile) {
      const shade = 86 + (((x * 13 + y * 7) % 19) - 9);
      pctx.fillStyle = `rgb(${shade}, ${shade + 6}, ${shade + 14})`;
      pctx.fillRect(x + 2, y + 2, tile - 4, tile - 4);
      pctx.strokeStyle = "rgba(18,24,34,0.35)";
      pctx.lineWidth = 2;
      pctx.strokeRect(x + 1, y + 1, tile - 2, tile - 2);
    }
  }
  const paverMap = finalizeTex(pc, 14, 14);

  // 2. Asphalt Road Texture with subtle aggregate & dashed lane markings
  const [ac, actx] = makeCanvas(512, 256);
  actx.fillStyle = "#262c36";
  actx.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 3200; i++) {
    const rx = (i * 97) % 512;
    const ry = (i * 53) % 256;
    const v = 32 + (i % 24);
    actx.fillStyle = `rgb(${v},${v + 3},${v + 7})`;
    actx.fillRect(rx, ry, 2, 2);
  }
  // White curb edges & center dashed lane line
  actx.fillStyle = "rgba(226,232,240,0.55)";
  actx.fillRect(0, 14, 512, 5);
  actx.fillRect(0, 237, 512, 5);
  actx.fillStyle = "rgba(250,204,21,0.75)";
  for (let x = 20; x < 512; x += 96) {
    actx.fillRect(x, 125, 48, 6);
  }
  const asphaltMap = finalizeTex(ac, 10, 1);

  // 3. Landscaped Campus Lawn Turf
  const [lc, lctx] = makeCanvas(512, 512);
  lctx.fillStyle = "#233c2e";
  lctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 5500; i++) {
    const gx = (i * 73) % 512;
    const gy = (i * 41) % 512;
    const g = 52 + (i % 28);
    lctx.fillStyle = `rgb(${Math.round(g * 0.56)}, ${g + 16}, ${Math.round(g * 0.64)})`;
    lctx.fillRect(gx, gy, 3, 2);
  }
  const lawnMap = finalizeTex(lc, 22, 18);

  // 4. Curtain-Wall Architectural Glass Facade (Day & Night interior floor glow)
  const buildCurtainWall = (night: boolean) => {
    const [gc, gctx] = makeCanvas(512, 512);
    gctx.fillStyle = night ? "#0b1322" : "#1f324a";
    gctx.fillRect(0, 0, 512, 512);
    const cols = 8;
    const rows = 6;
    const cw = 512 / cols;
    const rh = 512 / rows;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const lit = ((r * 7 + c * 11) % 5) !== 0;
        const grad = gctx.createLinearGradient(0, r * rh, 0, (r + 1) * rh);
        if (night) {
          if (lit) {
            grad.addColorStop(0, "#1c3354");
            grad.addColorStop(0.55, "#f5d08a");
            grad.addColorStop(1, "#a67c42");
          } else {
            grad.addColorStop(0, "#0c1729");
            grad.addColorStop(1, "#132238");
          }
        } else {
          grad.addColorStop(0, "#7ab3d6");
          grad.addColorStop(0.5, "#3d6a8e");
          grad.addColorStop(1, "#1e3a54");
        }
        gctx.fillStyle = grad;
        gctx.fillRect(c * cw + 4, r * rh + 6, cw - 8, rh - 14);
        // Horizontal spandrel slab
        gctx.fillStyle = "#182230";
        gctx.fillRect(c * cw, (r + 1) * rh - 8, cw, 8);
      }
    }
    // Vertical aluminum mullions
    gctx.fillStyle = "#334155";
    for (let c = 0; c <= cols; c++) {
      gctx.fillRect(c * cw - 2, 0, 4, 512);
    }
    return finalizeTex(gc, 2, 1);
  };
  const curtainWallDay = buildCurtainWall(false);
  const curtainWallNight = buildCurtainWall(true);

  // 5. Brushed Architectural Concrete Wall Texture
  const [cc, cctx] = makeCanvas(256, 256);
  cctx.fillStyle = "#3a4554";
  cctx.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 64) {
    cctx.fillStyle = "rgba(15,23,42,0.28)";
    cctx.fillRect(0, y, 256, 2);
  }
  for (let i = 0; i < 1200; i++) {
    const x = (i * 61) % 256;
    const y = (i * 29) % 256;
    const v = 54 + (i % 18);
    cctx.fillStyle = `rgba(${v},${v + 8},${v + 18},0.4)`;
    cctx.fillRect(x, y, 2, 2);
  }
  const concreteMap = finalizeTex(cc, 3, 2);

  return { asphaltMap, paverMap, lawnMap, curtainWallDay, curtainWallNight, concreteMap };
}

export interface TreePlacement {
  x: number;
  z: number;
  scale: number;
  rotY: number;
}

export function generateCampusTreePlacements(): TreePlacement[] {
  const pts: TreePlacement[] = [];
  // Tree-lined East-West Boulevard & North-South Mall + perimeter parklands
  for (let x = -78; x <= 78; x += 13) {
    if (Math.abs(x) < 12) continue;
    pts.push({ x, z: -7.5, scale: 0.9 + ((Math.abs(x) % 5) * 0.08), rotY: x * 0.4 });
    pts.push({ x: x + 4, z: 12.5, scale: 0.95 + ((Math.abs(x) % 4) * 0.07), rotY: x * 0.7 });
  }
  // Campus perimeter grove clusters
  const groves: [number, number][] = [
    [-72, -52], [-64, -56], [-56, -50], [-74, -32], [-68, 36], [-60, 44], [-52, 48],
    [-32, 48], [32, 50], [44, 46], [58, 42], [72, 34], [76, -34], [70, -48], [58, -54],
    [34, -54], [-14, -56], [14, -56],
  ];
  groves.forEach(([gx, gz], i) => {
    pts.push({ x: gx, z: gz, scale: 1.05 + (i % 3) * 0.16, rotY: i * 1.1 });
    pts.push({ x: gx + 5.2, z: gz - 3.6, scale: 0.85 + (i % 4) * 0.1, rotY: i * 2.1 });
  });
  return pts;
}

export interface HumanAgentPlacement {
  x: number;
  z: number;
  rotY: number;
  role: "attendee" | "volunteer" | "staff";
  color: string;
}

const ATTENDEE_PALETTE = ["#334155", "#475569", "#1e3a5f", "#4b5563", "#57534e", "#3f3f46", "#1e293b", "#64748b"];

export function generateCampusHumanPlacements(venues: any[]): HumanAgentPlacement[] {
  const people: HumanAgentPlacement[] = [];
  for (const v of venues || []) {
    if (v.status !== "open") continue;
    const [px, , pz] = v.position;
    const [dw, , dd] = v.dimensions;
    const baseR = Math.max(dw, dd) * 0.54;

    // Attendees proportional to live occupancy (capped for 60 FPS instancing)
    const attendeeCount = Math.min(28, Math.max(4, Math.round((v.live_occupancy || 0) / 48)));
    for (let i = 0; i < attendeeCount; i++) {
      const ang = (i / attendeeCount) * Math.PI * 2 + (v.id * 0.37);
      const r = baseR + 1.4 + (i % 4) * 1.35;
      people.push({
        x: px + Math.cos(ang) * r,
        z: pz + Math.sin(ang) * r,
        rotY: ang + Math.PI,
        role: "attendee",
        color: ATTENDEE_PALETTE[(v.id + i) % ATTENDEE_PALETTE.length],
      });
    }

    // Volunteers in high-visibility cyan/teal vests near venue entrances
    const volCount = Math.min(6, Math.max(1, v.volunteer_shifts_assigned || 2));
    for (let j = 0; j < volCount; j++) {
      const offset = (j - (volCount - 1) / 2) * 1.65;
      people.push({
        x: px + offset,
        z: pz + dd * 0.5 + 3.2,
        rotY: 0,
        role: "volunteer",
        color: "#06b6d4",
      });
    }

    // Operations Staff near command/entrance point
    people.push({
      x: px + dw * 0.42,
      z: pz + dd * 0.5 + 2.4,
      rotY: -0.4,
      role: "staff",
      color: "#f59e0b",
    });
  }
  return people;
}
