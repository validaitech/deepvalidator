"use client";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";

export default function DataValidationPage() {
  return (
    <div className="p-6">
      <Card>
        <CardHeader>
          <CardTitle>Data Validation</CardTitle>
        </CardHeader>
        <CardContent>
          <p>Upload dataset and view validation results here.</p>
        </CardContent>
      </Card>
    </div>
  );
}
