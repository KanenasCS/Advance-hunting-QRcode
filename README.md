# Teams QR phishing hunting pack: live validation PoC

Status: in progress. On 2026-11-30 all seven hunts ran without error on live data. Positive results are proven for Hunt 1 only. Seven test messages remain, pending tenant owner approval. See section 13.

## 1. Question

Do the seven hunts in `teams-qr-phishing-hunts.kql` (draft v0.5) return the right rows on real tenant data?

The pack has only passed an offline syntax and column check. Three facts decide whether its design holds, and only live data shows them:

1. Does `MessageUrlInfo` have a `UrlLocation` column with the value `QRCode` in your tenant? Yes. Column and value both confirmed on 2026-11-30.
2. Are clean QR URLs logged, or only the ones Defender judges malicious?
3. Does an internal message that holds only a QR image get a `MessageEvents` row?

## 2. What is documented and what is unknown

Documented:

- Message center post MC1490905 (7 Oct 2026): Teams messages with QR codes are analysed after delivery. URLs from QR codes appear in `MessageUrlInfo` with `QRCode` in `UrlLocation`. Rollout October to November 2026. Needs Defender for Office 365 Plan 1 or Plan 2.
- Ignite 2026 Defender post (17 Nov 2026): malicious QR code protection in Teams chats is in public preview. Hunting needs no extra admin setup.
- Microsoft Learn, Defender for Office 365 support for Teams: messages found to hold malicious URLs up to 48 hours after delivery also get a warning.

Unknown until this PoC runs:

- Whether any Teams URL data flows in the test tenant. `MessageUrlInfo` had no rows for 30 days on 2026-11-30.
- Whether clean QR URLs are logged. The message center post speaks of "QR code URL detections".
- What `MessageEvents.ThreatTypes` holds for a clean message. `MessageUrlInfo` has no `ThreatTypes` column in the test tenant.
- How long a QR URL row takes to appear.
- Which image forms are decoded: pasted image, QR inside a larger picture, file attachment.
- Whether an internal QR-only message gets a `MessageEvents` row.

## 3. Safety rules

- Use a tenant you are allowed to test in. Test accounts only.
- Group chat and channel tests go into a private test team with no real users.
- Send only the QR images from this kit. All of them open harmless public pages.
- Add no lure wording to the messages. A short line such as "PoC T1" is enough, or no text at all where the table says so.
- Never type `example.org` as text in Teams or email during the test. It must exist only inside QR codes, or Hunt 3 is spoiled.
- After the results are exported, delete the test messages and the test email. Rows stay in advanced hunting until retention ends. They carry the marker `qrpoc`, so any analyst can tell them apart.

## 4. What you need

| Item | Detail |
|---|---|
| INT-A | Internal test account. Sends the internal tests. |
| INT-B | Internal test account. Receives every test. Needs a Defender for Office 365 licence. |
| EXT-S | External Teams account from another tenant. Your tenant must allow external chat with it. |
| External mailbox | Any outside mailbox, for the email test T8. |
| Phone | On mobile data, for the Hunt 6 sign-in. |
| Private test team | One channel, members INT-A and INT-B. |
| Licences | Defender for Office 365 P1 or P2. Entra ID P2 for Hunt 6. |
| Access | Advanced hunting in the Defender portal. |

Optional: give EXT-S a display name that contains "Help Desk". Hunt 2 should then set `LureName` to true.

## 5. Kit contents

| File | Purpose |
|---|---|
| `teams-qr-phishing-hunts.kql` | The pack under test. Draft v0.5. Five checks, seven hunts. |
| `poc-queries.kql` | Helper queries: S1, P0 to P6 for the test rows, D2 and D3 for data flow, B2 to B11 for real traffic. |
| `qr/qr-T1.png` to `qr/qr-T8.png` | One harmless QR code per test. Each URL carries its test id. |
| `run_log.csv` | One row per test message. Fill it while you send. |
| `hunt_results.csv` | One row per check and hunt, with the expected result. Fill the actual result. |
| `make_qr.py` | Rebuilds the QR images. Not needed for the run. |

QR targets: T2 opens `https://learn.microsoft.com/?qrpoc=T2`. All others open `https://example.org/?qrpoc=<test id>`. All eight images were decoded back and match.

## 6. Steps

### Phase 0: prepare (15 minutes)

