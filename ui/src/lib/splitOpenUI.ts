export type MessageSegment =
  | { kind: "markdown"; text: string }
  | { kind: "openui"; code: string; complete: boolean };

// The calendar agent answers in OpenUI "inline mode": chat text with optional
// ```openui-lang fenced programs. Split them so text renders as markdown and
// programs render as UI. An unclosed fence (still streaming) is marked incomplete.
const OPEN_FENCE = "```openui-lang";
const CLOSE_FENCE = "```";

export function splitOpenUI(content: string): MessageSegment[] {
  const segments: MessageSegment[] = [];
  let rest = content;

  while (rest.length > 0) {
    const open = rest.indexOf(OPEN_FENCE);
    if (open === -1) {
      pushMarkdown(segments, rest);
      break;
    }
    pushMarkdown(segments, rest.slice(0, open));

    const codeStart = open + OPEN_FENCE.length;
    const close = rest.indexOf(CLOSE_FENCE, codeStart);
    const complete = close !== -1;
    const code = rest.slice(codeStart, complete ? close : undefined).trim();
    segments.push({ kind: "openui", code, complete });
    rest = complete ? rest.slice(close + CLOSE_FENCE.length) : "";
  }

  return segments;
}

function pushMarkdown(segments: MessageSegment[], text: string) {
  if (text.trim()) segments.push({ kind: "markdown", text });
}
