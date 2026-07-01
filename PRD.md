# Helm — PRD

> **Status:** Draft v1 · **Scope:** Full product vision, with v1 boundaries marked · **Audience:** Solo builder (Alexander)

---

## Problem Statement

Running one Pi Coding agent is easy. Running five across three repos — one waiting on input, one committing, one deep in a refactor, one dispatching subagents — is where context collapses. Today this means a dozen terminal tabs, no at-a-glance status, no way to see which session needs me right now, no idea what tokens any of it cost, and constant context-switching out to a separate git client, a separate browser for issues, and a separate editor for notes.

The missing thing is not "another terminal." It is a **control surface**: one place where every Pi session is visible, switchable in a keystroke, and surrounded by the git, issues, memory, and skills that the work actually touches. Pi already has powerful multi-session primitives — intercom, subagents, context forks, LCM compression, cross-session search — but nothing surfaces them. They die in the terminal scrollback.

## Solution

**Helm is a desktop control surface for running many Pi Coding agents in parallel, grouped by project, without losing track of any of them.**

- **Terminal-first.** Every session is a real terminal (think Supacode or cmux, maybe use libghostty — pluggable).
- **Fleet view.** A home grid showing every session with live status (running / awaiting input / error / done), grouped by project, with per-project counts. This is the primary surface — not a tab bar.
- **Attention routing.** Desktop notifications + a global "needs attention" queue so a session waiting on input or hitting an error finds me instead of me polling.
- **Pi-native coordination.** Inter-session intercom messages and subagent dispatches are surfaced and routable. A planner-worker topology across projects is visible, not hidden.
- **Session lifecycle.** Pause / resume / stop / kill / fork / clone. The things you do to a running session, not just "run it."
- **Git & issues, first-class.** GitHub, GitLab, Codeberg. Live diff review → commit → push → PR/MR in one screen. Issues readable, writable, and launchable ("start a session on this issue").
- **Extension access.** Memory files (user / project / global / failure) and skills are editable and searchable in-app, where the agents live.
- **File browser + Code editor + Markdown editor** for the docs and notes that grow around real work.
- **Cost & context oversight.** Token usage and $ per session / project / model. Per-session context-fullness (LCM) so I know when a session is getting expensive or about to lose detail.
- **Impeccable skill** for UI design.

**Success criterion:** I never lose a session, never miss one waiting on input, and never context-switch out of Helm to ship.

---

## Vocabulary (domain glossary)

| Term                 | Meaning                                                      |
|----------------------|--------------------------------------------------------------|
| **Session**          | One running Pi Coding agent instance, scoped to a cwd.       |
| **Vessel**           | A project — a cwd with its sessions, git repo, issues, memory, and skills. (Nautical register, used sparingly.) |
| **Fleet**            | The set of all vessels / all sessions. The home view.        |
| **Helm**             | This app; also the act of steering sessions.                 |
| **Attention**        | A session state requiring the user: awaiting input, errored, or completed. |
| **Intercom message** | A message routed between Pi sessions via Pi's intercom primitive. |
| **Subagent**         | A worker Pi spawns from a parent session.                    |
| **Context-fullness** | How full a session's context window is, per Pi's LCM/compression state. |

---

## User Stories

### Fleet & navigation
1. As the operator, I want a home grid showing every session as a card with live status, so that I can see the whole fleet at a glance.
2. As the operator, I want sessions grouped by project, so that I can think in projects, not in tabs.
3. As the operator, I want per-project counts (running / awaiting input / error / done), so that I can spot the project that needs me.
4. As the operator, I want to switch to any session in one keystroke, so that moving between agents costs nothing.
5. As the operator, I want a quick-switcher (Cmd+K) to jump to any session or project by name, so that I don't hunt.
6. As the operator, I want to pin, group, and reorder vessels, so that the fleet reflects my priorities.
7. As the operator, I want to archive / hide idle vessels, so that the grid stays focused.

