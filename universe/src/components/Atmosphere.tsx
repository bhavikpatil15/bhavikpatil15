import { useMemo } from 'react';
import * as THREE from 'three';

const VERT = /* glsl */ `
  varying vec3 vNormal;
  varying vec3 vViewDir;

  void main() {
    vec4 mvPos = modelViewMatrix * vec4(position, 1.0);
    vNormal = normalize(normalMatrix * normal);
    vViewDir = normalize(-mvPos.xyz);
    gl_Position = projectionMatrix * mvPos;
  }
`;

const FRAG_INNER = /* glsl */ `
  varying vec3 vNormal;
  varying vec3 vViewDir;
  uniform vec3 uColor;
  uniform float uPower;
  uniform float uIntensity;

  void main() {
    float fresnel = pow(1.0 - max(dot(vNormal, vViewDir), 0.0), uPower);
    gl_FragColor = vec4(uColor * fresnel * uIntensity, fresnel * 0.72);
  }
`;

const FRAG_OUTER = /* glsl */ `
  varying vec3 vNormal;
  varying vec3 vViewDir;
  uniform vec3 uColor;

  void main() {
    float intensity = pow(max(0.62 - dot(vNormal, vViewDir), 0.0), 3.6);
    gl_FragColor = vec4(uColor, intensity * 0.55);
  }
`;

export function Atmosphere({ radius = 2.0 }: { radius?: number }) {
  const innerMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: VERT,
        fragmentShader: FRAG_INNER,
        uniforms: {
          uColor: { value: new THREE.Color('#73d7ff') },
          uPower: { value: 3.1 },
          uIntensity: { value: 1.45 },
        },
        transparent: true,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
      }),
    []
  );

  const outerMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: VERT,
        fragmentShader: FRAG_OUTER,
        uniforms: {
          uColor: { value: new THREE.Color('#399bff') },
        },
        transparent: true,
        depthWrite: false,
        side: THREE.BackSide,
        blending: THREE.AdditiveBlending,
      }),
    []
  );

  return (
    <group>
      <mesh material={innerMat}>
        <sphereGeometry args={[radius * 1.015, 64, 64]} />
      </mesh>
      <mesh material={outerMat}>
        <sphereGeometry args={[radius * 1.18, 64, 64]} />
      </mesh>
    </group>
  );
}
