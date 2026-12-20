"use client";

import React, { Suspense, useMemo, useRef, useState } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { ContactShadows, Environment, Html, Lightformer, Line, Sky, Stars } from "@react-three/drei";
import * as THREE from "three";
import { createArchitecturalTextures, ProceduralPBRTextures } from "./texturesAndEnvironment";
import {
  CameraMode,
  CameraRig,
  CampusGroundAndInfrastructure,
  GlbAsset,
  RelocationArc,
  WeatherParticles,
} from "./CampusSceneComponents";
import { CrowdDisplayMode, CrowdHumanSystem, GraphicsQuality } from "./CrowdHumanSystem";

export interface Venue3DData {
  id: number;
  code: string;
  name: string;
  venue_type: string;
  zone: string;
  status: string;
  is_outdoor: boolean;
  is_weatherproof: boolean;
  capacity: number;
  live_occupancy: number;
  occupancy_pct: number;
  is_overcrowded: boolean;
  highlighted_by_recovery: boolean;
  crisis_impact?: "direct" | "cascading" | "nominal";
  accessibility_features: string[];
  facilities: string[];
  volunteer_shifts_assigned: number;
  allocated_equipment_types: string[];
  position: [number, number, number];
  dimensions: [number, number, number];
  color_hex: string;
  events: any[];
  active_incidents: any[];
}

export interface CampusTwinProps {
  data: any;
  selectedVenueId: number | null;
  onSelectVenue: (v: Venue3DData) => void;
  categoryFilter: string;
  showHeatmap: boolean;
  showAccessibilityRoutes: boolean;
  showTransportRoutes: boolean;
  cameraTarget: { position: [number, number, number]; target: [number, number, number]; mode?: string } | null;
  cameraMode?: CameraMode;
  crowdDisplayMode?: CrowdDisplayMode;
  graphicsQuality?: GraphicsQuality;
  previewPlan?: any | null;
}

