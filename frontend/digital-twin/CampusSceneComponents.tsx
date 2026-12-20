"use client";

import React, { Suspense, useEffect, useMemo, useRef } from "react";
import { useFrame, useThree } from "@react-three/fiber";
import { Html, Line, OrbitControls, useGLTF } from "@react-three/drei";
import * as THREE from "three";
import { generateCampusTreePlacements, ProceduralPBRTextures } from "./texturesAndEnvironment";

export type CameraMode =
  | "aerial"
  | "free"
  | "first_person"
  | "third_person"
  | "venue"
  | "stage"
  | "crowd";

export function GlbAsset({ url, scale = 1, position = [0, 0, 0], rotation = [0, 0, 0] }: {
  url: string;
  scale?: number | [number, number, number];
  position?: [number, number, number];
  rotation?: [number, number, number];
}) {
  const { scene } = useGLTF(url);
  const cloned = useMemo(() => {
    const c = scene.clone(true);
    c.traverse((obj: any) => {
      if (obj.isMesh) {
        obj.castShadow = true;
        obj.receiveShadow = true;
        obj.frustumCulled = true;
      }
    });
    return c;
  }, [scene]);
  const sc: [number, number, number] = Array.isArray(scale) ? scale : [scale, scale, scale];
  return <primitive object={cloned} position={position} rotation={rotation} scale={sc} />;
}

export function CameraRig({
  preset,
  cameraMode,
}: {
  preset: { position: [number, number, number]; target: [number, number, number] } | null;
  cameraMode: CameraMode;
}) {
  const { camera } = useThree();
  const controlsRef = useRef<any>(null);
  const desiredPos = useRef<THREE.Vector3 | null>(null);
  const desiredTarget = useRef<THREE.Vector3 | null>(null);
  const keys = useRef<Record<string, boolean>>({});

  useEffect(() => {
    if (preset) {
      desiredPos.current = new THREE.Vector3(...preset.position);
      desiredTarget.current = new THREE.Vector3(...preset.target);
    }
  }, [preset]);

  useEffect(() => {
    const down = (e: KeyboardEvent) => { keys.current[e.key.toLowerCase()] = true; };
    const up = (e: KeyboardEvent) => { keys.current[e.key.toLowerCase()] = false; };
    window.addEventListener("keydown", down);
    window.addEventListener("keyup", up);
    return () => {
      window.removeEventListener("keydown", down);
      window.removeEventListener("keyup", up);
    };
  }, []);

  useFrame((_, delta) => {
    if (desiredPos.current && desiredTarget.current) {
      camera.position.lerp(desiredPos.current, 0.085);
      if (controlsRef.current) {
        controlsRef.current.target.lerp(desiredTarget.current, 0.085);
        controlsRef.current.update();
      }
      if (camera.position.distanceTo(desiredPos.current) < 0.55) {
        desiredPos.current = null;
      }
    }

    const speed = (cameraMode === "first_person" ? 16 : cameraMode === "third_person" ? 22 : 38) * delta;
    const fwd = new THREE.Vector3();
    camera.getWorldDirection(fwd);
    fwd.y = 0;
    if (fwd.lengthSq() > 0.001) fwd.normalize();
    const right = new THREE.Vector3().crossVectors(fwd, new THREE.Vector3(0, 1, 0)).normalize();

    const move = new THREE.Vector3();
    if (keys.current["w"] || keys.current["arrowup"]) move.add(fwd);
    if (keys.current["s"] || keys.current["arrowdown"]) move.sub(fwd);
    if (keys.current["d"] || keys.current["arrowright"]) move.add(right);
    if (keys.current["a"] || keys.current["arrowleft"]) move.sub(right);

    if (move.lengthSq() > 0) {
      move.normalize().multiplyScalar(speed);
      camera.position.add(move);
      if (cameraMode === "first_person") camera.position.y = 1.75;
      if (controlsRef.current) {
        controlsRef.current.target.add(move);
        if (cameraMode === "first_person") controlsRef.current.target.y = 1.7;
        controlsRef.current.update();
      }
    }
  });

  return (
    <OrbitControls
      ref={controlsRef}
      enableDamping
      dampingFactor={0.07}
      maxPolarAngle={cameraMode === "first_person" ? Math.PI * 0.54 : Math.PI / 2.05}
      minDistance={cameraMode === "first_person" ? 1.5 : 10}
      maxDistance={cameraMode === "first_person" ? 24 : 240}
    />
  );
}