### Session lifecycle
8. As the operator, I want to launch a new Pi session in a chosen vessel, so that I can put an agent to work.
9. As the operator, I want to pause / resume a session, so that I can throttle agent activity.
10. As the operator, I want to stop or kill a runaway session, so that a stuck agent doesn't burn tokens forever.
11. As the operator, I want to fork a session's context into a new session, so that I can explore a branch of work without losing the original.
12. As the operator, I want to clone a session's setup (skills, model, env) into a new session, so that I can repeat a winning configuration.
13. As the operator, I want to restart a session with the same context, so that I can recover from a crash cleanly.

### Terminal surface
15. As the operator, I want each session to render as a real terminal, so that I get the full terminal experience.
16. As the operator, I want split panes (up to 4) for sessions in the same vessel, so that I can watch parallel work side by side.
17. As the operator, I want terminal search, scrollback, and copy/paste, so that the terminal is actually usable.

### Attention & notifications
20. As the operator, I want desktop notifications when a session awaits input, errors, or completes, so that I don't have to poll.
21. As the operator, I want a global "needs attention" queue, so that every blocked session is one list away.
22. As the operator, I want to mute notifications per-vessel, so that noisy projects don't drown out quiet ones.
23. As the operator, I want a global hotkey to summon/dismiss Helm, so that it overlays my workflow without taking a permanent slot.

### Inter-session coordination
24. As the operator, I want to see intercom messages between sessions, so that I can follow cross-session coordination.
25. As the operator, I want to send/route an intercom message from Helm, so that I can steer a planner-worker topology manually.
26. As the operator, I want to see subagents spawned by a parent session, so that "many sessions" reflects reality.
27. As the operator, I want to collapse/expand a session's subagent tree, so that the fleet view stays readable.

### Oversight: cost & context
28. As the operator, I want token usage per session, so that I can see what each agent costs.
29. As the operator, I want cost ($) per session / project / model over time, so that I can spot runaway spend.
30. As the operator, I want a per-session context-fullness indicator, so that I know when a session is about to compress or get expensive.
31. As the operator, I want alerts when a session crosses a token or cost threshold, so that surprises don't happen.
32. As the operator, I want a usage/analytics dashboard across the fleet, so that I can see where my agents and tokens go.

### Cross-session search & history
33. As the operator, I want to search across all session outputs/history, so that I can find "which session fixed the auth bug."
34. As the operator, I want to replay or inspect a past session's log, so that I can recover decisions from dead sessions.
35. As the operator, I want to search across memory files, so that I can recall durable context fast.

### Git
36. As the operator, I want to see a live diff of an agent's uncommitted changes, so that I can review what it did before committing.
37. As the operator, I want to commit, push, and open a PR/MR from one screen, so that shipping doesn't context-switch.
38. As the operator, I want git status per vessel at a glance, so that I know what's dirty.
39. As the operator, I want branch management (create, switch, merge) per vessel, so that I can steer without leaving Helm.
40. As the operator, I want merge-conflict surfaces routed to my attention, so that a stuck agent doesn't sit silently.

### Issues
41. As the operator, I want to read issues from GitHub / GitLab / Codeberg per vessel, so that I can pick work in-context.
42. As the operator, I want to launch a session directly from an issue ("start work on this"), so that triage → agent is one click.
43. As the operator, I want to create / comment / close issues from Helm, so that I can close the loop without a browser.
44. As the operator, I want to link a session to the issue it's working, so that I can trace agent work back to intent.
45. As the operator, I want a triage view across vessels, so that I can process incoming work in one place.

### Extensions: memory & skills
46. As the operator, I want to view and edit memory files (user / project / global / failure), so that I can tune what agents remember.
47. As the operator, I want to browse, enable, disable, and edit skills, so that I can manage procedural knowledge in-app.
48. As the operator, I want to search memory and skills, so that I can find what I've already taught the agents.
49. As the operator, I want to see which skills a session has loaded, so that I understand its capabilities.

