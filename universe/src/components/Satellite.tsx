import { useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';

const ORBIT_RX = 3.15;
const ORBIT_RZ = 2.62;
const ORBIT_TILT = -0.49; // ~28 deg

export function getSatellitePosition(elapsed: number, out = new THREE.Vector3()): THREE.Vector3 {
  const angle = elapsed * 0.28 + 0.6;
  const x = Math.cos(angle) * ORBIT_RX;
  const z = Math.sin(angle) * ORBIT_RZ;
  const y = Math.sin(angle) * 0.55;
  out.set(x, y, z);
  out.applyAxisAngle(new THREE.Vector3(0, 0, 1), ORBIT_TILT);
  return out;
}

interface SatelliteProps {
  following: boolean;
  onSelect: () => void;
  satPosRef: React.MutableRefObject<THREE.Vector3>;
}

export function Satellite({ following, onSelect, satPosRef }: SatelliteProps) {
  const groupRef = useRef<THREE.Group>(null);
  const beaconRef = useRef<THREE.Mesh>(null);

  const orbitLine = useMemo(() => {
    const pts: THREE.Vector3[] = [];
    const segments = 140;
    const tiltAxis = new THREE.Vector3(0, 0, 1);
    for (let i = 0; i <= segments; i++) {
      const a = (i / segments) * Math.PI * 2;
      const p = new THREE.Vector3(Math.cos(a) * ORBIT_RX, Math.sin(a) * 0.55, Math.sin(a) * ORBIT_RZ);
      p.applyAxisAngle(tiltAxis, ORBIT_TILT);
      pts.push(p);
    }
    return new THREE.BufferGeometry().setFromPoints(pts);
  }, []);

  useFrame((state) => {
    const t = state.clock.getElapsedTime();
    const pos = getSatellitePosition(t, satPosRef.current);
    if (groupRef.current) {
      groupRef.current.position.copy(pos);
      groupRef.current.lookAt(0, 0, 0);
    }
    if (beaconRef.current) {
      const pulse = 0.55 + 0.45 * Math.sin(t * 4.5);
      const mat = beaconRef.current.material as THREE.MeshBasicMaterial;
      mat.opacity = pulse;
      beaconRef.current.scale.setScalar(following ? 1.45 : 1 + 0.25 * pulse);
    }
  });

  return (
    <group>
      {/* Delicate elliptical orbit path */}
      <lineLoop geometry={orbitLine}>
        <lineBasicMaterial color="#73d7ff" transparent opacity={following ? 0.5 : 0.22} />
      </lineLoop>

      {/* Clickable procedural spacecraft */}
      <group
        ref={groupRef}
        onClick={(e) => {
          e.stopPropagation();
          onSelect();
        }}
        onPointerOver={() => {
          document.body.style.cursor = 'pointer';
        }}
        onPointerOut={() => {
          document.body.style.cursor = 'default';
        }}
      >
        {/* Central metallic bus */}
        <mesh>
          <boxGeometry args={[0.13, 0.1, 0.16]} />
          <meshStandardMaterial color="#dce6f2" metalness={0.85} roughness={0.28} />
        </mesh>
        {/* Core sensor band */}
        <mesh position={[0, 0, 0.085]}>
          <boxGeometry args={[0.08, 0.06, 0.02]} />
          <meshBasicMaterial color="#73d7ff" />
        </mesh>
        {/* Solar array left */}
        <mesh position={[-0.22, 0, 0]}>
          <boxGeometry args={[0.24, 0.012, 0.11]} />
          <meshStandardMaterial color="#123c83" emissive="#2563eb" emissiveIntensity={0.45} metalness={0.7} roughness={0.22} />
        </mesh>
        {/* Solar array right */}
        <mesh position={[0.22, 0, 0]}>
          <boxGeometry args={[0.24, 0.012, 0.11]} />
          <meshStandardMaterial color="#123c83" emissive="#2563eb" emissiveIntensity={0.45} metalness={0.7} roughness={0.22} />
        </mesh>
        {/* Trusses */}
        <mesh position={[-0.085, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
          <cylinderGeometry args={[0.008, 0.008, 0.05, 8]} />
          <meshStandardMaterial color="#c9d1d9" metalness={0.9} roughness={0.2} />
        </mesh>
        <mesh position={[0.085, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
          <cylinderGeometry args={[0.008, 0.008, 0.05, 8]} />
          <meshStandardMaterial color="#c9d1d9" metalness={0.9} roughness={0.2} />
        </mesh>
        {/* Communication antenna + blinking navigation light */}
        <mesh position={[0, 0.09, 0]}>
          <cylinderGeometry args={[0.005, 0.005, 0.09, 6]} />
          <meshStandardMaterial color="#d5f5ff" metalness={0.8} roughness={0.2} />
        </mesh>
        <mesh ref={beaconRef} position={[0, 0.145, 0]}>
          <sphereGeometry args={[0.022, 12, 12]} />
          <meshBasicMaterial color="#73d7ff" transparent opacity={0.9} />
        </mesh>
      </group>
    </group>
  );
}
