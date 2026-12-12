#!/bin/sh
# install.sh - install the skills of this repository into an agent's skills folder.
#
# POSIX sh. No network, except `git clone` when --clone is given.
# Paths per agent: docs/agents.md (sources: docs/compatibility-sources.md).
#
# Usage:
#   sh scripts/install.sh --agent <name> [--scope user|project] [--project-dir DIR]
#                         [--skill NAME]... [--copy] [--force] [--agents-md]
#                         [--clone DIR] [--dry-run]
#   sh scripts/install.sh --autotest
#   sh scripts/install.sh --help
#
# Agents: claude, opencode, codex, gemini, cursor, copilot, generic.
# Default: --scope user, every skill, a symbolic link per skill (--copy to copy).

set -eu

REPO_URL="https://github.com/amberkite/tailored-course.git"

usage() {
    sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'
}

die() {
    printf 'install.sh: %s\n' "$1" >&2
    exit 2
}

# Print the skills folder of an agent for a scope. $1 agent, $2 scope, $3 project dir.
target_dir() {
    case "$1:$2" in
        claude:user)     printf '%s\n' "$HOME/.claude/skills" ;;
        claude:project)  printf '%s\n' "$3/.claude/skills" ;;
        opencode:user)   printf '%s\n' "$HOME/.config/opencode/skills" ;;
        opencode:project) printf '%s\n' "$3/.opencode/skills" ;;
        codex:user)      printf '%s\n' "$HOME/.agents/skills" ;;
        codex:project)   printf '%s\n' "$3/.agents/skills" ;;
        gemini:user)     printf '%s\n' "$HOME/.gemini/skills" ;;
        gemini:project)  printf '%s\n' "$3/.gemini/skills" ;;
        cursor:user)     printf '%s\n' "$HOME/.cursor/skills" ;;
        cursor:project)  printf '%s\n' "$3/.cursor/skills" ;;
        copilot:user)    printf '%s\n' "$HOME/.copilot/skills" ;;
        copilot:project) printf '%s\n' "$3/.github/skills" ;;
        generic:user)    printf '%s\n' "$HOME/.agents/skills" ;;
        generic:project) printf '%s\n' "$3/.agents/skills" ;;
        *) return 1 ;;
    esac
}

# Run a command, or only show it with --dry-run.
run() {
    if [ "$DRY_RUN" = 1 ]; then
        printf 'would run:'
        for a in "$@"; do printf ' %s' "$a"; done
        printf '\n'
    else
        "$@"
    fi
}

AGENTS_MD_BEGIN="<!-- tailored-course skills: begin -->"
AGENTS_MD_END="<!-- tailored-course skills: end -->"

