import { useEffect, useRef } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls, Stars } from '@react-three/drei';
import type { OrbitControls as OrbitControlsImpl } from 'three-stdlib';
import * as THREE from 'three';
import { Atmosphere } from './Atmosphere';
import { ContributionPlanet } from './ContributionPlanet';
import { Landmarks } from './Landmarks';
import { Satellite } from './Satellite';
import type { HoveredTile, ProjectLandmark, UniverseDataset } from '../data/types';

const DEFAULT_CAM_POS = new THREE.Vector3(0, 1.35, 6.4);
const PLANET_TILT_Z = -0.305; // ~17.5 deg axial tilt

interface RigProps {
  controlsRef: React.MutableRefObject<OrbitControlsImpl | null>;
  targetPosRef: React.MutableRefObject<THREE.Vector3 | null>;
  followSat: boolean;
  satPosRef: React.MutableRefObject<THREE.Vector3>;
  lastInteractionRef: React.MutableRefObject<number>;
}

function CameraRig({ controlsRef, targetPosRef, followSat, satPosRef, lastInteractionRef }: RigProps) {
  const { camera } = useThree();
  const desired = useRef(new THREE.Vector3());
  const lookTarget = useRef(new THREE.Vector3(0, 0, 0));

  useFrame((_, delta) => {
    const controls = controlsRef.current;
    if (!controls) return;
    const dt = Math.min(delta, 0.05);

    if (followSat) {
      // Smoothly trail slightly behind & outside the orbiting satellite
      const sPos = satPosRef.current;
      desired.current.copy(sPos).multiplyScalar(1.38).add(new THREE.Vector3(0, 0.35, 0));
      camera.position.lerp(desired.current, 1 - Math.exp(-dt * 4.5));
      lookTarget.current.lerp(sPos, 1 - Math.exp(-dt * 5.0));
      controls.target.copy(lookTarget.current);
      controls.update();
      return;
    }

    if (targetPosRef.current) {
      camera.position.lerp(targetPosRef.current, 1 - Math.exp(-dt * 4.2));
      controls.target.lerp(new THREE.Vector3(0, 0, 0), 1 - Math.exp(-dt * 5.0));
      controls.update();
      if (camera.position.distanceTo(targetPosRef.current) < 0.05) {
        targetPosRef.current = null;
      }
      return;
    }

    // Auto-resume gentle rotation after 5 seconds of inactivity
    const idleMs = performance.now() - lastInteractionRef.current;
    controls.autoRotate = idleMs > 5000;
    controls.update();
  });

  return null;
}

interface SceneProps {
  data: UniverseDataset;
  selectedLandmark: ProjectLandmark | null;
  followSat: boolean;
  onSelectLandmark: (lm: ProjectLandmark | null) => void;
  onToggleFollowSat: (val: boolean) => void;
  onHoverTile: (tile: HoveredTile | null) => void;
}

export function UniverseScene({
  data,
  selectedLandmark,
  followSat,
  onSelectLandmark,
  onToggleFollowSat,
  onHoverTile,
}: SceneProps) {
  const controlsRef = useRef<OrbitControlsImpl | null>(null);
  const targetPosRef = useRef<THREE.Vector3 | null>(null);
  const satPosRef = useRef(new THREE.Vector3(3, 0, 0));
  const lastInteractionRef = useRef<number>(performance.now() - 6000);
  const tiltMatrix = useRef(new THREE.Matrix4().makeRotationZ(PLANET_TILT_Z));

  // Fly smoothly to selected landmark
  useEffect(() => {
    if (!selectedLandmark) return;
    const lat = THREE.MathUtils.degToRad(selectedLandmark.lat);
    const lon = THREE.MathUtils.degToRad(selectedLandmark.lon);
    const dir = new THREE.Vector3(
      Math.cos(lat) * Math.sin(lon),
      Math.sin(lat),
      Math.cos(lat) * Math.cos(lon)
    ).applyMatrix4(tiltMatrix.current).normalize();
    targetPosRef.current = dir.multiplyScalar(4.45);
    lastInteractionRef.current = performance.now();
  }, [selectedLandmark]);

  const resetCamera = () => {
    onToggleFollowSat(false);
    onSelectLandmark(null);
    targetPosRef.current = DEFAULT_CAM_POS.clone();
    lastInteractionRef.current = performance.now();
  };

  const handleLandmarkClick = (lm: ProjectLandmark) => {
    onToggleFollowSat(false);
    onSelectLandmark(lm);
  };

  return (
    <Canvas
      dpr={[1, 2]}
      camera={{ position: [DEFAULT_CAM_POS.x, DEFAULT_CAM_POS.y, DEFAULT_CAM_POS.z], fov: 44, near: 0.1, far: 100 }}
      gl={{ antialias: true, powerPreference: 'high-performance' }}
      onDoubleClick={resetCamera}
    >
      <color attach="background" args={['#03060c']} />

      {/* Restrained directional + ambient aerospace lighting */}
      <ambientLight intensity={0.45} color="#73a9e8" />
      <directionalLight position={[-6, 5, 6]} intensity={2.1} color="#dceeff" />
      <directionalLight position={[6, -3, -4]} intensity={0.65} color="#399bff" />

      {/* Subtle distant starfield */}
      <Stars radius={42} depth={26} count={1800} factor={2.2} saturation={0.1} fade speed={0.4} />

      {/* Tilted planet + cities + atmosphere + landmarks */}
      <group rotation={[0, 0, PLANET_TILT_Z]}>
        <ContributionPlanet
          contributions={data.contributions}
          peakCount={data.peakCount}
          radius={2.0}
          onHover={onHoverTile}
        />
        <Atmosphere radius={2.0} />
        <Landmarks
          landmarks={data.landmarks}
          radius={2.0}
          selectedId={selectedLandmark?.id ?? null}
          onSelect={handleLandmarkClick}
        />
      </group>

      {/* Independent tilted orbiting satellite */}
      <Satellite
        following={followSat}
        satPosRef={satPosRef}
        onSelect={() => {
          onSelectLandmark(null);
          targetPosRef.current = null;
          onToggleFollowSat(!followSat);
        }}
      />

      <OrbitControls
        ref={controlsRef}
        enableDamping
        dampingFactor={0.055}
        enablePan={false}
        minDistance={3.2}
        maxDistance={10.5}
        minPolarAngle={0.35}
        maxPolarAngle={Math.PI - 0.35}
        autoRotate
        autoRotateSpeed={0.35}
        onStart={() => {
          lastInteractionRef.current = performance.now();
          targetPosRef.current = null;
          if (followSat) onToggleFollowSat(false);
        }}
        onEnd={() => {
          lastInteractionRef.current = performance.now();
        }}
      />

      <CameraRig
        controlsRef={controlsRef}
        targetPosRef={targetPosRef}
        followSat={followSat}
        satPosRef={satPosRef}
        lastInteractionRef={lastInteractionRef}
      />
    </Canvas>
  );
}
