"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export default function AlertsPage() {
  return (
    <div className="p-6 grid gap-4">
      <Card>
        <CardHeader>
          <CardTitle>Active Alerts</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-gray-600 mb-4">No alerts at the moment.</p>
          <Button variant="outline">Acknowledge Alert</Button>
        </CardContent>
      </Card>
    </div>
  );
}
