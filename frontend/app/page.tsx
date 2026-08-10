import { UploadForm } from "@/components/UploadForm";

export default function HomePage() {
  return (
    <main className="flex min-h-screen flex-col items-center gap-10 px-4 py-16">
      <div className="text-center">
        <h1 className="text-4xl font-bold tracking-tight">Incident Investigator Platform</h1>
        <p className="mt-3 text-lg text-muted-foreground">
          AI-powered Production Incident Investigation using Claude Sonnet
        </p>
      </div>
      <UploadForm />
    </main>
  );
}