export function WeatherParticles({ weather }: { weather: string }) {
  const pointsRef = useRef<THREE.Points>(null);
  const count = weather === "severe_storm" ? 2200 : 1000;
  const positions = useMemo(() => {
    const arr = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      arr[i * 3] = (Math.random() - 0.5) * 200;
      arr[i * 3 + 1] = Math.random() * 75;
      arr[i * 3 + 2] = (Math.random() - 0.5) * 160;
    }
    return arr;
  }, [count]);

  useFrame((_, delta) => {
    if (!pointsRef.current) return;
    const attr = pointsRef.current.geometry.attributes.position as THREE.BufferAttribute;
    const speed = weather === "severe_storm" ? 62 : 36;
    for (let i = 0; i < count; i++) {
      let y = attr.getY(i) - speed * delta;
      if (y < 0) y = 72;
      attr.setY(i, y);
    }
    attr.needsUpdate = true;
  });

  if (weather === "clear") return null;
  return (
    <points ref={pointsRef} frustumCulled>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" args={[positions, 3]} />
      </bufferGeometry>
      <pointsMaterial color="#bae6fd" size={0.32} transparent opacity={0.62} />
    </points>
  );
}

export function InstancedBotanicalTrees() {
  const trees = useMemo(() => generateCampusTreePlacements(), []);
  const trunkRef = useRef<THREE.InstancedMesh>(null);
  const crownARef = useRef<THREE.InstancedMesh>(null);
  const crownBRef = useRef<THREE.InstancedMesh>(null);

  useEffect(() => {
    const dummy = new THREE.Object3D();
    trees.forEach((t, i) => {
      dummy.position.set(t.x, 1.5 * t.scale, t.z);
      dummy.rotation.set(0, t.rotY, 0);
      dummy.scale.set(t.scale, t.scale, t.scale);
      dummy.updateMatrix();
      trunkRef.current?.setMatrixAt(i, dummy.matrix);

      dummy.position.set(t.x, 4.1 * t.scale, t.z);
      dummy.scale.set(1.15 * t.scale, 1.35 * t.scale, 1.15 * t.scale);
      dummy.updateMatrix();
      crownARef.current?.setMatrixAt(i, dummy.matrix);

      dummy.position.set(t.x + 0.65 * t.scale, 5.1 * t.scale, t.z - 0.45 * t.scale);
      dummy.scale.set(0.82 * t.scale, 1.0 * t.scale, 0.82 * t.scale);
      dummy.updateMatrix();
      crownBRef.current?.setMatrixAt(i, dummy.matrix);
    });
    if (trunkRef.current) trunkRef.current.instanceMatrix.needsUpdate = true;
    if (crownARef.current) crownARef.current.instanceMatrix.needsUpdate = true;
    if (crownBRef.current) crownBRef.current.instanceMatrix.needsUpdate = true;
  }, [trees]);

  return (
    <group>
      <instancedMesh ref={trunkRef} args={[undefined, undefined, trees.length]} castShadow receiveShadow frustumCulled>
        <cylinderGeometry args={[0.18, 0.3, 3.0, 8]} />
        <meshStandardMaterial color="#4a3728" roughness={0.9} />
      </instancedMesh>
      <instancedMesh ref={crownARef} args={[undefined, undefined, trees.length]} castShadow receiveShadow frustumCulled>
        <dodecahedronGeometry args={[1.65, 1]} />
        <meshStandardMaterial color="#274734" roughness={0.86} />
      </instancedMesh>
      <instancedMesh ref={crownBRef} args={[undefined, undefined, trees.length]} castShadow receiveShadow frustumCulled>
        <dodecahedronGeometry args={[1.25, 1]} />
        <meshStandardMaterial color="#315941" roughness={0.84} />
      </instancedMesh>
    </group>
  );
}

