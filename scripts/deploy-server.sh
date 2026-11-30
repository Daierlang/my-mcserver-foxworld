#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
DEPLOY_ROOT="${JIUHU_INSTALL_ROOT:-$(dirname "$REPO_ROOT")}"
RELEASES_DIR="${JIUHU_RELEASES_DIR:-$DEPLOY_ROOT/releases}"
DATA_DIR="${MC_DATA_DIR:-/srv/jiuhu/data}"
BACKUP_DIR="${MC_BACKUP_DIR:-/srv/jiuhu/backups/deploy}"
DEPLOY_REF="${1:-${DEPLOY_REF:-main}}"
PROJECT_NAME="${COMPOSE_PROJECT_NAME:-jiuhu}"
CURRENT_RELEASE_FILE="$DEPLOY_ROOT/current-release"
STARTUP_TIMEOUT="${MC_STARTUP_TIMEOUT:-1200}"

fail() {
    printf 'ERROR: %s\n' "$*" >&2
    exit 1
}

compose_for() {
    local release_dir="$1"
    shift
    docker compose --project-name "$PROJECT_NAME" --file "$release_dir/compose.yaml" "$@"
}

if [[ "$EUID" -eq 0 ]]; then
    fail "Run as the deployment user, not root. Set host directory ownership for that user."
fi

for command_name in docker git python3 tar; do
    command -v "$command_name" >/dev/null 2>&1 || fail "Required command not found: $command_name"
done
docker compose version >/dev/null 2>&1 || fail "Docker Compose v2 is required."

