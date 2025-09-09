"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";

export default function MetricsPage() {
  return (
    <div className="p-6 grid gap-4 md:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle>System Metrics</CardTitle>
        </CardHeader>
        <CardContent>
          <p>CPU, Memory, and latency stats will go here.</p>
        </CardContent>
      </Card>
    </div>
  );
}