function ParkedVehiclesAndShuttles({ isNight }: { isNight: boolean }) {
  const cars = useMemo(() => [
    { x: -64, z: 18, color: "#1e293b", isShuttle: false },
    { x: -58, z: 18, color: "#334155", isShuttle: false },
    { x: -52, z: 18, color: "#475569", isShuttle: false },
    { x: -46, z: 18, color: "#0f766e", isShuttle: false },
    { x: -64, z: 24, color: "#3f3f46", isShuttle: false },
    { x: -58, z: 24, color: "#1e3a8a", isShuttle: false },
    { x: -34, z: 2.5, color: "#0284c7", isShuttle: true },
    { x: 28, z: 2.5, color: "#0284c7", isShuttle: true },
  ], []);
  return (
    <group>
      {cars.map((c, idx) => (
        <group key={idx} position={[c.x, 0, c.z]}>
          {c.isShuttle ? (
            <>
              <mesh position={[0, 1.35, 0]} castShadow receiveShadow>
                <boxGeometry args={[7.2, 2.2, 2.5]} />
                <meshStandardMaterial color={c.color} metalness={0.35} roughness={0.35} />
              </mesh>
              <mesh position={[1.8, 1.6, 0]}>
                <boxGeometry args={[3.4, 0.9, 2.54]} />
                <meshStandardMaterial color="#0f172a" metalness={0.8} roughness={0.12} />
              </mesh>
              {isNight && <pointLight position={[3.8, 0.9, 0]} intensity={6} distance={14} color="#fef08a" />}
            </>
          ) : (
            <>
              <mesh position={[0, 0.55, 0]} castShadow receiveShadow>
                <boxGeometry args={[4.2, 0.72, 1.9]} />
                <meshStandardMaterial color={c.color} metalness={0.55} roughness={0.28} />
              </mesh>
              <mesh position={[-0.2, 1.05, 0]} castShadow>
                <boxGeometry args={[2.2, 0.55, 1.65]} />
                <meshStandardMaterial color="#0f172a" metalness={0.85} roughness={0.1} />
              </mesh>
            </>
          )}
        </group>
      ))}
    </group>
  );
}

export function CampusGroundAndInfrastructure({
  textures,
  isNight,
  weather = "clear",
}: {
  textures: ProceduralPBRTextures;
  isNight: boolean;
  weather?: string;
}) {
  const isWet = weather !== "clear";
  const lightPositions: [number, number, number][] = useMemo(
    () => [
      [-52, 0, -5], [-26, 0, -5], [26, 0, -5], [52, 0, -5],
      [-52, 0, 10], [-26, 0, 10], [26, 0, 10], [52, 0, 10],
      [-10, 0, -28], [10, 0, -28], [-10, 0, 26], [10, 0, 26],
    ],
    []
  );
  return (
    <group>
      {/* Landscaped Campus Turf */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.05, 0]} receiveShadow>
        <planeGeometry args={[280, 240]} />
        <meshStandardMaterial map={textures.lawnMap} roughness={isWet ? 0.55 : 0.92} metalness={0.02} />
      </mesh>
      {/* Central Architectural Travertine Plaza (Wet sheen when raining) */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, -4]} receiveShadow>
        <boxGeometry args={[56, 46, 0.14]} />
        <meshStandardMaterial map={textures.paverMap} roughness={isWet ? 0.22 : 0.72} metalness={isWet ? 0.25 : 0.08} />
      </mesh>
      {/* Reflecting Water Pool & Fountain */}
      <mesh position={[0, 0.18, 2]} receiveShadow>
        <boxGeometry args={[14, 0.36, 6]} />
        <meshStandardMaterial map={textures.concreteMap} roughness={0.6} />
      </mesh>
      <mesh position={[0, 0.32, 2]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[12.8, 4.8]} />
        <meshPhysicalMaterial color="#0c4a6e" roughness={0.06} metalness={0.35} reflectivity={0.92} />
      </mesh>
      {/* Primary Asphalt East-West Boulevard */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.03, 2.5]} receiveShadow>
        <planeGeometry args={[190, 9.2]} />
        <meshStandardMaterial map={textures.asphaltMap} roughness={isWet ? 0.24 : 0.82} metalness={isWet ? 0.22 : 0.05} />
      </mesh>
      {/* Primary Asphalt North-South Promenade */}
      <mesh rotation={[-Math.PI / 2, 0, Math.PI / 2]} position={[-6, 0.035, 0]} receiveShadow>
        <planeGeometry args={[145, 8.0]} />
        <meshStandardMaterial map={textures.asphaltMap} roughness={isWet ? 0.24 : 0.82} metalness={isWet ? 0.22 : 0.05} />
      </mesh>
      {/* West Campus Visitor & Staff Parking Apron */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-56, 0.025, 21]} receiveShadow>
        <planeGeometry args={[32, 16]} />
        <meshStandardMaterial map={textures.asphaltMap} roughness={isWet ? 0.26 : 0.84} />
      </mesh>
      {/* Landscaped Flowerbed Planters along Central Plaza */}
      {[[-20, 12], [20, 12], [-20, -18], [20, -18]].map(([fx, fz], i) => (
        <group key={i} position={[fx, 0.25, fz]}>
          <mesh receiveShadow castShadow>
            <boxGeometry args={[5.5, 0.5, 2.2]} />
            <meshStandardMaterial map={textures.concreteMap} roughness={0.7} />
          </mesh>
          <mesh position={[0, 0.35, 0]}>
            <boxGeometry args={[5.0, 0.3, 1.8]} />
            <meshStandardMaterial color="#166534" roughness={0.85} />
          </mesh>
          <mesh position={[0, 0.55, 0]}>
            <boxGeometry args={[4.6, 0.14, 1.4]} />
            <meshStandardMaterial color={i % 2 === 0 ? "#f43f5e" : "#f59e0b"} roughness={0.7} />
          </mesh>
        </group>
      ))}
      {/* Festival Entrance Arch & Digital Welcome Banner */}
      <group position={[-6, 0, 32]}>
        <mesh position={[-5.2, 3.2, 0]} castShadow><boxGeometry args={[0.7, 6.4, 0.7]} /><meshStandardMaterial color="#1e293b" metalness={0.7} roughness={0.3} /></mesh>
        <mesh position={[5.2, 3.2, 0]} castShadow><boxGeometry args={[0.7, 6.4, 0.7]} /><meshStandardMaterial color="#1e293b" metalness={0.7} roughness={0.3} /></mesh>
        <mesh position={[0, 6.2, 0]} castShadow><boxGeometry args={[11.4, 1.1, 0.8]} /><meshStandardMaterial color="#0f172a" metalness={0.6} roughness={0.3} /></mesh>
        <mesh position={[0, 6.2, 0.42]}><planeGeometry args={[10.4, 0.75]} /><meshStandardMaterial color="#0284c7" emissive="#0ea5e9" emissiveIntensity={isNight ? 1.4 : 0.45} /></mesh>
      </group>
      {/* GLB Food Court, Registration & Medical Kiosks */}
      <Suspense fallback={null}>
        <GlbAsset url="/models/festival_command_booth.glb" position={[-12, 0.08, 14]} scale={1.15} />
        <GlbAsset url="/models/festival_command_booth.glb" position={[16, 0.08, 14]} rotation={[0, -0.35, 0]} scale={1.08} />
        <GlbAsset url="/models/festival_command_booth.glb" position={[34, 0.08, -22]} rotation={[0, 0.5, 0]} scale={1.0} />
      </Suspense>
      {/* GLB Architectural Street Light Masts */}
      <Suspense fallback={null}>
        {lightPositions.map((pos, idx) => (
          <group key={idx} position={pos}>
            <GlbAsset url="/models/campus_light_mast.glb" scale={0.95} />
            {isNight && <pointLight position={[0, 6.4, 0]} intensity={14} distance={24} color="#fde68a" />}
          </group>
        ))}
      </Suspense>
      <ParkedVehiclesAndShuttles isNight={isNight} />
      <InstancedBotanicalTrees />
    </group>
  );
}

