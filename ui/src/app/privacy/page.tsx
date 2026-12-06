import LegalPage, { type LegalSection } from "@/components/LegalPage";

export const metadata = {
  title: "Privacy Policy",
  description: "How this site handles your data",
};

const sections: LegalSection[] = [
  {
    heading: "What this site is",
    body: "This is a personal website with an AI assistant that answers questions about the owner's professional background and can manage the owner's own calendar.",
  },
  {
    heading: "Chat messages",
    body: "Messages you send in the chat are processed to generate a reply, which includes sending them to a third-party language model provider. Conversations are not stored on this server after the reply is returned, and are not used for advertising or sold to anyone.",
  },
  {
    heading: "Google Calendar data",
    body: "The assistant connects to the site owner's Google Calendar only, using an access token authorized by the owner. It reads and creates events on that calendar when a chat request asks for it. Visitors are never asked to sign in with Google, and no visitor's Google data is accessed.",
  },
  {
    heading: "Google API Services User Data Policy",
    body: "Use and transfer of information received from Google APIs adheres to the Google API Services User Data Policy, including the Limited Use requirements. Calendar data is used only to answer the request it was fetched for and is not shared, sold, or used to train models.",
  },
  {
    heading: "Contact",
    body: "Questions about this policy can be sent to the site owner through the contact details on the home page.",
  },
];

export default function PrivacyPage() {
  return <LegalPage title="Privacy Policy" updated="December 6, 2026" sections={sections} />;
}
