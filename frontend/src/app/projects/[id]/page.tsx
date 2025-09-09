"use client";
import { useParams } from "next/navigation";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";

export default function ProjectDetailPage() {
  const { id } = useParams();

  return (
    <div className="p-6">
      <Card>
        <CardHeader>
          <CardTitle>Project Details – {id}</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-gray-600">Details of the project will load here.</p>
        </CardContent>
      </Card>
    </div>
  );
}
