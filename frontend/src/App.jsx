
import React, { useEffect, useState } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import api from "./api/client";

// Rotating 3D test object
function RotatingCube() {
  const cubeRef = React.useRef();

  useFrame((state, delta) => {
    if (cubeRef.current) {
      cubeRef.current.rotation.x += delta * 0.5;
      cubeRef.current.rotation.y += delta * 0.8;
    }
  });

  return (
    <mesh ref={cubeRef}>
      <boxGeometry args={[2, 2, 2]} />
      <meshStandardMaterial
        color="#22d3ee"
        metalness={0.5}
        roughness={0.25}
      />
    </mesh>
  );
}

function App() {
  const [backendStatus, setBackendStatus] = useState("checking...");
  const [error, setError] = useState("");

  useEffect(() => {
    const checkBackend = async () => {
      try {
        const response = await api.get("/api/health");

        if (response.data.status === "ok") {
          setBackendStatus("ok");
          setError("");
        } else {
          setBackendStatus("error");
          setError("Unexpected backend response");
        }
      } catch (err) {
        console.error("Backend connection failed:", err);
        setBackendStatus("error");
        setError(
          "Cannot connect to backend. Check whether FastAPI is running."
        );
      }
    };

    checkBackend();
  }, []);

  return (
    <main className="min-h-screen bg-[#080d19] text-white p-6 md:p-10">
      <header className="mb-10">
        <h1 className="text-4xl font-bold tracking-tight text-cyan-400">
          TwinGrid
        </h1>

        <p className="mt-2 text-gray-400">
          AI-Assisted EV Battery Digital Twin
        </p>
      </header>

      <section className="grid grid-cols-1 gap-6 md:grid-cols-2">

        {/* Backend status */}
        <div className="rounded-2xl border border-gray-700 bg-[#111827] p-6">
          <h2 className="mb-4 text-xl font-semibold">
            Backend Connection
          </h2>

          <div className="flex items-center gap-3">
            <span
              className={`h-3 w-3 rounded-full ${
                backendStatus === "ok"
                  ? "bg-green-500"
                  : backendStatus === "error"
                  ? "bg-red-500"
                  : "bg-yellow-400"
              }`}
            />

            <p className="text-lg">
              backend: {backendStatus}
            </p>
          </div>

          {error && (
            <p className="mt-3 text-sm text-red-400">
              {error}
            </p>
          )}

          <p className="mt-4 text-sm text-gray-400">
            API: http://127.0.0.1:8000/api/health
          </p>
        </div>

        {/* 3D test scene */}
        <div className="rounded-2xl border border-gray-700 bg-[#111827] p-6">
          <h2 className="mb-4 text-xl font-semibold">
            3D Rendering Test
          </h2>

          <div className="h-72 overflow-hidden rounded-xl bg-[#080d19]">
            <Canvas camera={{ position: [4, 3, 5], fov: 50 }}>
              <ambientLight intensity={1.5} />

              <directionalLight
                position={[5, 5, 5]}
                intensity={2}
              />

              <RotatingCube />

              <OrbitControls enableZoom={true} />
            </Canvas>
          </div>

          <p className="mt-3 text-sm text-gray-400">
            React Three Fiber is rendering a rotating 3D object.
          </p>
        </div>
      </section>

      <footer className="mt-10 text-sm text-gray-500">
        TwinGrid | Phase 1 | Environment Smoke Test
      </footer>
    </main>
  );
}

export default App;
