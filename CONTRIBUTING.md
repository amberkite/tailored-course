<p align="center"><b>English</b> · <a href="CONTRIBUTING.fr.md">Français</a></p>

# Contributing

Thank you for helping. Project rules: [GOVERNANCE.md](GOVERNANCE.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

```mermaid
flowchart LR
    A["Branch<br/>feat/... or fix/..."] --> B["Pull request<br/>conventional title"]
    B --> C["CI<br/>self-tests and gitleaks"]
    C --> D["Review and merge<br/>into main"]
    D --> E["release-please<br/>version and changelog"]
```

1. **Report a problem**: open an issue with the form (skill, version, what you asked the
   agent, what you got, what you expected). Attach no personal data about a learner.
   Questions go to Discussions. Security problems go to the private report, see [SECURITY.md](SECURITY.md).
2. **Propose a change**: fork the repository, create a branch (`feat/short-name`,
   `fix/short-name`), change, then open a pull request. One change per pull request.
3. **Conventional commits**: `type(scope): summary`, with type `feat`, `fix`, `docs`,
   `refactor`, `test`, `chore` or `ci`; add `!` after the type for a breaking change
   (`feat!: ...`). release-please reads them to compute versions and the changelog.
4. **Before you submit**, run every script's self-test from the skill folder:
   `python3 scripts/<script>.py --autotest`. All must exit with code 0. CI runs them too.
   If you touch `scripts/install.sh`, also run `sh scripts/install.sh --autotest`.
5. **Rules a change must keep**:
   - generated HTML stays deterministic and offline: no AI, no keys, no network calls;
   - no personal data in examples: fictional learners only;
   - every learning-science claim cites its source in `references/`;
   - documentation in English and French: update both versions of every file you touch
     (`X.md` in English, `X.fr.md` in French);
   - the skills stay agent-neutral: `SKILL.md` uses only the Agent Skills frontmatter fields
     (`name`, `description` up to 1024 characters, `license`, `compatibility`, `metadata`,
     `allowed-tools`; anything else under `metadata`, as strings), and a step that needs a
     capability some agents lack (question tool, subagents, web search, image input) says what
     to do without it.
6. **Test on another agent when you can.** Besides Claude Code, try the change on at least one
   other agent (OpenCode, Codex, Gemini CLI, Cursor, Copilot...) and name it and its version in the
   pull request. A change to [docs/agents.md](docs/agents.md) cites its source in
   [docs/compatibility-sources.md](docs/compatibility-sources.md).

> [!TIP]
> A self-test takes seconds. Run it before you push: a red CI costs a round trip.

<details>
<summary><b>Documentation conventions</b></summary>

<br>

- Every human-facing file exists twice: `X.md` in English and `X.fr.md` in French, with the same
  content. Each starts with a language selector (`English · Français`).
- `SKILL.md` and the `references/` folders stay in English only: they are read by the agent.
- Images live in `docs/assets/`, are rendered from the examples in this repository, and stay
  under 200 KB each.

</details>
