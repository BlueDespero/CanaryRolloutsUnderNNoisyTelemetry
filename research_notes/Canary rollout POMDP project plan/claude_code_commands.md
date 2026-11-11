# Claude Code slash commands, skills and documentation for a multi-iteration research/coding project

Research date: 2026-11-11. Latest Claude Code release at that date: v2.1.322 (November 10, 2026), per [Changelog](https://code.claude.com/docs/en/changelog).

Method note: all official facts below were read from the live documentation at `code.claude.com/docs/en/...` (raw Markdown is served by appending `.md` to any page URL). Descriptions of locally installed plugin or account-synced skills that are not in the official commands reference are labelled "session listing" and were not verified against official docs.

---

## 1. What is the official, complete list of built-in commands as of late 2026, and which of the asked-about commands actually exist?

### Takeaway
The authoritative list is the "All commands" table at https://code.claude.com/docs/en/commands, which mixes built-in commands (fixed logic), bundled skills (marked **Skill**) and one bundled workflow (`/deep-research`). Of the commands asked about, almost all exist; `/vim`, `/pr-comments` and `/ultraplan` have been removed, `/todos` is not in the reference, `/cost` and `/review` and `/ultrareview` survive only as aliases, and `/agents` no longer opens an interactive manager.

### Cited Findings

Status of every command named in the brief (all from [Commands reference, "All commands"](https://code.claude.com/docs/en/commands#all-commands) unless another source is given):

| Command | Status (Nov 2026) | What it does |
| :- | :- | :- |
| `/help` | Exists | "Show help and available commands" |
| `/init` | Exists | Initialises the project with a `CLAUDE.md` guide. `CLAUDE_CODE_NEW_INIT=1` gives an interactive flow that also walks through skills, hooks and personal memory files |
| `/memory` | Exists | Edit `CLAUDE.md` files, enable or disable auto memory, view auto memory entries |
| `/clear [name]` | Exists; aliases `/reset`, `/new` | Starts a new conversation with empty context; optional name labels the conversation being left so it is findable in `/resume` |
| `/compact [instructions]` | Exists | Summarises the conversation so far to free context; optional focus instructions |
| `/context [all]` | Exists | Visualises context usage as a coloured grid with optimisation suggestions; `all` expands the per-item breakdown |
| `/cost` | Alias only | "Alias for `/usage`" |
| `/usage` | Exists | Session cost, plan usage limits, activity stats; `/cost` and `/stats` are aliases |
| `/model [model]` | Exists | Switches model and saves it as default; picker also adjusts effort; `s` in picker = this session only |
| `/effort [level\|auto\|status\|ultracode [on\|off]]` | Exists | Sets effort `low` to `xhigh`, `max` (session-only) or `auto` |
| `/fast [on\|off]` | Exists | Toggles fast mode |
| `/config [key=value ...]` | Exists; alias `/settings` | Opens Settings UI, or sets a key directly, e.g. `/config model=sonnet` |
| `/permissions` | Exists; alias `/allowed-tools` | Manage allow/ask/deny rules, working directories, recent auto-mode denials |
| `/plan [description]` | Exists | Enters plan mode from the prompt; optional task description starts planning immediately |
| `/code-review [low\|medium\|high\|xhigh\|max\|ultra] [--fix] [--comment] [--max-findings ...] [pr#\|branch\|path]` | Exists; **Skill** | Reviews current diff (or PR/branch/path) for correctness bugs; `--fix` applies findings; `ultra` runs a cloud multi-agent review |
| `/review` | Alias of `/code-review` | Same levels and flags |
| `/ultrareview` | Alias (older name) | "The preferred invocation is `/code-review ultra`, and `/ultrareview` is an alias." 3 free runs on Pro/Max/Ultra, then usage credits |
| `/security-review` | Exists | Analyses the diff between current branch and origin's default branch for vulnerabilities; "Needs an `origin` remote" |
| `/simplify [target]` | Exists; **Skill** | Four parallel review agents look for reuse, simplification, efficiency and abstraction-level cleanups and apply fixes; does not look for bugs |
| `/agents` | Exists, behaviour changed | Now only prints a reminder to ask Claude to create/manage subagents or edit `.claude/agents/`; "On v2.1.197 and earlier, opens an interactive interface" |
| `/mcp [...]` | Exists | Manage MCP server connections and OAuth |
| `/plugin [subcommand]` | Exists | Manage plugins (`list`, `install`, `enable`, `disable`, or menu) |
| `/skills` | Exists | Lists available skills; filter, sort by token count, cycle visibility |
| `/hooks` | Exists | View hook configurations |
| `/resume [session]` | Exists; alias `/continue` | Resume a conversation by ID or name, or open the session picker |
| `/rewind` | Exists; aliases `/checkpoint`, `/undo` | Rewind conversation and/or code to a previous point, or summarise from a selected message |
| `/export [filename]` | Exists | Export the current conversation as plain text (file or clipboard) |
| `/add-dir <path>` | Exists | Adds a working directory for file access in the current session |
| `/doctor [prompt-audit [path]]` | Exists; now a **Skill**; alias `/checkup` | Setup checkup of installation, settings, extensions and `CLAUDE.md`; proposes fixes applied after confirmation |
| `/status` | Exists | Opens Settings on the Status tab: version, model, account, connectivity |
| `/statusline` | Exists | Configure the status line |
| `/todos` | **Not in the commands reference** | Claude's to-do checklist is toggled with `Ctrl+T`; "To see all tasks or clear them, ask Claude directly" — [Interactive mode, Task list](https://code.claude.com/docs/en/interactive-mode#task-list) |
| `/tasks` | Exists; "Also available as `/bashes`" | View and manage background work in the current session, including finished subagents |
| `/loop [interval] [prompt]` | Exists; **Skill**; alias `/proactive` | Runs a prompt repeatedly while the session stays open |
| `/schedule [description]` | Exists; alias `/routines` | Create/update/list/run cloud scheduled tasks ("formerly routines") |
| `/ide` | Exists | Manage IDE integrations and show status |
| `/terminal-setup` | Exists | Installs Shift+Enter newline keybinding in VS Code, Cursor, etc. |
| `/vim` | **Removed in v2.1.92** | Use `/config` → Editor mode |
| `/output-style [style]` | Exists (requires v2.1.269+) | Lists output styles or switches to one, e.g. `/output-style concise` |
| `/install-github-app` | Exists | Installs the Claude GitHub App for a repo; github.com only |
| `/pr-comments` | **Removed in v2.1.91** | "Ask Claude directly to view pull request comments instead" |
| `/bug [report]` | Exists; alias `/share` | Report a bug / share conversation, with a consent screen. "Before v2.1.212, `/bug` and `/share` were aliases of `/feedback`" |
| `/feedback [report]` | Exists | Product feedback; opens the same dialog as `/bug` |
| `/artifacts` | Exists | Lists artifacts you own or that are shared with you; attach, open or copy link |
| `/release-notes` | Exists | Interactive changelog picker by version |
| `/batch <instruction>` | Exists; **Skill** | Decomposes a large change into 5–30 units, one background subagent per unit in its own git worktree |
| `/goal [condition\|clear]` | Exists | Claude keeps working across turns until the condition is met |
| `/btw [question]` | Exists | Side question that does not enter the conversation history |
| `/insights` | Exists | Generates an HTML report analysing recent sessions on this machine |
| `/ultraplan` | **Removed** | "Use plan mode instead" |

Other commands in the same table that are relevant to this project (same source):

- `/diff` — "Review the changes in your working tree, including the edits Claude has made so far."
- `/verify` (**Skill**, runs only when invoked), `/run` (**Skill**), `/run-skill-generator` (**Skill**) — build, launch and observe the project's app rather than relying on tests alone.
- `/debug [description]` (**Skill**) — enables debug logging and troubleshoots from the session debug log.
- `/deep-research <question>` (**Workflow**) — "Fan out web searches on a question, fetch and cross-check sources, and synthesize a cited report."
- `/workflows` — progress view for running/completed dynamic workflows; `/workflow-authoring` (**Skill**).
- `/branch [name]`, `/fork [prompt]`, `/subtask <task>`, `/background [prompt]` (alias `/bg`) — branch the conversation, copy it to a background session, spawn a forked subagent, or detach the session.
- `/rename [name]`, `/recap`, `/copy [N]`, `/cd <path>`, `/focus`, `/exit`.
- `/autocompact [auto|<tokens>]` (v2.1.221+), `/advisor [model|off]` (v2.1.260+).
- `/fewer-permission-prompts` (**Skill**), `/update-config [request]` (**Skill**), `/auto-mode-setup`, `/sandbox`.
- `/dataviz [request]` (**Skill**), `/slides [brief]` (**Skill**), `/design [brief]` (**Skill**), `/artifact-capabilities` (**Skill**), `/artifact-diagramming` (**Skill**).
- `/claude-api [...]` (**Skill**), `/plugin-authoring` (skill from a built-in plugin, v2.1.287+).
- `/reload-skills`, `/reload-plugins [--force]`, `/skill-doctor` (v2.1.252+), `/keybindings`, `/import [codex|gemini|cursor]`, `/powerup`, `/usage-credits`, `/rate-limit-options`, `/remote-control` (alias `/rc`), `/teleport`, `/desktop`, `/mobile`, `/login`, `/logout`, `/theme`, `/tui`, `/voice`, `/chrome`, `/web-setup`, `/remote-env`, `/autofix-pr`, `/install-slack-app`, `/team-onboarding`, `/privacy-settings`, `/upgrade`, `/restart` (alias `/update`; macOS/Linux native install only), `/heapdump` (hidden), `/setup-bedrock`, `/setup-vertex`, `/list-agents`, `/stop`, `/scroll-speed`, `/color`, `/passes`, `/radio`, `/stickers`, `/design-login`, `/design-sync`, `/claude-in-chrome`.

Further facts:

- "Not every command appears for every user. Availability depends on your platform, plan, and environment." — [Commands](https://code.claude.com/docs/en/commands#all-commands)
- "A command is only recognized at the start of your message. Text that follows the command name becomes its arguments." — [Commands](https://code.claude.com/docs/en/commands)
- `/code-review` "was named `/simplify` before v2.1.147, when it applied fixes by default. If you scripted `/simplify` for bug-finding, switch to `/code-review --fix`." — [Review locally with /code-review](https://code.claude.com/docs/en/code-review-local)
- `/schedule` manages "cloud scheduled tasks, formerly routines" — [Commands](https://code.claude.com/docs/en/commands#all-commands); [Routines](https://code.claude.com/docs/en/routines)
- `/usage-credits` was "Previously `/extra-usage`" — [Commands](https://code.claude.com/docs/en/commands#all-commands)

Verification of the skills/commands installed in the student's session against the official commands reference:

| In session | In official commands reference? | Notes |
| :- | :- | :- |
| `/init`, `/security-review` | Yes, built-in commands | [Commands](https://code.claude.com/docs/en/commands#all-commands) |
| `/code-review`, `/simplify`, `/loop`, `/run`, `/update-config`, `/fewer-permission-prompts`, `/claude-api`, `/dataviz` | Yes, bundled **Skills** | same |
| `/schedule`, `/fast` | Yes, built-in commands | same |
| `/plugin-authoring` | Yes, "a skill from a built-in plugin" | same |
| `artifact-capabilities`, `artifact-diagramming` | Yes, bundled **Skills** | same |
| `/keybindings-help` | **Not listed** (the reference lists `/keybindings`) | session listing only |
| `artifact-design` | **Not listed** | session listing only |
| `anthropic-skills:*` (deep-research, docs, docx, pdf, pptx, xlsx, learn, grill-me, grilling, skill-creator, chrome-browser, built-in-browser, computer-use, google-workspace, morning, import-memory) | Not in the commands table; these are skills synced from the claude.ai account | Docs confirm the mechanism and name `pdf` and `xlsx` as examples of "Anthropic's built-in skills" — [Skills, "Skills synced from claude.ai"](https://code.claude.com/docs/en/skills#skills-synced-from-claude-ai). Individual descriptions are session listing only |
| `mattpocock-skills:*` | No — third-party plugin | See section 7 |

### Inferences
- The session has two different things called "deep-research": the official bundled workflow `/deep-research` and an account-synced skill `anthropic-skills:deep-research`. Per the skills docs, a synced skill whose short name matches another command "is then listed and runs only under its full name" ([Skills, resolve skills that share a name](https://code.claude.com/docs/en/skills#resolve-skills-that-share-a-name)), so typing `/deep-research` should run the bundled workflow and `/anthropic-skills:deep-research` the synced skill. Not tested.
- `/keybindings-help` and `artifact-design` are probably internal or renamed helper skills shipped with the current build; they should be described as "present in this session" rather than as documented commands.

### Gaps
- The table was captured through a fetch of the `.md` page on 2026-11-11; it changes with almost every release (the docs cite per-command version requirements up to v2.1.299), so the live page should be treated as the source of truth.
- I did not find `/bookmarks` in the CLI commands table; it appears only on the VS Code page (see section 6).

---

## 2. Where is the full documentation?

### Takeaway
The canonical home is **https://code.claude.com/docs/en/** — both `docs.claude.com/en/docs/claude-code/...` and `docs.anthropic.com/en/docs/claude-code/...` return HTTP 301 redirects to it. A machine-readable index exists at https://code.claude.com/docs/llms.txt (about 230 pages), and every page is available as raw Markdown by appending `.md`.

### Cited Findings

Canonical location and index:
- `https://docs.claude.com/en/docs/claude-code/overview` → 301 → `https://code.claude.com/docs/en/overview`; `https://docs.claude.com/en/docs/claude-code/slash-commands` and `https://docs.anthropic.com/en/docs/claude-code/slash-commands` → 301 → `https://code.claude.com/docs/en/slash-commands` (which returns 200) — observed with HTTP HEAD requests on 2026-11-11.
- Every docs page starts with: "Fetch the complete documentation index at: https://code.claude.com/docs/llms.txt. Use this file to discover all available pages before exploring further." — [Commands](https://code.claude.com/docs/en/commands.md)
- The index lists roughly 230 pages plus 11 language indexes (e.g. `https://code.claude.com/docs/_llms/fr.txt`) — [llms.txt](https://code.claude.com/docs/llms.txt)
- `https://code.claude.com/docs/llms-full.txt` returns HTTP 200 (contents not inspected).

Exact URLs by topic (descriptions quoted from [llms.txt](https://code.claude.com/docs/llms.txt)):

| Topic | URL |
| :- | :- |
| **Commands reference (complete list: built-in commands and bundled skills)** | https://code.claude.com/docs/en/commands |
| Skills (create custom skills, custom commands, bundled skills) | https://code.claude.com/docs/en/skills |
| Plugins overview | https://code.claude.com/docs/en/plugins/overview |
| Install plugins / scopes | https://code.claude.com/docs/en/plugins/install |
| Anthropic's marketplaces | https://code.claude.com/docs/en/plugins/anthropic-marketplaces |
| Create a plugin / marketplace | https://code.claude.com/docs/en/plugins/create , https://code.claude.com/docs/en/plugins/create-marketplace |
| Plugin CLI reference (`claude plugin`, `/plugin`, `/reload-plugins`) | https://code.claude.com/docs/en/plugins/cli-reference |
| Plugin security and trust | https://code.claude.com/docs/en/plugins/security |
| Subagents | https://code.claude.com/docs/en/sub-agents |
| Agents and parallel work overview | https://code.claude.com/docs/en/agents |
| Dynamic workflows (`/deep-research`, ultracode) | https://code.claude.com/docs/en/workflows |
| Hooks guide / hooks reference | https://code.claude.com/docs/en/hooks-guide , https://code.claude.com/docs/en/hooks |
| Memory, CLAUDE.md, AGENTS.md, auto memory | https://code.claude.com/docs/en/memory |
| Plan mode | https://code.claude.com/docs/en/permission-modes#analyze-before-you-edit-with-plan-mode |
| Permission modes (auto, manual, plan, …) | https://code.claude.com/docs/en/permission-modes |
| Permissions rules | https://code.claude.com/docs/en/permissions |
| Checkpointing / rewind | https://code.claude.com/docs/en/checkpointing |
| Settings (how to) / every settings key / examples | https://code.claude.com/docs/en/settings , https://code.claude.com/docs/en/settings-reference , https://code.claude.com/docs/en/settings-example |
| VS Code extension | https://code.claude.com/docs/en/vs-code |
| MCP / MCP quickstart | https://code.claude.com/docs/en/mcp , https://code.claude.com/docs/en/mcp-quickstart |
| Headless / non-interactive (`claude -p`) | https://code.claude.com/docs/en/headless |
| Agent SDK | https://code.claude.com/docs/en/agent-sdk/overview |
| Changelog | https://code.claude.com/docs/en/changelog (generated from https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md) |
| CLI reference (launch flags) | https://code.claude.com/docs/en/cli-reference |
| Interactive mode (shortcuts, `/btw`, `/diff`, background Bash) | https://code.claude.com/docs/en/interactive-mode |
| Sessions (resume, name, branch, export, transcripts) | https://code.claude.com/docs/en/sessions |
| Best practices | https://code.claude.com/docs/en/best-practices |
| Common workflows | https://code.claude.com/docs/en/common-workflows |
| Prompt library | https://code.claude.com/docs/en/prompt-library |
| `/loop` and session scheduling | https://code.claude.com/docs/en/scheduled-tasks |
| Cloud scheduled tasks (`/schedule`) | https://code.claude.com/docs/en/routines |
| Desktop scheduled tasks | https://code.claude.com/docs/en/desktop-scheduled-tasks |
| `/goal` | https://code.claude.com/docs/en/goal |
| Local review (`/code-review`) / ultrareview | https://code.claude.com/docs/en/code-review-local , https://code.claude.com/docs/en/ultrareview |
| Model, effort, context configuration | https://code.claude.com/docs/en/model-config |
| Fast mode | https://code.claude.com/docs/en/fast-mode |
| Costs and usage | https://code.claude.com/docs/en/costs |
| Context window explainer | https://code.claude.com/docs/en/context-window |
| Artifacts | https://code.claude.com/docs/en/artifacts |
| Extend Claude Code (when to use CLAUDE.md, skills, subagents, hooks, MCP, plugins) | https://code.claude.com/docs/en/features-overview |
| The `.claude` directory | https://code.claude.com/docs/en/claude-directory |
| Debug your config | https://code.claude.com/docs/en/debug-your-config |
| Tools reference | https://code.claude.com/docs/en/tools-reference |
| Output styles | https://code.claude.com/docs/en/output-styles |
| Worktrees | https://code.claude.com/docs/en/worktrees |
| Platforms comparison (CLI, Desktop, VS Code, web, …) | https://code.claude.com/docs/en/platforms |
| Glossary | https://code.claude.com/docs/en/glossary |

Other:
- The changelog page says: "This page is generated from the CHANGELOG.md on GitHub" and "Run `claude --version` to check your installed version." — [Changelog](https://code.claude.com/docs/en/changelog)
- Anthropic's engineering blog post URL `https://www.anthropic.com/engineering/claude-code-best-practices` now returns a 308 Permanent Redirect to `https://code.claude.com/docs/en/best-practices` (observed 2026-11-11).
- Custom commands: "A file at `.claude/commands/deploy.md` and a skill at `.claude/skills/deploy/SKILL.md` both create `/deploy` and work the same way. Your existing `.claude/commands/` files keep working." — [Skills](https://code.claude.com/docs/en/skills)
- Plugin marketplaces: official repo `anthropics/claude-plugins-official` (marketplace name `claude-plugins-official`), community repo `anthropics/claude-plugins-community` (name `claude-community`); web catalogue at https://claude.com/marketplace/plugins; topic marketplaces include `anthropics/skills`. — [Anthropic's marketplaces](https://code.claude.com/docs/en/plugins/anthropic-marketplaces)

### Inferences
- The single most useful link for the student's question is https://code.claude.com/docs/en/commands; the second is https://code.claude.com/docs/en/skills (how to make their own commands); the third is https://code.claude.com/docs/en/vs-code (what differs in the extension).
- The old page name "slash-commands" is still reachable but the page listed in the index is `commands`; cite `commands`.

### Gaps
- I did not inspect what `https://code.claude.com/docs/en/slash-commands` renders (only that it returns 200), nor the contents of `llms-full.txt`.
- I did not open the `anthropics/skills` or `anthropics/claude-code` GitHub repositories directly; their existence is taken from the official docs pages cited above.

---

## 3. How can commands be discovered in-product, and how do built-in commands differ from bundled skills, user/project skills, plugin skills and MCP prompts?

### Takeaway
Type `/` (then letters to filter) in any surface; in VS Code the `/` command menu also has a Customize → "Slash commands" dialog, and `/skills` lists every skill with its source. Built-in commands run fixed logic; everything else (bundled, personal, project, plugin, synced skills, and MCP prompts) is a prompt handed to Claude, distinguished by where it lives and how it is namespaced.

### Cited Findings

Discovery:
- "Type `/` to see the commands available to you, or type `/` followed by letters to filter." — [Commands](https://code.claude.com/docs/en/commands)
- `/help` — "Show help and available commands"; `/skills` — "List available skills. Type to filter the list by name, description, or source."; `/powerup` — "Discover Claude Code features through quick interactive lessons with animated demos"; `/release-notes` — changelog picker. — [Commands](https://code.claude.com/docs/en/commands#all-commands)
- Commands that aren't available to you are left out of the menu; a few (e.g. `/heapdump`) are hidden until the full name is typed. — [Commands, "How the command menu matches what you type"](https://code.claude.com/docs/en/commands#how-the-command-menu-matches-what-you-type)
- VS Code: "click `/` or type `/` to open the command menu… To browse commands such as `/usage` or `/remote-control`, select **Slash commands** in the Customize section. A dialog lists them with a filter box… Typing `/skills` also opens this dialog" (v2.1.257+ / v2.1.280+). — [VS Code, "Use the prompt box"](https://code.claude.com/docs/en/vs-code#use-the-prompt-box)
- "Claude can answer questions about its own features and limitations. It looks up the answers in the current Claude Code documentation, so they aren't limited to the version you're running." Example: `what skills are available?` — [Common workflows, "Ask Claude about its capabilities"](https://code.claude.com/docs/en/common-workflows#ask-claude-about-its-capabilities)
- A built-in helper subagent `claude-code-guide` (Haiku) is used "When you ask questions about Claude Code features". — [Subagents, "Built-in subagents"](https://code.claude.com/docs/en/sub-agents#built-in-subagents)
- Plugins: `/plugin` has a searchable **Discover** tab. — [Anthropic's marketplaces](https://code.claude.com/docs/en/plugins/anthropic-marketplaces)
- Diagnostics of what is loaded: "Use /context, /doctor, /hooks, and /mcp to see what actually loaded." — [llms.txt entry for debug-your-config](https://code.claude.com/docs/llms.txt)

Differences between kinds of command:
- "Most are built-in commands whose behavior is coded into the CLI." Entries marked **Skill** are bundled skills: "It works like skills you write yourself: a prompt handed to Claude." Entries marked **Workflow** are bundled dynamic workflows that "fan work out across many subagents and run in the background." — [Commands](https://code.claude.com/docs/en/commands#all-commands)
- "Bundled skills are prompt-based: they give Claude detailed instructions and let it orchestrate the work using its tools. Most built-in commands instead execute fixed logic directly." Claude invokes some bundled skills automatically; others, including `/verify`, run only when you invoke them. They can be turned off with `disableBundledSkills`. — [Skills, "Bundled skills"](https://code.claude.com/docs/en/skills#bundled-skills)
- Skill locations: Enterprise (managed settings dir), Personal `~/.claude/skills/<name>/SKILL.md`, Project `.claude/skills/<name>/SKILL.md`, Nested `<subdir>/.claude/skills/...`, Plugin `<plugin>/skills/<name>/SKILL.md`, and skills enabled for the claude.ai account. — [Skills, "Where skills live"](https://code.claude.com/docs/en/skills#where-skills-live)
- Precedence: a skill of the same name replaces a bundled skill or (in local terminal sessions) a built-in command, but never its aliases; a skill beats a `.claude/commands/` file of the same name. — [Skills, "Resolve skills that share a name"](https://code.claude.com/docs/en/skills#resolve-skills-that-share-a-name)
- Plugin skills are namespaced `/plugin-name:skill-name` (reported in the skills page summary; the workflows page gives the parallel example "`/acme-tools:release-audit`"). — [Skills](https://code.claude.com/docs/en/skills); [Workflows, "Distribute a workflow in a plugin"](https://code.claude.com/docs/en/workflows#distribute-a-workflow-in-a-plugin)
- Synced skills: when signed in with a claude.ai account, "Claude Code loads the skills enabled for your claude.ai account… Those skills include the ones you create or turn on in your claude.ai settings, skills your organization provides there, and Anthropic's built-in skills such as `pdf` and `xlsx`." They download to `~/.claude/skills/synced/`; the name `anthropic-skills` is reserved. — [Skills, "Skills synced from claude.ai"](https://code.claude.com/docs/en/skills#skills-synced-from-claude-ai)
- MCP prompts: "MCP servers can expose prompts that appear as commands." Example name form: `/mcp__github__list_prs`. — [Commands, "MCP prompts"](https://code.claude.com/docs/en/commands#mcp-prompts); [Scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks#run-a-prompt-repeatedly-with-%2Floop)
- SKILL.md frontmatter (all optional): `name`, `description`, `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `disallowed-tools`, `model`, `effort`, `context: fork`, `agent`, `background`, `hooks`, `paths`, `shell` (`bash` default or `powershell`). Substitutions `$ARGUMENTS`, `$0`/`$1`…, and dynamic context injection with `` !`command` ``. Description + `when_to_use` is truncated at 1,536 characters in the listing. — [Skills, frontmatter reference](https://code.claude.com/docs/en/skills#frontmatter-reference)
- Skill stacking: at the terminal prompt `/skill-a /skill-b do XYZ` loads both, up to six. — [Commands](https://code.claude.com/docs/en/commands)
- `/reload-skills` re-scans skill and command directories so skills added mid-session become available without restart. — [Commands](https://code.claude.com/docs/en/commands#all-commands)

### Inferences
- For the student, the practical taxonomy is: (a) built-ins such as `/clear`, `/compact`, `/model`; (b) Anthropic bundled skills such as `/code-review`, `/simplify`, `/loop`, `/verify`; (c) account-synced Anthropic skills that show as `anthropic-skills:<name>` (pdf, docx, deep-research…); (d) the third-party plugin, always typed `/mattpocock-skills:<name>`; (e) any project skill they write in `.claude/skills/`.
- The `shell: powershell` frontmatter option matters on Windows 11 if a project skill injects command output.

### Gaps
- The exact sentence defining plugin-skill namespacing was read through a summarising fetch, not verbatim; the namespacing itself matches the names shown in the student's session (`mattpocock-skills:tdd`).

---

## 4. Which commands and features best support each phase of this project?

### Takeaway
A small set covers the whole plan → implement → test → review → write-up loop: `/init` + `/memory` (set-up), plan mode via `/plan` (planning), a test command in `CLAUDE.md` plus `/goal` or a Stop hook (implementation/testing), `/code-review` then `/simplify` (review), background commands + `/tasks` + `/loop` (experiments), the `dataviz`/`pdf`/docs skills (writing), and `/clear`, `/compact`, `/context`, `/resume`, `/rewind`, `/rename` (session hygiene).

### Cited Findings

**Set-up**
- `/init` "generates a starting version from your codebase. From there the work is mostly removing lines"; if a `CLAUDE.md` already exists it "suggests improvements rather than overwriting it." — [Best practices, "Keep CLAUDE.md short"](https://code.claude.com/docs/en/best-practices#keep-claude-md-short); [Memory, "Set up a project CLAUDE.md"](https://code.claude.com/docs/en/memory#set-up-a-project-claude-md)
- The docs' own first-session recipe: "Run `/init` to generate a starter `CLAUDE.md`, then `/memory` to refine it. Use `/mcp` to set up any servers the project needs, ask Claude to create any subagents you want, and run `/permissions` to set your approval rules." — [Commands, "Commands across a typical workflow"](https://code.claude.com/docs/en/commands#commands-across-a-typical-workflow)
- `/permissions`, `/fewer-permission-prompts` ("scans your recent transcripts for common read-only Bash and MCP calls and adds them to an allowlist in `.claude/settings.json`") and `/update-config` (describe a settings change and Claude edits the matching `settings.json`). — [Best practices, "Change the permission mode"](https://code.claude.com/docs/en/best-practices#change-the-permission-mode); [Commands](https://code.claude.com/docs/en/commands#all-commands)
- New terminal and VS Code sessions start in **auto mode** (v2.1.283+), where "a classifier reviews anything risky before it runs". — [Permission modes](https://code.claude.com/docs/en/permission-modes); [Best practices](https://code.claude.com/docs/en/best-practices)
- `/doctor` checks installation, extensions, `CLAUDE.md` files, permissions and usage. — [Skills, "Check your setup with /doctor"](https://code.claude.com/docs/en/skills#check-your-setup-with-/doctor)

**Planning each iteration**
- `/plan [description]` enters plan mode; also `Shift+Tab`, `claude --permission-mode plan`, or the Plan choice in the VS Code mode indicator. In plan mode Claude can read files, run exploratory shell commands and write a plan, but cannot edit source until a plan is approved. Approval options: "Yes, and use auto mode", "Yes, manually approve edits", "No, keep planning". — [Permission modes, "Analyze before you edit with plan mode"](https://code.claude.com/docs/en/permission-modes#analyze-before-you-edit-with-plan-mode)
- In VS Code: "VS Code automatically opens the plan as a full Markdown document where you can add inline comments to give feedback before Claude begins." — [VS Code, "Use the prompt box"](https://code.claude.com/docs/en/vs-code#use-the-prompt-box)
- Plan files default to `~/.claude/plans`; `plansDirectory` (e.g. `"./plans"`) moves them into the project. — [Settings reference, `plansDirectory`](https://code.claude.com/docs/en/settings-reference#plansdirectory)
- Spec-first pattern: "Interview me until you could write the spec, then write it to SPEC.md… Once `SPEC.md` exists, start a fresh session to build from it". — [Best practices, "Brainstorm with Claude first"](https://code.claude.com/docs/en/best-practices#brainstorm-with-claude-first)
- `opusplan` model alias "Uses `opus` in plan mode, then `sonnet` for execution". — [Model configuration](https://code.claude.com/docs/en/model-config)
- Built-in **Plan** subagent gathers context during plan mode; **Explore** is a fast read-only search agent. — [Subagents, "Built-in subagents"](https://code.claude.com/docs/en/sub-agents#built-in-subagents)
- Session listing (third-party / synced, unverified in official docs): `mattpocock-skills:grilling`, `anthropic-skills:grill-me` (interview to stress-test a plan), `mattpocock-skills:domain-modeling`, `mattpocock-skills:codebase-design`, `mattpocock-skills:prototype`.

**Implementation**
- Project procedures belong in skills: "a procedure or a piece of team knowledge saved at `.claude/skills/<name>/SKILL.md`"; add `disable-model-invocation: true` for workflows with side effects so they run only when typed. — [Best practices, "Put team procedures in skills"](https://code.claude.com/docs/en/best-practices#put-team-procedures-in-skills)
- Path-scoped rules in `.claude/rules/` with a `paths:` filter load only when Claude works on matching files. — [Best practices, "Scope rules to one part of the codebase"](https://code.claude.com/docs/en/best-practices#scope-rules-to-one-part-of-the-codebase)
- `/goal <condition>`: "After each turn, a model checks whether the condition holds… Claude starts another turn instead of returning control to you." Conditions up to 4,000 characters; can include "or stop after 20 turns". The evaluator "doesn't run commands or read files independently". — [Goal](https://code.claude.com/docs/en/goal)
- `/btw` answers a side question without adding to history and has no tool access. — [Interactive mode, "Side questions with /btw"](https://code.claude.com/docs/en/interactive-mode#side-questions-with-%2Fbtw)
- `/diff` shows working-tree changes including Claude's edits. — [Commands](https://code.claude.com/docs/en/commands#all-commands)
- `/batch` needs a git repo and splits work into 5–30 worktree units each opening a PR. — [Commands](https://code.claude.com/docs/en/commands#all-commands)

**Testing and debugging**
- "If your repo already has one of these [checks], the single most useful line in your `CLAUDE.md` is the command that runs it." — [Best practices, "Give Claude a check to run"](https://code.claude.com/docs/en/best-practices#give-claude-a-check-to-run)
- A `Stop` hook "runs your script whenever Claude tries to end its turn, and sends Claude back to work if the script exits with code 2"; a `PostToolUse` hook with matcher `Edit|Write` can run a formatter after every edit. — [Best practices, "Enforce the check with a Stop hook"](https://code.claude.com/docs/en/best-practices#enforce-the-check-with-a-stop-hook) and ["Enforce steps with hooks"](https://code.claude.com/docs/en/best-practices#enforce-steps-with-hooks); how-to in [Hooks guide](https://code.claude.com/docs/en/hooks-guide)
- `/verify` "has Claude build and run the app and look at the result. That catches the kind of problem that tests and typechecks miss." `/run-skill-generator` records a per-project launch recipe at `.claude/skills/run-<name>/`. — [Skills, "Run and verify your app"](https://code.claude.com/docs/en/skills#run-and-verify-your-app)
- `/debug [description]` enables debug logging for the session. — [Commands](https://code.claude.com/docs/en/commands#all-commands)
- `/rewind` (or `Esc` twice) restores code and/or conversation to an earlier prompt. — [Checkpointing](https://code.claude.com/docs/en/checkpointing#rewind-and-summarize)
- Session listing (third-party): `mattpocock-skills:tdd`, `mattpocock-skills:diagnosing-bugs`.

**Review (after each iteration)**
- `/code-review` "reviews the diff in a fresh subagent that never saw your conversation. It isn't swayed by the reasoning that produced the code." — [Best practices, "Give Claude a check to run"](https://code.claude.com/docs/en/best-practices#give-claude-a-check-to-run)
- Effort levels: "At `low`, the review reports the findings it's most confident in… From `medium` through `max`, the review broadens coverage." With no target it reviews "your branch's commits ahead of its upstream branch plus your uncommitted changes. If the branch has no upstream, Claude compares against `main`, or against the previous commit." Targets can be a range such as `/code-review HEAD~15..HEAD` or a path such as `/code-review src/auth`. "The command works on any plan." — [Review locally with /code-review](https://code.claude.com/docs/en/code-review-local)
- `--fix` edits made by a background review are outside session checkpoints: "use git to revert them." — [Review locally with /code-review](https://code.claude.com/docs/en/code-review-local#what-the-review-reads-and-edits)
- `/code-review ultra` runs in the cloud, requires a claude.ai account; "3 free runs on Pro, Max, and Ultra, then requires usage credits". — [Commands](https://code.claude.com/docs/en/commands#all-commands); [Ultrareview](https://code.claude.com/docs/en/ultrareview)
- `/simplify` "reviews for cleanup only and applies its fixes". — [Review locally with /code-review](https://code.claude.com/docs/en/code-review-local#change-or-build-on-the-review)
- `/security-review` targets "injection, auth issues, and data exposure" and needs an `origin` remote. — [Commands](https://code.claude.com/docs/en/commands#all-commands)
- Review against a spec: "use a subagent to review the rate limiter diff against SPEC.md, check every requirement is implemented and the listed edge cases have tests, report gaps that affect correctness and skip style". — [Best practices, "Review against your spec"](https://code.claude.com/docs/en/best-practices#review-against-your-spec)
- A read-only reviewer subagent can be defined in `.claude/agents/reviewer.md` with `tools: Read, Grep, Glob`. — [Best practices, "Know what subagents cost"](https://code.claude.com/docs/en/best-practices#know-what-subagents-cost)
- Session listing (third-party): `mattpocock-skills:code-review` (two-axis review: standards and spec, since a fixed point).

**Experiments and long-running jobs**
- Background Bash: ask Claude to run a command in the background or press `Ctrl+B` (CLI); output goes to a file Claude can read; "Background commands in a local session you work in from a terminal, the desktop app, or the VS Code extension have no time limit"; "Background tasks are automatically cleaned up when Claude Code exits"; terminated if output exceeds 5GB. — [Interactive mode, "Background Bash commands"](https://code.claude.com/docs/en/interactive-mode#background-bash-commands)
- VS Code: click **Run in background** below a tool call (v2.1.287+); type `/tasks` to open the agent map listing background commands with latest output and a stop button (v2.1.277+). — [VS Code, "Run work in the background"](https://code.claude.com/docs/en/vs-code#run-work-in-the-background)
- `/loop 5m <prompt>` runs on a fixed interval (units `s`, `m`, `h`, `d`; minimum granularity one minute); `/loop <prompt>` lets Claude pick a delay between one minute and one hour. Recurring tasks expire after 7 days; tasks fire only while Claude Code is running and idle; background Bash commands are not restarted on resume. — [Scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks)
- Comparison of scheduling options: cloud tasks run on a fresh clone with no local file access and a 1-hour minimum interval; Desktop scheduled tasks and `/loop` run on your machine with local file access. — [Scheduled tasks, "Compare scheduling options"](https://code.claude.com/docs/en/scheduled-tasks#compare-scheduling-options)
- `/schedule` "needs a claude.ai login rather than an API key". — [Best practices, "Start runs on a schedule or an event"](https://code.claude.com/docs/en/best-practices#start-runs-on-a-schedule-or-an-event)
- With `/goal`, "If a subagent or a background shell command is still running when a turn ends, Claude Code skips the evaluation for that turn", with check-ins after 30 minutes. — [Goal, "Background work defers evaluation"](https://code.claude.com/docs/en/goal#background-work-defers-evaluation)
- Unattended runs checklist (what done looks like, self-check, what it may touch, what stops it, who signs off). — [Best practices, "Let Claude run without you"](https://code.claude.com/docs/en/best-practices#let-claude-run-without-you)
- Headless batch: `claude -p "prompt"` with `--allowedTools`, `--permission-mode dontAsk`, `--max-turns`, `--output-format json`. — [Best practices, "Run Claude from a script"](https://code.claude.com/docs/en/best-practices#run-claude-from-a-script); [Headless](https://code.claude.com/docs/en/headless)

**Literature search and reading**
- `/deep-research <question>`: "Fans out web searches on a question across several angles, fetches and cross-checks the sources it finds, votes on each claim, and returns a cited report with claims that didn't survive cross-checking filtered out. Requires the WebSearch tool". Dynamic workflows are "available on all paid plans… On Pro, turn them on from the Dynamic workflows row in `/config`"; runs "can use meaningfully more tokens". — [Workflows](https://code.claude.com/docs/en/workflows)
- "use a subagent to investigate …" keeps file reads out of the main context. — [Common workflows, "Delegate research to subagents"](https://code.claude.com/docs/en/common-workflows#delegate-research-to-subagents)
- `@` file references include file contents; in VS Code, large PDFs can be read by page range (needs poppler-utils). — [Common workflows, "Reference files and directories"](https://code.claude.com/docs/en/common-workflows#reference-files-and-directories); [VS Code, "Read specific pages of a PDF"](https://code.claude.com/docs/en/vs-code#read-specific-pages-of-a-pdf)
- Session listing (unverified in official docs): `anthropic-skills:pdf`, `anthropic-skills:deep-research`, `anthropic-skills:learn`, `mattpocock-skills:research` (writes cited Markdown findings into the repo).

**Writing / report**
- `/dataviz [request]` (**Skill**): "Design guidance for charts, graphs, and dashboards. Claude picks the chart form for the data, assigns color by role, validates the palette for colorblind safety and contrast with a bundled script". — [Commands](https://code.claude.com/docs/en/commands#all-commands)
- The VS Code chat panel typesets LaTeX math in responses (v2.1.301+); copying gives TeX source. Not typeset in terminal mode. — [VS Code, "LaTeX math in responses"](https://code.claude.com/docs/en/vs-code#latex-math-in-responses)
- Artifacts: "live, interactive pages on claude.ai"; available on Pro, Max, Ultra, Team, Enterprise with a claude.ai login; `/slides [brief]` makes a deck; Claude Docs is reached as a connector for documents meant for other people. — [Artifacts](https://code.claude.com/docs/en/artifacts)
- `/output-style` lists or switches output styles (built-ins include Concise and Explanatory). — [Commands](https://code.claude.com/docs/en/commands#all-commands); [llms.txt entry for output-styles](https://code.claude.com/docs/llms.txt)
- `/copy [N]` copies a response; in VS Code it preserves TeX source. — [Commands](https://code.claude.com/docs/en/commands#all-commands)
- Session listing (unverified in official docs): `anthropic-skills:docx`, `pptx`, `xlsx`, `docs`.

**Session and context management**
- `/clear` "between unrelated tasks. It costs nothing"; `/clear <name>` names the session being left. `/compact` with a focus, e.g. `/compact keep the API changes and the test commands`. — [Best practices, "Keep cost and context down"](https://code.claude.com/docs/en/best-practices#keep-cost-and-context-down)
- `/context` shows what is consuming context; `/context all` confirms `CLAUDE.md` was loaded. — [Sessions](https://code.claude.com/docs/en/sessions#manage-context-within-a-session); [Best practices](https://code.claude.com/docs/en/best-practices#keep-claude-md-short)
- `/rename <name>` then `claude --resume <name>`; `claude --continue` resumes the most recent session; `/resume` switches from inside a session; `/branch` copies the conversation to try another direction. — [Sessions](https://code.claude.com/docs/en/sessions)
- `/rewind` menu: Restore code and conversation / Restore conversation / Restore code / Summarize from here / Summarize up to here. Keeps the 100 most recent checkpoints; "A file that only Bash commands changed isn't tracked"; subagent edits usually not restored; "Not a replacement for version control". — [Checkpointing](https://code.claude.com/docs/en/checkpointing)
- Auto memory: Claude's own notes at `~/.claude/projects/<project>/memory/` with a `MEMORY.md` index; "The first 200 lines of `MEMORY.md`, or the first 25KB, whichever comes first, are loaded at the start of every conversation"; toggled in `/memory` (`autoMemoryEnabled`). — [Memory, "Auto memory"](https://code.claude.com/docs/en/memory#auto-memory)
- `/usage` breaks usage down by skill, subagent, plugin and MCP server on subscription plans. — [Best practices, "Keep cost and context down"](https://code.claude.com/docs/en/best-practices#keep-cost-and-context-down)
- `/recap` gives a one-line summary of the session. — [Interactive mode, "Session recap"](https://code.claude.com/docs/en/interactive-mode#session-recap)

**Model, effort and speed**
- Default: "Claude Opus 5.5 at medium effort on most plans and providers". Raise with `/effort high` or `xhigh` "when getting it right depends on cases that are quick to overlook"; lower with `/effort low` for quick back-and-forth; `max` "tends to overthink" on ordinary tasks; `ultrathink` in a prompt raises one turn only. — [Best practices, "Change the model and effort"](https://code.claude.com/docs/en/best-practices#change-the-model-and-effort)
- Fable 5.2 via `/model fable`; "Fable usage can bill to usage credits instead of your plan's included limits, depending on plan and seat tier." — [Model configuration](https://code.claude.com/docs/en/model-config)
- Fast mode: "up to 2.5x faster at a higher cost per token"; supported on Fable 5.2, Opus 5.5, Opus 5, Opus 4.8; on subscription plans "available via usage credits only and not included in the subscription rate limits". — [Fast mode](https://code.claude.com/docs/en/fast-mode)
- Subagent cost: "every subagent sends its own requests and they count against the same usage as your main conversation." — [Best practices, "Know what subagents cost"](https://code.claude.com/docs/en/best-practices#know-what-subagents-cost)

### Inferences
- **Set-up for this repo**: because the repository is nearly empty, `/init` will have little to discover; the valuable `CLAUDE.md` content is what Claude cannot infer — the exact test command, the experiment-suite command, where results and figures go, the random-seed convention, the LaTeX build command, and the course's AI-disclosure requirement. Re-run or hand-edit after the first iteration creates real structure.
- **Planning**: one plan-mode session per iteration, with `plansDirectory` set to a folder inside the repo, would leave a committed plan per iteration (useful both for continuity and for the audit trail). Starting a fresh session to implement an approved spec matches the official "Brainstorm with Claude first" advice.
- **Custom project skills worth creating**: e.g. `.claude/skills/run-experiments/SKILL.md` ("run the sweep, regenerate figures, update the results table") with `disable-model-invocation: true`, and a `build-paper` skill for the LaTeX build. This is the documented home for repeatable procedures and is lighter on context than `CLAUDE.md`.
- **Testing**: for a simulator and POMDP model, the "check to run" should be a unit-test suite (transition/observation probabilities sum to one, belief update sanity checks, seeded regression tests). A Stop hook that runs the fast tests is the deterministic version; `/goal all tests pass … or stop after N turns` is the lightweight version.
- **Review**: `/code-review` compares against upstream/`main`/previous commit, so doing each iteration on its own branch (the repo is currently on `master` with one commit) gives the review a meaningful diff. Sequence per iteration: `/code-review` (optionally `high`) → fix → `/simplify` → commit. `/security-review` is low-value for an offline simulator and needs an `origin` remote. `/code-review ultra` and `max` are the costliest options and unnecessary for a course project.
- **Long sweeps**: since background tasks are cleaned up when Claude Code exits and are not restarted on resume, multi-hour simulation sweeps are safer launched in a separate VS Code terminal (or written to checkpoint results to disk), with `/loop 15m check results/…` or `/tasks` used only for monitoring. `/schedule` (cloud, fresh clone, no local files) is a poor fit for local simulations; Desktop scheduled tasks or plain OS scheduling fit better if unattended local runs are wanted.
- **Cost**: fast mode and Fable can draw on usage credits; for a student, default model at medium effort, `/effort high` for the tricky modelling/debugging turns, and `/clear` between iterations is the economical configuration. `/deep-research` and ultracode spawn many agents and should be used sparingly.
- **Memory**: auto memory lives under the user profile on one machine, not in the repo; project decisions that must persist and be auditable are better written to `CLAUDE.md` or a decisions file in the repository.
- **Hooks on Windows**: the official hook examples use POSIX shell syntax and `jq`; on native Windows these need adapting (or asking Claude via `/update-config` to write a Windows-compatible hook).

### Gaps
- No official Claude Code feature specific to LaTeX compilation or bibliography management was found; this would be an ordinary shell command (e.g. `latexmk`) recorded in `CLAUDE.md` or a project skill.
- Whether `/loop`, `/goal` and `/deep-research` are all usable from the VS Code chat panel (as opposed to the CLI) is not stated explicitly on the pages read. The workflows page says workflows are available in "the IDE extensions"; the common-workflows table describes `/loop` as running in "The current CLI session"; the goal page names non-interactive mode, the desktop app and Remote Control. The student should type `/` in the panel to confirm.
- Descriptions of the account-synced Anthropic skills (docx, pptx, learn, grill-me, skill-creator, google-workspace, morning, import-memory, browser/computer-use skills) come only from the session listing.

---

## 5. What are Anthropic's documented best practices (explore → plan → code → verify → commit, CLAUDE.md, verification targets, context management)?

### Takeaway
The current official page (https://code.claude.com/docs/en/best-practices) is organised around three ideas — "tell Claude what it can't see, give it a check to run, and enforce the rules that can't have exceptions" — rather than the older "Explore, plan, code, commit" headings; the old Anthropic engineering blog URL now redirects to this page. Plan-before-edit, verification and context hygiene are all still recommended, but the page explicitly retires several older habits.

### Cited Findings
- Page summary: "Get more out of Claude Code: tell Claude what it can't see, give it a check to run, and enforce the rules that can't have exceptions." — [Best practices](https://code.claude.com/docs/en/best-practices)
- Section headings on the page: "Deterministic and non-deterministic instructions"; "Tell Claude what it can't see" (Write a specific prompt; Brainstorm with Claude first; Keep CLAUDE.md short; Scope rules to one part of the codebase; Put team procedures in skills; Connect the tools Claude needs); "Give Claude a check to run" (Review against your spec; Enforce the check with a Stop hook); "Enforce the rules that can't have exceptions"; "Change a default" (permission mode; model and effort; Know what subagents cost; Keep cost and context down); "Steer the session"; "Let Claude run without you"; "What you can stop doing". — [Best practices](https://code.claude.com/docs/en/best-practices)
- `https://www.anthropic.com/engineering/claude-code-best-practices` returns 308 Permanent Redirect to `https://code.claude.com/docs/en/best-practices` (observed 2026-11-11).
- **Explore / plan**: "For changes you want to review before they touch disk, switch to plan mode. Claude reads files and proposes a plan but makes no edits until you approve." — [Common workflows, "Plan before editing"](https://code.claude.com/docs/en/common-workflows#plan-before-editing). "`/plan` switches into plan mode before a large change." — [Commands](https://code.claude.com/docs/en/commands#commands-across-a-typical-workflow)
- **Spec first**: "Once `SPEC.md` exists, start a fresh session to build from it, so the build begins with a clean context and a written definition of done." — [Best practices, "Brainstorm with Claude first"](https://code.claude.com/docs/en/best-practices#brainstorm-with-claude-first)
- **Specific prompts**: instead of "fix the login bug", "users report login fails after the session times out. look at token refresh in src/auth/, write a failing test that reproduces it, then fix it". — [Best practices, "Write a specific prompt"](https://code.claude.com/docs/en/best-practices#write-a-specific-prompt)
- **Verify**: "Give Claude something it can run that comes back pass or fail. Once it has that, it can keep going on its own and you don't have to watch." Options in increasing strictness: in the prompt; `/goal`; a `Stop` hook; review "by someone who didn't write the code" (`/code-review`). "Whichever option you use, ask Claude for *evidence*: the command it ran and its output". — [Best practices, "Give Claude a check to run"](https://code.claude.com/docs/en/best-practices#give-claude-a-check-to-run)
- **Review caution**: "A reviewer that's asked to find problems will always find *something*. If you fix every finding, you end up with extra abstraction layers and tests for cases that can't happen." — [Best practices, "Review against your spec"](https://code.claude.com/docs/en/best-practices#review-against-your-spec)
- **CLAUDE.md contents**: it "works best when it only holds what Claude couldn't work out from the code itself": how to confirm work (exact test, typecheck, lint commands, how to run a single test file); places where the code is misleading; decisions that aren't in the repo; "Anything you've had to correct twice already". Test before writing something down: "Could it find this by reading the code? Would it actually go and look? If both are yes, leave it out." — [Best practices, "Keep CLAUDE.md short"](https://code.claude.com/docs/en/best-practices#keep-claude-md-short) and ["Tell Claude what it can't see"](https://code.claude.com/docs/en/best-practices#tell-claude-what-it-cant-see)
- **CLAUDE.md size**: "target under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence." — [Memory, "Write effective instructions"](https://code.claude.com/docs/en/memory#write-effective-instructions)
- **CLAUDE.md locations**: project `./CLAUDE.md` or `./.claude/CLAUDE.md`; local `./CLAUDE.local.md` (gitignored personal preferences); user `~/.claude/CLAUDE.md`; path rules in `.claude/rules/`; `AGENTS.md` is read when no `CLAUDE.md` exists (v2.1.277+). — [Memory](https://code.claude.com/docs/en/memory)
- **Guidelines vs enforcement**: "If something has to happen every time, make it a hook, a deny rule, or a managed setting. `CLAUDE.md` is for guidelines, and Claude is allowed to decide a guideline doesn't apply." — [Best practices, "Enforce the rules that can't have exceptions"](https://code.claude.com/docs/en/best-practices#enforce-the-rules-that-cant-have-exceptions)
- **Steering**: "Watch the first minute, press `Esc` the moment Claude drifts, and after two failed corrections run `/clear` and write a better prompt instead of a third." — [Best practices, "Steer the session"](https://code.claude.com/docs/en/best-practices#steer-the-session)
- **Context**: "With a 1M-token window on most current models and compaction near the top of it, you'll rarely run out of context. You can still *pay* for context you don't need". Fixes: `/clear` between unrelated tasks; `/compact` with a focus; watch background work. — [Best practices, "Keep cost and context down"](https://code.claude.com/docs/en/best-practices#keep-cost-and-context-down)
- **Checkpoints and git**: "They work alongside git rather than replacing it." — [Best practices, "Steer the session"](https://code.claude.com/docs/en/best-practices#steer-the-session)
- **Commit / PR**: "You can create pull requests by asking Claude directly ('create a pr for my changes')". — [Common workflows, "Create pull requests"](https://code.claude.com/docs/en/common-workflows#create-pull-requests)
- **Independent reviewer**: "A second session is also the easiest independent reviewer you can get." — [Best practices, "Run sessions in parallel"](https://code.claude.com/docs/en/best-practices#run-sessions-in-parallel)
- **Advice explicitly retired** ("What you can stop doing"): aggressive context-window management; adding IMPORTANT/ALL CAPS; using subagents to protect context or to get "a better answer"; `think hard`/`be thorough` phrases ("Effort is the control for that"); "keep going, don't be lazy" lines; describing architecture and file layout in `CLAUDE.md` ("Claude reads the repo itself. Only write down what isn't in there."). — [Best practices, "What you can stop doing"](https://code.claude.com/docs/en/best-practices#what-you-can-stop-doing)
- Test-writing recipe: "find functions … not covered by tests" → "add tests" → "add test cases for edge conditions" → "run the new tests and fix any failures". — [Common workflows, "Work with tests"](https://code.claude.com/docs/en/common-workflows#work-with-tests)

### Inferences
- The explore → plan → code → verify → commit loop the student has in mind is still consistent with official guidance, but should be attributed to the plan-mode and "check to run" sections of the current docs rather than to a named four-step recipe.
- An iteration template faithful to the current docs: (1) fresh session, plan mode, produce/approve a plan or `SPEC.md`; (2) implement with a runnable check (tests) named in the prompt or as a `/goal`; (3) ask for evidence (command + output); (4) `/code-review`, optionally reviewed against the spec with "skip style"; (5) commit; (6) `/clear` (or a named session) before the next iteration.

### Gaps
- The phrase "Explore, plan, code, commit" and the "Write tests, commit; code, iterate, commit" recipe from the original 2025 engineering post are no longer on the page that URL redirects to; I could not retrieve the original text, so its exact steps are not cited here.

---

## 6. Are there limitations in the VS Code extension relative to the CLI, and how is the CLI opened from VS Code?

### Takeaway
The extension's chat panel offers only a subset of commands and lacks the `!` shell shortcut and tab completion; anything CLI-only can be done by running `claude` in VS Code's integrated terminal (Ctrl+`), which requires the separate standalone CLI install. Conversation history is shared, so `claude --resume` continues an extension conversation in the CLI.

### Cited Findings
- Comparison table: Commands and skills — CLI "All", extension "Subset (type `/` to see available)"; MCP server config — both; Checkpoints — both; `!` Bash shortcut — CLI yes, extension **No**; Tab completion — CLI yes, extension **No**. — [VS Code, "VS Code extension vs. Claude Code CLI"](https://code.claude.com/docs/en/vs-code#vs-code-extension-vs-claude-code-cli)
- "Some features are only available in the CLI. If you need a CLI-only feature, run `claude` in VS Code's integrated terminal. This requires the standalone CLI install: the extension does not add `claude` to your PATH." — same section
- "press `` Ctrl+` `` on Windows/Linux … to open the integrated terminal, then run `claude`." In the integrated terminal the CLI connects to the extension automatically once the extension is installed; from an external terminal run `/ide`. — [VS Code, "Run CLI in VS Code"](https://code.claude.com/docs/en/vs-code#run-cli-in-vs-code)
- "The extension and CLI share the same conversation history. To continue an extension conversation in the CLI, run `claude --resume` in the terminal." — [VS Code, "Switch between extension and CLI"](https://code.claude.com/docs/en/vs-code#switch-between-extension-and-cli)
- Terminal mode inside the extension: enable the `claudeCode.useTerminal` setting ("Use Terminal") under Extensions > Claude Code. — [VS Code, "Switch to terminal mode"](https://code.claude.com/docs/en/vs-code#switch-to-terminal-mode)
- Commands the VS Code page explicitly documents as typable in the prompt box, with minimum versions: `/plan`, `/plan open` (v2.1.280+); `/model` (v2.1.284+); `/skills` (v2.1.280+); `/status`, `/sandbox`, `/chrome`, `/export` (v2.1.280+); `/logout` (v2.1.277+); `/bug`, `/feedback` (v2.1.229+); `/btw` (v2.1.227+; opens a side panel with follow-ups); `/copy` (v2.1.277+); `/bookmarks` (v2.1.286+); `/tasks` (v2.1.277+); `/compact`; `/usage`; `/remote-control`. — [VS Code, "Use the prompt box"](https://code.claude.com/docs/en/vs-code#use-the-prompt-box)
- `/plugins` opens a graphical **Manage plugins** interface (Plugins and Marketplaces tabs); `/mcp` opens a dialog to add/remove/enable/reconnect servers. — [VS Code, "Manage plugins"](https://code.claude.com/docs/en/vs-code#manage-plugins); [VS Code comparison table](https://code.claude.com/docs/en/vs-code#vs-code-extension-vs-claude-code-cli)
- Customize section of the command menu gives GUI equivalents for Hooks (v2.1.269+), Permissions (v2.1.269+), Memory (v2.1.274+), Instructions/CLAUDE.md (v2.1.274+), Output styles (v2.1.257+); "Items with a terminal icon open in the integrated terminal." — [VS Code, "Use the prompt box"](https://code.claude.com/docs/en/vs-code#use-the-prompt-box)
- Rewind in the extension: hover over a message for the rewind button; options "Fork conversation from here", "Rewind code to here", "Fork conversation and rewind code". — [VS Code, "Rewind with checkpoints"](https://code.claude.com/docs/en/vs-code#rewind-with-checkpoints)
- Resume in the extension: **Session history** button (search, rename, archive); sessions inactive for 14 days are auto-archived by default (`claudeCode.archiveInactiveSessions`). — [VS Code, "Resume past conversations"](https://code.claude.com/docs/en/vs-code#resume-past-conversations)
- Permission mode is switched with the mode indicator at the bottom of the prompt box (Auto, Manual, Plan, Edit automatically) rather than `Shift+Tab`. — [VS Code, "Use the prompt box"](https://code.claude.com/docs/en/vs-code#use-the-prompt-box)
- Background work: **Run in background** button instead of `Ctrl+B`. — [VS Code, "Run work in the background"](https://code.claude.com/docs/en/vs-code#run-work-in-the-background)
- Fast mode: "The VS Code extension offers a **Toggle fast mode** command when the selected model supports fast mode." — [Fast mode](https://code.claude.com/docs/en/fast-mode)
- Shortcuts (Windows): `Ctrl+Esc` focus input; `Ctrl+Shift+Esc` open in new tab; `Alt+K` insert @-mention of selection; `Shift+Enter` new line. — [VS Code, "VS Code commands and shortcuts"](https://code.claude.com/docs/en/vs-code#vs-code-commands-and-shortcuts)
- Platform limits relevant to Windows 11: the sandbox "confines Claude's shell commands on macOS, Linux, and WSL2"; `/restart` requires "a native install on macOS or Linux, not WSL"; `/desktop` requires "macOS or x64 Windows". — [Best practices](https://code.claude.com/docs/en/best-practices#limit-access-with-permission-rules-and-the-sandbox); [Commands](https://code.claude.com/docs/en/commands#all-commands)
- Artifacts "Surface" requirement lists "Claude Code CLI, or the Claude desktop app version 1.13576.0 or later" (plus Claude Tag and Remote Control sessions). — [Artifacts, "Availability"](https://code.claude.com/docs/en/artifacts#availability)

### Inferences
- The docs give no exhaustive list of which commands are missing from the extension; the instruction is literally "type `/` to see available". The reliable fallback for anything missing (`/context`, `/rewind` menu with summarise options, `/loop`, `/goal`, `/insights`, `/diff`, `!` shell mode, etc., if not offered in the panel) is the integrated-terminal CLI after installing the standalone CLI, then `claude --resume` to pick up the same conversation.
- The CLI `/rewind` menu has "Summarize from here / up to here" options that the extension's three-option rewind button does not list, so targeted summarisation may be CLI-only.

### Gaps
- No official per-command availability matrix for the VS Code extension was found.
- The artifacts availability table does not name the VS Code extension as a surface, although the task context says artifacts are available in the student's session; I could not reconcile this from the docs.

---

## 7. What is the public source of the third-party "mattpocock-skills" plugin and what do its skills do?

### Takeaway
The plugin comes from the public GitHub repository **https://github.com/mattpocock/skills** (MIT licence, "Skills for Real Engineers. Straight from my .agents directory.") and is installed for Claude Code with `claude plugin install mattpocock-skills@claude-plugins-official`. It is a third-party plugin distributed through Anthropic's official marketplace, not Anthropic-authored.

### Cited Findings
- Repository `mattpocock/skills`; About: "Skills for Real Engineers. Straight from my .agents directory."; licence MIT; contains `.claude-plugin`, `skills/engineering`, `skills/productivity`, plus `AGENTS.md`, `CLAUDE.md`, `GLOSSARY.md`. — [github.com/mattpocock/skills](https://github.com/mattpocock/skills)
- Install command for Claude Code: `claude plugin install mattpocock-skills@claude-plugins-official`; "After installing, run `/setup-matt-pocock-skills` once per repo." Installing both the plugin and manual copies duplicates every skill. — [README](https://raw.githubusercontent.com/mattpocock/skills/main/README.md)
- The official marketplace contains "Plugins Anthropic maintains, plus plugins from partners and other authors". — [Anthropic's marketplaces](https://code.claude.com/docs/en/plugins/anthropic-marketplaces)
- Skill descriptions quoted from the README ([github.com/mattpocock/skills](https://github.com/mattpocock/skills)):
  - **tdd**: "Test-driven development with a red-green-refactor loop. Builds features or fixes bugs one vertical slice at a time."
  - **grilling**: "Interview the user relentlessly about a plan, decision, or idea until every branch of the design tree is resolved."
  - **grill-me**: "Get relentlessly interviewed about a plan or design until every branch of the design tree is resolved."
  - **prototype**: "Build a throwaway prototype to answer a design question"
  - **diagnosing-bugs**: "Disciplined diagnosis loop for hard bugs and performance regressions"
  - **domain-modeling**: "Actively build and sharpen a project's domain model: challenge terms against the glossary"
  - **codebase-design**: "Shared discipline and vocabulary for designing deep modules"
  - **research**: "Investigate a question against high-trust primary sources and capture the findings"
  - **pr**: "The shape a pull request body should take"
  - **code-review**: "Two-axis review of the diff since a fixed point"
  - **wizard**: "Generate an interactive bash wizard that walks a human through steps only they can perform"
  - **writing-for-agents**: "Writing documents for agents: skills, AGENTS.md/CLAUDE.md, and any doc an agent reaches by a pointer."
- The README groups skills as Engineering/Productivity and user-invoked/model-invoked. Model-invoked: prototype, diagnosing-bugs, research, tdd, domain-modeling, codebase-design, code-review, pr, wizard (engineering); grilling, writing-for-agents (productivity). User-invoked: ask-matt, grill-with-docs, triage, improve-codebase-architecture, setup-matt-pocock-skills, to-spec, to-tickets, implement, implement-spec, wayfinder, retro (engineering); grill-me, handoff, teach, to-questionnaire, wait-what (productivity). — [README](https://raw.githubusercontent.com/mattpocock/skills/main/README.md) (grouping reported via summarised fetch)
- "Anthropic doesn't review third-party marketplaces, so read Plugin security and trust before you add one." — [Anthropic's marketplaces, "Third-party marketplaces"](https://code.claude.com/docs/en/plugins/anthropic-marketplaces#third-party-marketplaces); [Plugin security](https://code.claude.com/docs/en/plugins/security)

### Inferences
- The eleven `mattpocock-skills:*` skills visible in the student's session are exactly the README's "model-invoked" set, which suggests the plugin's user-invoked skills (e.g. `to-spec`, `to-tickets`, `implement`, `handoff`, `teach`, `grill-with-docs`) are also installed but hidden from Claude's own listing; they would appear in the `/` menu as `/mattpocock-skills:<name>`. Not verified.
- There are name collisions in the session: `mattpocock-skills:code-review` vs the bundled `/code-review`, `mattpocock-skills:research` vs the synced `anthropic-skills:deep-research`/bundled `/deep-research`, and `mattpocock-skills:grilling` vs `anthropic-skills:grilling`. Because plugin skills are namespaced, the plain `/code-review` remains Anthropic's bundled review.
- Several of the plugin's skills assume a team workflow (issue tracker, PR bodies, tickets); for a solo course project the most applicable are `tdd`, `diagnosing-bugs`, `grilling`/`grill-me`, `prototype`, `domain-modeling` (glossary of POMDP/canary terms) and `research`.

### Gaps
- I did not read individual `SKILL.md` files in the repository, so behaviour beyond the README one-liners is not described.
- The GitHub page fetch reported about 321k stars; I did not verify this independently and it should not be quoted.
- Whether `/setup-matt-pocock-skills` has been run in the student's repository is unknown.

---

## 8. Academic-integrity angle: which features help keep an audit trail of AI assistance?

### Takeaway
Claude Code leaves three usable records: exportable conversation transcripts (`/export`, plus JSONL transcripts on disk that are deleted after 30 days by default), git commits carrying a `Co-Authored-By` trailer naming the model, and usage summaries (`/usage`, `/insights`). Plans, specs and memory files add a human-readable record if they are kept in the repository.

### Cited Findings
- `/export [filename]`: "Export the current conversation as plain text. With a filename, writes directly to that file. Without, opens a dialog to copy to clipboard or save to a file". Works in the VS Code panel (v2.1.280+): "`/export notes.txt`". — [Commands](https://code.claude.com/docs/en/commands#all-commands); [VS Code, "Use the prompt box"](https://code.claude.com/docs/en/vs-code#use-the-prompt-box)
- Transcripts: "Claude Code stores transcripts as JSONL at `~/.claude/projects/<project>/<session-id>.jsonl`, where `<project>` is your working directory path with non-alphanumeric characters replaced by `-`." The entry format "is internal to Claude Code and changes between versions". — [Sessions, "Where transcripts are stored"](https://code.claude.com/docs/en/sessions#where-transcripts-are-stored)
- Retention: default 30 days, changeable with `cleanupPeriodDays` in `settings.json`. Auto-memory files are excluded from the retention sweep. — [Sessions](https://code.claude.com/docs/en/sessions#where-transcripts-are-stored); [Memory, "Auto memory"](https://code.claude.com/docs/en/memory#auto-memory)
- Automated archiving: hooks receive a `transcript_path` field; "A `SessionEnd` hook can archive the transcript when a session ends." Script access: `claude -p --resume <session-id> --output-format json "summarize what we changed"`. — [Sessions, "Access conversations from scripts"](https://code.claude.com/docs/en/sessions#access-conversations-from-scripts)
- Commit attribution: by default Claude Code adds the trailer "`Co-Authored-By: <name> <noreply@anthropic.com>`. The name is the model in use when the commit is made"; PR descriptions get "🤖 Generated with [Claude Code](https://claude.com/claude-code)". Configurable or removable via the `attribution` setting; `includeCoAuthoredBy` is deprecated since v2.0.62. — [Settings reference, `attribution`](https://code.claude.com/docs/en/settings-reference#attribution)
- "Claude Code tells Claude that your own instructions about attribution, such as a CLAUDE.md or memory rule, take precedence over these commit and PR lines". — [Settings reference, `attribution`](https://code.claude.com/docs/en/settings-reference#attribution)
- `/insights`: "Generate an HTML report analyzing your recent sessions on this machine: which projects you work in, how you use Claude Code, where things go wrong, and features to try." — [Commands](https://code.claude.com/docs/en/commands#all-commands)
- `/usage`: session cost, plan usage and activity stats. `/recap`: one-line summary of the session. `/rename`: names a session so it can be found later. — [Commands](https://code.claude.com/docs/en/commands#all-commands)
- Plan files can be redirected into the project with `plansDirectory`. — [Settings reference, `plansDirectory`](https://code.claude.com/docs/en/settings-reference#plansdirectory)
- Checkpoints are "Not a replacement for version control"; use Git "for commits, branches, and long-term history". — [Checkpointing](https://code.claude.com/docs/en/checkpointing#not-a-replacement-for-version-control)
- `/bug` and `/feedback` send session content to Anthropic only after a consent screen. — [Commands](https://code.claude.com/docs/en/commands#all-commands)

### Inferences
- Because transcripts are swept after 30 days by default and the project runs for several weeks, the student should either `/export` each iteration's session into the repo (e.g. `ai_logs/iterN.txt`) or raise `cleanupPeriodDays`, otherwise early-iteration evidence may be gone when the disclosure is written.
- Keeping the default `Co-Authored-By` trailer on (i.e. not setting `attribution` to `false`) gives a commit-level record of which changes were AI-assisted and with which model; committing after each Claude-assisted step makes `git log` an honest timeline.
- A simple disclosure workflow consistent with the tools: one named session per iteration (`/rename iter-2-solver`), plan file committed, `/export` at the end, commit with trailer, and a short line in a disclosure log noting what Claude did versus what the student wrote or verified.
- Exported transcripts may contain file contents and paths; review before submitting them to course staff.

### Gaps
- I did not look up the AA228/CS238 course's AI-use policy; the statement that a disclosure is required comes from the task brief (the student's proposal). The exact disclosure format the course expects is unknown from this research.
- The docs do not describe a built-in feature that produces a per-project "AI assistance report"; `/insights` is machine-wide and `/export` is per-conversation.
