import React from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import MeetingForm from '@/components/MeetingForm'

const DRAFT = {
  title: 'Intro call',
  date: '2026-12-08',
  startTime: '10:00',
  durationMinutes: 45,
  attendees: ['sam@example.com'],
}

function mockFetch(response: { ok: boolean; body: unknown }) {
  const fetchMock = jest.fn().mockResolvedValue({
    ok: response.ok,
    status: response.ok ? 201 : 502,
    json: () => Promise.resolve(response.body),
  })
  global.fetch = fetchMock as unknown as typeof fetch
  return fetchMock
}

describe('MeetingForm', () => {
  it('prefills the fields from the draft', () => {
    render(<MeetingForm draft={DRAFT} />)
    expect(screen.getByLabelText('Title')).toHaveValue('Intro call')
    expect(screen.getByLabelText('Date')).toHaveValue('2026-12-08')
    expect(screen.getByLabelText('Start time')).toHaveValue('10:00')
    expect(screen.getByLabelText('Duration')).toHaveValue('45')
    expect(screen.getByLabelText(/Attendees/)).toHaveValue('sam@example.com')
  })

  it('tolerates null details from the model', () => {
    render(<MeetingForm draft={{ title: 'Sync', date: null, durationMinutes: null }} />)
    expect(screen.getByLabelText('Date')).toHaveValue('')
    expect(screen.getByLabelText('Duration')).toHaveValue('30')
  })

  it('creates the meeting and shows a confirmation', async () => {
    const fetchMock = mockFetch({ ok: true, body: { id: 'e1', summary: 'Intro call', htmlLink: 'https://cal/e1' } })
    render(<MeetingForm draft={DRAFT} />)

    await userEvent.click(screen.getByRole('button', { name: 'Schedule meeting' }))

    expect(await screen.findByText(/is on the calendar/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Open' })).toHaveAttribute('href', 'https://cal/e1')
    const body = JSON.parse(fetchMock.mock.calls[0][1].body)
    expect(body).toMatchObject({
      title: 'Intro call',
      date: '2026-12-08',
      start_time: '10:00',
      duration_minutes: 45,
      attendees: ['sam@example.com'],
    })
  })

  it('shows the server error and keeps the form', async () => {
    mockFetch({ ok: false, body: { detail: 'Calendar is not connected.' } })
    render(<MeetingForm draft={DRAFT} />)

    await userEvent.click(screen.getByRole('button', { name: 'Schedule meeting' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Calendar is not connected.')
    expect(screen.getByRole('button', { name: 'Schedule meeting' })).toBeEnabled()
  })

  it('locks the form while disabled (still streaming)', () => {
    render(<MeetingForm draft={DRAFT} disabled />)
    expect(screen.getByRole('button', { name: 'Schedule meeting' })).toBeDisabled()
  })
})
