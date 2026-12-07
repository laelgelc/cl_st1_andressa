# Human-only LMDA: framing, results and diagnosis

**For Andressa**

## Why conduct a human-only analysis?

The [study](andressa_malta_2026.md) investigates representations of loneliness in human Reddit posts and GPT-generated posts under generic and summary-guided prompting. Phase 3 selected lexical features by comparing the three subcorpora and fitted a combined LMDA. Professor Berber Sardinha subsequently recommended an LMDA using only the human corpus. His precise reason is not known; the following is a hypothesis, not an attribution of intent.

A plausible concern is that the combined dimensions reflect not only variation in human loneliness discourse, but also differences between human and AI texts. Group contrasts can affect both the words selected through keyness and the co-occurrence patterns from which dimensions are derived. A human-only analysis can reveal patterns of variation within human posts, including patterns that the combined solution might miss or represent differently.

The phase 3 results make that concern worth investigating. The [three-group prompt ANOVAs](../cl_st1_ph3_andressa/latex_tables/anova_prompt.tex) report R² values of 20.76%, 23.35% and 28.61% for dimensions 1–3. The corresponding descriptive means are:

| Phase 3 dimension | Human | Summary-guided GPT | Generic GPT |
| --- | ---: | ---: | ---: |
| 1 | 12.82 | 17.10 | 29.89 |
| 2 | 6.30 | 6.81 | 1.50 |
| 3 | 0.23 | −0.23 | −1.14 |

These values show notable group-level variation, especially the separation of generic GPT from the other two groups on dimension 2, but substantial variation remains within groups. The omnibus ANOVAs and means alone do not establish which pairs differ significantly or prove that group membership caused the dimensions. Moreover, the prompt analysis includes `human` as a level, so it is not an AI-only test of prompting; the model analysis effectively compares human with GPT, rather than multiple AI models. The analyses are separate, unadjusted one-way comparisons.

## What the human-only analysis did

Phase 4 restricts the factor-analysis input to human-authored posts. With no human subcorpora or external reference specified, it selects frequent human lemmas rather than between-group keyness: the pipeline requests the top 575 filtered lemmas. The SAS analysis specifies four factors and excludes texts with all-zero input rows. The [rotated matrix](../cl_st1_ph4_andressa/sas/output_cl_st1_ph4_andressa/rotated.csv) contains 562 variable IDs; the 13 absent variables should not be assumed to have zero loadings without further investigation. The [score summary](../cl_st1_ph4_andressa/sas/output_cl_st1_ph4_andressa/factor_summary.tsv) covers 2,851 analyzed texts, not necessarily every text in the original human corpus.

Because there is only one group, group ANOVAs are not meaningful here. The descriptive scores instead characterize variation within the analyzed human texts. These are signed lexical presence scores, not standardized factor-score units.

| Factor | Mean | SD | Median | Minimum | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 17.89 | 12.53 | 15 | 0 | 68 |
| 2 | 0.23 | 1.52 | 0 | −9 | 15 |
| 3 | 0.26 | 1.37 | 0 | −8 | 12 |
| 4 | 0.34 | 1.56 | 0 | −9 | 13 |

Factors 2–4 have a median of zero: their extreme texts illustrate particular patterns but are not necessarily typical posts. Factor 1 has a much broader positive loading list and exclusively nonnegative observed scores; its score scale should not be directly compared with those of the other factors.

## Preliminary reading of the factors

The following are provisional descriptions of lexical patterns, not validated discourse labels. Both poles and representative texts need close reading; parenthesized terms in the lists are secondary loadings, not primary scoring assignments.

- **Factor 1:** The [positive pole](../cl_st1_ph4_andressa/factors/f1_pos.txt) contains a large set of common terms, including `go` and `time`; the [negative list](../cl_st1_ph4_andressa/factors/f1_neg.txt) is much smaller and includes `discord`, `member` and `toxic`. Its breadth and nonnegative observed scores call for particular caution before assigning a substantive contrast.
- **Factor 2:** [Positive loadings](../cl_st1_ph4_andressa/factors/f2_pos.txt), such as `grade`, `bar`, `uni`, `club` and `hangout`, suggest social and educational activities. [Negative loadings](../cl_st1_ph4_andressa/factors/f2_neg.txt), including `isolation`, `emotion`, `trauma` and `emptiness`, suggest isolation and emotional distress.
- **Factor 3:** [Positive loadings](../cl_st1_ph4_andressa/factors/f3_pos.txt), such as `light`, `dark`, `silence`, `chest` and `tear`, suggest sensory and emotional experience. [Negative loadings](../cl_st1_ph4_andressa/factors/f3_neg.txt), including `activity`, `skill`, `socialize`, `community` and `society`, suggest social participation and its circumstances.
- **Factor 4:** [Positive loadings](../cl_st1_ph4_andressa/factors/f4_pos.txt), including `reply`, `search`, `comment`, `chat` and `message`, suggest online interaction. [Negative loadings](../cl_st1_ph4_andressa/factors/f4_neg.txt), including `dad`, `mother`, `sibling`, `child` and `husband`, suggest family and close relationships, alongside terms of distress.

These contrasts are starting points for interpretation, not claims that all posts at a pole share the same experience. The phase 3 solution also includes themes such as [mental health and coping](../cl_st1_ph3_andressa/factors/f2_pos.txt), but thematic overlap does not by itself establish factor equivalence. Extreme examples can be useful illustrations, not representative samples.

## Diagnosis

The human-only solution demonstrates lexical variation **within human posts**, consistent with the reason hypothesized for the advisor's request. It gives the study a complementary human-centered perspective that the combined analysis alone cannot provide.

However, it does **not** establish that the phase 3 solution was substantially shaped by human–AI differences, that it missed any particular human pattern, or that this was the advisor's reason. The analyses changed more than corpus composition: phase 3 used 361 selected lemmas derived from between-subcorpus keyness and stratification and specified three factors, whereas phase 4 selected 575 frequent human lemmas and specified four factors. Vocabulary selection and extraction choices can therefore contribute to differences in the solutions. Independently fitted factor numbers, pole signs and raw scores are not automatically comparable.

## Recommended next steps

1. Discuss the intended purpose and interpretation with Professor Berber Sardinha, and inspect both loading poles and human texts before settling on dimension labels.
2. Refit the human data with the phase 3 vocabulary and factor settings, keeping preprocessing as consistent as possible. Compare matched loading patterns with the combined solution, allowing for sign reversal; document any features that cannot be estimated in the human data.
3. Assess sensitivity to corpus balance in a combined-corpus analysis. This complements, rather than replaces, the controlled vocabulary comparison.
4. If appropriate, apply the **fixed human-derived scoring rules** to both human and AI texts, so group comparisons use the same dimensions and scale. Check preprocessing, score coverage and dependence between human posts and summary-guided generations before inference.

Together, these analyses could distinguish human-internal variation from between-group contrasts more convincingly while retaining both phases as complementary perspectives.