### File browser & editor
50. As the operator, I want a file browser per vessel, so that I can navigate the project without a separate editor.
51. As the operator, I want a Markdown editor for docs and notes, so that I can write around the code.
52. As the operator, I want a Code editor for source files, so that I can inspect and edit the code.
53. As the operator, I want inline diff viewing in the file browser, so that I can inspect changes file-by-file.

---

## Implementation Decisions

### Architecture stance
- **Desktop app, local-first, single-machine.** No multi-device sync, no team features, no remote sandboxes in scope (this is the explicit "for me" boundary vs. MissionControl).
- **Terminal-first means real PTYs.** The terminal backend is a pluggable adapter (libghostty); Helm does not reinvent terminal emulation. 
- **Pi is the source of truth; Helm is a viewer and steering wheel.** Helm reads Pi's existing artifacts (session logs, intercom, LCM state, subagent spawns, memory files, skills, `session_search` / `lcm_recall`) rather than duplicating them. Writes go through Pi's own interfaces where they exist.

### Modules (proposed — see "Open decisions" below)

1. **Session Manager** *(deep module)* — owns the lifecycle of every Pi session: spawn, pause/resume, stop/kill, fork, clone, state machine (running / awaiting input / error / done). Simple interface (`start`, `stop`, `list`, `getState`, `fork`, `clone`) hiding process + PTY + Pi-state management. Rarely-changing surface, lots of behavior behind it.
2. **Terminal Adapter** — pluggable backend (libghostty) behind one interface (`spawn`, `resize`, `write`, `onData`, `dispose`). 
3. **Vessel Registry** — project/cwd grouping, pinning, ordering, archive state. The grouping dimension under the fleet view.
4. **Pi Bridge** *(deep module)* — read-side adapter against Pi's artifacts: parses session logs, intercom messages, subagent trees, LCM context-fullness, memory files, skill manifests; exposes cross-session search via Pi's `session_search` / `lcm_recall`. One stable interface over Pi's evolving internals.
5. **Attention Router** — subscribes to Session Manager state changes and Pi Bridge events; produces desktop notifications and the "needs attention" queue; per-vessel mute rules.
6. **Intercom Coordinator** — surfaces inbound/outbound intercom messages and subagent trees; routes user-initiated messages between sessions.
7. **Git Provider** — abstracted over GitHub / GitLab / Codeberg behind one provider interface: repo status, diff, commit, push, branch ops, PR/MR creation. Diff rendering is a pure function of git output, testable in isolation.
8. **Issue Provider** — same provider pattern as Git: list, read, create, comment, close, link-to-session, launch-session-from-issue.
9. **Cost & Context Tracker** — parses Pi usage events into per-session/project/model token + $ aggregates; reads LCM context-fullness; threshold alerts. Pure aggregation logic, heavily unit-testable.
10. **Fleet View (UI)** — the home grid; composes Session Manager + Vessel Registry + Attention Router + Cost Tracker into the primary surface.
11. **File Browser + Code Editor + Markdown Editor** — per-vessel file tree with inline diff; Markdown editor component. Code Editor component. Both editor components can also be one component if integrated properly.
12. **Memory & Skills Panel** — composes Pi Bridge reads + writes for memory files and skill manifests.

### Provider abstraction decision
Git and Issue integrations share a **provider interface** keyed by platform (GitHub / GitLab / Codeberg). Adding Codeberg later means one new adapter, not a re-architecture. The interface is the deep module; each platform is a thin implementation. (No provider factory, no plugin config — just three implementations behind one interface.)

### State machine for a session (decision-rich, inlined)
```
idle ──start──▶ running ──await-input──▶ awaiting ──resume──▶ running
  │                │  │                      │
  │                │  └──error──▶ errored ───┘
  │                └──done──▶ done
  └──any──▶ stopped/ killed   (terminal)
fork(cloned-from) → new idle with copied preset
```
States are observable; the Attention Router fires on entry to `awaiting`, `errored`, `done`.

