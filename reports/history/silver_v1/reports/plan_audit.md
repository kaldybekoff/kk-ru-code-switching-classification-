> Historical experiment. Current results: [human_v2](../../../final_report.md).


# Historical Plan Audit

1 December 2026. This snapshot checks code, data, frozen predictions, metrics and
executed notebooks. Materials do not establish external submission or a completed defense.

The user approved automatic sentiment labels with validation against 100 human
examples, without a second annotator. Under that protocol, experimental deliverables
for Weeks 1–12 were present. Weeks 13–15 had a report, presentation materials and
notebooks; the actual defense was not verified.

The 1,000-row export at the time had 100 human and 900 automatic decisions. Training
used 557 silver rows, CV supplied 475 OOF predictions, and the main human test had
96 decisions from 74 video-disjoint sources: 46 positive, 16 negative and 34 neutral,
with four additional human skips. Source fields were `human` and `reviewer_A` for the test.

Character TF-IDF + LR had macro-F1 0.5639565 and accuracy 57/96=0.59375. No paired
comparison was significant after Holm correction. fastText + LR recognized none of
16 negative comments, compared with eight for character TF-IDF. Density analysis
covered 83 comments; only 11 were high-density.

Automated–human agreement was 62/96 (κ=0.455); human–human agreement was not measured.
Fully manual training labels and a second independent person were not required by
the approved method at that point. Final slide assembly and the actual presentation
remained part of Weeks 13–15. A separate partner comparison would need shared data,
predictions and protocol. No automatic label was presented as human annotation.
