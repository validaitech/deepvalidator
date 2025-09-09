"use client";

import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";

type MetricsPoint = {
  date: string | number | null;
  pass_rate: number | string | null;
  latency: number | string | null;
};

export default function TestMetrics({ data }: { data?: MetricsPoint[] }) {
  // ✅ Normalize & sanitize incoming data
  const chartData =
    Array.isArray(data) && data.length > 0
      ? data
          .filter((d) => d && d.pass_rate != null && d.latency != null)
          .map((d, i) => {
            const passRate = Number(d?.pass_rate);
            const latency = Number(d?.latency);

            return {
              date: d?.date ? String(d.date) : `Point ${i + 1}`,
              pass_rate:
                Number.isFinite(passRate) && !isNaN(passRate) ? passRate : 0,
              latency:
                Number.isFinite(latency) && !isNaN(latency) ? latency : 0,
            };
          })
      : [
          { date: "Sept 1", pass_rate: 0.9, latency: 1.4 },
          { date: "Sept 2", pass_rate: 0.88, latency: 1.2 },
          { date: "Sept 3", pass_rate: 0.95, latency: 1.8 },
        ];

  return (
    <div className="card p-6 mt-10">
      <h2 className="mb-4 text-xl font-semibold">Test Metrics Over Time</h2>

      {/* ✅ Responsive container MUST have explicit width & height */}
      <div style={{ width: "100%", height: 300 }}>
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart
            data={chartData}
            margin={{ top: 10, right: 30, left: 0, bottom: 0 }}
          >
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />

            {/* ✅ Y-axis safeguards */}
            <YAxis
              yAxisId="left"
              domain={[0, 1]}
              tickFormatter={(v: number) =>
                !Number.isFinite(v) ? "0%" : `${Math.round(v * 100)}%`
              }
            />
            <YAxis
              yAxisId="right"
              orientation="right"
              domain={[0, "auto"]}
              tickFormatter={(v: number) =>
                !Number.isFinite(v) ? "0s" : `${v}s`
              }
            />

            {/* ✅ Tooltip safeguards */}
            <Tooltip
              formatter={(value: unknown, name: string) => {
                const num = Number(value);
                if (!Number.isFinite(num)) {
                  return name === "pass_rate" ? "0%" : "0s";
                }
                return name === "pass_rate"
                  ? `${Math.round(num * 100)}%`
                  : `${num}s`;
              }}
            />

            {/* ✅ Safe Area rendering */}
            <Area
              yAxisId="left"
              type="monotone"
              dataKey="pass_rate"
              stroke="#6366F1"
              fill="#818CF8"
              name="Pass Rate"
              connectNulls
            />
            <Area
              yAxisId="right"
              type="monotone"
              dataKey="latency"
              stroke="#10B981"
              fill="#6EE7B7"
              name="Latency"
              connectNulls
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
