import { Component, Suspense, useRef, useState, useMemo } from 'react';
import { Canvas, useFrame, useLoader } from '@react-three/fiber';
import { OrbitControls, Environment, useGLTF, Center, Html } from '@react-three/drei';
import { TextureLoader, DoubleSide } from 'three';

const FALLBACK_MODEL = `${import.meta.env.VITE_GLTF_CDN || 'https://cdn.jsdelivr.net/gh/KhronosGroup/glTF-Sample-Models@master/2.0'}/Box/glTF-Binary/Box.glb`;

/** Local error boundary — @react-three/drei does not export ErrorBoundary in v9+. */
class ModelErrorBoundary extends Component {
  state = { hasError: false };

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidUpdate(prevProps) {
    if (prevProps.url !== this.props.url) {
      this.setState({ hasError: false });
    }
  }

  render() {
    if (this.state.hasError) {
      return this.props.fallback;
    }
    return this.props.children;
  }
}

function FallbackMesh() {
  const ref = useRef();
  useFrame((_, delta) => {
    if (ref.current) ref.current.rotation.y += delta * 0.4;
  });
  return (
    <mesh ref={ref}>
      <boxGeometry args={[1.2, 1.2, 1.2]} />
      <meshStandardMaterial color="#7c3aed" metalness={0.4} roughness={0.3} />
    </mesh>
  );
}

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

function ProductImagePlane({ url }) {
  const groupRef = useRef();
  const texture = useLoader(TextureLoader, url);

  const [width, height] = useMemo(() => {
    const aspect = texture.image.width / texture.image.height;
    const maxW = 2.4;
    return aspect >= 1 ? [maxW, maxW / aspect] : [maxW * aspect, maxW];
  }, [texture]);

  useFrame((_, delta) => {
    if (groupRef.current) {
      groupRef.current.rotation.y += delta * 0.12;
    }
  });

  return (
    <group ref={groupRef}>
      <Center>
        <mesh>
          <planeGeometry args={[width, height]} />
          <meshStandardMaterial
            map={texture}
            toneMapped={false}
            side={DoubleSide}
            metalness={0.05}
            roughness={0.85}
          />
        </mesh>
      </Center>
    </group>
  );
}

function Loader() {
  return (
    <Html center>
      <div className="text-accent-light text-sm animate-pulse">Loading preview...</div>
    </Html>
  );
}

function ModelWithFallback({ url }) {
  const safeUrl = url?.includes('Guitar.glb') ? FALLBACK_MODEL : url || FALLBACK_MODEL;
  return (
    <ModelErrorBoundary url={safeUrl} fallback={<FallbackMesh />}>
      <Model url={safeUrl} />
    </ModelErrorBoundary>
  );
}

function ImageViewerCanvas({ imageUrl }) {
  return (
    <Canvas
      camera={{ position: [0, 0, 3.2], fov: 45 }}
      gl={{ antialias: true, alpha: true, powerPreference: 'high-performance' }}
      style={{ background: 'linear-gradient(180deg, #1a1a26 0%, #0a0a0f 100%)' }}
      onCreated={({ gl }) => {
        gl.domElement.addEventListener('webglcontextlost', (e) => e.preventDefault(), false);
      }}
    >
      <ambientLight intensity={0.7} />
      <directionalLight position={[4, 4, 4]} intensity={1} />
      <pointLight position={[-2, 1, 2]} intensity={0.4} color="#a78bfa" />
      <Suspense fallback={<Loader />}>
        <ModelErrorBoundary
          url={imageUrl}
          fallback={
            <Html center>
              <img src={imageUrl} alt="" className="max-w-[280px] rounded-lg shadow-xl" />
            </Html>
          }
        >
          <ProductImagePlane url={imageUrl} />
        </ModelErrorBoundary>
        <Environment preset="city" />
      </Suspense>
      <OrbitControls
        enablePan={false}
        minDistance={2}
        maxDistance={5}
        autoRotate={false}
        makeDefault
      />
    </Canvas>
  );
}

export default function ModelViewer({ modelUrl, images, className = '' }) {
  const gallery = images?.filter(Boolean) ?? [];
  const [activeIndex, setActiveIndex] = useState(0);
  const activeImage = gallery[activeIndex];

  if (activeImage) {
    return (
      <div className={`relative bg-surface-elevated rounded-xl overflow-hidden ${className}`}>
        <ImageViewerCanvas key={activeImage} imageUrl={activeImage} />
        {gallery.length > 1 && (
          <div className="absolute bottom-12 left-0 right-0 flex justify-center gap-2 px-3">
            {gallery.map((src, index) => (
              <button
                key={src}
                type="button"
                onClick={() => setActiveIndex(index)}
                className={`w-14 h-14 rounded-lg overflow-hidden border-2 transition-colors ${
                  index === activeIndex ? 'border-accent-light' : 'border-transparent opacity-70 hover:opacity-100'
                }`}
              >
                <img src={src} alt="" className="w-full h-full object-cover" />
              </button>
            ))}
          </div>
        )}
        <div className="absolute bottom-3 left-3 text-xs text-gray-500 bg-surface/80 px-2 py-1 rounded">
          Drag to rotate · Scroll to zoom
        </div>
      </div>
    );
  }

  return (
    <div className={`relative bg-surface-elevated rounded-xl overflow-hidden ${className}`}>
      <Canvas
        camera={{ position: [0, 1, 3], fov: 45 }}
        gl={{ antialias: true, alpha: true, powerPreference: 'high-performance' }}
        style={{ background: 'linear-gradient(180deg, #1a1a26 0%, #0a0a0f 100%)' }}
        onCreated={({ gl }) => {
          gl.domElement.addEventListener('webglcontextlost', (e) => e.preventDefault(), false);
        }}
      >
        <ambientLight intensity={0.4} />
        <directionalLight position={[5, 5, 5]} intensity={1.2} castShadow />
        <pointLight position={[-3, 2, -2]} intensity={0.6} color="#a78bfa" />
        <Suspense fallback={<Loader />}>
          <ModelWithFallback url={modelUrl} />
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
