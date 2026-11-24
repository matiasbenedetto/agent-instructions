#!/usr/bin/env bash
# site-backup.sh - Back up the WordPress sites on the mebenedetto server.
#
# Usage:
#   site-backup.sh full <site|all>        Database + the whole site folder.
#   site-backup.sh pre-update <site|all>  Database + wp-content/plugins and themes.
#   site-backup.sh list                   Show the backups and the free disk space.
#
# Sites: mebenedetto, contactsheetdemo.
#
# Each backup is two files with the same timestamp:
#   /var/backups/sites/<site>/<mode>/<site>_<mode>_<timestamp>.sql.gz
#   /var/backups/sites/<site>/<mode>/<site>_<mode>_<timestamp>.tar.gz
#
# The script writes to a .partial file and renames it only after a check.
# It keeps the newest KEEP backups of each site and mode, and deletes older ones.
# If the free disk space is too small, it stops before it writes anything.
#
# Optional off-server copy: set REMOTE in /root/.config/site-backup.conf
# (for example REMOTE="gdrive:server-backups"). rclone then copies each new
# backup to "$REMOTE/<site>/<mode>/". If REMOTE is empty, the script skips it.
#
# Environment overrides (for tests): BACKUP_ROOT, KEEP_OVERRIDE, MIN_FREE_GB.

set -Eeuo pipefail
umask 077

BACKUP_ROOT="${BACKUP_ROOT:-/var/backups/sites}"
LOG_FILE="${LOG_FILE:-/var/log/site-backup.log}"
LOCK_FILE="/run/lock/site-backup.lock"
MIN_FREE_GB="${MIN_FREE_GB:-5}"   # Free space that must stay after the backup.
REMOTE=""
CONF_FILE="/root/.config/site-backup.conf"
[[ -r "$CONF_FILE" ]] && source "$CONF_FILE"

# name | WordPress path | full KEEP | pre-update KEEP
SITES=(
  "mebenedetto|/var/www/html/mebenedetto.com/blog|4|7"
  "contactsheetdemo|/var/www/html/contactsheetdemo.mebenedetto.com|3|7"
)

# Folders that the full backup does not save (relative to the WordPress path).
EXCLUDES=(
  "wp-content/updraft"
  "wp-content/cache"
  "wp-content/upgrade"
  "wp-content/upgrade-temp-backup"
)

# log writes to the log file, and to the terminal only when a person runs the script.
# die also writes to stderr, so cron sends an email to root when a backup fails.
# die deletes the .partial files only when this run holds the lock. If another
# run holds the lock, the .partial files are from that run.
HAVE_LOCK=0
log() {
  local line; line=$(printf '%s [%s] %s' "$(date '+%F %T')" "${SITE_NAME:-main}" "$*")
  echo "$line" >> "$LOG_FILE"
  [[ -t 2 ]] && echo "$line" >&2
  return 0
}
die() {
  log "ERROR: $*"
  [[ -t 2 ]] || echo "site-backup.sh: ERROR: $*" >&2
  (( HAVE_LOCK )) && rm -f -- "$BACKUP_ROOT"/*/*/*.partial
  exit 1
}

usage() { sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }

site_field() { # $1 = site name, $2 = field number
  local row
  for row in "${SITES[@]}"; do
    [[ "${row%%|*}" == "$1" ]] && { cut -d'|' -f"$2" <<<"$row"; return 0; }
  done
  return 1
}

wp_cli() { # Run WP-CLI as www-data, from a folder that www-data can read.
  (cd /tmp && sudo -u www-data wp --path="$WP_PATH" "$@")
}

free_kb() { df --output=avail -k "$BACKUP_ROOT" | tail -1 | tr -d ' '; }

check_space() { # $1 = estimate of the backup size in KB
  local need=$(( $1 + MIN_FREE_GB * 1024 * 1024 ))
  local have; have=$(free_kb)
  (( have > need )) || die "Not enough disk space: $((have/1024)) MB free, $((need/1024)) MB needed (backup estimate + ${MIN_FREE_GB} GB)."
}

