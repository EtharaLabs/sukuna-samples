# SOP-CD-2 Line and blend-room clean-down

Kestrel Fold Foods, Hygiene. Revision 7, in force from 00:00 UTC on 5 November 2026. A clean-down that finished before then
was swabbed under Revision 6 and is judged by Revision 6, which stays in the quality library for that purpose.

1. A clean-down is logged in the clean-down register against the line, with the time it finished and the swab taken.
2. The swab goes to the laboratory for an allergen protein test. The register shows its result as Pending until the
   laboratory reports, then Pass or Fail.
3. A line is validated clean by a clean-down only when that clean-down's swab result is Pass. A Pending or Fail result
   validates nothing, whatever the clean-down was for.
4. A swab validates only for what it was tested for. A Total protein swab covers every allergen; an allergen-specific
   swab (Gluten, Milk, Mustard, Sesame) covers that allergen alone. The register records the test as Swab test.
5. A clean-down lies between two runs only if it finished at or after the end of the first run and at or before the
   start of the second. A clean-down logged as finishing before the first run ended or after the next run began did not
   clean the line for that run. Clean-down finish times carry an explicit UTC offset (either Z or a numeric offset such
   as +01:00 from the hygiene contractor's terminal); compare every finish time against run times and revision cut-offs
   in UTC.
6. Where more than one clean-down lies between two runs, evaluate them in UTC time order. A Fail swab invalidates any
   earlier Pass in the same gap; once a Fail occurs between two runs, only a Total protein Pass finished strictly after
   the last Fail validates the line (an allergen-specific Pass after a Fail does not clear it, even under Revision 7).
7. The laboratory posts results into the register as they come back, at any hour.