1. In `poc-queries.kql`, replace the placeholder addresses in P2, P4 and P6 with INT-A, EXT-S and INT-B. Use lower case.
2. Run CHECK E from the pack. It lists the sender domains seen in internal threads and whether the directory knows them. Your own domains must show `Internal` true. A guest domain must show false. Only if that is not the case, use `ExtraInternalDomains` or `NeverInternalDomains` in Hunt 2 and Hunt 7. Since v0.5 both lists can normally stay empty.
3. From INT-A, send INT-B a normal text message with the plain link `https://learn.microsoft.com`. This puts the known domain into the baseline for Hunt 3.
4. Sign in to INT-B once on your normal work device. Hunt 6 then has a known IP to compare against.
5. Run CHECK A, CHECK B, CHECK D, S1 and P0. Export each result. This is the state before the test.
6. In P0, confirm `example.org` is absent. If it is present, tell me before you continue.
7. Gate: run CHECK D again one hour after step 3. `MessageUrlInfo` must now show at least one row, from the plain link. If it stays empty, Teams URL data does not reach hunting in this tenant, and no QR result can be judged until that is fixed.

### Phase 1: send the test messages (20 minutes)

Paste means the image shows inline in the message. Fill `run_log.csv` after each one, with the local time.

| Test | Sender | Where | Image | How | Text |
|---|---|---|---|---|---|
| T1 | EXT-S | 1:1 chat with INT-B | `qr-T1.png` | Paste | "PoC T1" |
| T2 | EXT-S | Same 1:1 chat | `qr-T2.png` | Paste | "PoC T2" |
| T3 | INT-A | 1:1 chat with INT-B | `qr-T3.png` | Paste | None |
| T4 | INT-A | Group chat with INT-B | `qr-T4.png` | Paste | "PoC T4" |
| T5 | INT-A | Channel in the test team | `qr-T5.png` | Paste | "PoC T5" |
| T6 | INT-A | 1:1 chat with INT-B | `qr-T6-embedded.png` | Paste | "PoC T6" |
| T7 | INT-A | 1:1 chat with INT-B | `qr-T7.png` | Attach as a file | "PoC T7" |
| T8 | External mailbox | Email to INT-B | `qr-T8.png` | Inline in the body | Subject "QR PoC T8" |

Rules for this phase:

- Send T3, T4 and T5 within 60 minutes of each other. Hunt 7 uses a sliding one-hour window.
- A group chat needs three members. Add your own account as the third, or skip T4 and post T5 in two different channels.
- On INT-B, open each chat and take a screenshot of how the QR code looks: normal, blurred, or with a warning.

### Phase 2: follow-on sign-in for Hunt 6 (5 minutes)

Do this right after Phase 1. It must happen within 6 hours of T1.

1. On the phone, turn Wi-Fi off.
2. Open a private browser tab and go to `https://www.office.com`.
3. Sign in as INT-B and complete MFA. Then sign out.
4. Write the time and the outcome into `run_log.csv`.

If Conditional Access blocks the sign-in, write that down. Hunt 6 needs a successful sign-in, so no row is then the correct result.

Scanning the QR code itself is optional. It only opens example.org.

### Phase 3: read the results

Wait 60 minutes after the last message.

1. Run P1, P2, P3, P4, P5 and P6. Export each result as CSV.
2. Run CHECK A, CHECK B and CHECK C. Export each.
3. Run Hunt 1 to Hunt 7. Export each.
4. Fill `hunt_results.csv`.
5. If P1 is empty, run it again after 4 hours, 24 hours and 48 hours. Write down when the first row appears.

## 7. Expected results

| Item | Expected if the pack design holds |
|---|---|
| CHECK A | `UrlLocation` is in the column list. Confirmed 2026-11-30. |
| CHECK B | One row with `UrlLocation` equal to `QRCode`. `UrlThreatTypes` reads `COLUMN MISSING` in the test tenant. |
| CHECK D | Rows for `MessageEvents` and `MessageUrlInfo`. |
| S1 | Six rows. |
| CHECK C | `QrMessages` is at least 5. `Missing` is 0. |
| Hunt 1 | Rows for T1 to T5. T6 and T7 only if those forms are decoded. |
| Hunt 2 | Two rows from EXT-S: `example.org` (T1) and `learn.microsoft.com` (T2). |
| Hunt 3 | `example.org` with `OrdinaryUses` 0. `learn.microsoft.com` only if it has five ordinary uses or fewer. |
| Hunt 4 | No rows. The test URLs are clean. |
| Hunt 5 | One row for `example.org`, once T8 is logged. |
| Hunt 6 | INT-B with the phone IP. One row per QR message INT-B received before the sign-in. |
| Hunt 7 | One row for INT-A with `Threads` of 3 or more. |