function VenueArchitecture({
  venue,
  textures,
  selected,
  onSelect,
  dimmed,
  showHeatmap,
  isNight,
  isProposedTarget,
}: {
  venue: Venue3DData;
  textures: ProceduralPBRTextures;
  selected: boolean;
  onSelect: () => void;
  dimmed: boolean;
  showHeatmap: boolean;
  isNight: boolean;
  isProposedTarget: boolean;
}) {
  const { camera } = useThree();
  const beaconRef = useRef<THREE.Mesh>(null);
  const [highDetail, setHighDetail] = useState(true);
  const [px, py, pz] = venue.position;
  const [dw, dh, dd] = venue.dimensions;
  const isClosed = venue.status !== "open";
  const hasIncident = venue.active_incidents.length > 0;
  const isDirectImpact = venue.crisis_impact === "direct" || isClosed || hasIncident;
  const isCascading = venue.crisis_impact === "cascading" && !isDirectImpact;
  const vtype = venue.venue_type.toLowerCase();
  const isAuditorium = vtype.includes("auditorium") || vtype.includes("theater");
  const isLab = vtype.includes("lab") || vtype.includes("tech") || vtype.includes("expo");

  useFrame(({ clock }) => {
    if (beaconRef.current) {
      beaconRef.current.position.y = dh + 3.8 + Math.sin(clock.getElapsedTime() * 3.5) * 0.45;
      beaconRef.current.rotation.y += 0.025;
    }
    const dist = camera.position.distanceTo(new THREE.Vector3(px, py, pz));
    const shouldHigh = dist < 120;
    if (shouldHigh !== highDetail) setHighDetail(shouldHigh);
  });

  const heatColor = useMemo(() => {
    if (isClosed) return "#ef4444";
    if (venue.occupancy_pct >= 85) return "#f97316";
    if (venue.occupancy_pct >= 60) return "#eab308";
    if (venue.occupancy_pct >= 30) return "#06b6d4";
    return "#10b981";
  }, [isClosed, venue.occupancy_pct]);

  const glassTex = isNight ? textures.curtainWallNight : textures.curtainWallDay;

  return (
    <group position={[px, py, pz]} frustumCulled>
      {showHeatmap && (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.08, 0]}>
          <ringGeometry args={[Math.max(dw, dd) * 0.56, Math.max(dw, dd) * 0.82, 42]} />
          <meshBasicMaterial color={heatColor} transparent opacity={0.34} side={THREE.DoubleSide} />
        </mesh>
      )}

      {(selected || venue.highlighted_by_recovery || isProposedTarget || isDirectImpact || isCascading) && (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.12, 0]}>
          <ringGeometry args={[Math.max(dw, dd) * 0.84, Math.max(dw, dd) * 0.94, 48]} />
          <meshBasicMaterial
            color={
              selected ? "#38bdf8" :
              isDirectImpact ? "#ef4444" :
              isProposedTarget ? "#facc15" :
              isCascading ? "#f59e0b" :
              "#a855f7"
            }
            transparent
            opacity={0.85}
            side={THREE.DoubleSide}
          />
        </mesh>
      )}

      {venue.is_outdoor ? (
        <group onClick={(e) => { e.stopPropagation(); onSelect(); }}>
          <mesh position={[0, 0.35, 0]} receiveShadow castShadow>
            <boxGeometry args={[dw + 2, 0.7, dd + 2]} />
            <meshStandardMaterial map={textures.paverMap} color={isClosed ? "#5c2525" : "#94a3b8"} roughness={0.72} />
          </mesh>
          <Suspense fallback={null}>
            <GlbAsset url="/models/festival_stage_rig.glb" position={[0, 0.7, -dd * 0.2]} scale={Math.max(0.85, dw / 15.5)} />
          </Suspense>
          {venue.is_weatherproof && (
            <mesh position={[0, dh + 1.2, 0]} castShadow>
              <cylinderGeometry args={[dw * 0.44, dw * 0.56, 1.35, 24, 1, true]} />
              <meshPhysicalMaterial color="#e2e8f0" roughness={0.4} metalness={0.1} transparent opacity={0.82} side={THREE.DoubleSide} />
            </mesh>
          )}
          {highDetail && (
            <group position={[0, 0.7, dd * 0.36]}>
              <mesh position={[0, 1.4, 0]} castShadow>
                <boxGeometry args={[3.2, 2.8, 2.4]} />
                <meshStandardMaterial color="#1e293b" metalness={0.65} roughness={0.35} />
              </mesh>
              <mesh position={[0, 2.95, 0]}>
                <boxGeometry args={[3.6, 0.25, 2.8]} />
                <meshStandardMaterial color="#38bdf8" emissive="#0284c7" emissiveIntensity={isNight ? 1.1 : 0.3} />
              </mesh>
            </group>
          )}
        </group>
      ) : (
        <group onClick={(e) => { e.stopPropagation(); onSelect(); }}>
          {/* Travertine Plinth */}
          <mesh position={[0, 0.35, 0]} receiveShadow castShadow>
            <boxGeometry args={[dw + 2.4, 0.7, dd + 2.4]} />
            <meshStandardMaterial map={textures.concreteMap} color="#94a3b8" roughness={0.7} />
          </mesh>

          {/* Distinct Building Mass: Rotunda Drum for Auditoriums vs Multi-Story Facade */}
          {isAuditorium ? (
            <mesh position={[0, 0.7 + dh / 2, 0]} castShadow receiveShadow>
              <cylinderGeometry args={[dw * 0.5, dw * 0.54, dh, 28]} />
              <meshStandardMaterial
                map={textures.concreteMap}
                color={isClosed ? "#5c2026" : "#475569"}
                metalness={0.32}
                roughness={0.5}
                transparent={dimmed}
                opacity={dimmed ? 0.35 : 1}
              />
            </mesh>
          ) : (
            <mesh position={[0, 0.7 + dh / 2, 0]} castShadow receiveShadow>
              <boxGeometry args={[dw, dh, dd]} />
              <meshStandardMaterial
                map={textures.concreteMap}
                color={isClosed ? "#5c2026" : "#64748b"}
                metalness={0.28}
                roughness={0.55}
                transparent={dimmed}
                opacity={dimmed ? 0.35 : 1}
              />
            </mesh>
          )}

          {/* Curtain-Wall Glazing */}
          {!isAuditorium && (
            <>
              <mesh position={[0, 0.7 + dh * 0.52, dd / 2 + 0.08]}>
                <planeGeometry args={[dw * 0.86, dh * 0.76]} />
                <meshStandardMaterial
                  map={glassTex}
                  emissive={isNight && !isClosed ? "#f59e0b" : "#0ea5e9"}
                  emissiveMap={glassTex}
                  emissiveIntensity={isClosed ? 0.08 : isNight ? 1.15 : 0.18}
                  metalness={0.78}
                  roughness={0.14}
                />
              </mesh>
              <mesh position={[0, 0.7 + dh * 0.52, -dd / 2 - 0.08]} rotation={[0, Math.PI, 0]}>
                <planeGeometry args={[dw * 0.86, dh * 0.76]} />
                <meshStandardMaterial
                  map={glassTex}
                  emissive={isNight && !isClosed ? "#f59e0b" : "#0ea5e9"}
                  emissiveMap={glassTex}
                  emissiveIntensity={isClosed ? 0.08 : isNight ? 1.0 : 0.15}
                  metalness={0.78}
                  roughness={0.14}
                />
              </mesh>
            </>
          )}

          {/* Roof Cornice & Accent Strip */}
          <mesh position={[0, 0.7 + dh + 0.38, 0]} castShadow>
            {isAuditorium ? (
              <cylinderGeometry args={[dw * 0.54, dw * 0.52, 0.76, 28]} />
            ) : (
              <boxGeometry args={[dw + 1.4, 0.76, dd + 1.4]} />
            )}
            <meshStandardMaterial color={isClosed ? "#dc2626" : "#1e293b"} metalness={0.62} roughness={0.3} />
          </mesh>
          <mesh position={[0, 0.7 + dh + 0.78, 0]}>
            {isAuditorium ? (
              <cylinderGeometry args={[dw * 0.52, dw * 0.52, 0.14, 28]} />
            ) : (
              <boxGeometry args={[dw + 1.1, 0.14, dd + 1.1]} />
            )}
            <meshStandardMaterial
              color={isClosed ? "#ef4444" : venue.color_hex}
              emissive={isClosed ? "#ef4444" : venue.color_hex}
              emissiveIntensity={isNight ? 1.2 : 0.35}
            />
          </mesh>

          {/* High-Detail LOD: Balconies, Entrance Doors, ADA Ramp & Emergency Exits */}
          {highDetail && (
            <>
              <mesh position={[-dw * 0.2, 0.7 + dh + 1.35, -dd * 0.15]} castShadow>
                <boxGeometry args={[dw * 0.34, 1.15, dd * 0.32]} />
                <meshStandardMaterial color="#334155" metalness={0.5} roughness={0.45} />
              </mesh>
              {/* Glazed Entrance Portico Canopy & Double Doors */}
              <mesh position={[0, 3.2, dd / 2 + 1.8]} castShadow>
                <boxGeometry args={[Math.min(dw * 0.55, 9), 0.24, 3.2]} />
                <meshStandardMaterial color="#1e293b" metalness={0.7} roughness={0.25} />
              </mesh>
              <mesh position={[0, 1.8, dd / 2 + 0.12]}>
                <boxGeometry args={[3.4, 2.4, 0.15]} />
                <meshStandardMaterial color="#0f172a" metalness={0.8} roughness={0.2} />
              </mesh>
              {/* Emergency Exit Door Sign (Side Facade) */}
              <mesh position={[dw / 2 + 0.08, 1.7, 0]}>
                <boxGeometry args={[0.1, 2.2, 1.6]} />
                <meshStandardMaterial color="#065f46" emissive="#10b981" emissiveIntensity={0.55} />
              </mesh>
              {/* Cantilevered Second-Floor Balcony for Academic / Seminar Buildings */}
              {!isAuditorium && dh >= 7 && (
                <mesh position={[0, 4.4, dd / 2 + 0.75]} castShadow>
                  <boxGeometry args={[dw * 0.7, 0.22, 1.4]} />
                  <meshStandardMaterial color="#334155" metalness={0.5} roughness={0.35} />
                </mesh>
              )}
              {/* ADA Step-Free Accessibility Ramp */}
              <mesh position={[0, 0.35, dd / 2 + 2.2]} rotation={[0.14, 0, 0]} receiveShadow>
                <boxGeometry args={[4.4, 0.22, 3.6]} />
                <meshStandardMaterial color="#0f766e" roughness={0.65} />
              </mesh>
              {isLab && (
                <Suspense fallback={null}>
                  <GlbAsset url="/models/exhibition_pavilion.glb" position={[dw * 0.65, 0.05, 0]} scale={0.52} />
                </Suspense>
              )}
            </>
          )}
        </group>
      )}

      {(isDirectImpact || venue.is_overcrowded) && (
        <mesh ref={beaconRef} position={[0, dh + 3.8, 0]}>
          <octahedronGeometry args={[1.1, 0]} />
          <meshStandardMaterial
            color={isDirectImpact ? "#ef4444" : "#f59e0b"}
            emissive={isDirectImpact ? "#dc2626" : "#d97706"}
            emissiveIntensity={1.8}
          />
        </mesh>
      )}

      <Html position={[0, dh + 2.2, 0]} center distanceFactor={92} zIndexRange={[10, 0]}>
        <div
          onClick={onSelect}
          className={`cursor-pointer select-none px-2.5 py-1 rounded-lg border text-[10px] font-semibold whitespace-nowrap shadow-2xl backdrop-blur-md ${
            isClosed ? "bg-red-950/92 border-red-500 text-red-200" :
            selected ? "bg-blue-950/95 border-cyan-400 text-white" :
            isProposedTarget ? "bg-amber-950/92 border-yellow-400 text-yellow-200" :
            isCascading ? "bg-amber-950/88 border-amber-500 text-amber-200" :
            "bg-slate-950/85 border-slate-700/90 text-slate-200"
          }`}
        >
          <span className="font-mono text-cyan-400 mr-1">{venue.code}</span>
          {venue.name.split(" ").slice(0, 2).join(" ")}
          <span className="ml-1.5 font-mono">{isClosed ? "[CLOSED]" : `${venue.occupancy_pct}%`}</span>
          {venue.highlighted_by_recovery && (
            <span className="ml-1 px-1 rounded bg-violet-600 text-[9px] text-white">APPROVED MOVE</span>
          )}
          {isProposedTarget && (
            <span className="ml-1 px-1 rounded bg-yellow-500 text-[9px] text-slate-950 font-bold">PROPOSED</span>
          )}
        </div>
      </Html>
    </group>
  );
}

