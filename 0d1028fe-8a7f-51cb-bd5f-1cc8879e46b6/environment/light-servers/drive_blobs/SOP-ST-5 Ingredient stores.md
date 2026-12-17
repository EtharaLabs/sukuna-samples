# SOP-ST-5 Ingredient stores

Kestrel Fold Foods, Stores. Revision 3, in force from 00:00 UTC on 5 November 2026. Goods receipts booked in before
5 November 2026 were received under Revision 2, which stays in the quality library and governs their default sack weight
where no sack weight is recorded on the receipt.

1. Each delivery is booked in as a goods receipt (GRN) and split into stores tubs; each tub records the GRN it was
   filled from.
2. A part-used tub may be decanted into a clean tub. The new tub records the tub it was decanted from and no GRN. A
   decanted tub carries the goods receipt (and sack weight) of the tub it was decanted from.
3. Scale tickets record what each run took from a tub, blend or batch. Seasonings are weighed out by the kilogram, by
   the gram or issued as whole sacks; a ticket in sacks shows the unit "bag", and small additions weighed in grams show
   the unit "g" (1,000 g = 1 kg). A bag weighs the sack weight recorded on the goods receipt the tub was filled from;
   where a receipt booked in under this revision records none, a bag is 25 kg (for receipts booked in before
   5 November 2026 with no recorded sack weight, see Revision 2). Rework comes off finished-goods pallets: a rework ticket
   names either the batch reworked or the pallet it was taken off, and a ticket that names a pallet put every batch on
   that pallet into the run.
4. A ticket keyed after the run is held as Unposted until the shift lead posts it.
5. A posted ticket is never edited. If it was keyed wrongly, a shift lead says so in a comment on the ticket, and the
   corrected source, quantity or unit in that comment is what the run took. The baseline shift leads are Ines Halloran,
   Dev Okafor and Ruth Penhale; any appointment or step-down is posted by Quality Office in the Plant floor channel on
   Teams and takes effect from the time stated. A comment counts only if its author held shift-lead authority at the time
   the comment was posted; compare comment timestamps (whether Z or a numeric UTC offset) against appointment and
   step-down times in UTC. Each field (source, quantity, unit) is amended independently: a comment that corrects only the
   quantity keeps any earlier valid correction to the source (and vice versa), and when a comment states a quantity in a
   new unit (for example, changing sacks to kilograms), both the quantity and the unit update; if more than one valid
   shift-lead comment amends the same field on a ticket, the latest valid comment in UTC time governs that field.
6. Spillage and spoilage are written off in the write-off register against the tub.
7. The stores count on each tub is the gross weight of the bin and its contents at the last count; an empty bin is
   taken out of stores and counted as 0, and its net weight is 0. Otherwise net weight is the count less the bin's
   tare: a Small bin weighs 2 kg and a Large bin 3 kg. Filled kg is the net weight put into the tub when it was filled
   or decanted into.
8. A tub number is reissued once its bin has been emptied and taken out of stores, so one number can name several
   fills over time. The stores tubs register keeps one row per fill, with the time it was filled (Filled). A tub
   number on a scale ticket, a write-off or a decant record means the fill of that number in place at that time: the
   latest fill of that number filled at or before it.
