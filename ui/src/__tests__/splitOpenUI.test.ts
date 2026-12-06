import { splitOpenUI } from '@/lib/splitOpenUI'

describe('splitOpenUI', () => {
  it('returns plain markdown untouched', () => {
    expect(splitOpenUI('Hello **there**')).toEqual([{ kind: 'markdown', text: 'Hello **there**' }])
  })

  it('splits text and a closed openui-lang fence', () => {
    const content = 'Here you go:\n\n```openui-lang\nroot = MeetingForm("Sync")\n```\n\nDone.'
    expect(splitOpenUI(content)).toEqual([
      { kind: 'markdown', text: 'Here you go:\n\n' },
      { kind: 'openui', code: 'root = MeetingForm("Sync")', complete: true },
      { kind: 'markdown', text: '\n\nDone.' },
    ])
  })

  it('marks an unclosed fence as incomplete while streaming', () => {
    expect(splitOpenUI('Sure\n```openui-lang\nroot = MeetingForm("Sy')).toEqual([
      { kind: 'markdown', text: 'Sure\n' },
      { kind: 'openui', code: 'root = MeetingForm("Sy', complete: false },
    ])
  })

  it('leaves other code fences in the markdown', () => {
    const content = '```python\nprint(1)\n```'
    expect(splitOpenUI(content)).toEqual([{ kind: 'markdown', text: content }])
  })
})
