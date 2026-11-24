# The mebenedetto server

This file is for agents and people who work on this server. Read it before
you change anything.

The master copy of this file and of the files in `bin/` and `cron.d/` is in
the `agent-instructions` repo, in `servers/mebenedetto-digitalocean/`. The
copy on the server is `/root/AGENTS.md`. When you change a file, change it in
the repo first. Then copy it to the server (see "Change the files" below).

## The server

- A DigitalOcean droplet. The hostname is `wp1`. SSH: `ssh mebenedetto`
  (user `root`).
- 1 vCPU, 1.9 GB RAM, no swap, 58 GB disk.
- Ubuntu 22.04 LTS. Standard support ends in April 2027.
- Apache 2.4, PHP 8.3 from `https://packages.sury.org/php/`, MySQL 8.0,
  WP-CLI as a phar at `/usr/bin/wp`. The package `debsuryorg-repository-php`
  makes the apt source `/etc/apt/sources.list.d/php.sources`. The old
  `ondrej/php` PPA is frozen. Do not add it again.
  After a move to a new Ubuntu release, run
  `dpkg-reconfigure debsuryorg-repository-php` to change the `Suites` line
  of `php.sources`.
- Security: `ufw` (ports 22, 80, 443, 1022), `fail2ban`, `unattended-upgrades`.
- TLS: Let's Encrypt. The `certbot` timer renews the certificates.
- The server clock is UTC.

## The sites

| Site | WordPress path | Database |
|---|---|---|
| https://mebenedetto.com/blog | `/var/www/html/mebenedetto.com/blog` | `mebenedetto` |
| https://contactsheetdemo.mebenedetto.com | `/var/www/html/contactsheetdemo.mebenedetto.com` | `contactsheetdemo` |

- `https://mebenedetto.com/` loads the blog through
  `/var/www/html/mebenedetto.com/index.php`.
- The `contact-sheet` theme is my own theme. It has no update source.
- `/var/www/html/luna-rosa.com.ar` is an old WordPress copy with no Apache
  site. Do not change it.
- The databases `a11y`, `lunarosa`, `wordpress`, and `wp_foto` are old. No
  site uses them. Do not delete them.

## Rules

- Run WP-CLI as `www-data`, from `/tmp`:
  `cd /tmp && sudo -u www-data wp --path=<path> ...`.
  Do not use `--allow-root`, because it makes files that `root` owns.
- Make a backup before you change a site (see below).
- Do not install a backup plugin. The backups use the script below.
- Do not put scripts or backups in `/var/www`. Apache serves that folder.

## Backups

The script `/root/bin/site-backup.sh` makes the backups. It needs no
plugin and no external service.

### What the script saves

| Mode | Saves | Keeps | When it runs |
|---|---|---|---|
| `full` | The database and the whole WordPress folder, with uploads and `wp-config.php` | 4 for `mebenedetto`, 3 for `contactsheetdemo` | `cron`: `mebenedetto` every Sunday at 06:00 UTC, `contactsheetdemo` on day 1 of each month at 06:30 UTC |
| `pre-update` | The database, `wp-content/plugins`, `wp-content/themes`, `wp-content/mu-plugins` | 7 for each site | The daily update task, before it applies updates |

The full backup does not save these folders: `wp-content/updraft`,
`wp-content/cache`, `wp-content/upgrade`, `wp-content/upgrade-temp-backup`.

### Where the backups are

```
/var/backups/sites/<site>/<mode>/<site>_<mode>_<YYYYMMDD-HHMMSS>.sql.gz
/var/backups/sites/<site>/<mode>/<site>_<mode>_<YYYYMMDD-HHMMSS>.tar.gz
```

Only `root` can read the folder (mode `700`, files `600`). The log is
`/var/log/site-backup.log`.

Disk use at 2026-11-24: a full backup of `mebenedetto` is 2.0 GB and a full
backup of `contactsheetdemo` is 294 MB. A `pre-update` backup is about
50 MB for both sites. With all backups kept, the total is about 10 GB.

The backups are on the same disk as the sites. If the droplet is lost, the
backups are lost too. See "Off-server copy" below.

### Commands

```bash
/root/bin/site-backup.sh full mebenedetto        # one site
/root/bin/site-backup.sh full all                # all sites
/root/bin/site-backup.sh pre-update all          # small backup before updates
/root/bin/site-backup.sh list                    # backups and free disk space
tail -20 /var/log/site-backup.log                # the last results
```

### How the script keeps the backups safe

1. It stops if another backup runs (lock file `/run/lock/site-backup.lock`).
2. It stops if less than the backup size plus 5 GB of disk space is free.
3. It reads the database name from `wp-config.php` with WP-CLI.
4. It dumps the database with `mysqldump --single-transaction`. This gives a
   consistent dump and does not lock the tables. It checks the
   `Dump completed` line at the end of the dump.
