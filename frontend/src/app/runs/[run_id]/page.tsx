"use client";
import { useParams } from "next/navigation";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function RunDetailPage() {
  const { run_id } = useParams();

  return (
    <div className="p-6">
      <Card>
        <CardHeader>
          <CardTitle>Test Run – {run_id}</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="mb-4 text-gray-600">Results and logs of this run will show here.</p>
          <Badge variant="outline">Status: Pending</Badge>
        </CardContent>
      </Card>
    </div>
  );
}
