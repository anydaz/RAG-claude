export type NewMeeting = {
  title: string;
  date: string; // YYYY-MM-DD
  startTime: string; // HH:MM, 24-hour
  durationMinutes: number;
  attendees: string[];
  description?: string;
};

export type ScheduledMeeting = {
  id: string;
  summary?: string;
  htmlLink?: string;
};

export function browserTimeZone(): string {
  return Intl.DateTimeFormat().resolvedOptions().timeZone;
}

export async function createMeeting(
  meeting: NewMeeting,
): Promise<ScheduledMeeting> {
  const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/calendar/events`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      title: meeting.title,
      date: meeting.date,
      start_time: meeting.startTime,
      duration_minutes: meeting.durationMinutes,
      time_zone: browserTimeZone(),
      attendees: meeting.attendees,
      description: meeting.description,
    }),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    const detail = typeof body?.detail === "string" ? body.detail : null;
    throw new Error(detail ?? `Server error: ${res.status}`);
  }
  return res.json();
}
