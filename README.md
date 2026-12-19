# Flutter Guardian

An intelligent Flutter project auditor that detects security vulnerabilities, memory leaks, performance bottlenecks, architectural problems, and code-quality issues, then proposes safe, testable improvements.

Works with AI IDEs that support Agent Skills, including Cursor, Claude Code, OpenAI Codex, GitHub Copilot, Windsurf, Gemini CLI, Continue, Trae, and OpenCode.

## Install

### Fastest: one command for every supported IDE

```bash
npx skills add AdityaYadav777/flutter-guardian -g -y --all
```

This needs Node.js. `-g` installs it for your user account so every Flutter project can use it.

### Windows PowerShell

```powershell
irm https://raw.githubusercontent.com/AdityaYadav777/flutter-guardian/main/install.ps1 | iex
```

### macOS / Linux

```bash
curl -fsSL https://raw.githubusercontent.com/AdityaYadav777/flutter-guardian/main/install.sh | bash
```

### From a clone

```bash
git clone https://github.com/AdityaYadav777/flutter-guardian.git
cd flutter-guardian
python install.py
```

Install into the current Flutter project only:

```bash
python install.py --project
```

Restart the IDE after installing.

## Use

Open a Flutter project and ask the agent to audit it, or use:

- `/audit-all`
- `/audit-security`
- `/audit-memory`
- `/audit-performance`
- `/audit-quality`
- `/audit-state`
- `/optimize-flutter`
- `/fix-security`

The agent analyzes the project, writes a scored report, and applies fixes only after you approve them.

## What gets installed

The skill is copied into the standard skill folders for each IDE, including:

- `~/.agents/skills/flutter-guardian` (shared by Cursor, Codex, Copilot, and others)
- `~/.cursor/skills/flutter-guardian`
- `~/.claude/skills/flutter-guardian`
- `~/.codex/skills/flutter-guardian`
- `~/.copilot/skills/flutter-guardian`

Python 3 is needed to run the bundled scanners. Flutter/Dart tools are used when they are already installed.

## Update

```bash
npx skills update -g
```

Or run the installer again.

## License

MIT
