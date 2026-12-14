# Dragline

[![check](https://github.com/spider-rs/dragline/actions/workflows/check.yml/badge.svg)](https://github.com/spider-rs/dragline/actions/workflows/check.yml)

A public list of lookalike scam sites and bad browser extensions. Every row cites a dated public report.

Use it in any blocker. The data is CC0, so no permission or credit is needed.

Check one site or extension at https://spider-rs.github.io/dragline/. The check runs in your browser and sends nothing.

| File | For |
|---|---|
| `dist/hosts.txt` | Pi-hole, hosts files |
| `dist/domains.txt` | AdGuard Home, Technitium, NextDNS and anything that takes one host per line |
| `dist/adblock.txt` | uBlock Origin, AdGuard |
| `dist/rpz.txt` | BIND, Unbound, PowerDNS |
| `dist/chrome-ExtensionInstallBlocklist.json` | Chrome, Edge and Brave policy |
| `dist/extensions.txt` | Every extension id, Chromium and Firefox |
| `dist/dragline.json` | Every row with its source, date and expiry |

Subscribe with `https://spider-rs.github.io/dragline/<file>`, for example `https://spider-rs.github.io/dragline/hosts.txt`. The lists rebuild on every change and once a day. Changes are in [CHANGELOG.md](CHANGELOG.md).

uBlock Origin or AdGuard in one click: [subscribe](https://subscribe.adblockplus.org/?location=https%3A%2F%2Fspider-rs.github.io%2Fdragline%2Fadblock.txt&title=Dragline).

## Block the extensions in Chrome, Edge or Brave

Set the `ExtensionInstallBlocklist` policy to the ids in `chrome-ExtensionInstallBlocklist.json`. The browser disables a listed extension that is already installed.

- Linux: put `{"ExtensionInstallBlocklist": [ ...ids ]}` in `/etc/opt/chrome/policies/managed/dragline.json`. Brave reads `/etc/brave/policies/managed/`.
- Windows: one string value per id under `HKLM\SOFTWARE\Policies\Google\Chrome\ExtensionInstallBlocklist`, named `1`, `2` and so on. Edge uses `Microsoft\Edge`, Brave uses `BraveSoftware\Brave`.
- macOS: an array under `ExtensionInstallBlocklist` in a `com.google.Chrome` or `com.brave.Browser` configuration profile.

Check the result at `chrome://policy`.

## What gets in

A row is one exact host or extension id that a named publisher reported on a known date. Dragline never adds a row because a name looks suspicious, a domain is new, or a page reads oddly. Those signals can start a review, but only a citation adds a row.

Host rows expire 180 days after the report, because domains lapse and change hands. Extension rows get a yearly review. [POLICY.md](POLICY.md) has the full rules.

A program reads security teams' public reports and proposes rows as pull requests. A person approves each one before it lands.

Dragline leaves out VPN, proxy and bandwidth-sharing apps and extensions, because of who runs it. A miss on one of those says nothing about it.

## Report a site or an extension

Open an issue with the **Report** form. Link the public report that names it. A curator checks it, and if it holds, the row lands with your name in the credits.

If your own site is listed by mistake, use the **Remove my site** form. You get the row and its source at once, and a decision within 48 hours.

## Who runs it

Dragline is maintained by [Spider](https://spider.cloud), which sells web scraping and residential proxy services. The list is built only from cited public reports and from what people type into the report form. It is never built from any app's DNS data, crawl traffic or lookups. [POLICY.md](POLICY.md) covers conflicts of interest.

## Run the checks

```
python3 tools/check.py
python3 tools/build.py
```

Both use only the Python standard library and make no network calls.

## License

Data in `data/` and `dist/`: CC0-1.0 ([LICENSE](LICENSE)). Tools in `tools/`: MIT ([tools/LICENSE](tools/LICENSE)).