### Stack
- **Not yet decided.** Reference projects split: MissionControl = Electron + TanStack Start + SQLite/Drizzle + node-pty + xterm.js; Bridge = Tauri v2 + SolidJS. This is an open decision (see below) — it does not block the PRD. Can also be Swift or a web app like Next.js.

---

## Testing Decisions

**What makes a good test here:** test external behavior through a module's public interface, never its internals. For Helm this means: drive the Session Manager interface and assert state transitions; feed canned Pi artifacts into the Pi Bridge and assert parsed output; feed canned git/issue output into providers and assert rendered diffs / issue lists. No assertions on DOM structure or private helpers.

**Modules that warrant tests (proposed — confirm with user):**
- **Session Manager** — the lifecycle state machine is pure logic and high-risk; exhaustive transition tests.
- **Pi Bridge** — parsing Pi's artifacts is where subtle breakage lives; fixture-based parse tests.
- **Cost & Context Tracker** — pure aggregation; unit tests with synthetic usage streams.
- **Git Provider / Issue Provider** — diff rendering and provider interface conformance; one shared test suite run against each platform adapter.

**Modules likely tested lightly or via integration:**
- Terminal Adapter — mostly wraps an external binary; integration smoke test only.
- Fleet View / UI — behavior-level only (status renders, switching works), via the underlying modules' fakes.
- File Browser / Markdown Editor — thin wrappers; minimal.

**Prior art:** none yet (greenfield). The Session Manager state machine tests will set the pattern for the repo.

---

## Out of Scope

- **Multi-user / team features.** Solo operator only.
- **Multi-device sync.** Single machine.
- **Remote VM / sandbox provisioning** (MissionControl's AWS EC2 flow). Not needed for "for me."
- **External REST API for third-party CLIs to POST status back.** Helm is the only surface.
- **Terminal emulation from scratch.** Always delegated to a real terminal backend.
- **Symbol navigation / code intelligence in the file browser.** Pi's gitnexus handles code intel inside sessions; Helm doesn't rebuild it.
- **Custom chat interface as a co-primary surface.** Chat is a fallback only.
- **Automated CI/CD pipelines, auto-updater infrastructure** (deferred past v1).

---

## Further Notes

- **Naming/register:** "Helm" + nautical vocabulary (vessel, fleet, attention, cargo-for-diffs) used *sparingly* — identity, not a theme park. Every metaphor term maps to a real function (per Bridge's PRODUCT.md discipline).
- **Anti-references** (inherited from Bridge, agreed): no generic SaaS dashboard pastels, no gamer/sci-fi HUD excess, no bland utilitarianism, no AI-slop gradients. Density over decoration; motion only signals state change.
- **Reference projects in `./reference/`:**
  - `mission-control-main/` — production-ready Electron control surface. Primary reference for fleet grid, status columns, multi-select split terminals, and the external-API/SSE live-update pattern (which Helm does *not* need but is instructive).
  - `bridge/` — half-finished Tauri v2 + SolidJS mission control with a strong nautical identity and excellent PRODUCT.md/DESIGN.md. Primary reference for brand, design principles, diff-review → commit → push loop, and register/tone.
- **Two open product decisions deferred to implementation:**
  1. **Electron vs Tauri.** Determines native-module story (node-pty needs Electron; Tauri wants a Rust PTY). Blocks nothing in this PRD.
  2. **Terminal backend default.** Supacode / cmux / libghostty — pick one as the v1 default; others become adapters.

---

## Open decisions for the user (before implementation)

1. **Module list** — do these 13 modules match your mental model? Anything to merge, split, or drop?
2. **Test targets** — confirm Session Manager, Pi Bridge, Cost/Context Tracker, and the Git/Issue providers as the unit-tested core?
3. **Stack** — Electron (match MissionControl's proven PTY story) or Tauri (match Bridge's identity, leaner runtime)?
4. **v1 default terminal backend** — Supacode, cmux, or libghostty?