## 8. Reading the result

| What you see | What it means |
|---|---|
| P1 has rows and `UrlLocation` is `QRCode` | The design holds. Go on to the hunts. |
| P1 has rows and `UrlLocation` is `COLUMN MISSING` or another value | The QR filter in every hunt needs a change. Send me CHECK A and P1. |
| P1 is empty after 48 hours and P2 has rows | Clean QR URLs are not logged, or the feature has not reached the tenant. Hunts 1 and 3 cannot work as baseline hunts. The pack and the article need a new shape. |
| P1 and P2 are both empty | The messages are not in hunting at all. Check the INT-B licence and the addresses in P2. |
| CHECK D shows no rows for `MessageEvents` and `MessageUrlInfo`, hours after the plain link | Teams data does not reach hunting in this tenant. This is a tenant setup question, not a QR question. |
| T3 is in P1 and CHECK C shows `Missing` above 0 | Internal QR-only messages have no sender data. Hunts 2, 6 and 7 under-report on internal threads. |
| T6 is missing and T3 is present | A QR code inside a larger picture is not decoded. |
| T7 is missing | A QR code sent as a file attachment is not scanned. |
| P6 has rows | ZAP acted on a harmless message. Send me the rows. |

A negative result is still publishable. "What the new Teams QR telemetry does not show" is a valid article.

## 9. Limits of this PoC

- Hunt 4 is not proven. It needs a real malicious verdict, and this PoC uses clean URLs only. It ships marked as logic-checked unless your tenant already holds such rows.
- The six columns first assumed from the documented schema are confirmed by the full export of 2026-11-30: `EmailUrlInfo.UrlDomain`, `EmailUrlInfo.UrlLocation`, and `AccountObjectId`, `AccountUpn`, `Application`, `Country` in `EntraIdSignInEvents`. S1 is no longer needed.
- One run per test. This shows that a hunt can fire. It does not give a false positive rate.
- The false positive side needs real tenant data. Hunt 1 on 14 days of normal traffic gives the first view.

## 10. Changes made in v0.2

1. `UrlLocation` and `ThreatTypes` in `MessageUrlInfo` are read with `column_ifexists`. The pack runs on the documented schema and on the test tenant schema.
2. The verdict is the URL verdict where the column exists, and the message verdict from `MessageEvents.ThreatTypes` otherwise.
3. Hunt 4 was rebuilt on that verdict.
4. Hunt 7 uses a sliding one-hour window. A burst that crosses the hour mark is no longer split.
5. CHECK D was added. It counts rows per table.

### Changes made in v0.3

1. Hunts 2 and 7 learn the internal domains by themselves. A domain counts as internal when at least three senders use it in threads with `IsExternalThread` false. `ExtraInternalDomains` is an optional manual list.
2. CHECK E was added. It shows the learned domains for review.

Reason: the first live run of Hunt 2 returned two internal senders as outside senders. The hand-typed list did not cover the sender domains.

Assumption behind the change, not yet proven: a sender in a thread with `IsExternalThread` false is always internal. Tests T1 and T2 check it.

### Changes made in v0.4

1. Hunt 3 ranks QR domains by how rarely they appear as ordinary links (`OrdinaryUses`, default limit 5). Before, one ordinary link anywhere hid the domain.
2. Hunts 2 and 7 accept `NeverInternalDomains`, for domains that sit in internal threads and are not yours.

### Changes made in v0.5

1. Hunts 2 and 7 take the internal domains from the directory: every domain a member account in `IdentityInfo` uses in its sign-in name or mail address. Guest accounts carry `#EXT#` in the sign-in name and are left out.
2. The learned list of v0.3 stays as a fallback for tenants where `IdentityInfo` is empty or missing. It now counts only senders of type `User`.
3. Hunt 2 shows `SenderType` and `InExternalThread`.
4. CHECK E shows sender type and the directory verdict per domain.

By design, not verified on live data: when `IdentityInfo` does not exist, `union isfuzzy=true` lets the query run and the fallback takes over. The offline checker reports this case as a warning, not an error.

Still proposals, not in v0.5: the 90-day baseline and the `MessageContents` lure-text hunt.

## 11. What to send back

- The exported results of CHECK A to D, S1, P0 to P6 and Hunts 1 to 7.
- `run_log.csv` and `hunt_results.csv`, filled.
- The screenshots from INT-B.

From these I fix the pack, package it for the detection-as-code repo and write the article.

## 12. Sources