export function RelocationArc({ movement, proposed = false }: { movement: any; proposed?: boolean }) {
  const from = movement.from_pos || [0, 0, 0];
  const to = movement.to_pos || [0, 0, 0];
  const height = proposed ? 19 : 14;
  const mid: [number, number, number] = [
    (from[0] + to[0]) / 2,
    Math.max(from[1], to[1]) + height,
    (from[2] + to[2]) / 2,
  ];
  const points = useMemo(() => {
    const curve = new THREE.QuadraticBezierCurve3(
      new THREE.Vector3(from[0], 4.0, from[2]),
      new THREE.Vector3(mid[0], mid[1], mid[2]),
      new THREE.Vector3(to[0], 4.0, to[2])
    );
    return curve.getPoints(32).map((pt) => [pt.x, pt.y, pt.z] as [number, number, number]);
  }, [from, to, mid]);

  const color = proposed ? "#facc15" : "#c084fc";
  return (
    <group>
      <Line points={points} color={color} lineWidth={proposed ? 2.6 : 3.2} dashed={proposed} dashSize={1.6} gapSize={0.9} />
      <mesh position={[to[0], 4.6, to[2]]}>
        <coneGeometry args={[0.95, 2.2, 10]} />
        <meshStandardMaterial color={color} emissive={color} emissiveIntensity={1.4} />
      </mesh>
      <Html position={[mid[0], mid[1] + 1.2, mid[2]]} center distanceFactor={98} zIndexRange={[10, 0]}>
        <div
          className={`px-2 py-0.5 rounded border text-[9px] font-mono whitespace-nowrap shadow-lg ${
            proposed
              ? "bg-amber-950/92 border-yellow-400 text-yellow-200"
              : "bg-violet-950/92 border-violet-400 text-violet-200"
          }`}
        >
          {proposed ? "[PROPOSED] " : "[APPROVED] "}
          {movement.event_code}: {movement.from_venue_code} -&gt; {movement.to_venue_code}
        </div>
      </Html>
    </group>
  );
}
