#!/usr/bin/env bash
# Calculate the next SemVer version from Conventional Commits.
set -euo pipefail

last_tag() {
    git describe --tags --abbrev=0 --match 'v[0-9]*' 2>/dev/null || echo v0.0.0
}

commits_since() {
    if [ "$1" = v0.0.0 ]; then
        git log --format='%s%n%b'
    else
        git log "$1..HEAD" --format='%s%n%b'
    fi
}

bump_type() {
    local log
    log=$(cat)
    if grep -qE '^[a-z]+(\(.+\))?!:|^BREAKING[ -]CHANGE:' <<< "$log"; then
        echo major
    elif grep -qE '^feat(\(.+\))?:' <<< "$log"; then
        echo minor
    elif grep -qE '^fix(\(.+\))?:' <<< "$log"; then
        echo patch
    else
        echo none
    fi
}

next_version() {
    local major minor patch
    IFS=. read -r major minor patch <<< "${1#v}"
    case "$2" in
        major) echo "v$((major + 1)).0.0" ;;
        minor) echo "v$major.$((minor + 1)).0" ;;
        patch) echo "v$major.$minor.$((patch + 1))" ;;
    esac
}

main() {
    local last type next
    last=$(last_tag)
    type=$(commits_since "$last" | bump_type)
    if [ "$type" = none ]; then
        echo "No feat or fix commit since $last. Skipping release."
        return 0
    fi

    next=$(next_version "$last" "$type")
    echo "Last: $last. Next: $next ($type)."
    if [ -n "${GITHUB_OUTPUT:-}" ]; then
        echo "next=$next" >> "$GITHUB_OUTPUT"
    fi
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    main "$@"
fi
