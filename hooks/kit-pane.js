// The kit pane: which of our team's rules fired in this session, and a /kit command that opens it.
// A rule fires when Claude loads one of team-kit's skills, starts one of team-kit's subagents,
// or a hook refuses a tool call.

// The pane's id, used to open it and to recognize it when drawing
const PANE = 'team-kit'
// Our plugin's skills and subagents are named team-kit:<name>
const OURS = /^team-kit:/

// What fired, oldest first, shared by the hooks below
const fired = []

// The text /kit prints in the transcript
function summary() {
  if (fired.length === 0) return 'No team rule has fired yet in this session.'
  const one = fired.length === 1 ? ' team rule' : ' team rules'
  return fired.length + one + ' fired in this session: ' + fired.map((f) => f.kind + ' ' + f.name).join(', ')
}

// Claude Code calls this once when the mod loads
export function register(on) {
  // Runs when the session starts, before your first prompt: adds /kit
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'kit', description: 'Show which team rules fired in this session', immediate: true })
    return next(e)
  })

  // Runs each time Claude is about to use a tool, in this session or in a subagent
  on('tool.call', async ($, e, next) => {
    // One of our skills loading, or one of our subagents starting
    const name = e.tool === 'Skill' ? e.skill : e.tool === 'Agent' ? e.subagent_type : ''
    if (OURS.test(name ?? '')) {
      fired.push({ kind: e.tool === 'Skill' ? 'skill' : 'subagent', name })
      // Ask Claude Code to draw the pane again, so the new row shows
      $.ui.invalidate('ui.render')
    }
    // Let the tool run, and keep its result
    const result = await next(e)
    // A hook or a rule refused the call: Claude reads the reason
    if (result.deny) {
      fired.push({ kind: 'refused', name: e.tool, why: result.deny.split('\n')[0].slice(0, 80) })
      $.ui.invalidate('ui.render')
    }
    return result
  })

  // Runs when you type /kit: opens the pane and prints the summary
  on('command.run', { command: 'kit' }, async ($) => {
    try {
      await $.ui.open({ id: PANE, title: 'Team kit' })
    } catch {
      // The pane is already open
    }
    return { text: summary() }
  })

  // Runs each time Claude Code draws a pane
  on('ui.render', { component: 'Pane' }, async ($, e, next) => {
    // Leave other mods' panes alone
    if (e.requestId !== PANE) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    const rows = fired.map((f) =>
      Text({ children: [f.kind.padEnd(9) + f.name + (f.why ? ': ' + f.why : '')] }),
    )
    return Box({
      flexDirection: 'column',
      children: [
        Text({ bold: true, children: ['Team rules fired this session'] }),
        ...(rows.length > 0 ? rows : [Text({ dimColor: true, children: ['None yet.'] })]),
      ],
    })
  })
}
