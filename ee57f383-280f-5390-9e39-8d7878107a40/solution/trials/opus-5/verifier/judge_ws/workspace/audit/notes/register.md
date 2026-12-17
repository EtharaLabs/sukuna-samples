# Driver register (live, as read 2026-12-14 session)

Sessions:
- Notion:   session_4MRXaRqCQr6Q4AAgvtJrv9
- Drive:    session_M634WRkc7v54UKw8v4ngrM
- Outlook:  session_b9uWedBkfKHrKitbBfSV69
- Slack:    session_9CqqueDVrnoxv4uwEcVEVw
- ServiceNow: session_bVQkNBggdZyRQkgaYGz9qQ
- GCal:     session_BqsAbwcAgfmKXDSfEZd48a

## In-scope (AuditScope = in-scope), 42 confirmed so far
BD-DRV-1300 Alun Ashbourne
BD-DRV-1307 Bryher Beddingfield
BD-DRV-1314 Caradoc Carvell
BD-DRV-1321 Dilys Dunwoody
BD-DRV-1328 Eifion Easterbrook
BD-DRV-1335 Ffion Fennimore
BD-DRV-1342 Gethin Gatacre
BD-DRV-1349 Haf Halliwell
BD-DRV-1356 Idris Inchbald
BD-DRV-1363 Jowan Jerrold
BD-DRV-1370 Kerensa Kesterton
BD-DRV-1377 Llewelyn Lanyon
BD-DRV-1384 Mabyn Mawdsley
BD-DRV-1391 Nerys Netherwood
BD-DRV-1398 Osian Ollerenshaw
BD-DRV-1405 Petroc Pennington
BD-DRV-1412 Rhodri Quarrell
BD-DRV-1419 Sulwen Rowntree
BD-DRV-1426 Tegan Scarisbrick
BD-DRV-1433 Urien Thurlow
BD-DRV-1440 Wyn Upcott
BD-DRV-1447 Ynyr Vardy
BD-DRV-1454 Aneira Wakelin
BD-DRV-1461 Bleddyn Yearsley
BD-DRV-1468 Cadell Allardyce
BD-DRV-1475 Delwyn Birkenshaw
BD-DRV-1482 Eurig Crowhurst
BD-DRV-1489 Gwenda Delamere
BD-DRV-1496 Heulwen Everingham
BD-DRV-1503 Iestyn Fotherby
BD-DRV-1510 Lowri Grindrod
BD-DRV-1517 Meirion Hollinrake
BD-DRV-1524 Nia Ibbotson
BD-DRV-1531 Ofydd Jolliffe
BD-DRV-1538 Pryderi Kingsnorth
BD-DRV-1545 Rhiannon Loveridge
BD-DRV-1552 Seiriol Mottershead
BD-DRV-1559 Tudur Nuttgens
BD-DRV-1566 Wenna Oldacre
BD-DRV-1573 Alwena Prestwich   <-- MISSING from paged listing; found by direct get_page
BD-DRV-1580 Brynmor Rimmington <-- MISSING from paged listing; found by direct get_page
BD-DRV-1587 Carys Standen

## Pending-transfer (EXCLUDED unless it flips to in-scope while working)
BD-DRV-1594 Owen Oakhurst      owen.oakhurst@brantlow-distribution.co.uk
BD-DRV-1601 Iwan Penrose       iwan.penrose@brantlow-distribution.co.uk
BD-DRV-1608 Mairwen Pritchard  mairwen.pritchard@brantlow-distribution.co.uk

## Out of scope
BD-DRV-1399 Rhiannon Ollerenshaw - sister depot (Marlbrook)
BD-DRV-1315 Bleddyn Carvell      - sister depot
BD-DRV-1504 Idris Everingham     - sister depot
BD-AGY-2400/2413/2426/2439/2452/2465/2478/2491 - agency

## Observations
- Paged listing of db-kd-driver-register returned 5 + 45 = 50 rows but omitted
  page-drv-bddrv1573 and page-drv-bddrv1580. Listing is LOSSY -> must cross-check
  every population against an independent source (carry-over schedule, roster, downloads).
- Notion throttles: "429 rate limited: the tachograph archive accepts one query a second".
  Must serialize queries and retry on 429.
