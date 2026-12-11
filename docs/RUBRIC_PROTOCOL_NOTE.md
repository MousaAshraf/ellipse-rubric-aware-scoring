# Rubric implementation clarification (prospective)

Date: 2026-12-11 (review and commit before the first held-out scoring run).

This note supplements the initial PREREGISTRATION.md, which must remain in the repository history. It does not assert that inference has occurred.

## Source
- ELLIPSE Corpus, scrosseye/ELLIPSE-Corpus, revision 710963bbf1acf23a28e40643d9f937d06f047dd4, ELL_Rubrics.docx.
- SHA-256: 0c0ac5dfa6ae89c9c99ffe483c13ea4a57e8152a1472797e1fe361c2c203efdc.
- Crossley et al. (2023), *International Journal of Learner Corpus Research*, 9(2), 248–269, https://doi.org/10.1075/ijlcr.22026.cro; preprint section 2.2, Figure 1, pp. 9–14.
- GitHub README describes the corpus as CC BY 4.0; the challenge brief specifies noncommercial use. This work is for the challenge only; attribute the source and verify applicable terms before any wider redistribution.

## Implementation
The official Word document has a single table containing one holistic criterion and six analytic criteria. It provides 30 analytic level descriptors and a separate glossary of key terms, rather than six individually defined analytic criteria. To avoid inventing definitions, the implementation includes the published glossary verbatim apart from whitespace normalization, as a single identical block in both full and shuffled conditions. The names-only condition omits the glossary and descriptors. The holistic Overall column is excluded throughout. This clarifies the initial protocol's wording about criterion definitions; the effect estimated is the effect of the authentic analytic rubric package (descriptors and glossary), not each component independently.

The five original integer-level descriptors are preserved in meaning. Whitespace is normalized and three visibly split-word layout artifacts are rejoined: Vocabulary level 2 and Conventions levels 1 and 4. These repairs are logged in rubric_metadata.json and applied before creating any condition. The original source checksum and pinned revision preserve auditability. No paraphrases, new descriptors, benchmark examples or essay labels are added.

The half-point output scale matches the averaged human reference labels. Selecting an intermediate score is an operational choice already specified in the pre-registration; the original rubric does not supply nine distinct descriptions.

The shuffled condition uses the preregistered within-criterion fixed-point-free permutation (seed 42), with the mapping saved explicitly as displayed level -> original descriptor level. The same mapping and all shared instructions apply to both models and all runs. This interpretation remains conditional on any clarification from the organizer; if a different manipulation is specified, amend the protocol before scoring held-out essays.

No claims about model accuracy are made here. Technical validation uses only a synthetic text and checks structural equivalence and provenance, not model performance. If an evaluation run has already occurred, do not represent this note as prospective; disclose that timing and separate affected runs.
