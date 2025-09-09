"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export default function ToolsPage() {
  return (
    <div className="p-6">
      <Card>
        <CardHeader>
          <CardTitle>Agent Tools</CardTitle>
        </CardHeader>
        <CardContent>
          <p>Browse and validate tools available for agents.</p>
          <Button variant="outline" className="mt-4">Validate Tool</Button>
        </CardContent>
      </Card>
    </div>
  );
}
