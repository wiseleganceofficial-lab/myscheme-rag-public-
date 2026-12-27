# Data sources log

Checked 2026-12-27. Each row in `schemes.csv` was read from the official page in `source_url`.
The text is condensed from the page; nothing was added from memory. Blank cells mean the page
did not say. **Verify each row against its page before relying on it.**

## Site terms

| Scheme | Site terms on automated access | Site terms on reproduction |
|---|---|---|
| myScheme (not used) | **Prohibits bots and scrapers** without written permission | Allows accurate reproduction with the source acknowledged, so **copying by hand is fine** |
| PMJDY | Silent | ⚠️ "may not be reproduced ... without due permission" (DFS) |
| PMAY-G | Silent | ⚠️ "may not be reproduced ... without prior written permission" (MoRD) |
| PMAY-U | Silent | ⚠️ "may not be reproduced ... without due permission from NIC" |
| PM Vishwakarma | Silent | ⚠️ No translation, distribution or publication without MoMSME's written consent |
| PM SVANidhi | No terms page found (privacy policy only) | Not stated |
| PMUY | No terms page found | Footer: © IOCL/BPCL/HPCL |
| PM-SYM, e-Shram | e-Shram terms are silent | Not stated |

**Decision (2026-12-27): keep the four ⚠️ rows for now. They are to be replaced with text
copied by hand from myScheme, with `source_url` changed to the myScheme page.**

⚠️ Background on the four marked rows: The project is a non-commercial
student project, it stores condensed facts and always links back to the source, but those
policies ask for permission to reproduce. The safest option is to email the department, or to
replace each row with text copied by hand from myScheme, whose policy allows it.

## Gaps and caveats per row
- **PMAY-U**: the page describes the original mission. PMAY-U 2.0 details (on pmaymis.gov.in) are not included. CLSS closed on 31.03.2022.
- **PM SVANidhi**: limited to States/UTs that have notified Street Vendors Act rules. The state list is at /Home/States and was not read, so `states` is blank.
- **PM-SYM**: taken from the e-Shram "Schemes" page because labour.gov.in blocked access.
- **e-Shram**: only the registration route was found. Benefits and eligibility are blank.

## Not collected (12): fill these in by hand from myScheme or the official site
| Scheme | Why |
|---|---|
| PM-KISAN | pmkisan.gov.in certificate error |
| PM Fasal Bima Yojana | pmfby.gov.in only works with JavaScript |
| PM Surya Ghar | pmsuryaghar.gov.in returned 403 |
| PMJJBY, PMSBY, Atal Pension Yojana | jansuraksha.gov.in certificate error |
| NSAP (old age pension) | nsap.nic.in did not resolve |
| Ayushman Bharat PM-JAY | nha.gov.in only works with JavaScript; pmjay.gov.in timed out |
| PM Matru Vandana Yojana | wcd.gov.in certificate error / 403 |
| PM Internship Scheme | pminternship.mca.gov.in 404 |
| National Apprenticeship Promotion Scheme | only works with JavaScript |
| Sukanya Samriddhi | India Post terms page did not load, so it wasn't used |