- MC1490905, Post-delivery protection for malicious QR codes in Microsoft Teams: https://mc.merill.net/message/MC1490905
- Ignite 2026: What's new in Microsoft Defender and Sentinel: https://techcommunity.microsoft.com/blog/microsoftthreatprotectionblog/ignite-2026-whats-new-in-microsoft-defender--sentinel/4569975
- Microsoft Defender for Office 365 support for Microsoft Teams: https://learn.microsoft.com/en-us/defender-office-365/mdo-support-teams-about

## 13. Findings log

### 2026-11-30, schema checks in the test tenant

Source: CHECK A screenshot, a pasted schema export for five tables, and a CHECK B screenshot.

Observed:

- `MessageUrlInfo` has ten columns: `Timestamp`, `TeamsMessageId`, `Url`, `UrlDomain`, `ReportId`, `UrlLocation`, `TenantId`, `Type`, `SourceSystem`, `TimeGenerated`.
- `UrlLocation` exists. The Learn schema page did not list it on 2026-11-19.
- `ThreatTypes` does not exist in `MessageUrlInfo`. The Learn schema page listed it. Pack v0.1 read it in seven places and would have failed.
- `MessageEvents` differs from the documented schema used for v0.1: `ThreadSubType` (capital T), `MessageType` and `MessageSubtype`, `Subject`, plus `ThreadName` and `ThreadType`. No column the pack uses is affected. Helper query P2 was corrected.
- All five tables carry `TenantId`, `Type`, `SourceSystem` and `TimeGenerated`.
- CHECK B returned no rows. `MessageUrlInfo` held no rows for the last 30 days.

Unknown:

- Why `MessageUrlInfo` is empty. Candidates, none verified: little or no Teams traffic with links in this tenant, a licence gap, or Teams data not reaching the store that advanced hunting reads.
- Whether `MessageEvents` is also empty. CHECK D answers it.
- Whether the four extra columns mean the tables are read from a Sentinel workspace.
- Six columns missing from the pasted export, most likely a copy gap. S1 confirms them.

Checker results for v0.2: pack 33 of 33 blocks clean across the documented schema, the message center variant and the tenant schema. Helper queries 8 of 8 clean on the tenant schema.

### 2026-11-30, CHECK D in the test tenant (run about 12:10 local time)

Source: CHECK D screenshot.

Observed, rows for the last 30 days:

| Table | Rows | Last seen |
|---|---|---|
| `EmailUrlInfo` | 2015 | 30 Nov 2026 10:51 |
| `EntraIdSignInEvents` | 178192 | 30 Nov 2026 11:43 |
| `MessageEvents` | 0 | none |
| `MessagePostDeliveryEvents` | 0 | none |
| `MessageUrlInfo` | 0 | none |

What this supports:

- Email and sign-in data reach advanced hunting. Teams message data does not, or does not exist.
- The PoC cannot be judged in this tenant until one ordinary Teams link shows up in `MessageUrlInfo`.

Unknown:

- The cause. Candidates, none verified: the test accounts lack Defender for Office 365 Plan 2, Teams chat with links is not used in this tenant, or the plain link was sent too recently to be logged.
- Whether the plain link from Phase 0 step 3 had been sent before this run.

Documented, for context: Microsoft blogs state the Teams hunting tables are for customers with Defender for Office 365 Plan 2 or E5. The Learn security operations guide says `MessageEvents` holds every internal and external Teams message that included a URL.

### 2026-11-30, the schema difference is documented by Microsoft

Source: Microsoft Learn, "Update Microsoft Sentinel content to use Advanced Hunting tables", updated 2026-11-17. https://learn.microsoft.com/en-us/azure/sentinel/transition-advanced-hunting-tables

- `MessageUrlInfo.ThreatTypes` exists in the Microsoft Sentinel schema and is not available in advanced hunting. Microsoft says to join `MessageEvents` on `TeamsMessageId` for the verdict. Pack v0.2 does this.
- `MessageUrlInfo.UrlLocation` exists in advanced hunting and not in the Sentinel schema.
- `MessageEvents`: `MessageSubject`, `MessageFormatType` and `MessageFormatSubtype` are Sentinel only. Advanced hunting has `Subject`. `LastEditedTime` is a datetime in advanced hunting.
- `MessagePostDeliveryEvents.DetectionMethods` is dynamic in advanced hunting.

This matches the schema exported from the test tenant. The difference is between two Microsoft schemas, not a fault in the tenant. It resolves the first unknown of the earlier entry. The page does not mention `ThreadSubType`, `MessageType`, `MessageSubtype`, `ThreadName` or `ThreadType`.

