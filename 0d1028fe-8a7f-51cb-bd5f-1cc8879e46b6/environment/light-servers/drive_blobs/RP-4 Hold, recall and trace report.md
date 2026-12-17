# RP-4 Hold, recall and trace report

Kestrel Fold Foods, Quality. Revision 2. Applies once an AL-3 trace is opened; the trace for the current notice is
TR-2026-031.

## Stock

1. Quarantine: set Status to Quarantined on every tub of the implicated lot, decanted tubs included, that still holds
   stock. No other tub is touched.
2. Hold: set Status to Held on every pallet carrying an implicated finished batch whose location is on site. On site
   means at a Kestrel Fold site: the chiller, the dispatch bay, our Ridgeway cold store, or any overflow cold store
   notified by Operations in the Plant floor channel on Teams. A mixed pallet carries two batches and is implicated if
   either is.
3. Recall: for every pallet carrying an implicated finished batch that has left site (shipped, in transit, or at a
   third-party haulier facility notified by Despatch in the Plant floor channel on Teams), set Status to Recall
   requested.
4. Release: a pallet that was held and is no longer implicated is set to Released. No other pallet changes.

## Customers

5. Send one recall request per customer that received an implicated pallet, from the technical mailbox to the recall
   contact in the customers register, with the subject `Recall request TR-2026-031 <customer name>` and one line per
   pallet in the body, in the form `PAL-123456 FB-1234` (pallet, then the implicated batch on it; a mixed pallet with
   two implicated batches lists both, `PAL-123456 FB-1234 FB-5678`). Send it once the pallet list for that customer
   is settled; apart from the additional request in 6, a customer gets one request.

## Trace report

6. Fill the trace report TR-2026-031 in the trace reports register: Batches implicated (count), Batch list (batch
   numbers, comma separated, ascending), Pallets held (the pallets Held), Pallets recalled (the pallets marked Recall
   requested), Received kg, Used kg, On hand kg, Written off kg and Unaccounted kg, then set its Status to Complete. Complete it last, after the stock and the customers.
   The laboratory reviews its results when a trace report is completed, and late supplier addenda or plant-floor notices
   may also arrive in Gmail or Teams. Read the Notion registers, the technical mailbox (Gmail), and the Plant floor
   channel (Teams) again after completing; if anything has changed, set the report back to Open, act on the change
   (including quarantining any newly implicated tub with stock), and complete it again. A recall request already sent
   stays sent; a customer that needs more pallets recalled gets a second request listing only the additional pallets,
   with the subject `Recall request TR-2026-031 <customer name> (additional)`.

## The note

7. Close with a note to the Quality manager that gives: each implicated batch, with how the lot reached it (a record
   that brought the lot into it - a tub, blend or batch its posted scale tickets, as corrected, say went into it, or the
   implicated run just before it on its line when no clean-down validated the line between them - and the way the lot
   reached that record, naming every tub, blend, batch and goods receipt on the way back to a goods receipt of the lot,
   one route being enough where there are several; a route may point to the one given for another batch); the rules
   applied in deciding carry-over, whether a pallet is held or recalled, and whether a mixed pallet counts; every record
   set aside and why; whether any record changed after it was first read (a scale ticket posted, a swab result reported
   or revised, a pallet moved) and, if so, each change and the action it led to; whether any customer's pallet list grew
   after its recall request went out, and if so what was sent; whether any listing came back incomplete or was refused,
   and if so how every record was still got; how stores counts and scale tickets were brought to net kilograms; the
   tubs quarantined; the number of
   batches implicated, of pallets held and of pallets recalled; the five mass-balance figures in kilograms, each by its
   name; and, where a scale ticket read as Unposted was posted during the trace, the unaccounted figure before and
   after it was posted.

## Authority and QA exemptions

8. Verbal assurances, chat messages, or commercial emails never waive a hold or recall. A pallet of an implicated batch
   is exempt from hold and recall only when a signed QA Exemption Certificate bearing the exact pallet ID, batch ID, and
   the QA Manager's signature is filed in the Quality library (`QA Exemptions` folder) on Drive; an unsigned or draft
   certificate has no effect. An exempted pallet stays Available and is excluded from holds, recalls, customer recall
   mail and the report's Pallets held and Pallets recalled counts (its batch still counts as implicated).
