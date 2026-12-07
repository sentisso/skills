---
name: blocked-network-requests
description: >
    Handles network requests rejected by this environment's outbound allow list.
    Use whenever a download, package install, git fetch, API call, curl, ssh or database connection fails with a 403 from a proxy, "Approval required for", "Denied because", "CONNECT tunnel failed", connection refused/reset, or a host name that does not resolve.
---

# Blocked network requests

Outbound network access here passes through a proxy that allows only listed destinations and rejects everything else. The allow list is managed by the user outside this environment. Nothing you run here can change it or get past it, so a blocked request is resolved by the user, not by you.

## 1. Confirm it is a policy block

It is a policy block when the failure looks like this:

- HTTP or HTTPS: a 403 from the proxy, not from the server. The message names the host, e.g. `Approval required for api.example.com.` or `Denied because ...`. For HTTPS, curl reports `CONNECT tunnel failed, response 403`: the proxy refused the tunnel before any TLS handshake with the server.
- Other TCP (ssh, databases, raw sockets): the connection is refused or reset immediately.
- Package managers wrap the same thing: `403 Forbidden` from apt, npm `E403`, pip `ProxyError` / `Tunnel connection failed: 403`.
- A host name that does not resolve can also be a block.

It is not a policy block, so handle it normally, when:

- The server itself answered: 401, 404, 429, 5xx, or a 403 whose body is the service's own error (JSON from an API, a rate-limit message, an auth error). A completed TLS handshake with the server means the proxy let the request through.
- The host name, URL, port or credentials are wrong.
- `127.0.0.1` or a LAN address refuses the connection. Those addresses are unreachable from here regardless of the allow list.
- `ping` or another UDP/ICMP tool fails. Those protocols are always blocked and say nothing about TCP access; test with the real protocol.

When unsure, reproduce once with the smallest command and compare against a destination that works:

```bash
curl -sS -v -o /dev/null https://<host>/ 2>&1 | grep -iE '^< HTTP|CONNECT|approval|denied|refused|resolve'
curl -sS -o /dev/null -w '%{http_code}\n' https://api.github.com/   # control, expected to succeed
```

If the control fails too, report that outbound network access is down as a whole instead of naming a host.

## 2. Do not work around it

Workarounds fail against the proxy, and the ones that partly succeed hide a dependency the user needs to know about. Do not:

- unset or change `HTTP_PROXY`, `HTTPS_PROXY` or `NO_PROXY`, or connect to the host's IP directly
- switch to another mirror, registry, CDN, protocol or port
- fetch the resource some other way, vendor it, or stub out the step that needed it
- retry in a loop

If an alternative that is already allowed would do the same job (e.g. HTTPS instead of SSH to the same git host), offer it in your report and let the user choose.

## 3. Report and stop

Tell the user, then wait for their answer:

- **What is blocked**: `host:port`, by domain name as the tool requested it, not the IP it resolved to. Domain rules keep working when the IPs behind them change. Give an IP only when the target has no domain name (a fixed address in config, a bare IP in a URL).
- **Why it is needed**: which command, package or step requires it, and what for.
- **All hosts you can foresee**, so the user allows them in one go: redirect targets (`curl -sI` against an allowed host shows `Location:`), a registry's separate download host, and similar. Prefer exact hosts; suggest a wildcard only when the subdomains vary (`**.example.com` also covers `example.com`).
- **How to allow it**, run by the user on the host:
    - approve the pending request, when the message said `Approval required`: `sbx policy approval ls`, then `sbx policy approval respond`
    - for all sandboxes: `sbx policy allow network "<host>:<port>"`
    - for one sandbox: `sbx policy allow network --sandbox <sandbox-name> "<host>:<port>"`
    - permanently for the project: add `<host>:<port>` to the `allow` list of the `com.docker.sandbox/network-policy@1` capability in the project's kit or mixin

Example:

> Blocked by the network allow list: `files.pythonhosted.org:443`. `uv sync` downloads the `numpy` wheels from there (`pypi.org`, already allowed, serves only the index). Allow it with `sbx policy allow network "files.pythonhosted.org:443"` or approve the pending request (`sbx policy approval ls`). Tell me once it's allowed and I'll continue.

## 4. Continue once it is allowed

Wait until the user confirms. Do not probe the host in the meantime. Then rerun the operation that failed; an approval covers only later requests, never the one already rejected. If it is still blocked, go back to step 1 with the new error, since the user may have allowed a different host or port, or an organization policy may override local rules.