Diagnostic queries added for the data-flow question (syntax checked against documented columns only, not against this tenant):

- D2: `UrlClickEvents` grouped by `Workload`. Shows whether Safe Links records any Teams clicks.
- D3: `CloudAppEvents` for Microsoft Teams with `MessageCreatedHasLink`. Shows whether Teams messages with links exist in the audit trail.

### 2026-11-30, CHECK D in a second environment (run about 12:14 local time)

Source: CHECK D screenshot. The row counts differ from the first run by orders of magnitude, so this is a different tenant or workspace. Which one is not recorded here.

Observed, rows for the last 30 days:

| Table | Rows | Last seen |
|---|---|---|
| `EmailUrlInfo` | 3416098 | 30 Nov 2026 12:09 |
| `EntraIdSignInEvents` | 7347673 | 30 Nov 2026 12:13 |
| `MessageEvents` | 39352 | 30 Nov 2026 12:10 |
| `MessagePostDeliveryEvents` | 29 | 17 Nov 2026 13:54 |
| `MessageUrlInfo` | 35826 | 30 Nov 2026 12:10 |

What this supports:

- Teams message data reaches advanced hunting in this environment. The pack can be exercised here.
- 29 post-delivery events exist. Hunt 4 may be testable on real data, which the harmless test URLs cannot do.

Unknown:

- Whether any row has `UrlLocation` equal to `QRCode`. CHECK B and helper query B2 answer it without sending anything.
- Whether the schema here matches the first environment. CHECK A and S1 answer it.

Handling for a production environment:

- Read-only checks first. Share totals only (CHECK B, CHECK C, CHECK D, B2). Do not paste rows that hold real user names, addresses or URLs.
- Send test QR codes here only with the approval of the tenant owner, and tell the SOC that rows marked `qrpoc` are test data.

### 2026-11-30, full schema export (received 12:16 local time)

Source: CSV export of the all-tables schema query, 126 rows, five tables. Which environment it came from is not stated. It arrived right after the second CHECK D run.

Observed:

- Column counts: `EmailUrlInfo` 12, `EntraIdSignInEvents` 52, `MessageEvents` 33, `MessagePostDeliveryEvents` 19, `MessageUrlInfo` 10.
- The six columns missing from the earlier paste are present. The earlier gap was a copy gap.
- `MessageUrlInfo`, `MessageEvents` and `MessagePostDeliveryEvents` match the first export column for column.

Checker result against this export: 20 of 20 blocks clean (four checks, seven hunts, S1, P0 to P6, B2). D2 and D3 were skipped because their tables are not in the export.

Still unproven: every result on live rows. No query output with data has been reviewed yet.

### 2026-11-30, B2 on real traffic (run about 12:16 local time)

Source: B2 screenshot, one row of totals for the last 30 days.

| Measure | Value |
|---|---|
| QrUrlRows | 3 |
| QrMessages | 3 |
| QrDomains | 3 |
| WithMessageEvent | 3 |
| ExternalThread | 0 |
| WithVerdict | 0 |
| FirstSeen | 13 Nov 2026 19:52 |
| LastSeen | 24 Nov 2026 16:45 |

What this supports:

- `UrlLocation` holds the value `QRCode` on live data. The QR filter in every hunt works.
- QR URLs are logged for messages that carry no verdict. This answers question 2 of section 1, under one assumption: an empty `MessageEvents.ThreatTypes` means clean.
- All three QR messages have a `MessageEvents` row. All three are in internal threads.
- QR codes are rare here: 3 messages against 35826 Teams URL rows in the same 30 days.

What it does not support yet:

- That a message holding only a QR code, with no ordinary link, gets a `MessageEvents` row. The three messages may also have held links. Helper query B3 answers it.
- Any claim about external senders. No real example exists, so T1 and T2 are still needed for Hunt 2.
- Any claim about when the feature reached the tenant. The first row is from 13 Nov. Whether earlier QR codes were sent and missed is unknown.
- Hunt 4. No QR message has a verdict.

Queries added: B3 (one row per real QR message, with delay and link counts, no names and no URLs) and B4 (field names inside `RecipientDetails`, which Hunts 2 and 6 depend on). Both pass the syntax check against the full schema export. Neither has run on live data.

### 2026-11-30, CHECK B on real traffic (run about 12:18 local time)

Source: CHECK B screenshot, last 30 days.

| UrlLocation | UrlThreatTypes | Rows | Messages | First seen | Last seen |
|---|---|---|---|---|---|
| `Body` | COLUMN MISSING | 35832 | 21800 | 31 Oct 2026 12:22 | 30 Nov 2026 12:13 |
| `QRCode` | COLUMN MISSING | 3 | 3 | 13 Nov 2026 19:52 | 24 Nov 2026 16:45 |

