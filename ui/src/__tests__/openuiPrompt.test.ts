import fs from 'fs'
import path from 'path'
import { meetingLibrary, MEETING_PROMPT_OPTIONS } from '@/lib/openui/meetingLibrary'

// The backend calendar agent sends this prompt to the LLM so it can answer with
// OpenUI Lang. It is generated from the UI library; regenerate with
// `npm run openui:prompt` whenever the library changes.
const PROMPT_PATH = path.resolve(__dirname, '../../../backend/app/agents/prompts/openui_meeting.md')

describe('OpenUI meeting prompt', () => {
  const generated = meetingLibrary.prompt(MEETING_PROMPT_OPTIONS) + '\n'

  it('matches the prompt committed for the backend', () => {
    if (process.env.UPDATE_OPENUI_PROMPT === '1') {
      fs.writeFileSync(PROMPT_PATH, generated)
    }
    expect(fs.readFileSync(PROMPT_PATH, 'utf8')).toBe(generated)
  })
})
