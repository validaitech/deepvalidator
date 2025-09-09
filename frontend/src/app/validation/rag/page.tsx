"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";

export default function RagValidationPage() {
  return (
    <div className="p-6">
      <Card>
        <CardHeader>
          <CardTitle>RAG Validation</CardTitle>
        </CardHeader>
        <CardContent>
          <p>Validate retrieval-augmented generation workflows here.</p>
        </CardContent>
      </Card>
    </div>
  );
}