5. It makes the archive with `nice` and `ionice`, so the sites stay fast.
6. It reads the whole archive again to check it.
7. It writes `.partial` files and renames them only after the checks. On an
   error, it deletes the `.partial` files.
8. After a good backup, it deletes the oldest backups of that site and mode.
9. On an error, it writes `ERROR` in the log and to stderr. `cron` then
   sends an email to `root` on the server.

### Restore a site

Caution: a restore replaces the current site. Make a `full` backup of the
current state first, so that you can go back.

1. Choose the backup: `/root/bin/site-backup.sh list`.
2. Restore the database. This example uses `mebenedetto`:

   ```bash
   gzip -dc /var/backups/sites/mebenedetto/full/<file>.sql.gz | mysql mebenedetto
   ```

3. Restore the files. The archive contains the folder name of the site
   (`blog/...` or `contactsheetdemo.mebenedetto.com/...`), so extract it in
   the parent folder:

   ```bash
   tar -xzf /var/backups/sites/mebenedetto/full/<file>.tar.gz -C /var/www/html/mebenedetto.com
   ```

4. Check the site: `curl -sL -o /dev/null -w '%{http_code}' https://mebenedetto.com/blog/`.

### Restore one plugin or theme

`tar -xzf` does not delete files. If you extract over the current folder,
the files that a new version added stay there. Move the current folder out
of `/var/www` first. This example restores a plugin of `mebenedetto`:

```bash
mkdir -p /root/restore-old
mv /var/www/html/mebenedetto.com/blog/wp-content/plugins/<slug> /root/restore-old/<slug>-$(date +%Y%m%d-%H%M%S)
tar -xzf <file>.tar.gz -C /var/www/html/mebenedetto.com blog/wp-content/plugins/<slug>
```

Use a `pre-update` or a `full` archive. For a theme, use
`wp-content/themes/<slug>`. For `contactsheetdemo`, extract in
`/var/www/html` and start the path with `contactsheetdemo.mebenedetto.com/`.
Then check the site. Delete the folder in `/root/restore-old` when the site
works.

To test a database dump with no risk, load it into a temporary database:

```bash
mysql -e "CREATE DATABASE restore_test"
gzip -dc <file>.sql.gz | mysql restore_test
mysql -e "SELECT COUNT(*) FROM restore_test.wp_posts"
mysql -e "DROP DATABASE restore_test"
```

### Off-server copy (not set up yet)

The script can copy each new backup with `rclone`. To set it up:

1. Install `rclone` on the server.
2. On a computer with a browser, run `rclone authorize "drive"`. Sign in with
   a Google account only for backups. Use the `drive.file` scope.
3. On the server, run `rclone config` and make a remote with the name
   `gdrive`. Paste the token from step 2.
4. Write this line in `/root/.config/site-backup.conf`:

   ```bash
   REMOTE="gdrive:server-backups"
   ```

5. Run `/root/bin/site-backup.sh pre-update all` and check the log.

The script does not delete old backups in the remote. Delete them by hand, or
add a step with `rclone delete --min-age`.

## Updates

A T3 Code scheduled task updates the server every day at 12:00 Buenos Aires
time (15:00 UTC). Its instructions are in the `agent-instructions` repo:
`scheduled-tasks/mebenedetto-server-updates.md`.

## Change the files

From the `agent-instructions` repo on the laptop:

```bash
cd ~/agent-instructions/servers/mebenedetto-digitalocean
scp AGENTS.md mebenedetto:/root/AGENTS.md
scp bin/site-backup.sh mebenedetto:/root/bin/site-backup.sh
scp cron.d/site-backups mebenedetto:/etc/cron.d/site-backups
ssh mebenedetto 'chmod 700 /root/bin/site-backup.sh; chmod 644 /etc/cron.d/site-backups'
```

## History

- 2026-11-24: UpdraftPlus removed from the blog, with its options, its
  WP-Cron event, its Google Drive token, and `wp-content/updraft` (494 MB).
  The old script `/var/www/html/mebenedetto.com/backup-mysql.sh` deleted.
  `site-backup.sh` added.
- 2026-11-24: The `ondrej/php` PPA is frozen, and `apt-get update` failed on
  it. PHP now comes from `packages.sury.org/php` (package
  `debsuryorg-repository-php`). The old PPA source file removed. A copy of
  the old apt sources is in `/root/apt-backup-20261124/`. PHP updated from
  8.3.36 to 8.3.37.
- 2026-11-24: The old `ondrej/php` key `ondrej_ubuntu_php.gpg` removed from
  `/etc/apt/trusted.gpg.d/` (copy in `/root/apt-backup-20261124/`).
  `blog/wp-config-backup.php` (from 2023) moved out of `/var/www` to
  `/root/old-files/blog_wp-config-backup.php`.
