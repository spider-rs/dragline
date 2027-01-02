# Changelog

## 2027-01-02, expired

- 1 host rows reached their expiry date and left the list. The one source no longer cited left with them.

## 2027-01-01, expired

- 13 host rows reached their expiry date and left the list. 2 sources no longer cited left with them.

## 2026-12-29, expired

- 4 host rows reached their expiry date and left the list. The one source no longer cited left with them.

## 2026-12-28, removed

- 5 hosts no longer in DNS (NXDOMAIN twice on a public DNS-over-HTTPS resolver, in the weekly check). Most such names are suspended by their registrar or registry. A row for a name that resolves nowhere blocks nothing.

## 2026-12-26, expired

- 1 host rows reached their expiry date and left the list. The one source no longer cited left with them.

## 2026-12-24, removed

- `xml.securetrackingnode.com`. The report names it as a redirect feed, not a lure. It is a shared ad redirect under a widely used domain, so a block can stop unrelated links.

## 2026-12-21, removed

- 7 hosts no longer in DNS (NXDOMAIN twice on a public DNS-over-HTTPS resolver, in the weekly check). Most such names are suspended by their registrar or registry. A row for a name that resolves nowhere blocks nothing.

## 2026-12-19, expired

- 5 host rows reached their expiry date and left the list. The one source no longer cited left with them.

## 2026-12-14, removed

- 396 hosts no longer in DNS (NXDOMAIN twice on a public DNS-over-HTTPS resolver, in the weekly check). Most such names are suspended by their registrar or registry. A row for a name that resolves nowhere blocks nothing. 2 sources no longer cited left with them.

## 2026-12-14, removed

- 27 hosts whose names are no longer registered (NXDOMAIN on a public DNS-over-HTTPS resolver). A row for an unregistered name blocks nothing.

## 2026-12-14, fourth update

- 815 new hosts from 27 reports by Palo Alto Unit 42, Group-IB, Recorded Future, Google Threat Intelligence, Push Security, Guardio, Fortinet, Netcraft, Proofpoint, Microsoft, Okta, Malwarebytes, Silent Push, ESET and Cisco Talos.
- Left out: command-and-control servers, compromised legitimate sites, hosting platforms, URL shorteners, and 41 rows whose 170-day window had already closed.

## 2026-12-14, third update

- 431 new extension ids, Firefox included, from Koi Security (ShadyPanda, DarkSpectre), Secure Annex, Socket, Spin.AI, Sekoia and Palo Alto Unit 42.
- Held back: 17 ids that Unit 42 calls high-risk without calling them malicious, and every VPN, proxy and bandwidth-sharing extension.

## 2026-12-14, second update

- 120 new hosts from Malwarebytes, Microsoft Threat Intelligence, Check Point Research, Zscaler ThreatLabz, DomainTools, Infoblox, Sophos X-Ops and Island. New categories: fake-download, fake-update, phishing, scam.
- 204 new extension ids from Socket, LayerX, GitLab Threat Intelligence, Koi Security and Secure Annex.
- Proxy and VPN extensions named in those reports stay out, under the conflict-of-interest rule.
- Chrome, Edge and Brave policy file for the extension ids.

## 2026-12-14

- First release: 25 typosquat hosts from Island's report of 2026-11-12, and 50 extension ids from LayerX (now part of Akamai) and Microsoft.
- Lookup page at https://spider-rs.github.io/dragline/.