git -C "$REPO_ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1 || fail "Run this from a Git checkout."
[[ "$DATA_DIR" = /* && "$DATA_DIR" != "/" ]] || fail "MC_DATA_DIR must be an absolute, non-root path."
[[ "$STARTUP_TIMEOUT" =~ ^[0-9]+$ ]] || fail "MC_STARTUP_TIMEOUT must be an integer of at least 10 seconds."
STARTUP_TIMEOUT=$((10#$STARTUP_TIMEOUT))
(( STARTUP_TIMEOUT >= 10 )) || fail "MC_STARTUP_TIMEOUT must be an integer of at least 10 seconds."
case "$DATA_DIR/" in
    "$REPO_ROOT/"*|"$RELEASES_DIR/"*)
        fail "MC_DATA_DIR must be outside the repository and release directories."
        ;;
esac
case "$RELEASES_DIR/" in
    "$DATA_DIR/"*|"$BACKUP_DIR/"*)
        fail "Release and backup directories must be outside the data directory and each other."
        ;;
esac
case "$BACKUP_DIR/" in
    "$DATA_DIR/"*)
        fail "MC_BACKUP_DIR must be outside MC_DATA_DIR."
        ;;
esac
case "$DATA_DIR/" in
    "$BACKUP_DIR/"*)
        fail "MC_DATA_DIR must not be inside MC_BACKUP_DIR."
        ;;
esac
[[ -d "$DATA_DIR" ]] || fail "Persistent data directory does not exist: $DATA_DIR. Create it after migrating data, or intentionally create an empty world directory."
[[ -w "$DATA_DIR" ]] || fail "Persistent data directory is not writable by the deployment user: $DATA_DIR"

mkdir -p "$RELEASES_DIR" "$BACKUP_DIR"
git -C "$REPO_ROOT" fetch --no-tags origin "$DEPLOY_REF"
TARGET_COMMIT="$(git -C "$REPO_ROOT" rev-parse --verify 'FETCH_HEAD^{commit}')"
RELEASE_DIR="$RELEASES_DIR/$TARGET_COMMIT"
STAGING_DIR=""

cleanup_staging() {
    if [[ -n "$STAGING_DIR" && -d "$STAGING_DIR" ]]; then
        rm -rf -- "$STAGING_DIR"
    fi
}
trap cleanup_staging EXIT

if [[ ! -d "$RELEASE_DIR" ]]; then
    STAGING_DIR="$(mktemp -d "$RELEASES_DIR/.staging-${TARGET_COMMIT:0:12}.XXXXXX")"
    git -C "$REPO_ROOT" archive "$TARGET_COMMIT" | tar -xf - -C "$STAGING_DIR"
    printf '%s\n' "$TARGET_COMMIT" > "$STAGING_DIR/.deploy-commit"

    python3 "$STAGING_DIR/scripts/restore_server_mods.py" \
        --manifest "$STAGING_DIR/mods-manifest.txt" \
        --mods-dir "$STAGING_DIR/mods" \
        --manual-dir "$STAGING_DIR/manual-mods/server"
    python3 "$STAGING_DIR/scripts/ci_validate.py" --check-local-mods
    MC_DATA_DIR="$DATA_DIR" MC_UID="$(id -u)" MC_GID="$(id -g)" \
        docker compose --project-name "$PROJECT_NAME" --file "$STAGING_DIR/compose.yaml" config --quiet

    mv -- "$STAGING_DIR" "$RELEASE_DIR"
    STAGING_DIR=""
else
    [[ -f "$RELEASE_DIR/.deploy-commit" ]] || fail "Release directory exists without a commit marker: $RELEASE_DIR"
    [[ "$(cat "$RELEASE_DIR/.deploy-commit")" == "$TARGET_COMMIT" ]] || fail "Release commit marker mismatch."
    python3 "$RELEASE_DIR/scripts/restore_server_mods.py" \
        --manifest "$RELEASE_DIR/mods-manifest.txt" \
        --mods-dir "$RELEASE_DIR/mods" \
        --manual-dir "$RELEASE_DIR/manual-mods/server"
    python3 "$RELEASE_DIR/scripts/ci_validate.py" --check-local-mods
    MC_DATA_DIR="$DATA_DIR" MC_UID="$(id -u)" MC_GID="$(id -g)" \
        docker compose --project-name "$PROJECT_NAME" --file "$RELEASE_DIR/compose.yaml" config --quiet
fi

export MC_DATA_DIR="$DATA_DIR"
export MC_UID="$(id -u)"
export MC_GID="$(id -g)"

compose_for "$RELEASE_DIR" pull

PREVIOUS_COMMIT=""
PREVIOUS_RELEASE=""
if [[ -f "$CURRENT_RELEASE_FILE" ]]; then
    PREVIOUS_COMMIT="$(cat "$CURRENT_RELEASE_FILE")"
    [[ "$PREVIOUS_COMMIT" =~ ^[0-9a-f]{40}$ ]] || fail "Invalid commit in $CURRENT_RELEASE_FILE."
    PREVIOUS_RELEASE="$RELEASES_DIR/$PREVIOUS_COMMIT"
    [[ -f "$PREVIOUS_RELEASE/compose.yaml" ]] || fail "Previous release is missing: $PREVIOUS_RELEASE"
    [[ -d "$DATA_DIR" ]] || fail "Persistent data directory is missing: $DATA_DIR"
    compose_for "$PREVIOUS_RELEASE" stop server
else
    if command -v ss >/dev/null 2>&1 && ss -ltnH 2>/dev/null | awk '$4 ~ /:25565$/ { found=1 } END { exit !found }'; then
        fail "Port 25565 is already in use. Stop the existing server and migrate its data before first Docker deployment."
    fi
    existing_container="$(docker ps -a --filter "label=com.docker.compose.project=$PROJECT_NAME" --format '{{.ID}}')"
    [[ -z "$existing_container" ]] || fail "A Compose project named '$PROJECT_NAME' exists without a release record; inspect it before deploying."
fi

TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"
BACKUP_FILE="$BACKUP_DIR/data-before-${TIMESTAMP}-${TARGET_COMMIT:0:12}.tar.gz"
HAD_DATA=false
if [[ -d "$DATA_DIR" ]]; then
    HAD_DATA=true
    if ! tar -czf "$BACKUP_FILE" -C "$(dirname "$DATA_DIR")" "$(basename "$DATA_DIR")"; then
        if [[ -n "$PREVIOUS_RELEASE" ]]; then
            compose_for "$PREVIOUS_RELEASE" up -d
        fi
        fail "Data backup failed; the previous deployment was restarted."
    fi
fi

rollback() {
    local failed_data="${DATA_DIR}.failed-${TIMESTAMP}"
    compose_for "$RELEASE_DIR" stop server >/dev/null 2>&1 || true

    if [[ "$HAD_DATA" == true ]]; then
        if [[ -e "$DATA_DIR" ]]; then
            mv -- "$DATA_DIR" "$failed_data"
        fi
        if ! tar -xzf "$BACKUP_FILE" -C "$(dirname "$DATA_DIR")"; then
            printf 'ERROR: Could not restore data backup. Backup retained at %s\n' "$BACKUP_FILE" >&2
            return 1
        fi
    elif [[ -e "$DATA_DIR" ]]; then
        mv -- "$DATA_DIR" "$failed_data"
    fi

    if [[ -n "$PREVIOUS_RELEASE" ]]; then
        compose_for "$PREVIOUS_RELEASE" up -d || return 1
    fi
    return 0
}

if ! compose_for "$RELEASE_DIR" up -d; then
    rollback || true
    fail "New release failed to start; rollback was attempted."
fi

ready=false
for ((attempt = 0; attempt < STARTUP_TIMEOUT / 10; attempt++)); do
    container_id="$(compose_for "$RELEASE_DIR" ps -q server)"
    if [[ -n "$container_id" ]]; then
        running="$(docker inspect --format '{{.State.Running}}' "$container_id" 2>/dev/null || true)"
        logs="$(compose_for "$RELEASE_DIR" logs --no-color --tail=250 server 2>&1 || true)"
        if grep -Fq 'Done (' <<< "$logs"; then
            ready=true
            break
        fi
        if [[ "$running" != true ]]; then
            break
        fi
    fi
    sleep 10
done

if [[ "$ready" != true ]]; then
    compose_for "$RELEASE_DIR" logs --no-color --tail=500 server >&2 || true
    rollback || true
    fail "Server did not reach the ready state; rollback was attempted."
fi

printf '%s\n' "$TARGET_COMMIT" > "$CURRENT_RELEASE_FILE.tmp"
mv -- "$CURRENT_RELEASE_FILE.tmp" "$CURRENT_RELEASE_FILE"
printf 'Deployment succeeded: %s\n' "$TARGET_COMMIT"
if [[ -n "$BACKUP_FILE" && -f "$BACKUP_FILE" ]]; then
    printf 'Data backup retained at: %s\n' "$BACKUP_FILE"
fi
