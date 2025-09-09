"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";

export default function ModelValidationPage() {
  return (
    <div className="p-6">
      <Card>
        <CardHeader>
          <CardTitle>Model Validation</CardTitle>
        </CardHeader>
        <CardContent>
          <p>Evaluate models against benchmarks and validation rules.</p>
        </CardContent>
      </Card>
    </div>
  );
}
