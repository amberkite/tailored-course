#!/bin/sh
# install.sh - install the skills of this repository into an agent's skills folder.
#
# POSIX sh. No network, except `git clone` when --clone is given.
# Paths per agent: docs/agents.md (sources: docs/compatibility-sources.md).
#
# Usage:
#   sh scripts/install.sh --agent <name> [--scope user|project] [--project-dir DIR]
#                         [--skill NAME]... [--link|--copy] [--force] [--agents-md]
#                         [--clone DIR] [--dry-run]
#   sh scripts/install.sh --autotest
#   sh scripts/install.sh --help
#
# Agents: claude, opencode, codex, gemini, cursor, copilot, generic.
# Default: --scope user, every skill. User scope links each skill (--copy to copy);
# project scope copies (--link to link). --force moves an existing real folder to
# <skills folder's parent>/skills-backup/, never inside the folder the agent reads.

set -eu

REPO_URL="https://github.com/amberkite/tailored-course.git"

usage() {
    sed -n '2,18p' "$0" | sed 's/^# \{0,1\}//'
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
        for a in "$@"; do printf " '%s'" "$a"; done
        printf '\n'
    else
        "$@"
    fi
}

AGENTS_MD_BEGIN="<!-- tailored-course skills: begin -->"
AGENTS_MD_END="<!-- tailored-course skills: end -->"

# One-line description of a known skill, for the AGENTS.md pointer block.
skill_desc() {
    case "$1" in
        flow-tailored-course) printf 'a tailored course for one learner' ;;
        build-anki-deck)      printf 'an Anki deck and a review plan' ;;
        *)                    printf 'see its SKILL.md' ;;
    esac
}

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
        block=$(printf '%s\n- `%s/%s/SKILL.md`: %s' "$block" "$rel" "$s" "$(skill_desc "$s")")
    done
    block=$(printf '%s\n%s\n' "$block" "$AGENTS_MD_END")
    if [ "$DRY_RUN" = 1 ]; then
        printf 'would append to %s:\n%s\n' "$file" "$block"
    else
        # A blank line separates the block from existing text; a new or empty file starts clean.
        if [ -s "$file" ]; then printf '\n%s\n' "$block" >> "$file"; else printf '%s\n' "$block" > "$file"; fi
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
            # A real folder is never deleted: it is moved aside, outside the folder the
            # agent scans (a copy left there would load as a second, duplicate skill).
            bdir="$(dirname "$(dirname "$dest")")/skills-backup"
            run mkdir -p "$bdir"
            run mv "$dest" "$bdir/$(basename "$dest").$(date +%Y%m%d%H%M%S)"
            [ "$DRY_RUN" = 1 ] || printf 'moved the old folder to: %s\n' "$bdir"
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
    MODE=""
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
            --link) MODE=link; shift ;;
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
    if [ -z "$MODE" ]; then
        if [ "$SCOPE" = project ]; then MODE=copy; else MODE=link; fi
    fi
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

    # Validate the names first, dry run included (a clone may not exist yet).
    if [ -z "$CLONE_DIR" ]; then
        for s in $SKILLS; do
            [ -f "$ROOT/skills/$s/SKILL.md" ] || die "no such skill: $s"
        done
    fi

    if [ "$MODE" = link ] && [ -n "$CLONE_DIR" ]; then
        printf 'note: the links point into %s; keep that folder.\n' "$ROOT"
    fi
    printf 'agent: %s, scope: %s, mode: %s\ntarget: %s\n' "$AGENT" "$SCOPE" "$MODE" "$TARGET"
    run mkdir -p "$TARGET"
    for s in $SKILLS; do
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
        *" flow-tailored-course "*) printf '  python3 -m playwright install chromium   # optional: fallback PDF engine\n' ;;
    esac
    printf 'then restart the agent so it discovers the skills.\n'
}