What this supports:

- `UrlLocation` takes two values here: `Body` and `QRCode`. The QR count matches B2.
- 3 of 21803 Teams messages with a URL carried a QR code, about 1 in 7300.
- `Body` rows span the whole 30 days. `QRCode` rows start on 13 Nov.
- `ThreatTypes` is absent from `MessageUrlInfo`, as Microsoft documents for advanced hunting.

Unknown: whether other `UrlLocation` values can occur in Teams. Only these two were seen.

### 2026-11-30, B3 and B4 on real traffic (run about 12:22 local time)

Source: two screenshots. The B3 screenshot cuts off the columns after `MessageType`.

B3, one row per real QR message:

| QrTime | MsgTime | DelaySeconds | QrUrls | OtherUrlRows | ThreadType | MessageType |
|---|---|---|---|---|---|---|
| 13 Nov 2026 19:52 | 13 Nov 2026 19:52:25 | 0 | 1 | 1 | chat | RichText (cut off) |
| 24 Nov 2026 13:25 | 24 Nov 2026 13:25:43 | 0 | 1 | 1 | chat | RichText (cut off) |
| 24 Nov 2026 16:45 | 24 Nov 2026 16:45:29 | 0 | 1 | 1 | chat | RichText (cut off) |

B4, field names inside `RecipientDetails` (sample of 2000 messages, 5945 recipients): `RecipientDisplayName`, `RecipientObjectId`, `RecipientSmtpAddress`, `RecipientType`.

What this supports:

- The `MessageUrlInfo` timestamp of a QR row equals the `MessageEvents` timestamp to the second. It is the message time, not the scan time. This answers known unknown 3 of the pack. Scan delay cannot be read from these timestamps.
- `RecipientSmtpAddress` and `RecipientObjectId` exist. Hunts 2 and 6 read the right fields.
- All three real QR codes were in chats.

What it does not support:

- That a QR-only message gets a `MessageEvents` row. Each of the three messages also has one ordinary URL row. What that row is, is unknown: the QR URL repeated, the link of the pasted image, or a link the sender typed. Helper query B5 answers it with flags only.
- `MessageSubtype`, `SenderType` and `DeliveryAction` for these rows. They were outside the screenshot.

Query added: B5. It passes the syntax check against the full schema export and has not run on live data.

### 2026-11-30, B5 on real traffic (run about 12:26 local time)

Source: B5 screenshot, three rows.

| QrTime | SameUrl | SameDomain | BodyIsMicrosoftHost | GenDelaySeconds |
|---|---|---|---|---|
| 13 Nov 2026 19:52 | 0 | 0 | 1 | 0 |
| 24 Nov 2026 13:25 | 0 | 0 | 1 | 0 |
| 24 Nov 2026 16:45 | 0 | 0 | 1 | 0 |

What this supports:

- The ordinary link beside each real QR code is not the QR URL and not on the QR domain. Defender does not log the QR URL twice.
- In all three messages that link is on a Microsoft host.
- `TimeGenerated` equals `Timestamp` on the QR rows. It gives no ingestion delay.

What it does not support:

- That the link is the pasted image itself. A Microsoft host fits that reading, and it also fits a shared file or a typed Microsoft link. Which host family it is, is unknown. Helper query B6 answers it.
- That a QR-only message gets a `MessageEvents` row. Likely if the image link counts as a URL, not proven. Test T3 settles it.

Query added: B6. It passes the syntax check against the full schema export and has not run on live data.

### 2026-11-30, B6 on real traffic (run about 12:27 local time)

Source: B6 screenshot, three rows. `HostFamily` is `skype.com` for all three real QR messages.

What this supports:

- Each real QR message has exactly one ordinary URL row, and it is on a skype.com host. The QR URL itself is on another domain (B5).
- This fits the reading that a pasted image leaves its own link in `MessageUrlInfo` as a `Body` row. If so, every pasted QR code makes its message a "message with a URL", and the message gets a `MessageEvents` row with sender data.

What it does not support:

- Proof of that reading. Only the host family was read, not the link. Test T3 (QR code pasted with no text) confirms or refutes it.
- Anything about QR codes sent as file attachments. None of the three used a sharepoint.com link. Test T7 is still needed.
- The earlier figure of 1 QR message in 7300 messages with a URL. If image links count as URLs, that base mixes typed links and pasted images. Helper query B7 splits them.

