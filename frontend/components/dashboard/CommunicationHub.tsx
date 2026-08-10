"use client";

import { useCallback, useState } from "react";
import { Loader2, MessagesSquare, Sparkles } from "lucide-react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { CommunicationTabPanel } from "@/components/dashboard/CommunicationTabPanel";
import { useCommunicationDrafts } from "@/hooks/useCommunicationDrafts";
import { COMMUNICATION_TABS } from "@/lib/communication";
import type { CommunicationAudience } from "@/types/communication";
import type { IncidentInfo, InvestigationReport } from "@/types/investigation";

interface CommunicationHubProps {
  incident: IncidentInfo;
  report: InvestigationReport;
}

/**
 * The natural continuation of the investigation report: turns the completed
 * findings into editable, audience-specific communication drafts. Generation is
 * explicit (a button, not automatic) since it is a second paid AI call the user
 * may not always want.
 *
 * This is a POC — drafts only. Nothing here sends anything anywhere.
 */
export function CommunicationHub({ incident, report }: CommunicationHubProps) {
  const [activeTab, setActiveTab] = useState<CommunicationAudience>("CLIENT");
  const {
    status,
    error,
    drafts,
    generate,
    updateField,
    regenerate,
    regeneratingAudience,
    regenerateError,
  } = useCommunicationDrafts(incident, report);

  // Stable identity so <Tabs>'s context memo (keyed on this callback) actually holds.
  const handleTabChange = useCallback((value: string) => {
    setActiveTab(value as CommunicationAudience);
  }, []);

  return (
    <Card>
      <CardHeader className="space-y-1.5">
        <div className="flex items-center gap-2">
          <MessagesSquare className="h-5 w-5 text-muted-foreground" aria-hidden="true" />
          <CardTitle>Stakeholder Communication Hub</CardTitle>
        </div>
        <p className="text-sm text-muted-foreground">
          Generate AI-assisted communication drafts based on the completed investigation.
        </p>
      </CardHeader>
      <CardContent>
        {status === "idle" && (
          <EmptyState onGenerate={generate} />
        )}

        {status === "generating" && <GeneratingState />}

        {status === "error" && (
          <div className="space-y-4">
            <Alert variant="destructive">
              <AlertTitle>Could not generate communications</AlertTitle>
              <AlertDescription>{error}</AlertDescription>
            </Alert>
            <Button type="button" onClick={generate}>
              Try again
            </Button>
          </div>
        )}

        {status === "ready" && drafts && (
          <Tabs value={activeTab} onValueChange={handleTabChange}>
            <TabsList>
              {COMMUNICATION_TABS.map((tab) => (
                <TabsTrigger key={tab.audience} value={tab.audience}>
                  {tab.label}
                </TabsTrigger>
              ))}
            </TabsList>

            {COMMUNICATION_TABS.map((tab) => (
              <TabsContent key={tab.audience} value={tab.audience} className="space-y-3">
                <p className="text-xs text-muted-foreground">{tab.description}</p>
                <CommunicationTabPanel
                  audienceLabel={tab.label}
                  fields={drafts[tab.audience]}
                  onFieldChange={(fieldKey, value) => updateField(tab.audience, fieldKey, value)}
                  onRegenerate={() => regenerate(tab.audience)}
                  isRegenerating={regeneratingAudience === tab.audience}
                  regenerateError={activeTab === tab.audience ? regenerateError : null}
                />
              </TabsContent>
            ))}
          </Tabs>
        )}
      </CardContent>
    </Card>
  );
}

function EmptyState({ onGenerate }: { onGenerate: () => void }) {
  return (
    <div className="flex flex-col items-center gap-4 rounded-lg border border-dashed border-input py-10 text-center">
      <Sparkles className="h-8 w-8 text-muted-foreground" aria-hidden="true" />
      <div className="space-y-1">
        <p className="text-sm font-medium text-foreground">No communications generated yet</p>
        <p className="text-sm text-muted-foreground">
          Draft client, engineering, executive, support, and status page updates from this
          investigation in one step.
        </p>
      </div>
      <Button type="button" onClick={onGenerate}>
        <Sparkles className="mr-2 h-4 w-4" aria-hidden="true" />
        Generate Communications
      </Button>
    </div>
  );
}

function GeneratingState() {
  return (
    <div className="flex flex-col items-center gap-3 rounded-lg border border-dashed border-input py-10 text-center">
      <Loader2 className="h-6 w-6 animate-spin text-muted-foreground" aria-hidden="true" />
      <p className="text-sm text-muted-foreground">Generating Communications...</p>
    </div>
  );
}
