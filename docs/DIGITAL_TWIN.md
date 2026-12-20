# FESTIVALOS AI — 3D Festival Digital Twin

## Stack
- **Three.js**, **React Three Fiber (`@react-three/fiber`)**, **Drei (`@react-three/drei`)**
- **Binary glTF 2.0 PBR Assets**: `digital-twin-3d/assets/festival_stage_rig.glb` (`frontend/public/models/festival_stage_rig.glb`)
- **2D Interactive Vector Fallback**: `frontend/digital-twin/FallbackMap2D.tsx`

## Features & Live Synchronization
- Consumes `/api/digital-twin/state` backed by the exact same SQLAlchemy tables as all 23 operational modules.
- Renders 10 realistic campus buildings/arenas, asphalt roads, pedestrian quad plaza, trees, streetlamps, parking bays, and main gate archway.
- Supports orbit/pan/zoom, 5 camera presets, Day/Dusk/Night lighting, Clear/Rain/Storm 3D particle weather, crowd & utilization thermal rings, pulsing incident warning beacons, recovery-relocated purple halos, EV shuttle polylines, and step-free wheelchair accessibility routes.
- Clearly discloses that crowd occupancy combines verified QR gate check-ins with synthetic demo modeling (zero false IoT hardware claims).