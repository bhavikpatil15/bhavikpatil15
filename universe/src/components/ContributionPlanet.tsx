import { useEffect, useMemo, useRef } from 'react';
import { ThreeEvent } from '@react-three/fiber';
import * as THREE from 'three';
import type { ContributionDay, HoveredTile } from '../data/types';

const GOLDEN_ANGLE = Math.PI * (3 - Math.sqrt(5));

function colorForLevel(level: number, count: number): THREE.Color {
  if (count <= 0) return new THREE.Color('#132238');
  if (level <= 1) return new THREE.Color('#1d4ed8');
  if (level === 2) return new THREE.Color('#2563eb');
  if (level === 3) return new THREE.Color('#399bff');
  return new THREE.Color('#a5e6ff');
}

interface Props {
  contributions: ContributionDay[];
  peakCount: number;
  radius?: number;
  onHover: (tile: HoveredTile | null) => void;
}

export function ContributionPlanet({ contributions, peakCount, radius = 2.0, onHover }: Props) {
  const meshRef = useRef<THREE.InstancedMesh>(null);
  const hoveredIdRef = useRef<number | null>(null);

  const tiles = useMemo(() => {
    const n = contributions.length;
    const maxC = Math.max(peakCount, 1);
    const up = new THREE.Vector3(0, 1, 0);

    return contributions.map((d, i) => {
      const y = 0.88 - (i / Math.max(n - 1, 1)) * 1.76;
      const r = Math.sqrt(Math.max(0, 1 - y * y));
      const theta = GOLDEN_ANGLE * i;
      const normal = new THREE.Vector3(Math.cos(theta) * r, y, Math.sin(theta) * r).normalize();

      const h = d.count <= 0 ? 0.035 : 0.14 + Math.sqrt(d.count / maxC) * 0.62;
      const pos = normal.clone().multiplyScalar(radius + h * 0.5 - 0.01);
      const quat = new THREE.Quaternion().setFromUnitVectors(up, normal);
      const baseSize = d.count <= 0 ? 0.145 : 0.105;
      const scale = new THREE.Vector3(baseSize, h, baseSize);
      const matrix = new THREE.Matrix4().compose(pos, quat, scale);
      const color = colorForLevel(d.level, d.count);
      const isPeak = d.count === peakCount && peakCount > 0;

      return { d, normal, matrix, color, h, isPeak };
    });
  }, [contributions, peakCount, radius]);

  const peakTile = useMemo(() => tiles.find((t) => t.isPeak) ?? null, [tiles]);

  useEffect(() => {
    const mesh = meshRef.current;
    if (!mesh) return;
    tiles.forEach((t, i) => {
      mesh.setMatrixAt(i, t.matrix);
      mesh.setColorAt(i, t.color);
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  }, [tiles]);

  const handlePointerMove = (e: ThreeEvent<PointerEvent>) => {
    e.stopPropagation();
    const id = e.instanceId;
    if (id === undefined || !tiles[id]) return;
    const mesh = meshRef.current;
    if (mesh && hoveredIdRef.current !== id) {
      if (hoveredIdRef.current !== null && tiles[hoveredIdRef.current]) {
        mesh.setColorAt(hoveredIdRef.current, tiles[hoveredIdRef.current].color);
      }
      mesh.setColorAt(id, new THREE.Color('#e2faff'));
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
      hoveredIdRef.current = id;
    }
    const { d } = tiles[id];
    document.body.style.cursor = 'pointer';
    onHover({ date: d.date, count: d.count, level: d.level, x: e.clientX, y: e.clientY });
  };

  const handlePointerOut = () => {
    const mesh = meshRef.current;
    if (mesh && hoveredIdRef.current !== null && tiles[hoveredIdRef.current]) {
      mesh.setColorAt(hoveredIdRef.current, tiles[hoveredIdRef.current].color);
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
      hoveredIdRef.current = null;
    }
    document.body.style.cursor = 'default';
    onHover(null);
  };

  const peakBeamObj = useMemo(() => {
    if (!peakTile) return null;
    const p1 = peakTile.normal.clone().multiplyScalar(radius + peakTile.h);
    const p2 = peakTile.normal.clone().multiplyScalar(radius + peakTile.h + 0.85);
    const geo = new THREE.BufferGeometry().setFromPoints([p1, p2]);
    const mat = new THREE.LineBasicMaterial({ color: '#d5f5ff', transparent: true, opacity: 0.85 });
    return new THREE.Line(geo, mat);
  }, [peakTile, radius]);

  return (
    <group>
      {/* Core dark obsidian sphere */}
      <mesh>
        <sphereGeometry args={[radius, 64, 64]} />
        <meshStandardMaterial color="#0b1526" roughness={0.62} metalness={0.35} />
      </mesh>

      {/* Subtle geodesic wireframe lattice */}
      <mesh>
        <sphereGeometry args={[radius * 1.003, 28, 18]} />
        <meshBasicMaterial color="#399bff" wireframe transparent opacity={0.1} />
      </mesh>

      {/* Single draw-call InstancedMesh for all 368 contribution towers */}
      <instancedMesh
        ref={meshRef}
        args={[undefined, undefined, tiles.length]}
        onPointerMove={handlePointerMove}
        onPointerOut={handlePointerOut}
      >
        <boxGeometry args={[1, 1, 1]} />
        <meshStandardMaterial roughness={0.28} metalness={0.55} />
      </instancedMesh>

      {/* Peak contribution radial zenith light beam */}
      {peakBeamObj && <primitive object={peakBeamObj} />}
    </group>
  );
}
