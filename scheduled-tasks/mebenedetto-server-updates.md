# Daily security updates on the mebenedetto server

Connect to my DigitalOcean server and update all the software to the latest
versions. The goal is security. Make a backup first, then update, then check
that the sites still work. At the end, write a short report.

This task runs every day. Most runs find few updates or none.

## The server

First, read `/root/AGENTS.md` on the server
(`ssh mebenedetto cat /root/AGENTS.md`). It describes the server, the sites,
the backups, and the restore steps. Obey its rules. If it does not agree with
this file, obey this file and tell me in the report.

- SSH: `ssh mebenedetto`. You log in as `root`. The host is a DigitalOcean
  droplet with the hostname `wp1`.
- OS: Ubuntu 22.04 LTS. Apache 2.4, PHP 8.3 from
  `https://packages.sury.org/php/` (apt source
  `/etc/apt/sources.list.d/php.sources`), MySQL 8.0, WP-CLI as a phar at
  `/usr/bin/wp`.
- Security services: `ufw`, `fail2ban`, `unattended-upgrades`.
- TLS: Let's Encrypt certificates. The `certbot` timer renews them.

The WordPress sites that Apache serves:

| Site | WordPress path | Database |
|---|---|---|
| https://mebenedetto.com/blog | `/var/www/html/mebenedetto.com/blog` | `mebenedetto` |
| https://contactsheetdemo.mebenedetto.com | `/var/www/html/contactsheetdemo.mebenedetto.com` | `contactsheetdemo` |

`https://mebenedetto.com/` loads the blog through
`/var/www/html/mebenedetto.com/index.php`.

The `contact-sheet` theme is my own theme. It has no update source. Do not
change it.

`/var/www/html/luna-rosa.com.ar` is an old WordPress copy with no Apache site.
Do not update it. Do not delete it. Name it in the report only if its state
changes.

At the start of the run, find the WordPress sites again with
`find /var/www -maxdepth 4 -name wp-config.php` and the `DocumentRoot` lines
in `/etc/apache2/sites-enabled/`. If you find a new site that Apache serves,
update it too, and tell me in the report.

## Rules

- Run WP-CLI as the `www-data` user, from `/tmp`:
  `cd /tmp && sudo -u www-data wp --path=<path> ...`.
  Do not use `--allow-root`, because it makes files that `root` owns.
- Use `DEBIAN_FRONTEND=noninteractive` for all `apt-get` commands. Keep the
  current config files (`-o Dpkg::Options::=--force-confold`).
- Do not run `do-release-upgrade`. Do not change the PHP or MySQL major
  version. Tell me in the report if a new major version or a new Ubuntu
  LTS release is available.
- Do not change the Apache, PHP, MySQL, `ufw`, or `fail2ban` configuration.
- Do not delete sites, databases, plugins, themes, or users.
- Do not activate or deactivate a plugin or a theme, except for the rollback
  in step 5.
- If a step fails and you do not know the cause, stop the updates. Do not
  guess. Report the failure with the command output.

## 1. Check the state before the updates

1. Check the free disk space with `df -h /`. If less than 3 GB is free, stop
   and report it.
2. Record the HTTP status of each site URL with
   `curl -sL -o /dev/null -w '%{http_code}' <url>`. All sites must return
   `200`. If a site does not return `200` before the updates, do not update
   that site. Report it.
3. Record the versions before the updates:
   - WordPress core, plugins, and themes of each site
     (`wp core version`, `wp plugin list`, `wp theme list`).
   - The list of upgradable packages: `apt list --upgradable` after
     `apt-get update`.

## 2. Make a backup

Caution: a WordPress update has no automatic rollback. Make the backup before
you update anything.

1. Find the pending updates. Use `apt list --upgradable` from step 1, and run
   `wp core check-update`, `wp plugin list --update=available`,
   `wp theme list --update=available`, and `wp cli check-update` for each site.
2. If there are no pending updates, do not make a backup. Go to step 7 and
   report "No updates".
3. If there are pending updates, run `/root/bin/site-backup.sh pre-update all`.
   The script saves the databases and the plugin and theme code in
   `/var/backups/sites/<site>/pre-update/`, and keeps the newest 7.
4. Check the exit code and the last lines of `/var/log/site-backup.log`.

If the backup fails, stop. Do not update anything. Report the log lines.

Do not make a `full` backup. `cron` makes the full backups (see
`/root/AGENTS.md`). Do not change `/root/bin/site-backup.sh` or
`/etc/cron.d/site-backups`.

## 3. Update the system packages

1. `apt-get update`
2. `apt-get -y -o Dpkg::Options::=--force-confold upgrade --with-new-pkgs`
3. `apt-get -y autoremove`
4. `snap refresh`
5. If the output shows held-back packages, list them in the report.
6. Check that the services are active: `apache2`, `mysql`, `fail2ban`, `ssh`.
   Run `apache2ctl configtest`.

## 4. Update WP-CLI and WordPress

1. Update WP-CLI: `wp cli update --yes` as `root` (it writes to `/usr/bin/wp`).
2. For each site:
   1. `wp core update`
   2. `wp core update-db`
   3. `wp plugin update --all`
   4. `wp theme update --all`
   5. `wp language core update`, `wp language plugin update --all`,
      `wp language theme update --all`
   6. `wp core verify-checksums` and `wp plugin verify-checksums --all`.
      A plugin that is not on WordPress.org can fail this check. Report a
      failure of WordPress core as a security problem.

## 5. Check the sites after the updates

1. Check the HTTP status of each site URL again. All sites must return `200`.
2. Look for PHP fatal errors since the start of the run in
   `/var/log/apache2/error.log` and in `wp-content/debug.log` if it exists.
3. If a site fails after a plugin or theme update:
   1. Find the cause in the error log.
   2. Install the previous version of that plugin or theme:
      `wp plugin install <slug> --version=<old version> --force`.
   3. Check the site again.
   4. If the site still fails, restore the code from the `pre-update` backup
      of step 2. Follow "Restore one plugin or theme" in `/root/AGENTS.md`.
      Do not make the `full` backup that "Restore a site" asks for. The
      `pre-update` backup of step 2 is the backup of the state before the
      updates. Restore the database only if `wp core update-db` changed it
      and the site still fails.
   5. Report what you did.

## 6. Reboot if necessary

1. If `/var/run/reboot-required` exists, read
   `/var/run/reboot-required.pkgs` and run `reboot`.
2. Wait until SSH works again, up to 5 minutes.
3. Do the checks of step 5 again, and check the services of step 3.6.
4. Run `uname -r` and compare it with the newest installed kernel.

## 7. Report

Write a short report in this thread. Use a vertical list. Give:

- The result: "No updates", "Updated", or "Failed".
- The packages, WordPress core, plugins, themes, and translations that you
  updated, with the old and the new version.
- The HTTP status of each site after the updates.
- Whether the server did a reboot.
- The backup files that you made.
- The state of the `cron` backups. Report a problem if one of these is true:
  - `/var/log/site-backup.log` has an `ERROR` line from the last 24 hours.
  - The newest `full` backup of `mebenedetto` is older than 8 days.
  - The newest `full` backup of `contactsheetdemo` is older than 32 days.
  - Less than 10 GB of disk space is free.
- Problems, warnings, and items that need my decision. For example: held-back
  packages, failed checksums, a new major version, or the end of Ubuntu 22.04
  standard support (April 2027).

Keep the report short when there are no updates.
