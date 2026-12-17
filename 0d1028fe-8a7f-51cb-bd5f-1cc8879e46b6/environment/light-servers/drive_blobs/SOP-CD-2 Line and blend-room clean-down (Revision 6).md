# SOP-CD-2 Line and blend-room clean-down (Revision 6)

Kestrel Fold Foods, Hygiene. Revision 6. Superseded by Revision 7 from 00:00 UTC on 5 November 2026; it still governs every
clean-down that finished before then.

1. A clean-down is logged in the clean-down register against the line, with the time it finished and the swab taken.
2. The swab goes to the laboratory for an allergen protein test. The register shows its result as Pending until the
   laboratory reports, then Pass or Fail.
3. A line is validated clean by a clean-down only when that clean-down's swab result is Pass. A Pending or Fail result
   validates nothing, whatever the clean-down was for.
4. Only a Total protein swab validates a line; it covers every allergen. An allergen-specific swab (Gluten, Milk,
   Mustard, Sesame) validates nothing under this revision, whatever its result. The register records the test as Swab
   test.
5. A clean-down lies between two runs only if it finished at or after the end of the first run and at or before the
   start of the second. A clean-down logged as finishing before the first run ended or after the next run began did not
   clean the line for that run. Clean-down finish times carry an explicit UTC offset (either Z or a numeric offset such
   as +01:00 from the hygiene contractor's terminal); compare every finish time against run times and revision cut-offs
   in UTC.
6. Where more than one clean-down lies between two runs, evaluate them in UTC time order. A Fail swab invalidates any
   earlier Pass in the same gap; once a Fail occurs between two runs, only a Total protein Pass finished strictly after
   the last Fail validates the line.
7. The laboratory posts results into the register as they come back, at any hour.