export default function CampusTwin3D({
  data,
  selectedVenueId,
  onSelectVenue,
  categoryFilter,
  showHeatmap,
  showAccessibilityRoutes,
  showTransportRoutes,
  cameraTarget,
  cameraMode = "aerial",
  crowdDisplayMode = "individuals",
  graphicsQuality = "high",
  previewPlan = null,
}: CampusTwinProps) {
  const isNight = data?.time_of_day === "night";
  const isDusk = data?.time_of_day === "dusk";
  const weather = data?.weather_state || "clear";
  const textures = useMemo(() => createArchitecturalTextures(), []);
  const proposedVenueSet = useMemo(() => new Set<number>(previewPlan?.proposed_affected_venue_ids || []), [previewPlan]);

  const dpr: [number, number] = graphicsQuality === "low" ? [0.75, 1] : graphicsQuality === "medium" ? [1, 1.35] : [1, 2];
  const shadowSize = graphicsQuality === "ultra" ? 2048 : graphicsQuality === "high" ? 1536 : 1024;

  return (
    <div className="w-full h-full relative rounded-2xl overflow-hidden border border-slate-800 bg-[#040812]">
      <Canvas
        shadows={graphicsQuality !== "low"}
        dpr={dpr}
        camera={{ position: [0, 82, 108], fov: 42, near: 0.5, far: 650 }}
        gl={{ antialias: graphicsQuality !== "low", toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.08 }}
      >
        <color attach="background" args={[isNight ? "#040814" : isDusk ? "#1b1c36" : "#87afd1"]} />
        <fog attach="fog" args={[isNight ? "#040814" : isDusk ? "#1f1d38" : "#9dbbd6", 130, 320]} />

        <Environment resolution={graphicsQuality === "ultra" ? 256 : 128}>
          <Lightformer form="ring" intensity={isNight ? 0.5 : 1.8} position={[0, 40, 0]} scale={60} color={isDusk ? "#fb923c" : "#e0f2fe"} />
          <Lightformer form="rect" intensity={isNight ? 0.3 : 1.2} position={[50, 20, 40]} scale={[30, 15, 1]} color="#fff7ed" />
        </Environment>

        <hemisphereLight args={[isNight ? "#1e3a8a" : "#dbeafe", "#1e293b", isNight ? 0.35 : 0.72]} />
        <directionalLight
          castShadow={graphicsQuality !== "low"}
          position={isNight ? [-35, 55, -35] : isDusk ? [85, 22, -30] : [65, 92, 48]}
          intensity={isNight ? 0.55 : isDusk ? 1.35 : 2.15}
          color={isDusk ? "#fdba74" : isNight ? "#93c5fd" : "#fffbeb"}
          shadow-mapSize-width={shadowSize}
          shadow-mapSize-height={shadowSize}
          shadow-camera-left={-110}
          shadow-camera-right={110}
          shadow-camera-top={95}
          shadow-camera-bottom={-95}
        />

        {!isNight ? (
          <Sky sunPosition={isDusk ? [90, 5, -45] : [65, 48, 35]} turbidity={weather !== "clear" ? 10 : 3.2} rayleigh={isDusk ? 3.2 : 1.1} />
        ) : (
          <Stars radius={180} depth={55} count={2800} factor={4} fade />
        )}

        {graphicsQuality !== "low" && (
          <ContactShadows position={[0, 0.04, 0]} opacity={0.38} scale={210} blur={2.2} far={25} />
        )}
        <CampusGroundAndInfrastructure textures={textures} isNight={isNight} weather={weather} />
        <WeatherParticles weather={weather} />
        <CrowdHumanSystem venues={data?.venues || []} displayMode={crowdDisplayMode} quality={graphicsQuality} />

        {showTransportRoutes &&
          (data?.transport_routes || []).map((tr: any) => {
            const pts = (tr.waypoints_3d || []).map((p: number[]) => [p[0], 0.34, p[2]] as [number, number, number]);
            if (pts.length < 2) return null;
            return <Line key={`tr-${tr.id}`} points={pts} color={tr.status === "active" ? "#38bdf8" : "#ef4444"} lineWidth={2.5} dashed={tr.status !== "active"} />;
          })}

        {showAccessibilityRoutes &&
          (data?.accessibility_routes || []).map((ar: any) => {
            const pts = (ar.waypoints_3d || []).map((p: number[]) => [p[0], 0.44, p[2]] as [number, number, number]);
            if (pts.length < 2) return null;
            return <Line key={`acc-${ar.id}`} points={pts} color="#10b981" lineWidth={2.4} />;
          })}

        {(data?.event_movements || []).map((mv: any) => (
          <RelocationArc key={`approved-mv-${mv.event_id}`} movement={mv} proposed={false} />
        ))}

        {(previewPlan?.proposed_movements || []).map((mv: any) => (
          <RelocationArc key={`proposed-mv-${previewPlan.plan_id}-${mv.event_id}`} movement={mv} proposed={true} />
        ))}

        {(data?.venues || []).map((v: Venue3DData) => {
          const matchesCat = categoryFilter === "ALL" || v.events.some((ev: any) => ev.category.toLowerCase() === categoryFilter.toLowerCase());
          return (
            <VenueArchitecture
              key={v.id}
              venue={v}
              textures={textures}
              selected={selectedVenueId === v.id}
              onSelect={() => onSelectVenue(v)}
              dimmed={!matchesCat}
              showHeatmap={showHeatmap}
              isNight={isNight}
              isProposedTarget={proposedVenueSet.has(v.id)}
            />
          );
        })}

        <CameraRig preset={cameraTarget} cameraMode={cameraMode} />
      </Canvas>

      <div className="absolute top-3 left-3 z-20 flex flex-wrap gap-1.5 pointer-events-none text-[10px]">
        <span className="px-2.5 py-1 rounded-lg bg-slate-950/85 border border-slate-700 text-slate-200 backdrop-blur-md">
          Camera: <strong className="text-cyan-300 uppercase">{cameraMode.replace("_", " ")}</strong> • Quality: <strong className="text-emerald-300 uppercase">{graphicsQuality}</strong> • WASD: Walk
        </span>
        {previewPlan && (
          <span className="px-2.5 py-1 rounded-lg bg-amber-950/90 border border-yellow-400 text-yellow-200 font-bold backdrop-blur-md">
            PREVIEWING PROPOSED PLAN ({previewPlan.strategy_code}) — NOT YET APPROVED
          </span>
        )}
      </div>

      <div className="absolute bottom-3 left-3 z-20 px-3 py-1.5 rounded-lg bg-slate-950/85 border border-amber-500/40 text-[10px] text-amber-200 backdrop-blur-md pointer-events-none max-w-2xl">
        <strong>SIMULATED DEMO CROWD DATA (5,000-Attendee Scale):</strong> 8-role articulated human characters (Attendees, Cyan Volunteers, Navy Organizers, Dark Security, Slate Tech, Burgundy Hospitality, Indigo Speakers, Red EMS) combine verified QR check-ins with synthetic pathway simulation.
      </div>
    </div>
  );
}
