import { Suspense, useRef } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Environment, useGLTF, Center, Html } from '@react-three/drei';

function Model({ url }) {
  const groupRef = useRef();
  const { scene } = useGLTF(url);

  useFrame((_, delta) => {
    if (groupRef.current) {
      groupRef.current.rotation.y += delta * 0.3;
    }
  });

  return (
    <group ref={groupRef}>
      <Center>
        <primitive object={scene.clone()} scale={1.2} />
      </Center>
    </group>
  );
}

function Loader() {
  return (
    <Html center>
      <div className="text-accent-light text-sm animate-pulse">Loading 3D model...</div>
    </Html>
  );
}

export default function ModelViewer({ modelUrl, className = '' }) {
  return (
    <div className={`relative bg-surface-elevated rounded-xl overflow-hidden ${className}`}>
      <Canvas
        camera={{ position: [0, 1, 3], fov: 45 }}
        gl={{ antialias: true, alpha: true }}
        style={{ background: 'linear-gradient(180deg, #1a1a26 0%, #0a0a0f 100%)' }}
      >
        <ambientLight intensity={0.4} />
        <directionalLight position={[5, 5, 5]} intensity={1.2} castShadow />
        <pointLight position={[-3, 2, -2]} intensity={0.6} color="#a78bfa" />
        <Suspense fallback={<Loader />}>
          <Model url={modelUrl} />
          <Environment preset="city" />
        </Suspense>
        <OrbitControls
          enablePan={false}
          minDistance={1.5}
          maxDistance={6}
          autoRotate={false}
          makeDefault
        />
      </Canvas>
      <div className="absolute bottom-3 left-3 text-xs text-gray-500 bg-surface/80 px-2 py-1 rounded">
        Drag to rotate · Scroll to zoom
      </div>
    </div>
  );
}
