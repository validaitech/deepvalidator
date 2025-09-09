"use client";
import { useParams } from "next/navigation";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export default function ReportDetailPage() {
  const { report_id } = useParams();

  return (
    <div className="p-6">
      <Card>
        <CardHeader>
          <CardTitle>Report – {report_id}</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-gray-600 mb-4">Generated report details will be displayed here.</p>
          <Button>Download Report</Button>
        </CardContent>
      </Card>
    </div>
  );
}
