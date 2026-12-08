
import { useState } from "react";
import axios from "axios";

function App() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSimulate = async () => {
    setLoading(true);
    setError("");

    try {
      const response = await axios.post(
        "http://localhost:8000/api/simulate",
        {
          scenario: {
            ambient_temperature: 44,
            valve_blockage_percent: 30,
            pump_efficiency: 0.7,
            charging_mode: "fast",
            consecutive_charging_cycles: 2,
            initial_soc: 30,
            duration_minutes: 30
          },
          geometry: {
            center_cell_spacing: 5,
            edge_cell_spacing: 3,
            channel_width: 4,
            baffle_count: 0,
            flow_rate: 1
          }
        }
      );

      setResult(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.message ||
        "Simulation failed"
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white p-10">
      <h1 className="text-4xl font-bold text-cyan-400 mb-6">
        TwinGrid
      </h1>

      <button
        onClick={handleSimulate}
        disabled={loading}
        className="bg-cyan-500 text-black px-6 py-3 rounded-lg font-bold"
      >
        {loading ? "Simulating..." : "Run Simulation"}
      </button>

      {error && (
        <p className="text-red-400 mt-4">{error}</p>
      )}

      {result && (
        <pre className="mt-6 bg-slate-800 p-5 rounded-lg overflow-auto">
          {JSON.stringify(result, null, 2)}
        </pre>
      )}
    </div>
  );
}

export default App;