Correction to the test count given in chat: the tests still needed are T1, T2, T6 and T7, plus T3 to T5 for the Hunt 7 burst. That is seven, not five. T8 and the phone sign-in are optional.

### 2026-11-30, Hunts 1 to 7 (pack v0.2) and B7 on real traffic (run about 12:28 local time)

Source: eight screenshots. Some show real user names and addresses. None are copied here.

| Query | Rows | Error | Reading |
|---|---|---|---|
| Hunt 1 | 2 | none | Correct. Two of the three real QR messages fall inside the 14 day lookback. Both are in internal threads, sender type User. |
| Hunt 2 | 2 | none | Wrong result, right logic. Both rows are internal senders, on two different domains of the same organisation. The internal domain list did not cover them. Fixed in v0.3. |
| Hunt 3 | 0 | none | Unexplained. Two QR domains exist in the lookback and neither was returned. Either both also appear as ordinary links in Teams or email, or the hunt has a fault. Helper query B8 decides. |
| Hunt 4 | 0 | none | Expected. No QR message has a verdict. |
| Hunt 5 | 0 | none | Expected. No evidence of the same domain as a QR code in email. |
| Hunt 6 | 0 | none | No follow-on sign-in matched. Positive path unproven. |
| Hunt 7 | 0 | none | Expected with two messages from two senders. Positive path unproven. The domain list fault of Hunt 2 applied here too. |

B7, ordinary URL rows split by host, last 30 days:

| Host family | URL rows | Messages |
|---|---|---|
| skype.com link | 20053 | 13240 |
| other link | 15805 | 9127 |
| QR code | 3 | 3 |

What this supports:

- All seven hunts execute on live advanced hunting data without error.
- Hunt 1 returns the real QR messages.
- skype.com links are the majority of Teams URL rows. This fits the reading that pasted images are logged as links.
- A fairer rarity figure: 3 QR codes against 13240 messages with a skype.com link, about 1 in 4400. This holds only if a skype.com link means a pasted image, which is not proven.

What it does not support:

- A positive result for Hunts 2 to 7. None has returned a correct true positive yet.
- That Hunt 3 works. Its empty result is not yet explained.

Tests still needed, pending approval: T1 and T2 (external sender, Hunt 2 and the internal domain assumption), T3 to T5 (burst, Hunt 7, and the QR-only question), T6 and T7 (image forms). T8 and the phone sign-in are optional, for Hunts 5 and 6.

Checker result for v0.3: 12 of 12 blocks clean against the real schema export, 24 of 24 across the two documented schema variants. v0.3 has not run on live data.

### 2026-11-30, Hunt 2 (v0.3), B8 and CHECK E on real traffic (run about 12:39 local time)

Source: three screenshots. Organisation domain names are not copied here.

Hunt 2, v0.3: 0 rows, no error. The two internal senders are no longer returned. The fix works on live data. A true positive is still unproven.

B8, one row per QR domain of the last 14 days:

| QrMessages | TeamsNormalRows | EmailNormalRows |
|---|---|---|
| 1 | 0 | 2 |
| 1 | 0 | 4 |

CHECK E, sender domains in internal threads, last 30 days:

| Domain | Senders | Messages | Internal |
|---|---|---|---|
| Organisation domain 1 | 260 | 14894 | true |
| Organisation domain 2 | 27 | 3805 | true |
| `teams.microsoft.com` | 3 | 9476 | true |
| A fourth domain | 3 | 22 | true |

What this supports:

- Hunt 3 in v0.3 worked as written. Both QR domains also appear as ordinary links in email, so both were hidden. The empty result is explained.
- The v0.3 design of Hunt 3 was too strict. Two ordinary emails in 30 days, among 3.4 million email URL rows, were enough to hide a QR domain. An attacker domain used in a few emails would hide the same way. Changed in v0.4.
- The learned domain list finds both organisation domains without any typing.

Unknown:

- Whether the fourth domain belongs to the organisation. It sits exactly on the three sender threshold. If it is a partner or guest domain, then a thread with `IsExternalThread` false can hold outside senders, and the assumption behind the learned list is wrong for guests. To be confirmed by the user.
- What the three `teams.microsoft.com` senders are. Most likely service or app senders. Whether they should count as internal is open. Helper query B9 shows the sender types.

Checker result for v0.4: 12 of 12 blocks clean against the real schema export, 24 of 24 across the documented variants. v0.4 has not run on live data. Expected on live data: Hunt 3 returns the two QR domains, with `OrdinaryUses` of at most 2 and 4.

