import { createLibrary, defineComponent } from "@openuidev/react-lang";
import { z } from "zod/v4";
const MeetingForm = defineComponent({
  name: "MeetingForm",
  description: "Interactive form to schedule a meeting",
  props: z.object({
    title: z.string().describe("Meeting title"),
    date: z.string().optional().describe("YYYY-MM-DD"),
  }),
  component: () => null,
});
const lib = createLibrary({ components: [MeetingForm], root: "MeetingForm" });
const p = lib.prompt({ preamble: "PRE", inlineMode: true, toolCalls: false, bindings: false, examples: ['root = MeetingForm("Sync", "2026-12-08")'] });
console.log(p); console.log("LEN", p.length);
