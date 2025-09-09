"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";


export default function SummarizationValidationPage() {
  return (
    <div className="p-6">
      <Card>
        <CardHeader>
          <CardTitle>Summarization Validation</CardTitle>
        </CardHeader>
        <CardContent>
          <p>Test summarization accuracy and quality.</p>
        </CardContent>
      </Card>
    </div>
  );
}
