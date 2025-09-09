"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";

export default function PerformancePage() {
  return (
    <div className="p-6">
      <Card>
        <CardHeader>
          <CardTitle>Performance Overview</CardTitle>
        </CardHeader>
        <CardContent>
          <p>Charts and graphs for performance monitoring will load here.</p>
        </CardContent>
      </Card>
    </div>
  );
}
