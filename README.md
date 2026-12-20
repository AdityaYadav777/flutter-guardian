<div align="center">

# 🛡️ Flutter Guardian

### AI Flutter Code Auditor for Security, Memory Leaks, Performance, and Architecture

**Flutter Guardian** is an open-source **AI IDE skill** that reviews a Flutter and Dart project like a senior Flutter developer and application security engineer. It finds hardcoded secrets, authentication risks, undisposed controllers, widget rebuild waste, weak architecture, and state-management bugs, then proposes safe, testable fixes.

[![GitHub stars](https://img.shields.io/github/stars/AdityaYadav777/flutter-guardian?style=for-the-badge&logo=github&color=gold)](https://github.com/AdityaYadav777/flutter-guardian/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/AdityaYadav777/flutter-guardian?style=for-the-badge&logo=github)](https://github.com/AdityaYadav777/flutter-guardian/network/members)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![Flutter](https://img.shields.io/badge/Flutter-02569B?style=for-the-badge&logo=flutter&logoColor=white)](https://flutter.dev)
[![Dart](https://img.shields.io/badge/Dart-0175C2?style=for-the-badge&logo=dart&logoColor=white)](https://dart.dev)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-blueviolet?style=for-the-badge)](https://github.com/AdityaYadav777/flutter-guardian)

[Install](#-installation) · [Features](#-features) · [Commands](#-audit-commands) · [How it works](#-how-it-works) · [FAQ](#-faq)

</div>

---

## 📌 Table of contents

- [Why Flutter Guardian](#-why-flutter-guardian)
- [Features](#-features)
- [Supported AI IDEs](#-supported-ai-ides)
- [Installation](#-installation)
- [Audit commands](#-audit-commands)
- [How it works](#-how-it-works)
- [Sample health report](#-sample-health-report)
- [Project structure](#-project-structure)
- [Tools used](#-tools-used)
- [FAQ](#-faq)
- [Contributing](#-contributing)
- [License](#-license)

---

## 💡 Why Flutter Guardian

Most AI coding assistants can write Flutter widgets. Fewer can **audit an entire Flutter app** for production issues.

Flutter Guardian turns Cursor, Claude Code, GitHub Copilot, Codex, Windsurf, and other Agent Skill IDEs into a **Flutter code health, security, and performance reviewer**. It is built for:

- Flutter security audits
- Dart memory leak and lifecycle checks
- Flutter performance optimization
- Clean Architecture and SOLID reviews
- Riverpod, Bloc, Provider, and GetX audits
- One-command install from GitHub

> Analyze the project. Report issues with evidence. Apply only approved fixes.

---

## ✨ Features

| Area | What Flutter Guardian checks |
|---|---|
| 🔐 **Security auditing** | Hardcoded API keys, passwords, tokens, auth flaws, TLS issues, insecure storage, Android/iOS config, Firebase rules, Supabase RLS |
| 🧠 **Memory leak detection** | Undisposed `TextEditingController`, `ScrollController`, `AnimationController`, `StreamSubscription`, `Timer`, `FocusNode`, listeners, and async work after dispose |
| ⚡ **Performance optimization** | Extra rebuilds, missing `const`, slow `ListView`/`GridView`, heavy `build()` work, large images, extra API calls, main-isolate blocking |
| 🧱 **Code quality** | SOLID, Clean Architecture, separation of concerns, error handling, null safety, duplication, large classes, unused dependencies |
| 🔄 **State management** | Riverpod lifecycles, Bloc/Cubit misuse, GetX reactive issues, Provider rebuilds, duplicated state, bad async state handling |
| 🗄️ **Database and API** | N+1 requests, missing pagination, inefficient SQLite queries, weak caching, missing request cancellation |
| 📊 **Professional reports** | Security, quality, performance, and memory scores with Critical / High / Medium / Low findings |
| 🛠️ **Safe fixes** | Three-stage workflow: analyze, report, then optimize only after approval |

### Security

- Finds secrets in Dart, Gradle, plist, env, and CI files
- Reviews login, logout, token storage, and route guards
- Flags `http://` APIs, certificate bypasses, and cleartext traffic
- Checks Firebase `allow read, write: if true` and missing Supabase RLS
- Redacts secrets in reports and tells you to rotate exposed credentials

### Memory and lifecycle

- Understands **ownership**: a child widget must not dispose a parent-owned controller
- Detects controllers created in `build()`
- Flags streams, timers, observers, and listeners that are never released
- Warns when `setState` or `BuildContext` is used after `await` without a `mounted` check

### Performance

- Distinguishes **theoretical** cleanup from **measured** jank
- Recommends `ListView.builder`, image caching, pagination, and isolates only when they fit
- Uses Flutter DevTools and profiling guidance instead of guessing that complex code is slow

---

## 🧩 Supported AI IDEs

Flutter Guardian follows the open **Agent Skills** format (`SKILL.md`), so one install works across popular AI coding tools.

| IDE / agent | Support |
|---|---|
| Cursor | ✅ |
| Claude Code | ✅ |
| OpenAI Codex | ✅ |
| GitHub Copilot | ✅ |
| Windsurf | ✅ |
| Gemini CLI | ✅ |
| Continue | ✅ |
| Trae | ✅ |
| OpenCode | ✅ |

---

## 🚀 Installation

Restart the IDE after installing, then open any Flutter project.

### One command for every supported IDE

```bash
npx skills add AdityaYadav777/flutter-guardian -g -y --all
```

Requires Node.js. `-g` installs Flutter Guardian for your user account.

### Windows PowerShell

```powershell
irm https://raw.githubusercontent.com/AdityaYadav777/flutter-guardian/main/install.ps1 | iex
```

### macOS / Linux

```bash
curl -fsSL https://raw.githubusercontent.com/AdityaYadav777/flutter-guardian/main/install.sh | bash
```

### Clone from GitHub

```bash
git clone https://github.com/AdityaYadav777/flutter-guardian.git
cd flutter-guardian
python install.py
```

Install into the current Flutter project only:

```bash
python install.py --project
```

### Requirements

- An AI IDE with Agent Skills support
- Python 3 for the bundled scanners
- Flutter / Dart SDK recommended for `flutter analyze`, tests, and dependency checks

---

## 🧭 Audit commands

| Command | Purpose |
|---|---|
| `/audit-all` | Full Flutter project health audit |
| `/audit-security` | Security vulnerabilities and secret scanning |
| `/audit-memory` | Memory leaks and widget lifecycle |
| `/audit-performance` | Rebuilds, lists, images, APIs, isolates |
| `/audit-quality` | Architecture and Dart code quality |
| `/audit-state` | Riverpod, Bloc, Provider, GetX |
| `/optimize-flutter` | Apply approved performance and quality fixes |
| `/fix-security` | Apply approved security fixes |

You can also ask in plain language: *“Audit this Flutter app for memory leaks and security issues.”*

---

## 🔁 How it works

```mermaid
flowchart LR
    A[Analyze project] --> B[Run scanners and Flutter tools]
    B --> C[Write scored report]
    C --> D{Fixes approved?}
    D -->|Yes| E[Apply safe changes]
    E --> F[Format, analyze, test]
    D -->|No| G[Stop after report]
```

1. **Analyze** — Read the Flutter project, detect architecture, and run scanners.
2. **Report** — List findings with severity, evidence, impact, and a recommended fix.
3. **Optimize** — Apply only approved changes, then run regression checks.

Flutter Guardian does **not** invent CVEs, reprint secrets, or claim a runtime memory leak from static analysis alone.

---

## 📋 Sample health report

Illustrative example, not a real scan:

```text
Flutter project health report     86/100
Security                          78/100
Code quality                      90/100
Performance                       84/100
Memory safety                     92/100

Critical  2
High      4
Medium    8
Low       5
```

Each finding includes file path, line evidence, severity, confidence, and a recommended fix.

---

## 🗂️ Project structure

```text
flutter-guardian/
├── README.md
├── install.py
├── install.ps1
├── install.sh
└── skills/
    └── flutter-guardian/
        ├── SKILL.md
        ├── rules/
        │   ├── security/
        │   ├── memory/
        │   ├── performance/
        │   ├── code-quality/
        │   └── state-management/
        ├── scripts/
        └── templates/
```

---

## 🧰 Tools used

| Tool | Purpose |
|---|---|
| `flutter analyze` | Dart and Flutter static analysis |
| `dart fix --dry-run` | Automated fix discovery |
| `dart format` | Formatting checks |
| `flutter pub outdated` | Dependency updates |
| pub.dev | Package and advisory research |
| Flutter DevTools | Memory, CPU, frames, rebuilds |
| `flutter test` | Regression checks after fixes |
| Bundled Python scanners | Secrets, lifecycle, dependencies, code smells |

---

## ❓ FAQ

### What is Flutter Guardian?

Flutter Guardian is an AI IDE skill for **Flutter code review, security auditing, memory leak detection, and performance optimization**.

### Does it work only in Cursor?

No. It works in Cursor, Claude Code, Codex, GitHub Copilot, Windsurf, and other IDEs that support `SKILL.md` agent skills.

### Can it automatically change my app?

Only after you approve fixes with `/optimize-flutter` or `/fix-security`. The default audit is read-only. It will not silently rewrite Riverpod providers or other state-management code.

### What if Supabase or Firebase rules are only in the dashboard?

The report must say where it looked. If the policies are not in the repo, that surface is **Not verified**. Flutter Guardian will not call that "nothing found", because missing files are not proof that the backend is safe.

### How does it avoid Riverpod false positives?

Controllers and streams owned by a provider can be released with `ref.onDispose` or `autoDispose`. A widget that only watches that provider should not add its own `dispose()`. Scanner hits are confirmed in source before they become findings.

### Can static analysis prove memory leaks?

No. Missing `dispose()` calls are strong lifecycle findings, but some leaks need tests or Flutter DevTools profiling.

### Is this a replacement for `flutter analyze`?

No. Flutter Guardian uses `flutter analyze` and then adds security, lifecycle, architecture, and performance review on top.

---

## 🤝 Contributing

Issues and pull requests are welcome on [GitHub](https://github.com/AdityaYadav777/flutter-guardian).

1. Fork the repository
2. Create a feature branch
3. Keep skill rules portable across IDEs
4. Open a pull request with a clear description

---

## ⭐ Support

If Flutter Guardian helps your Flutter workflow, star the repo so more developers can find it.

**Repository:** [https://github.com/AdityaYadav777/flutter-guardian](https://github.com/AdityaYadav777/flutter-guardian)

---

## 📄 License

Released under the [MIT License](LICENSE).

<div align="center">

**Flutter Guardian** · Flutter security audit · Dart memory leak detection · AI code review skill

Made for Flutter developers who want safer, faster, cleaner apps.

</div>