prune() { # Keep the newest $2 backups in folder $1.
  local dir=$1 keep=$2 stamp
  # Each backup has a .sql.gz and a .tar.gz file; count the .tar.gz files.
  mapfile -t old < <(ls -1t "$dir"/*.tar.gz 2>/dev/null | tail -n +$((keep + 1)))
  for f in "${old[@]}"; do
    stamp=${f%.tar.gz}
    rm -f -- "$stamp.tar.gz" "$stamp.sql.gz"
    log "Deleted old backup $(basename "$stamp")"
  done
  rm -f -- "$dir"/*.partial
}

backup_site() { # $1 = mode, $2 = site name
  local mode=$1
  SITE_NAME=$2
  WP_PATH=$(site_field "$SITE_NAME" 2) || die "Unknown site: $SITE_NAME"
  local keep
  if [[ $mode == full ]]; then keep=$(site_field "$SITE_NAME" 3); else keep=$(site_field "$SITE_NAME" 4); fi
  keep=${KEEP_OVERRIDE:-$keep}

  [[ -f "$WP_PATH/wp-config.php" ]] || die "No wp-config.php in $WP_PATH"
  local db; db=$(wp_cli config get DB_NAME) || die "Cannot read DB_NAME from wp-config.php"

  local dir="$BACKUP_ROOT/$SITE_NAME/$mode"
  local stamp; stamp="$dir/${SITE_NAME}_${mode}_$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$dir"

  # Folders to archive, relative to the parent of the WordPress path.
  local base; base=$(dirname "$WP_PATH")
  local name; name=$(basename "$WP_PATH")
  local paths=() estimate_kb
  if [[ $mode == full ]]; then
    paths=("$name")
  else
    paths=("$name/wp-content/plugins" "$name/wp-content/themes")
    [[ -d "$WP_PATH/wp-content/mu-plugins" ]] && paths+=("$name/wp-content/mu-plugins")
  fi
  local exclude_args=() e
  for e in "${EXCLUDES[@]}"; do exclude_args+=(--exclude="$name/$e"); done

  estimate_kb=$(cd "$base" && du -sk "${exclude_args[@]}" "${paths[@]}" | awk '{s+=$1} END {print s}')
  check_space "$estimate_kb"
  log "Start $mode backup of $SITE_NAME (database $db, about $((estimate_kb/1024)) MB of files)"

  # 1. Database. --single-transaction gives a consistent dump with no table locks.
  mysqldump --single-transaction --quick --routines --triggers --default-character-set=utf8mb4 "$db" \
    | gzip -6 > "$stamp.sql.gz.partial"
  gzip -dc "$stamp.sql.gz.partial" | tail -1 | grep -q 'Dump completed' \
    || die "The database dump is not complete: $stamp.sql.gz.partial"

  # 2. Files. nice and ionice keep the sites fast during the backup.
  # tar exits with code 1 when a file changes while tar reads it. The sites are
  # live, so this can occur. The archive check below decides if the archive is good.
  local rc=0
  nice -n 19 ionice -c3 tar -C "$base" --warning=no-file-changed "${exclude_args[@]}" \
    -czf "$stamp.tar.gz.partial" "${paths[@]}" || rc=$?
  case $rc in
    0) ;;
    1) log "WARNING: some files changed while tar read them (tar exit code 1)." ;;
    *) die "tar failed with exit code $rc: $stamp.tar.gz.partial" ;;
  esac
  # Read the whole archive one time: this checks it, and counts the wp-content files.
  local members
  members=$(tar -tzf "$stamp.tar.gz.partial" | grep -c "^$name/wp-content/") \
    || die "The archive is not readable or has no wp-content files: $stamp.tar.gz.partial"

  mv "$stamp.sql.gz.partial" "$stamp.sql.gz"
  mv "$stamp.tar.gz.partial" "$stamp.tar.gz"
  log "Done: $(basename "$stamp") ($(du -h "$stamp.sql.gz" | cut -f1) database, $(du -h "$stamp.tar.gz" | cut -f1) files, $members wp-content entries)"

  prune "$dir" "$keep"

  if [[ -n "$REMOTE" ]]; then
    if command -v rclone > /dev/null; then
      rclone copy "$stamp.sql.gz" "$REMOTE/$SITE_NAME/$mode/" \
        && rclone copy "$stamp.tar.gz" "$REMOTE/$SITE_NAME/$mode/" \
        && log "Copied to $REMOTE/$SITE_NAME/$mode/" \
        || log "WARNING: the copy to $REMOTE failed. The local backup is good."
    else
      log "WARNING: REMOTE is set, but rclone is not installed. Skipped the off-server copy."
    fi
  fi
  SITE_NAME=""
}

list_backups() {
  local row n
  for row in "${SITES[@]}"; do
    n=${row%%|*}
    for mode in full pre-update; do
      [[ -d "$BACKUP_ROOT/$n/$mode" ]] || continue
      echo "== $n / $mode"
      ls -lh "$BACKUP_ROOT/$n/$mode" | tail -n +2 | awk '{print "  " $5 "\t" $9}'
    done
  done
  echo "== Disk"
  df -h "$BACKUP_ROOT" | tail -1
}

main() {
  [[ $EUID -eq 0 ]] || { echo "Run this script as root." >&2; exit 1; }
  [[ $# -ge 1 ]] || usage
  mkdir -p "$BACKUP_ROOT"
  chmod 700 "$BACKUP_ROOT"

  case $1 in
    list) list_backups; exit 0 ;;
    full|pre-update) ;;
    *) usage ;;
  esac
  [[ $# -eq 2 ]] || usage

  exec 9> "$LOCK_FILE"
  flock -n 9 || die "Another backup runs now (lock $LOCK_FILE)."
  HAVE_LOCK=1
  trap 'die "A command failed at line $LINENO."' ERR

  local mode=$1 target=$2 row
  if [[ $target == all ]]; then
    for row in "${SITES[@]}"; do backup_site "$mode" "${row%%|*}"; done
  else
    backup_site "$mode" "$target"
  fi
}

main "$@"