### 2026-11-30, the internal thread assumption is refuted (stated by the user, 12:47 local time)

Source: the user's statement about the CHECK E list.

- Organisation domains 1 and 2 belong to the organisation.
- The fourth domain and `teams.microsoft.com` do not. The user describes them as guests.

What this supports:

- A thread with `IsExternalThread` false can hold senders from outside domains. Guest accounts post in internal threads.
- The v0.3 rule "three or more senders in internal threads means an internal domain" is wrong for guests. A guest domain with three senders was learned as internal. A QR code from one of those guests would not have been flagged by Hunt 2.
- `NeverInternalDomains` (v0.4) is the working fix for now. It needs a manual review of CHECK E, so it is not a safe default for a public pack.

Unknown:

- Whether `SenderType` separates members from guests. If it does, Hunts 2 and 7 can filter on it and drop the domain list. Helper query B10 answers it.
- What the `teams.microsoft.com` senders are: guest users, apps or service notices.

Design consequence, for the article: "internal thread" is not the same as "internal sender". A hunt for outside senders has to look at the sender, not at the thread flag.

### 2026-11-30, Hunts 2 and 7 (v0.4) with the guest domains excluded (run about 12:51 local time)

Source: two screenshots. `NeverInternalDomains` held the two guest domains.

| Query | Rows | Error |
|---|---|---|
| Hunt 2 | 0 | none |
| Hunt 7 | 0 | none |

Both results are as expected. The two real QR messages of the last 14 days came from the organisation's own domains, and no sender posted into three threads within an hour. The override runs without error. True positives for both hunts still need tests T1 to T5.

Open read-only steps: Hunt 3 from v0.4 (expected 2 rows) and B10 (sender type per domain).

### 2026-11-30, Hunt 3 (v0.4) and B10 on real traffic (run about 12:53 local time)

Source: the user's statement for Hunt 3, one screenshot for B10.

Hunt 3, v0.4: 2 rows, as predicted from B8. The rarity ranking returns both real QR domains. This is the second hunt with a correct result on live data, after Hunt 1. Whether the two domains are benign was not assessed.

B10, sender type per domain in internal threads, last 30 days:

| Domain | SenderType | Senders | Messages |
|---|---|---|---|
| Organisation domain 1 | User | 260 | 14900 |
| Organisation domain 2 | User | 27 | 3814 |
| `teams.microsoft.com` | Applications | 3 | 9486 |
| Guest domain | User | 3 | 22 |

What this supports:

- `SenderType` separates apps from people. The `teams.microsoft.com` senders are applications, not guests.
- `SenderType` does not separate guests from members. Both show `User`.
- Filtering the learned list on `SenderType` equal to `User` removes the application domain without any manual entry.

What it does not support:

- Any automatic way, inside `MessageEvents`, to tell a guest from a member. The guest domain still needs `NeverInternalDomains`, or another source.

Proposal for v0.5, not yet built: take the internal domains from the directory. Member accounts in `IdentityInfo` have no `#EXT#` in their sign-in name, guests do. Helper query B11 lists the member domains. It is checked against documented `IdentityInfo` columns only. If it returns exactly the organisation's domains, Hunts 2 and 7 switch to it and keep the learned list as a fallback.

### 2026-11-30, B11 on the directory (run about 12:56 local time)

Source: one screenshot and the user's statement. Domain names are not copied here.

B11 ran without error, so `AccountUpn`, `EmailAddress` and `AccountObjectId` exist in `IdentityInfo` in this environment.

It returned nine domains used by member accounts: 430, 33 and 3 accounts for the first three, and 1 account each for six more. The user confirms all nine belong to the organisation. The guest domain from CHECK E is not among them. `teams.microsoft.com` is not among them either.

What this supports:

- The directory separates members from guests where `MessageEvents` cannot.
- Taking the internal domains from member accounts gives the right list here with no typing and no review. Built into pack v0.5.

Unknown:

- Whether this holds in other tenants. A member account with an outside mail address would add that outside domain. CHECK E makes this visible.
- The single account domains were accepted on the user's word. They were not examined.

Checker result for v0.5: 12 of 12 blocks clean against the real schema export with documented `IdentityInfo` columns, 12 of 12 on each documented variant. Without an `IdentityInfo` table, three blocks give a warning by design. v0.5 has not run on live data.

Expected on live data with both manual lists empty: Hunt 2 returns 0 rows, Hunt 7 returns 0 rows, CHECK E shows the two organisation domains as internal and the guest domain and `teams.microsoft.com` as not internal.

