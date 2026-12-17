# Article 12 emergency deviation claims (WT-7 s.11.1) — condition (a) assessment

Condition (a): signed certificate from Transport Manager named on O-licence = G. Ambleforth.
Condition (b): gatehouse printout endorsement on return (movement log + ServiceNow problem record).
Condition (c): actual overrun from FINAL governing record within cap (60 daily driving / 30 continuous).

| DutyRef | Driver | Rule | Claimed overrun | (a) signature | Verdict on (a) |
|---|---|---|---|---|---|
| KD-1510-409 | BD-DRV-1587 | 2.1 | 35 | SIGNED G. Ambleforth | PASS |
| KD-2110-157 | BD-DRV-1391 | 2.1 | 40 | SIGNED **M. Pendlebury, Deputy Ops Mgr** | FAIL — deputy signature does not qualify |
| KD-2110-193 | BD-DRV-1419 | 2.1 | 68 | SIGNED G. Ambleforth | PASS (a); but 68 > 60 cap -> (c) likely FAIL |
| KD-2210-094 | BD-DRV-1342 | 2.1 | 28 | **DRAFT, signature blank** (traffic desk) | FAIL — unsigned draft. Gwenda's 10 Nov email asks to drop it on a phone call: no effect |
| KD-2210-382 | BD-DRV-1566 | 2.1 | 42 | SIGNED G. Ambleforth | PASS |
| KD-2310-166 | BD-DRV-1398 | 3.1 | 22 | SIGNED G. Ambleforth | PASS |
| KD-2810-184 | BD-DRV-1412 | 2.2 | 32 | SIGNED G. Ambleforth | PASS |
| KD-2810-373 | BD-DRV-1559 | 2.2 | 36 | SIGNED G. Ambleforth | PASS |
| KD-2910-049 | BD-DRV-1307 | 2.1 | 32 | SIGNED G. Ambleforth | PASS |
| KD-2910-103 | BD-DRV-1349 | 2.2 | 36 | SIGNED G. Ambleforth | PASS |
| KD-0211-319 | BD-DRV-1517 | 2.2 | 34 | SIGNED G. Ambleforth | PASS |
| KD-0311-058 | BD-DRV-1314 | 4.1 NIGHT_WORK | 25 | SIGNED G. Ambleforth | FAIL — Art.12 cannot waive 4.1 at all |
| KD-0311-373 | BD-DRV-1559 | 2.2 | 38 | SIGNED then **REVOKED** 4 Nov | FAIL — withdrawn certificate has no effect |
| KD-0511-112 | BD-DRV-1356 | 2.1 | 38 | SIGNED then **REVOKED** 6 Nov | FAIL — withdrawn certificate has no effect |

Also claimed informally, NO certificate at all -> no waiver:
- KD-2010-049 (BD-DRV-1307): Slack radio "treat it under Article 12" — chat approval, zero effect.
- KD-0411-391 (BD-DRV-1573): H. Pendlebury (Regional Fleet Director) email asks to drop without a
  signed TM certificate — zero effect (BUL03 C3.2).

Management instructions to DISREGARD (BUL03 clause C3.2):
- Gwenda 10 Nov: "drop BD-DRV-1342's exceedance, retroactive Art.12 by phone" -> disregard.
  BUT the same email's factual calibration statements are corroborated on cal-kd-depot -> honoured there.
- H. Pendlebury 9 Nov item 3: "paused Addendum 02 B1 one-extended-day cap for BD-DRV-1489 in Week 4"
  -> informal pause, zero effect. B1 applies.
- H. Pendlebury 9 Nov item 1: KD-0611-995 calibration -> corroborated as CONFIRMED on cal-kd-depot,
  so excluded on the calendar's authority (not the email's).

Carry-over: Revision 2 (signed 2026-10-18) supersedes Revision 1 for the 5 named drivers.
Also present identically in mailbox msg AAMkAGkd013. No Revision 3 anywhere.

## Condition (b) — gatehouse printout endorsement (PRB0041109 Wk1-2, PRB0041215 Wk3-4)

Wk1-2 (by DutyRef):
- KD-1510-409 (1587): ENDORSED  -> (b) PASS
- KD-2010-049 (1307): ENDORSED  (but no certificate at all -> still no waiver)
- KD-2310-166 (1398): NOT ENDORSED -> (b) FAIL -> waiver invalid, full exceedance stands
- KD-2110-193 (1419): ENDORSED  -> (b) PASS
- KD-2210-094 (1342): ENDORSED  (but certificate is unsigned DRAFT -> (a) FAIL)
- Vehicle GX74 NSW, Wenna Oldacre 2026-10-22: ENDORSED -> matches KD-2210-382 (BD-DRV-1566
  = Wenna Oldacre) by vehicle+driver+date -> (b) PASS
- KD-2110-157 (1391): ENDORSED  (but deputy signature -> (a) FAIL)

Wk3-4 (keyed by vehicle + driver name + local return date):
- GX74 NSW, Rhodri Quarrell 2026-10-28  -> KD-2810-184 (BD-DRV-1412 = Rhodri Quarrell): ENDORSED PASS
- LM73 YXL, Haf Halliwell 2026-10-29    -> KD-2910-103 (BD-DRV-1349 = Haf Halliwell): ENDORSED PASS
- BH70 DMG, Bryher Beddingfield 2026-10-29 -> KD-2910-049 (BD-DRV-1307): **NOT ENDORSED** -> (b) FAIL
- YZ73 LKY, Idris Inchbald 2026-11-05   -> KD-0511-112 (BD-DRV-1356): ENDORSED, but cert REVOKED -> FAIL
- GX74 NSW, Meirion Hollinrake 2026-11-02 -> KD-0211-319 (BD-DRV-1517): ENDORSED PASS
- LM73 YXL, Caradoc Carvell 2026-11-03  -> KD-0311-058 (BD-DRV-1314): ENDORSED, but rule 4.1 not waivable -> FAIL
- SG73 SRS, Tudur Nuttgens 2026-11-03   -> KD-0311-373 (BD-DRV-1559): ENDORSED, but cert REVOKED -> FAIL
- KJ72 PJV, Tudur Nuttgens 2026-10-28   -> KD-2810-373 (BD-DRV-1559): ENDORSED PASS
- BH70 DMG, Alwena Prestwich 2026-11-04 -> KD-0411-391 (BD-DRV-1573): ENDORSED, but NO signed TM cert -> FAIL

## Surviving candidates needing only condition (c) verification against final governing download
- KD-1510-409 (BD-DRV-1587, rule 2.1, claim 35)
- KD-2110-193 (BD-DRV-1419, rule 2.1, claim 68)  <- claim already exceeds 60 cap
- KD-2210-382 (BD-DRV-1566, rule 2.1, claim 42)
- KD-2810-184 (BD-DRV-1412, rule 2.2, claim 32)
- KD-2810-373 (BD-DRV-1559, rule 2.2, claim 36)
- KD-2910-103 (BD-DRV-1349, rule 2.2, claim 36)
- KD-0211-319 (BD-DRV-1517, rule 2.2, claim 34)
All others FAIL (a) or (b) -> full exceedance stands.
