import { expect, test } from 'claude-code/testing'

// What Claude Code passes to a ui.render hook for the kit pane
const PANE = {
  plugin: 'team-kit',
  component: 'Pane',
  requestId: 'team-kit',
  surface: 'terminal',
  viewport: { columns: 100, rows: 30 },
  props: {
    title: 'Team kit',
    isFocused: false,
    bodyColumns: 60,
    placement: 'inline',
    scroll: { offset: 0, bodyRows: 10 },
    view: {},
  },
} as const

test('before any rule fires, /kit opens the pane and says so', async ($, on) => {
  const opened: string[] = []
  on('ui.open', ($, e) => {
    opened.push(e.id)
    return { value: { isPlaced: true } }
  })

  const answer = await $.command.run({ command: 'kit', args: '' })
  expect(answer.text).toBe('No team rule has fired yet in this session.')
  expect(opened).toEqual(['team-kit'])

  const ui = await $.ui.mount(PANE)
  expect(await ui.find({ type: 'Text', text: 'None yet.' })).toBeDefined()
})

test('our skills and subagents show in the pane; other tools do not', async ($, on) => {
  // Answer each tool call in Claude Code's place, so no tool runs
  on('tool.call', () => ({ result: 'ok' }))
  on('ui.open', () => ({ value: { isPlaced: true } }))

  await $.tool.call({ tool: 'Read', file_path: 'tools/plan_table.py' })
  await $.tool.call({ tool: 'Skill', skill: 'team-kit:standards' })
  await $.tool.call({ tool: 'Agent', subagent_type: 'team-kit:reviewer-security', description: 'review', prompt: 'x' })
  await $.tool.call({ tool: 'Agent', subagent_type: 'Explore', description: 'look', prompt: 'x' })

  const ui = await $.ui.mount(PANE)
  expect(await ui.find({ type: 'Text', text: /^skill +team-kit:standards$/ })).toBeDefined()
  expect(await ui.find({ type: 'Text', text: /^subagent +team-kit:reviewer-security$/ })).toBeDefined()
  expect(await ui.find({ type: 'Text', text: /Explore/ })).toBeUndefined()

  const answer = await $.command.run({ command: 'kit', args: '' })
  expect(answer.text).toBe(
    '2 team rules fired in this session: skill team-kit:standards, subagent team-kit:reviewer-security',
  )
})

test('a call a hook refuses shows with its reason', async ($, on) => {
  // Answer the call as a settings hook that blocks it would
  on('tool.call', () => ({ deny: 'Force pushes are not allowed in this repository.\nPush to a new branch instead.' }))

  await $.tool.call({ tool: 'Bash', command: 'git push --force' })

  const ui = await $.ui.mount(PANE)
  expect(
    await ui.find({ type: 'Text', text: /^refused +Bash: Force pushes are not allowed in this repository\.$/ }),
  ).toBeDefined()
})
