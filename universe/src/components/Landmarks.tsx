import { useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import type { ProjectLandmark } from '../data/types';

export function latLonToVec3(latDeg: number, lonDeg: number, radius: number): THREE.Vector3 {
  const lat = THREE.MathUtils.degToRad(latDeg);
  const lon = THREE.MathUtils.degToRad(lonDeg);
  return new THREE.Vector3(
    radius * Math.cos(lat) * Math.sin(lon),
    radius * Math.sin(lat),
    radius * Math.cos(lat) * Math.cos(lon)
  );
}

interface LandmarksProps {
  landmarks: ProjectLandmark[];
  radius: number;
  selectedId: string | null;
  onSelect: (lm: ProjectLandmark, worldDir: THREE.Vector3) => void;
}

export function Landmarks({ landmarks, radius, selectedId, onSelect }: LandmarksProps) {
  const pulseRefs = useRef<(THREE.Mesh | null)[]>([]);

  const items = useMemo(
    () =>
      landmarks.map((lm) => {
        const dir = latLonToVec3(lm.lat, lm.lon, 1).normalize();
        const surface = dir.clone().multiplyScalar(radius + 0.02);
        const tipHeight = lm.featured ? 0.56 : 0.38;
        const tip = dir.clone().multiplyScalar(radius + tipHeight);
        const stemGeo = new THREE.BufferGeometry().setFromPoints([surface, tip]);
        const stemMat = new THREE.LineBasicMaterial({ color: lm.featured ? '#d5f5ff' : '#73d7ff', transparent: true, opacity: 0.65 });
        const stemLine = new THREE.Line(stemGeo, stemMat);
        return { lm, dir, tip, stemLine };
      }),
    [landmarks, radius]
  );

  useFrame((state) => {
    const t = state.clock.getElapsedTime();
    items.forEach((it, idx) => {
      const m = pulseRefs.current[idx];
      if (!m) return;
      const isSelected = it.lm.id === selectedId;
      const scale = isSelected ? 1.5 + 0.35 * Math.sin(t * 5) : 1 + 0.25 * Math.sin(t * 2.8 + idx);
      m.scale.setScalar(scale);
    });
  });

  return (
    <group>
      {items.map(({ lm, dir, tip, stemLine }, idx) => {
        const isSelected = lm.id === selectedId;
        const color = lm.featured || isSelected ? '#d5f5ff' : '#73d7ff';
        (stemLine.material as THREE.LineBasicMaterial).opacity = isSelected ? 0.95 : 0.6;
        return (
          <group
            key={lm.id}
            onClick={(e) => {
              e.stopPropagation();
              onSelect(lm, dir);
            }}
            onPointerOver={() => {
              document.body.style.cursor = 'pointer';
            }}
            onPointerOut={() => {
              document.body.style.cursor = 'default';
            }}
          >
            <primitive object={stemLine} />
            <mesh position={tip}>
              <sphereGeometry args={[lm.featured ? 0.065 : 0.045, 16, 16]} />
              <meshBasicMaterial color={color} />
            </mesh>
            <mesh
              ref={(el) => {
                pulseRefs.current[idx] = el;
              }}
              position={tip}
            >
              <sphereGeometry args={[lm.featured ? 0.1 : 0.072, 16, 16]} />
              <meshBasicMaterial color="#399bff" transparent opacity={isSelected ? 0.42 : 0.24} depthWrite={false} />
            </mesh>
          </group>
        );
      })}
    </group>
  );
}
