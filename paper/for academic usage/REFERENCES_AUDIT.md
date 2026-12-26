# Targeted reference audit

The earlier manuscript metadata concern was resolved by checking primary or authoritative records before revising the bibliography.

- The previous `wang1996` record was not retained. The title *Temporal Databases: Theory, Design, and Implementation* is a 1993 edited volume by Tansel, Clifford, Gadia, Jajodia, Segev, and Snodgrass; `references.bib` now uses that verified record and SIGMOD bibliographic page.
- The physical article *Traveling through time: how does it work?* is retained as Harris 2003, *American Journal of Physics* 71(8), 803--805, DOI `10.1119/1.1574042`.
- The quotient-causality item is separately recorded as Steven G. Harris, *Discrete Group Actions on Spacetimes: Causality Conditions and the Causal Boundary*, arXiv:gr-qc/0310071, dated 14 October 2003. It is not conflated with the AJP article.
- Dirmeier's 2011 arXiv record is cited as a preprint, not as a journal article: *Causal Classification of Conformally Flat Lorentzian Cylinders*, arXiv:1103.5960.

- Einstein's 1905 paper is cited as the source for the inertial-clock proposition: Albert Einstein, *Zur Elektrodynamik bewegter Körper*, *Annalen der Physik* 322(10), 891--921 (1905), DOI `10.1002/andp.19053221004`.
- The fictional case is cited to the official Marvel Studios awards screenplay PDF for *Avengers: Endgame* (2019), pp. 76--78 for the Banner--Ancient One scene; the paper uses the film only as scenario context and does not treat its alternatives as canonical events.
- The IEEE 754-2019 DOI was corrected to `10.1109/IEEESTD.2019.8766229` after checking the IEEE record; the prior `...8766227` suffix was erroneous.
- The bibliography is a targeted, cited-source audit rather than a claim that every non-DOI URL, edition, license, or source locator has been independently authenticated. The author checklist preserves those final verification gates.
- PROV-DM, TimeBench, Generative Agents, Gödel, Hawking, Snodgrass, Pearl, Arratia--Goldstein--Gordon, and Shewchuk are recorded with URLs/DOIs only where checked. No priority, first, SOTA, or exhaustive-literature claim is made.
# Bibliography audit — final cleanup

The submission source no longer uses a blanket `\\nocite` list. A clean build resolves 49 in-text citation keys to 49 bibliography items. The suspected duplicate temporal-glossary records were not cited by the manuscript; they therefore no longer enter the submission bibliography. The distinct 1992 glossary record (`jensen1992`) is retained because it is cited in the text. No reference was substituted or deleted from the source registry solely because it covered a similar topic.

Verification: `goal_cleanup_build2/main.bbl` contains 49 `\\bibitem` entries and the build log contains no undefined-citation or `[?]` diagnostics. DOI/URL fields remain subject to author/source verification where the source record itself is incomplete.
