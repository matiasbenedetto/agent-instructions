# Automattic GitHub Enterprise (github.a8c.com)

Repos with an `origin` on `github.a8c.com` need two different network paths.

- **git** works with no setup. `~/.ssh/config` sends SSH through
  `ProxyJump proxy.automattic.com`. Clone, fetch, pull, and push all work.
- **The HTTPS API needs the proxy.** Port 443 on `github.a8c.com` has no direct
  route, so `gh` and `curl` time out after about 8 seconds.

There is no VPN. `proxya8c` is the only way in.

## Symptom

`gh pr create`, `gh pr list`, or `gh api` stops and reports a timeout. `curl`
returns `HTTP 000` and exit code 28. The cause is the network, not `gh` auth:
`~/.config/gh/hosts.yml` already holds a token for `github.a8c.com`.

## Fix

Step 1. Check that `proxya8c` runs. It opens a SOCKS5 proxy on port 8080.

```bash
ss -ltn | grep :8080
```

If the port is free, ask me to run `proxya8c` in a terminal. The command runs
in the foreground, needs sudo, and needs a YubiKey touch. Do not start it
yourself.

Step 2. Send `gh` through that proxy.

```bash
HTTPS_PROXY=socks5h://127.0.0.1:8080 GH_HOST=github.a8c.com \
    gh pr list --repo Automattic/site-builder-engine
```

Use `socks5h`, not `socks5`. The `h` makes the proxy resolve the hostname.

## Why step 2 is necessary

`proxya8c` also sets up transparent routing with redsocks and iptables, but it
redirects only the IPs in `SANDBOX_IPS` in
`~/.config/proxya8c/transparent-up.sh`. That list holds the wpcom sandbox and
langfuse. It does not hold `github.a8c.com` (192.0.80.209), so traffic to
GitHub Enterprise stays on the direct route and times out.

To drop step 2 for good, add `192.0.80.209 # github.a8c.com` to `SANDBOX_IPS`
and start `proxya8c` again. Ask me first, because the edit needs sudo to apply.

## Rules for the agent

1. Set `HTTPS_PROXY` for the `gh` command only. Do not export it for the whole
   session, because it also sends github.com traffic through the proxy.
2. Do not open your own tunnel with `ssh -D`. `proxy.automattic.com` uses
   `ControlPersist`, so a second tunnel attaches to the running `proxya8c`
   connection and only adds a duplicate port.
3. Do not report "no access to the repo" when only `gh` fails. Say that the
   HTTPS API needs `proxya8c` and that git still works.
4. Some skills use `proxychains4 -f ~/.proxychains.conf gh ...`. That file
   does not exist here. Use the `HTTPS_PROXY` form from step 2.
