"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";

import { Button } from "@/components/ui/button";

export default function AgentTestPage() {
  return (
    <div className="p-6">
      <Card>
        <CardHeader>
          <CardTitle>Agent Testing</CardTitle>
        </CardHeader>
        <CardContent>
          <p>Run test prompts on your agents here.</p>
          <Button className="mt-4">Run Test</Button>
        </CardContent>
      </Card>
    </div>
  );
}
