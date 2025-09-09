"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";

export default function WorkflowTestPage() {
  return (
    <div className="p-6">
      <Card>
        <CardHeader>
          <CardTitle>Workflow Testing</CardTitle>
        </CardHeader>
        <CardContent>
          <p>Validate and run agent workflows.</p>
        </CardContent>
      </Card>
    </div>
  );
}