# Append a pointer block to AGENTS.md in the project dir, once. $1 project dir, $2 skills dir.
write_agents_md() {
    file="$1/AGENTS.md"
    rel=${2#"$1"/}
    if [ -f "$file" ] && grep -q "$AGENTS_MD_BEGIN" "$file"; then
        printf 'AGENTS.md already points to the skills: %s\n' "$file"
        return 0
    fi
    block=$(printf '%s\n## Skills\n\nThis project has agent skills in `%s/`, one folder per skill.\nBefore a task that matches a skill description, read `%s/<skill>/SKILL.md` and follow it.\n' \
        "$AGENTS_MD_BEGIN" "$rel" "$rel")
    for s in $SKILLS; do
        block=$(printf '%s\n- `%s/%s/SKILL.md`' "$block" "$rel" "$s")
    done
    block=$(printf '%s\n%s\n' "$block" "$AGENTS_MD_END")
    if [ "$DRY_RUN" = 1 ]; then
        printf 'would append to %s:\n%s\n' "$file" "$block"
    else
        printf '\n%s\n' "$block" >> "$file"
        printf 'appended a skills pointer to %s\n' "$file"
    fi
}

# Install one skill. $1 source folder, $2 target folder.
install_one() {
    src=$1
    dest=$2
    if [ -e "$dest" ] || [ -L "$dest" ]; then
        if [ "$FORCE" != 1 ]; then
            printf 'skipped (exists, use --force to replace): %s\n' "$dest"
            return 0
        fi
        if [ -L "$dest" ]; then
            run rm "$dest"
        else
            # A real folder is never deleted: it is moved aside.
            run mv "$dest" "$dest.bak.$(date +%Y%m%d%H%M%S)"
        fi
    fi
    if [ "$MODE" = copy ]; then
        run cp -R "$src" "$dest"
    else
        run ln -s "$src" "$dest"
    fi
    [ "$DRY_RUN" = 1 ] || printf 'installed (%s): %s\n' "$MODE" "$dest"
}

main() {
    AGENT=""
    SCOPE=user
    PROJECT_DIR=$(pwd)
    SKILLS=""
    MODE=link
    FORCE=0
    DRY_RUN=0
    AGENTS_MD=0
    CLONE_DIR=""
    while [ $# -gt 0 ]; do
        case "$1" in
            --agent) [ $# -ge 2 ] || die "--agent needs a value"; AGENT=$2; shift 2 ;;
            --scope) [ $# -ge 2 ] || die "--scope needs a value"; SCOPE=$2; shift 2 ;;
            --project-dir) [ $# -ge 2 ] || die "--project-dir needs a value"; PROJECT_DIR=$2; shift 2 ;;
            --skill) [ $# -ge 2 ] || die "--skill needs a value"; SKILLS="$SKILLS $2"; shift 2 ;;
            --copy) MODE=copy; shift ;;
            --force) FORCE=1; shift ;;
            --dry-run) DRY_RUN=1; shift ;;
            --agents-md) AGENTS_MD=1; shift ;;
            --clone) [ $# -ge 2 ] || die "--clone needs a folder"; CLONE_DIR=$2; shift 2 ;;
            --autotest) autotest; exit $? ;;
            -h|--help) usage; exit 0 ;;
            *) die "unknown option: $1 (see --help)" ;;
        esac
    done

    [ -n "$AGENT" ] || die "--agent is required: claude, opencode, codex, gemini, cursor, copilot or generic"
    case "$SCOPE" in user|project) ;; *) die "--scope must be user or project" ;; esac
    TARGET=$(target_dir "$AGENT" "$SCOPE" "$PROJECT_DIR") || die "unknown agent: $AGENT"

    # The source: this repository, or a fresh clone.
    if [ -n "$CLONE_DIR" ]; then
        if [ -d "$CLONE_DIR/skills" ]; then
            printf 'using the existing clone: %s\n' "$CLONE_DIR"
        else
            command -v git >/dev/null 2>&1 || die "git is needed for --clone"
            run git clone --depth 1 "$REPO_URL" "$CLONE_DIR"
        fi
        ROOT=$CLONE_DIR
    else
        ROOT=$(cd "$(dirname "$0")/.." && pwd)
    fi
    ROOT=$(cd "$ROOT" 2>/dev/null && pwd || printf '%s' "$ROOT")

    if [ -z "$SKILLS" ]; then
        if [ -d "$ROOT/skills" ]; then
            for d in "$ROOT"/skills/*/; do
                [ -f "$d/SKILL.md" ] && SKILLS="$SKILLS $(basename "$d")"
            done
        fi
        # A dry run with --clone has no clone yet: name the known skills.
        [ -n "$SKILLS" ] || SKILLS="build-anki-deck flow-tailored-course"
    fi

    if [ "$MODE" = link ] && [ -n "$CLONE_DIR" ]; then
        printf 'note: the links point into %s; keep that folder.\n' "$ROOT"
    fi
    printf 'agent: %s, scope: %s, mode: %s\ntarget: %s\n' "$AGENT" "$SCOPE" "$MODE" "$TARGET"
    run mkdir -p "$TARGET"
    for s in $SKILLS; do
        if [ "$DRY_RUN" != 1 ] && [ ! -f "$ROOT/skills/$s/SKILL.md" ]; then
            die "no such skill: $s"
        fi
        install_one "$ROOT/skills/$s" "$TARGET/$s"
    done

    if [ "$AGENTS_MD" = 1 ]; then
        if [ "$SCOPE" = project ]; then
            write_agents_md "$PROJECT_DIR" "$TARGET"
        else
            printf 'note: --agents-md applies to --scope project only; skipped.\n'
        fi
    fi

    case "$AGENT" in
        claude) printf 'tip: in Claude Code the plugin is simpler: /plugin marketplace add amberkite/tailored-course\n' ;;
    esac
    printf 'next: install the Python dependencies of each skill (Python 3.10+):\n'
    for s in $SKILLS; do
        printf '  python3 -m pip install -r "%s/skills/%s/requirements.txt"\n' "$ROOT" "$s"
    done
    case " $SKILLS " in
        *" flow-tailored-course "*) printf '  python3 -m playwright install chromium\n' ;;
    esac
    printf 'then restart the agent so it discovers the skills.\n'
}

# Self-test: every agent and scope in --dry-run, then a real link, copy and AGENTS.md
# in a temporary HOME and project. Touches nothing outside the temporary folder.
autotest() {
    tmp=$(mktemp -d "${TMPDIR:-/tmp}/install-autotest.XXXXXX")
    fail=0
    script=$0
    root=$(cd "$(dirname "$0")/.." && pwd)
    check() {
        # $1 label, $2 expected substring, $3 output
        case "$3" in
            *"$2"*) ;;
            *) printf 'FAIL %s: expected "%s"\n' "$1" "$2"; fail=1 ;;
        esac
    }
    for spec in \
        "claude user .claude/skills" "claude project .claude/skills" \
        "opencode user .config/opencode/skills" "opencode project .opencode/skills" \
        "codex user .agents/skills" "codex project .agents/skills" \
        "gemini user .gemini/skills" "gemini project .gemini/skills" \
        "cursor user .cursor/skills" "cursor project .cursor/skills" \
        "copilot user .copilot/skills" "copilot project .github/skills" \
        "generic user .agents/skills" "generic project .agents/skills"
    do
        set -- $spec
        if [ "$2" = user ]; then base="$tmp/home"; else base="$tmp/proj"; fi
        out=$(HOME="$tmp/home" sh "$script" --agent "$1" --scope "$2" --project-dir "$tmp/proj" --dry-run 2>&1) \
            || { printf 'FAIL %s %s: exit code\n' "$1" "$2"; fail=1; }
        check "$1 $2 target" "target: $base/$3" "$out"
        check "$1 $2 link" "would run: ln -s $root/skills/flow-tailored-course $base/$3/flow-tailored-course" "$out"
    done
    if [ -e "$tmp/home" ] || [ -e "$tmp/proj" ]; then
        printf 'FAIL dry-run wrote files\n'; fail=1
    fi
    # Real installs, inside the temporary folder only.
    mkdir -p "$tmp/proj"
    HOME="$tmp/home" sh "$script" --agent generic --scope user >/dev/null
    [ -L "$tmp/home/.agents/skills/build-anki-deck" ] && [ -f "$tmp/home/.agents/skills/build-anki-deck/SKILL.md" ] \
        || { printf 'FAIL link install\n'; fail=1; }
    HOME="$tmp/home" sh "$script" --agent codex --scope project --project-dir "$tmp/proj" --copy --agents-md >/dev/null
    [ -d "$tmp/proj/.agents/skills/flow-tailored-course" ] && [ ! -L "$tmp/proj/.agents/skills/flow-tailored-course" ] \
        || { printf 'FAIL copy install\n'; fail=1; }
    grep -q "tailored-course skills: begin" "$tmp/proj/AGENTS.md" 2>/dev/null \
        || { printf 'FAIL AGENTS.md block\n'; fail=1; }
    HOME="$tmp/home" sh "$script" --agent codex --scope project --project-dir "$tmp/proj" --copy --agents-md >/dev/null
    n=$(grep -c "tailored-course skills: begin" "$tmp/proj/AGENTS.md")
    [ "$n" = 1 ] || { printf 'FAIL AGENTS.md written %s times\n' "$n"; fail=1; }
    out=$(HOME="$tmp/home" sh "$script" --agent generic --scope user 2>&1)
    check "existing skipped" "skipped (exists" "$out"
    HOME="$tmp/home" sh "$script" --agent generic --scope user --copy --force >/dev/null
    [ -d "$tmp/home/.agents/skills/build-anki-deck" ] && [ ! -L "$tmp/home/.agents/skills/build-anki-deck" ] \
        || { printf 'FAIL --force replace\n'; fail=1; }
    if HOME="$tmp/home" sh "$script" --agent nosuch >/dev/null 2>&1; then
        printf 'FAIL unknown agent accepted\n'; fail=1
    fi
    rm -rf "$tmp"
    if [ "$fail" = 0 ]; then
        printf 'autotest: OK (14 dry runs, link, copy, AGENTS.md, skip, force, bad agent)\n'
        return 0
    fi
    return 1
}

main "$@"
