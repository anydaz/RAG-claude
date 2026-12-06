import {
  createLibrary,
  defineComponent,
  useIsStreaming,
  type PromptOptions,
} from "@openuidev/react-lang";
import { z } from "zod/v4";
import MeetingForm, { type MeetingDraft } from "@/components/MeetingForm";

// Arguments are positional in OpenUI Lang, so this order is part of the contract
// with the calendar agent's prompt (backend/app/agents/prompts/openui_meeting.md).
const meetingFormProps = z.object({
  title: z.string().describe("Meeting title"),
  date: z.string().optional().describe("Date as YYYY-MM-DD"),
  startTime: z.string().optional().describe("Start time as HH:MM, 24-hour"),
  durationMinutes: z.number().optional().describe("Length in minutes, default 30"),
  attendees: z.array(z.string()).optional().describe("Attendee email addresses"),
  description: z.string().optional().describe("Agenda or notes"),
});

function StreamingAwareMeetingForm({ props }: { props: MeetingDraft }) {
  const isStreaming = useIsStreaming();
  // While the program streams, props keep growing ("Sy" → "Sync"): remount on
  // every change so the form's local state starts from the final values.
  const key = isStreaming ? JSON.stringify(props) : "ready";
  return <MeetingForm key={key} draft={props} disabled={isStreaming} />;
}

const MeetingFormComponent = defineComponent({
  name: "MeetingForm",
  description:
    "Editable form the user reviews and submits to create a calendar meeting. Prefill every detail you know.",
  props: meetingFormProps,
  component: StreamingAwareMeetingForm,
});

export const meetingLibrary = createLibrary({
  components: [MeetingFormComponent],
  root: "MeetingForm",
});

export const MEETING_PROMPT_OPTIONS: PromptOptions = {
  inlineMode: true,
  toolCalls: false,
  bindings: false,
  examples: [
    `root = MeetingForm("Intro call", "2026-12-08", "10:00", 30, ["sam@example.com"], "Get to know each other")`,
    `root = MeetingForm("Meeting")`,
    `root = MeetingForm("Design review", null, null, 60, ["alex@example.com"])`,
  ],
  additionalRules: [
    "Each message is rendered on its own: always output the COMPLETE MeetingForm program, never a partial edit.",
    "Leave out details the user has not given rather than inventing them. Use null for an unknown argument that comes before a known one.",
  ],
};