# Self-test: every agent and scope in --dry-run, then real installs (link, copy, AGENTS.md,
# skip, force with backup, bad names) in a temporary HOME and project. Touches nothing
# outside the temporary folder, which is removed on exit.
autotest() {
    tmp=$(mktemp -d "${TMPDIR:-/tmp}/install-autotest.XXXXXX")
    trap 'rm -rf "$tmp"' EXIT
    fail=0
    script=$0
    root=$(cd "$(dirname "$0")/.." && pwd)
    h="$tmp/home"
    p="$tmp/proj"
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
        if [ "$2" = user ]; then
            base="$h"; want="'ln' '-s' '$root/skills/flow-tailored-course' '$base/$3/flow-tailored-course'"
        else
            base="$p"; want="'cp' '-R' '$root/skills/flow-tailored-course' '$base/$3/flow-tailored-course'"
        fi
        out=$(HOME="$h" sh "$script" --agent "$1" --scope "$2" --project-dir "$p" --dry-run 2>&1) \
            || { printf 'FAIL %s %s: exit code\n' "$1" "$2"; fail=1; }
        check "$1 $2 target" "target: $base/$3" "$out"
        check "$1 $2 default mode" "would run: $want" "$out"
    done
    if [ -e "$h" ] || [ -e "$p" ]; then
        printf 'FAIL dry-run wrote files\n'; fail=1
    fi
    # A bad skill name is refused, dry run included.
    if HOME="$h" sh "$script" --agent generic --skill nosuch --dry-run >/dev/null 2>&1; then
        printf 'FAIL unknown skill accepted in --dry-run\n'; fail=1
    fi
    # Real installs, inside the temporary folder only.
    mkdir -p "$p"
    HOME="$h" sh "$script" --agent generic --scope user >/dev/null || fail=1
    if [ -L "$h/.agents/skills/build-anki-deck" ] && [ -f "$h/.agents/skills/build-anki-deck/SKILL.md" ]; then :; else
        printf 'FAIL user scope should link\n'; fail=1
    fi
    HOME="$h" sh "$script" --agent codex --scope project --project-dir "$p" --agents-md >/dev/null || fail=1
    if [ -d "$p/.agents/skills/flow-tailored-course" ] && [ ! -L "$p/.agents/skills/flow-tailored-course" ]; then :; else
        printf 'FAIL project scope should copy by default\n'; fail=1
    fi
    HOME="$h" sh "$script" --agent claude --scope project --project-dir "$p" --link --skill build-anki-deck >/dev/null || fail=1
    [ -L "$p/.claude/skills/build-anki-deck" ] || { printf 'FAIL project --link\n'; fail=1; }
    grep -q "tailored-course skills: begin" "$p/AGENTS.md" 2>/dev/null \
        || { printf 'FAIL AGENTS.md block\n'; fail=1; }
    [ "$(head -n 1 "$p/AGENTS.md")" = "<!-- tailored-course skills: begin -->" ] \
        || { printf 'FAIL AGENTS.md starts with a blank line\n'; fail=1; }
    grep -q 'SKILL.md`: a tailored course for one learner' "$p/AGENTS.md" \
        || { printf 'FAIL AGENTS.md lacks the descriptions\n'; fail=1; }
    HOME="$h" sh "$script" --agent codex --scope project --project-dir "$p" --agents-md >/dev/null || fail=1
    n=$(grep -c "tailored-course skills: begin" "$p/AGENTS.md")
    [ "$n" = 1 ] || { printf 'FAIL AGENTS.md written %s times\n' "$n"; fail=1; }
    out=$(HOME="$h" sh "$script" --agent generic --scope user 2>&1) || fail=1
    check "existing skipped" "skipped (exists" "$out"
    HOME="$h" sh "$script" --agent generic --scope user --copy --force >/dev/null || fail=1
    if [ -d "$h/.agents/skills/build-anki-deck" ] && [ ! -L "$h/.agents/skills/build-anki-deck" ]; then :; else
        printf 'FAIL --force replace\n'; fail=1
    fi
    # --force on a real folder: the old one goes outside the skills folder.
    HOME="$h" sh "$script" --agent generic --scope user --copy --force >/dev/null || fail=1
    nb=$(ls "$h/.agents/skills-backup" 2>/dev/null | grep -c '^build-anki-deck\.' || true)
    [ "$nb" -ge 1 ] || { printf 'FAIL backup not in skills-backup/\n'; fail=1; }
    if ls "$h/.agents/skills" | grep -q '\.bak\|\.[0-9]\{14\}$'; then
        printf 'FAIL a backup was left inside the skills folder\n'; fail=1
    fi
    if HOME="$h" sh "$script" --agent nosuch >/dev/null 2>&1; then
        printf 'FAIL unknown agent accepted\n'; fail=1
    fi
    if [ "$fail" = 0 ]; then
        printf 'autotest: OK (14 dry runs, bad skill, link, copy, --link, AGENTS.md, skip, force and backup, bad agent)\n'
        return 0
    fi
    printf 'autotest: FAIL\n'
    return 1
}

main "$@"
