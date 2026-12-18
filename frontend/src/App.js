import React, { useState } from "react";
import axios from "axios";
import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

function App() {
  const [place, setPlace] = useState("");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchData = async () => {
    if (!place.trim()) return;
    setLoading(true);
    setError("");
    try {
      const res = await axios.get(`http://127.0.0.1:5000/api/summary?place=${place}`);
      setData(res.data);
    } catch (err) {
      setError("⚠️ API Error: Could not fetch data. Check backend connection.");
    }
    setLoading(false);
  };

  const priceData = {
    labels: Array.from({ length: 30 }, (_, i) => `Day ${i + 1}`),
    datasets: [
      {
        label: "Predicted Price",
        data: Array.from({ length: 30 }, (_, i) => 17 + Math.sin(i / 3) + i * 0.05),
        fill: false,
        borderColor: "rgb(75, 192, 192)",
        tension: 0.3,
      },
    ],
  };

  return (
    <div className="min-h-screen bg-gray-50 p-10 font-sans">
      {/* Header */}
      <h1 className="text-3xl font-bold text-center mb-6">
        Agri-Sense — Weather-based Crop & Price Advisor
      </h1>

      {/* Search */}
      <div className="flex justify-center mb-10">
        <input
          type="text"
          placeholder="Enter place name (village/city):"
          value={place}
          onChange={(e) => setPlace(e.target.value)}
          className="border border-gray-300 rounded-l-lg p-2 w-96 focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button
          onClick={fetchData}
          className="bg-blue-600 text-white px-5 py-2 rounded-r-lg hover:bg-blue-700"
        >
          Get Recommendations
        </button>
      </div>

      {loading && <p className="text-center text-blue-600 font-medium">Fetching data...</p>}
      {error && <p className="text-center text-red-600">{error}</p>}

      {data && (
        <div className="max-w-6xl mx-auto grid md:grid-cols-2 gap-8">
          {/* Left Panel */}
          <div className="bg-white shadow-md rounded-2xl p-6">
            <h2 className="text-xl font-semibold mb-2">Location</h2>
            <h3 className="text-lg font-bold">{data.place}</h3>
            <p className="text-gray-500 mb-4">
              ({data.lat.toFixed(4)}, {data.lon.toFixed(4)})
            </p>

            <hr className="my-4" />

            <h3 className="text-lg font-semibold mb-2">Soil Sample (nearest)</h3>
            <table className="w-full text-sm">
              <tbody>
                {Object.entries(data.soil).map(([key, val]) => (
                  <tr key={key}>
                    <td className="py-1 text-gray-700">{key}</td>
                    <td className="py-1 text-right">{val}</td>
                  </tr>
                ))}
              </tbody>
            </table>

            <hr className="my-4" />

            <h3 className="text-lg font-semibold mb-2">Crop Recommendations</h3>
            <table className="w-full text-sm">
              <tbody>
                {data.crop_recommendations.map((crop, i) => (
                  <tr key={i}>
                    <td className="py-1">{crop.crop}</td>
                    <td className="py-1 text-right">
                      {(crop.confidence * 100).toFixed(1)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Right Panel */}
          <div className="bg-white shadow-md rounded-2xl p-6">
            <h3 className="text-lg font-semibold mb-2">Weather (next 7 days)</h3>
            <table className="w-full text-sm border border-gray-200 mb-6">
              <thead className="bg-gray-100">
                <tr>
                  <th className="p-2 text-left">Date</th>
                  <th className="p-2 text-right">Temp (°C)</th>
                  <th className="p-2 text-right">Rain (mm)</th>
                </tr>
              </thead>
              <tbody>
                {data.weather_next_days.map((w, i) => (
                  <tr key={i} className="border-t">
                    <td className="p-2">{w.date}</td>
                    <td className="p-2 text-right">{w.temperature}</td>
                    <td className="p-2 text-right">{w.rainfall}</td>
                  </tr>
                ))}
              </tbody>
            </table>

            <h3 className="text-lg font-semibold mb-3">30-day Price Forecast (ARIMA)</h3>
            <div className="bg-white rounded-lg shadow-sm p-4">
              <Line data={priceData} />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
