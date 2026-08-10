"use client";

import { useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { FileText, Loader2, UploadCloud, X } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { LoadingProgress } from "@/components/LoadingProgress";
import {
  INVESTIGATION_RESULT_STORAGE_KEY,
  MAX_FILES_PER_REQUEST,
  MAX_FILE_SIZE_BYTES,
  SUPPORTED_FILE_EXTENSIONS,
} from "@/lib/constants";
import { ApiRequestError, investigateIncident } from "@/services/api";

const investigationFormSchema = z.object({
  title: z
    .string()
    .trim()
    .min(3, "Incident title must be at least 3 characters.")
    .max(200, "Incident title must be under 200 characters."),
  description: z.string().trim().max(2000, "Description must be under 2000 characters.").optional(),
  files: z
    .array(z.instanceof(File))
    .min(1, "Upload at least one log file.")
    .max(MAX_FILES_PER_REQUEST, `Upload at most ${MAX_FILES_PER_REQUEST} files.`)
    .refine(
      (files) => files.every((file) => hasSupportedExtension(file.name)),
      `Only ${SUPPORTED_FILE_EXTENSIONS.join(", ")} files are supported.`
    )
    .refine(
      (files) => files.every((file) => file.size <= MAX_FILE_SIZE_BYTES),
      `Each file must be under ${MAX_FILE_SIZE_BYTES / (1024 * 1024)}MB.`
    ),
});

type InvestigationFormValues = z.infer<typeof investigationFormSchema>;

function hasSupportedExtension(filename: string): boolean {
  const lower = filename.toLowerCase();
  return SUPPORTED_FILE_EXTENSIONS.some((ext) => lower.endsWith(ext));
}

function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function UploadForm() {
  const router = useRouter();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [complete, setComplete] = useState(false);

  const {
    register,
    handleSubmit,
    watch,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<InvestigationFormValues>({
    resolver: zodResolver(investigationFormSchema),
    defaultValues: { title: "", description: "", files: [] },
  });

  const selectedFiles = watch("files");

  function handleFilesSelected(fileList: FileList | null) {
    if (!fileList) return;
    const incoming = Array.from(fileList);
    const merged = [...selectedFiles, ...incoming].filter(
      (file, index, all) => all.findIndex((f) => f.name === file.name && f.size === file.size) === index
    );
    setValue("files", merged, { shouldValidate: true });
    if (fileInputRef.current) fileInputRef.current.value = "";
  }

  function removeFile(fileName: string) {
    setValue(
      "files",
      selectedFiles.filter((file) => file.name !== fileName),
      { shouldValidate: true }
    );
  }

  async function onSubmit(values: InvestigationFormValues) {
    setSubmitError(null);
    setComplete(false);
    try {
      const result = await investigateIncident({
        title: values.title,
        description: values.description,
        files: values.files,
      });
      setComplete(true);
      sessionStorage.setItem(INVESTIGATION_RESULT_STORAGE_KEY, JSON.stringify(result));
      // Brief pause so "Complete" is actually visible before navigating away.
      await new Promise((resolve) => setTimeout(resolve, 400));
      router.push("/result");
    } catch (error) {
      setComplete(false);
      if (error instanceof ApiRequestError) {
        setSubmitError(error.message);
      } else {
        setSubmitError("Something went wrong while analyzing the incident. Please try again.");
      }
    }
  }

  return (
    <Card className="w-full max-w-2xl">
      <CardHeader>
        <CardTitle>Investigate an Incident</CardTitle>
        <CardDescription>
          Upload production logs and Claude Sonnet will reconstruct the incident timeline and root cause.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form className="space-y-6" onSubmit={handleSubmit(onSubmit)} noValidate>
          <div className="space-y-2">
            <Label htmlFor="title">Incident Title</Label>
            <Input
              id="title"
              placeholder="e.g. Checkout service outage - Aug 5"
              {...register("title")}
            />
            {errors.title && <p className="text-sm text-destructive">{errors.title.message}</p>}
          </div>

          <div className="space-y-2">
            <Label htmlFor="description">Incident Description (optional)</Label>
            <Textarea
              id="description"
              placeholder="Any additional context about what was observed..."
              {...register("description")}
            />
            {errors.description && (
              <p className="text-sm text-destructive">{errors.description.message}</p>
            )}
          </div>

          <div className="space-y-2">
            <Label htmlFor="files">Upload Files</Label>
            <label
              htmlFor="files"
              className="flex flex-col items-center justify-center gap-2 rounded-lg border border-dashed border-input px-6 py-10 text-center cursor-pointer hover:bg-accent transition-colors"
            >
              <UploadCloud className="h-8 w-8 text-muted-foreground" aria-hidden="true" />
              <span className="text-sm font-medium">Click to select log files</span>
              <span className="text-xs text-muted-foreground">
                Supports {SUPPORTED_FILE_EXTENSIONS.join(", ")} — up to{" "}
                {MAX_FILE_SIZE_BYTES / (1024 * 1024)}MB each
              </span>
            </label>
            <input
              ref={fileInputRef}
              id="files"
              type="file"
              multiple
              accept={SUPPORTED_FILE_EXTENSIONS.join(",")}
              className="sr-only"
              onChange={(event) => handleFilesSelected(event.target.files)}
            />
            {errors.files && (
              <p className="text-sm text-destructive">{errors.files.message as string}</p>
            )}

            {selectedFiles.length > 0 && (
              <ul className="mt-2 divide-y divide-border rounded-md border border-border">
                {selectedFiles.map((file) => (
                  <li key={file.name} className="flex items-center justify-between gap-2 px-3 py-2 text-sm">
                    <span className="flex items-center gap-2 truncate">
                      <FileText className="h-4 w-4 shrink-0 text-muted-foreground" aria-hidden="true" />
                      <span className="truncate">{file.name}</span>
                      <span className="shrink-0 text-xs text-muted-foreground">
                        {formatFileSize(file.size)}
                      </span>
                    </span>
                    <button
                      type="button"
                      onClick={() => removeFile(file.name)}
                      aria-label={`Remove ${file.name}`}
                      className="text-muted-foreground hover:text-destructive"
                    >
                      <X className="h-4 w-4" />
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {submitError && (
            <Alert variant="destructive">
              <AlertTitle>Investigation failed</AlertTitle>
              <AlertDescription>{submitError}</AlertDescription>
            </Alert>
          )}

          <Button type="submit" size="lg" className="w-full" disabled={isSubmitting}>
            {isSubmitting ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Analyzing Incident...
              </>
            ) : (
              "Analyze Incident"
            )}
          </Button>

          <LoadingProgress active={isSubmitting} complete={complete} />
        </form>
      </CardContent>
    </Card>
  );
}
