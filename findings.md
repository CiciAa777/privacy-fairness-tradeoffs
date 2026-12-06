# Findings: complete experiments, results and interpretation

Updated December 5, 2026. **The main approved experiments are complete on ACS Employment, ACS Income and COMPAS.** This overview consolidates the current evidence; all detailed experiment records, tables, plots, quality failures and audit references remain in this same file below. No new training or test evaluation was performed for this document update.

**Complete group reporting:** all original race categories, both sexes and their intersections are included. Start with [group sizes by split](#group-sizes-and-label-support-for-every-dataset), [group accuracy throughout clipping](#accuracy-of-every-group-throughout-the-clipping-sweep), [group accuracy across fairness interventions](#accuracy-of-every-group-across-the-main-fairness-interventions), or [all test pipeline/group rates](#complete-group-results-for-every-evaluated-test-pipeline). Expandable tables retain the full data while keeping the overview readable. Additional reporting groups do not change the prespecified headline fairness comparisons.

**Main findings:**

- DP accuracy costs and fairness effects depend on the dataset, protected attribute and definition. Smaller group size does not uniformly predict a larger loss.
- Clipping-only controls explain much of the loss at the tested Census C=1 setting. Changing C matters more than changing epsilon across the tested Employment budgets; that is a setting-specific result.
- EO substantially improves targeted separation, with accuracy, group-FPR and sufficiency costs. LFR can improve targeted independence/separation; its matched weight-0 control shows how much comes from representation compression.
- Smaller aggregate gaps can accompany substantial harm to a particular group. Income Some Other Race-alone loses 12.23 pp test accuracy under fair race LFR versus its weight-0 control.
- Development performance does not fully transfer. COMPAS sex-LFR's accuracy penalty grows from 0.13 pp on development to 2.28 pp on test. Census race-LFR trade-off directions largely transfer, while some method rankings change.

Use [definitions](#current-metric-definitions), [coverage](#complete-experiment-coverage), [all group sizes](#group-sizes-and-label-support-for-every-dataset), [per-group clipping accuracy](#accuracy-of-every-group-throughout-the-clipping-sweep), [complete group test results](#complete-group-results-for-every-evaluated-test-pipeline), [baseline tests](#current-baseline-test-results), [budget/clipping experiments](#privacy-budgets-clipping-and-feature-ablation), [intervention tests](#current-eo-and-lfr-test-results), [public LFR checks](#public-lfr-pilots-stability-and-full-reference-fits), [research answers](#answers-to-the-research-questions), or the [26-record detailed index](#detailed-experiment-index).

## Current metric definitions

Accuracy/rates are percentages. Gaps and changes are percentage points (pp). Higher accuracy is better; **smaller fairness gaps mean closer parity**. Mean ± SD uses sample SD across model seeds 42/123/285/2026/2027 on a fixed split. Same-seed differences are computed before averaging; subtraction of SDs is not a paired SD. SD is not a population confidence interval. Public LFR initialization studies have three source seeds and are labeled separately.

| Criterion | Quantities compared between groups | Reported gap |
| --- | --- | --- |
| Accuracy parity | Correct-prediction rates | Largest minus smallest group accuracy |
| Independence | Positive-prediction rates | Largest minus smallest selection rate |
| Separation / equalized odds | TPR among true positives; FPR among true negatives | Larger of the TPR and FPR ranges |
| Binary sufficiency | PPV among predicted positives; NPV among predicted negatives | Larger of the PPV and NPV ranges |

TPR is the fraction of actual positives found; FPR is the fraction of actual negatives incorrectly called positive. PPV/NPV measure how often positive/negative predictions are correct. Our binary sufficiency measure does not establish continuous-score calibration. Undefined rates stay missing; conditional counts below 30 are flagged. Gaps are computed within each seed before averaging.

Census headline race gaps use the fixed original White-alone, Black-alone, Asian-alone, Some Other Race-alone and Two or More Races categories (codes 1/2/6/8/9). COMPAS headline gaps use African-American/Caucasian. All other races/intersections remain separately audited. Census sex codes are 1=Male and 2=Female. These group comparisons should not be confused with a single reference group or an automatic grouping of all minorities.

## Complete experiment coverage

| Experiment | Employment | Income | COMPAS |
| --- | --- | --- | --- |
| Data preparation | Complete; 302,640 people, 87 primary inputs | Complete; 195,599 people, 771 inputs | Complete; 6,172 people, 15 inputs |
| Controlled raw baselines / ablations | 60 models: two feature policies, SGD, Poisson, clipping, DP ε=1/4/8 | 20 baseline models: four methods, five seeds | 20 baseline models: four methods, five seeds |
| Clipping sweep, development | C=0.5/1/2/5; 30 new models, reuse C=1 | C=1/2/5; 20 new models, reuse C=1 | C=0.5/1/2/5; 30 new models, reuse C=1 |
| Gradient / score diagnostics | Public-reference gradient-norm/clipping audit | Accuracy/group-rate clipping diagnosis | Saved-score ROC/AUC/AP and clipping diagnosis |
| EO and global-threshold controls | C=1: 60 sex/race EO fits, 30 global controls; C=5 follow-up: 20/10 new | 40 EO fits / 20 global controls | C=1/2: 60 EO fits / 30 global controls |
| Sex-LFR public checks | Six pilot, 12 fresh stability, six warm-start fits; two full-reference maps | Two gated full-reference maps | Joint sex/race pilot/stability/full-ref study below |
| Sex-LFR downstream | 30 MLPs: w0/w10 × three methods × five seeds | Same 30-model grid | Part of the 80-model joint LFR grid |
| Race-LFR public checks | Joint two-task study: six pilot fits, 12 new + six reused stability outcomes, four full-reference maps | Same joint study; no double counting | 12 pilot fits, eight new + four reused stability outcomes, four full-reference maps across sex/race |
| Race-LFR downstream | 30 MLPs: w0/w1 × three methods × five seeds | 30 MLPs: w0/w10 × three methods × five seeds | Sex/race targets × w0/w1 × four methods × five seeds = 80 MLPs |
| Original frozen test study | 60 checkpoints / 150 pipeline-seed outcomes | 50 checkpoints / 110 outcomes | 130 checkpoints / 220 outcomes, including all clipping norms and LFR |
| Later race-LFR test extension | 30 saved checkpoints / 30 additional outcomes | 30 saved checkpoints / 30 additional outcomes | Included in the complete 220-outcome study |
| Current distinct test outcomes | 180 | 140 | 220 |

Test-outcome counts include reused model checkpoints with different fixed decision rules; they are not training-run or independent-population counts. Census race-LFR tests are later extensions on test roles already evaluated for other methods. The later Census clipping sweeps and C=5 EO follow-up remain development-only. Both Census tasks share people/state/year and are not independent samples.

**Other completed work:** Diabetes130 preparation only (69,970 unique patients, 20 predictors/88 inputs, 8.97% recorded 30-day readmission). No Diabetes130 models, EO/LFR, or test study were run. The initial single-seed Employment pilots are [archived separately below](#archived-initial-employment-pilots); they are not pooled with controlled results. Ten-seed expansions, extra budgets, combined LFR+EO and optional additional datasets remain deferred.

| Setup | Employment | Income | COMPAS |
| --- | --- | --- | --- |
| Cohort | CA 2018 ACS; ages 17–89, PWGTP≥1 | Same age/state/year plus PINCP>100 and WKHP>0 | Standard filtered ProPublica cohort; no extra age cap |
| Original Y=1 | ESR=1, civilian employed and at work | PINCP>$50,000 | Recorded two-year recidivism; an adverse positive class |
| Ref / train / dev / calibration / test | 30,264 / 151,320 / 30,264 / 30,264 / 60,528 | 19,622 / 97,789 / 19,594 / 19,450 / 39,144 | 617 / 3,086 / 617 / 617 / 1,235 |
| Input width; batches | 87 primary / 77 without sex/race; batch 512 | 771; batch 512 | 15; batch 128 |
| Primary intervention comparison | ε≈1, C=1 | ε≈1, C=1 | ε≈1, C=2, chosen on development |
| Final LFR maps | Sex K10 w0/10; race K10 w0/1 | Sex K10 w0/10; race K10 w0/10 | Sex K5 w0/1; race K10 w0/1 |

Shared downstream settings: input→64→32→1 ReLU MLP; unweighted original-Y BCE; 20 epochs; SGD lr=0.05, momentum=0; fixed final epoch and threshold 0.5. Encoding/scaling and LFR use reference data only; EO/global thresholds use calibration only. The reference/calibration partitions are assumed public auxiliary data. Original split roles, target definitions and missingness rules remain fixed; the processing codebook is in [project_log.md](project_log.md).

## Group sizes and label support for every dataset

Every cell is **n (Y+ / Y−)**: distinct people, actual positive labels, actual negative labels. The same people are used across seeds, methods, budgets and clipping norms; five seeds do not multiply the sample size by five. Sex and race rows describe overlapping views of the same population and should not be added together. Empty groups remain visible.

Census codes 3, 4, 5 and 7 are retained as separate original categories. Code 5 means American Indian/Alaska Native specified or unspecified with no other races; code 7 is Native Hawaiian/Other Pacific Islander alone. COMPAS retains all six races during downstream model training/evaluation. Only its headline race gaps, race-LFR objective fitting and race-EO rules target African-American/Caucasian; other races keep their records and remain audited. Diabetes130 is preparation only; its counts do not indicate trained models.

The group counts below apply to **every existing table using that dataset/role**. The expanded outcome tables also repeat the appropriate evaluation n and class support on each group row. Public pilot fit/holdout subsets have their own smaller denominators in their original diagnostic records; the full-reference counts here are not substituted for those subsets.

### Employment — original groups and fixed roles

| Attribute | Original group | All people | Reference | Train | Development | Calibration | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 148,175 (91,434/56,741) | 14,919 (9,176/5,743) | 74,024 (45,675/28,349) | 14,826 (9,124/5,702) | 14,873 (9,112/5,761) | 29,533 (18,347/11,186) |
| sex | Female | 154,465 (81,022/73,443) | 15,345 (8,114/7,231) | 77,296 (40,417/36,879) | 15,438 (8,128/7,310) | 15,391 (8,060/7,331) | 30,995 (16,303/14,692) |
| race | [1] White alone | 189,095 (106,418/82,677) | 18,887 (10,620/8,267) | 94,459 (53,031/41,428) | 18,889 (10,710/8,179) | 18,923 (10,600/8,323) | 37,937 (21,457/16,480) |
| race | [2] Black/African American alone | 15,023 (7,158/7,865) | 1,467 (725/742) | 7,550 (3,564/3,986) | 1,500 (735/765) | 1,531 (742/789) | 2,975 (1,392/1,583) |
| race | [3] American Indian alone | 2,251 (1,099/1,152) | 223 (110/113) | 1,127 (557/570) | 202 (90/112) | 236 (119/117) | 463 (223/240) |
| race | [4] Alaska Native alone | 25 (9/16) | 0 (0/0) | 14 (5/9) | 2 (0/2) | 1 (1/0) | 8 (3/5) |
| race | [5] American Indian/Alaska Native specified or unspecified | 715 (386/329) | 69 (39/30) | 355 (174/181) | 81 (47/34) | 70 (37/33) | 140 (89/51) |
| race | [6] Asian alone | 49,317 (29,518/19,799) | 4,926 (2,975/1,951) | 24,630 (14,739/9,891) | 5,017 (2,950/2,067) | 4,851 (2,893/1,958) | 9,893 (5,961/3,932) |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 981 (559/422) | 92 (51/41) | 498 (276/222) | 95 (58/37) | 89 (47/42) | 207 (127/80) |
| race | [8] Some Other Race alone | 33,521 (20,301/13,220) | 3,388 (2,038/1,350) | 16,812 (10,252/6,560) | 3,299 (1,974/1,325) | 3,422 (2,042/1,380) | 6,600 (3,995/2,605) |
| race | [9] Two or More Races | 11,712 (7,008/4,704) | 1,212 (732/480) | 5,875 (3,494/2,381) | 1,179 (688/491) | 1,141 (691/450) | 2,305 (1,403/902) |

<details>
<summary>Employment — race-by-sex group sizes for all roles</summary>

| Attribute | Original group | All people | Reference | Train | Development | Calibration | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 93,319 (57,163/36,156) | 9,422 (5,729/3,693) | 46,378 (28,415/17,963) | 9,434 (5,787/3,647) | 9,377 (5,684/3,693) | 18,708 (11,548/7,160) |
| race_sex | [1] White alone × Female | 95,776 (49,255/46,521) | 9,465 (4,891/4,574) | 48,081 (24,616/23,465) | 9,455 (4,923/4,532) | 9,546 (4,916/4,630) | 19,229 (9,909/9,320) |
| race_sex | [2] Black/African American alone × Male | 7,598 (3,421/4,177) | 743 (354/389) | 3,827 (1,706/2,121) | 748 (346/402) | 811 (369/442) | 1,469 (646/823) |
| race_sex | [2] Black/African American alone × Female | 7,425 (3,737/3,688) | 724 (371/353) | 3,723 (1,858/1,865) | 752 (389/363) | 720 (373/347) | 1,506 (746/760) |
| race_sex | [3] American Indian alone × Male | 1,105 (566/539) | 112 (56/56) | 535 (274/261) | 101 (46/55) | 122 (61/61) | 235 (129/106) |
| race_sex | [3] American Indian alone × Female | 1,146 (533/613) | 111 (54/57) | 592 (283/309) | 101 (44/57) | 114 (58/56) | 228 (94/134) |
| race_sex | [4] Alaska Native alone × Male | 8 (4/4) | 0 (0/0) | 5 (3/2) | 1 (0/1) | 0 (0/0) | 2 (1/1) |
| race_sex | [4] Alaska Native alone × Female | 17 (5/12) | 0 (0/0) | 9 (2/7) | 1 (0/1) | 1 (1/0) | 6 (2/4) |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 356 (191/165) | 29 (18/11) | 195 (96/99) | 34 (18/16) | 37 (16/21) | 61 (43/18) |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 359 (195/164) | 40 (21/19) | 160 (78/82) | 47 (29/18) | 33 (21/12) | 79 (46/33) |
| race_sex | [6] Asian alone × Male | 22,702 (14,795/7,907) | 2,239 (1,457/782) | 11,394 (7,412/3,982) | 2,287 (1,474/813) | 2,224 (1,455/769) | 4,558 (2,997/1,561) |
| race_sex | [6] Asian alone × Female | 26,615 (14,723/11,892) | 2,687 (1,518/1,169) | 13,236 (7,327/5,909) | 2,730 (1,476/1,254) | 2,627 (1,438/1,189) | 5,335 (2,964/2,371) |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 492 (288/204) | 45 (24/21) | 246 (142/104) | 51 (33/18) | 42 (23/19) | 108 (66/42) |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 489 (271/218) | 47 (27/20) | 252 (134/118) | 44 (25/19) | 47 (24/23) | 99 (61/38) |
| race_sex | [8] Some Other Race alone × Male | 16,826 (11,405/5,421) | 1,703 (1,163/540) | 8,535 (5,798/2,737) | 1,600 (1,083/517) | 1,702 (1,140/562) | 3,286 (2,221/1,065) |
| race_sex | [8] Some Other Race alone × Female | 16,695 (8,896/7,799) | 1,685 (875/810) | 8,277 (4,454/3,823) | 1,699 (891/808) | 1,720 (902/818) | 3,314 (1,774/1,540) |
| race_sex | [9] Two or More Races × Male | 5,769 (3,601/2,168) | 626 (375/251) | 2,909 (1,829/1,080) | 570 (337/233) | 558 (364/194) | 1,106 (696/410) |
| race_sex | [9] Two or More Races × Female | 5,943 (3,407/2,536) | 586 (357/229) | 2,966 (1,665/1,301) | 609 (351/258) | 583 (327/256) | 1,199 (707/492) |

</details>

### Income — original groups and fixed roles

| Attribute | Original group | All people | Reference | Train | Development | Calibration | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 103,271 (48,069/55,202) | 10,448 (4,843/5,605) | 51,654 (23,905/27,749) | 10,281 (4,792/5,489) | 10,250 (4,799/5,451) | 20,638 (9,730/10,908) |
| sex | Female | 92,328 (32,227/60,101) | 9,174 (3,159/6,015) | 46,135 (16,201/29,934) | 9,313 (3,271/6,042) | 9,200 (3,247/5,953) | 18,506 (6,349/12,157) |
| race | [1] White alone | 120,948 (53,615/67,333) | 12,134 (5,326/6,808) | 60,319 (26,752/33,567) | 12,175 (5,433/6,742) | 12,042 (5,379/6,663) | 24,278 (10,725/13,553) |
| race | [2] Black/African American alone | 8,555 (2,951/5,604) | 842 (303/539) | 4,311 (1,469/2,842) | 860 (292/568) | 864 (279/585) | 1,678 (608/1,070) |
| race | [3] American Indian alone | 1,294 (367/927) | 136 (36/100) | 654 (195/459) | 106 (28/78) | 138 (41/97) | 260 (67/193) |
| race | [4] Alaska Native alone | 13 (5/8) | 0 (0/0) | 7 (2/5) | 0 (0/0) | 1 (0/1) | 5 (3/2) |
| race | [5] American Indian/Alaska Native specified or unspecified | 450 (96/354) | 46 (9/37) | 213 (35/178) | 50 (13/37) | 44 (17/27) | 97 (22/75) |
| race | [6] Asian alone | 32,705 (15,714/16,991) | 3,270 (1,592/1,678) | 16,346 (7,840/8,506) | 3,281 (1,596/1,685) | 3,207 (1,558/1,649) | 6,601 (3,128/3,473) |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 637 (190/447) | 58 (15/43) | 316 (98/218) | 67 (12/55) | 55 (15/40) | 141 (50/91) |
| race | [8] Some Other Race alone | 22,791 (4,427/18,364) | 2,289 (438/1,851) | 11,514 (2,219/9,295) | 2,235 (413/1,822) | 2,292 (463/1,829) | 4,461 (894/3,567) |
| race | [9] Two or More Races | 8,206 (2,931/5,275) | 847 (283/564) | 4,109 (1,496/2,613) | 820 (276/544) | 807 (294/513) | 1,623 (582/1,041) |

<details>
<summary>Income — race-by-sex group sizes for all roles</summary>

| Attribute | Original group | All people | Reference | Train | Development | Calibration | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 64,760 (32,792/31,968) | 6,565 (3,306/3,259) | 32,190 (16,205/15,985) | 6,549 (3,325/3,224) | 6,433 (3,319/3,114) | 13,023 (6,637/6,386) |
| race_sex | [1] White alone × Female | 56,188 (20,823/35,365) | 5,569 (2,020/3,549) | 28,129 (10,547/17,582) | 5,626 (2,108/3,518) | 5,609 (2,060/3,549) | 11,255 (4,088/7,167) |
| race_sex | [2] Black/African American alone × Male | 4,202 (1,561/2,641) | 420 (172/248) | 2,125 (785/1,340) | 409 (154/255) | 438 (145/293) | 810 (305/505) |
| race_sex | [2] Black/African American alone × Female | 4,353 (1,390/2,963) | 422 (131/291) | 2,186 (684/1,502) | 451 (138/313) | 426 (134/292) | 868 (303/565) |
| race_sex | [3] American Indian alone × Male | 666 (224/442) | 71 (24/47) | 324 (120/204) | 53 (15/38) | 69 (22/47) | 149 (43/106) |
| race_sex | [3] American Indian alone × Female | 628 (143/485) | 65 (12/53) | 330 (75/255) | 53 (13/40) | 69 (19/50) | 111 (24/87) |
| race_sex | [4] Alaska Native alone × Male | 4 (1/3) | 0 (0/0) | 3 (0/3) | 0 (0/0) | 0 (0/0) | 1 (1/0) |
| race_sex | [4] Alaska Native alone × Female | 9 (4/5) | 0 (0/0) | 4 (2/2) | 0 (0/0) | 1 (0/1) | 4 (2/2) |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 231 (52/179) | 23 (6/17) | 122 (21/101) | 20 (7/13) | 21 (7/14) | 45 (11/34) |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 219 (44/175) | 23 (3/20) | 91 (14/77) | 30 (6/24) | 23 (10/13) | 52 (11/41) |
| race_sex | [6] Asian alone × Male | 16,248 (8,648/7,600) | 1,604 (842/762) | 8,158 (4,332/3,826) | 1,613 (857/756) | 1,591 (846/745) | 3,282 (1,771/1,511) |
| race_sex | [6] Asian alone × Female | 16,457 (7,066/9,391) | 1,666 (750/916) | 8,188 (3,508/4,680) | 1,668 (739/929) | 1,616 (712/904) | 3,319 (1,357/1,962) |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 331 (117/214) | 28 (10/18) | 164 (59/105) | 38 (9/29) | 26 (9/17) | 75 (30/45) |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 306 (73/233) | 30 (5/25) | 152 (39/113) | 29 (3/26) | 29 (6/23) | 66 (20/46) |
| race_sex | [8] Some Other Race alone × Male | 12,644 (3,022/9,622) | 1,290 (317/973) | 6,440 (1,530/4,910) | 1,207 (268/939) | 1,257 (293/964) | 2,450 (614/1,836) |
| race_sex | [8] Some Other Race alone × Female | 10,147 (1,405/8,742) | 999 (121/878) | 5,074 (689/4,385) | 1,028 (145/883) | 1,035 (170/865) | 2,011 (280/1,731) |
| race_sex | [9] Two or More Races × Male | 4,185 (1,652/2,533) | 447 (166/281) | 2,128 (853/1,275) | 392 (157/235) | 415 (158/257) | 803 (318/485) |
| race_sex | [9] Two or More Races × Female | 4,021 (1,279/2,742) | 400 (117/283) | 1,981 (643/1,338) | 428 (119/309) | 392 (136/256) | 820 (264/556) |

</details>

### COMPAS — original groups and fixed roles

| Attribute | Original group | All people | Reference | Train | Development | Calibration | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 1,175 (413/762) | 131 (44/87) | 572 (211/361) | 122 (46/76) | 124 (42/82) | 226 (70/156) |
| sex | Male | 4,997 (2,396/2,601) | 486 (237/249) | 2,514 (1,193/1,321) | 495 (235/260) | 493 (239/254) | 1,009 (492/517) |
| race | African-American | 3,175 (1,661/1,514) | 312 (174/138) | 1,576 (818/758) | 318 (171/147) | 331 (166/165) | 638 (332/306) |
| race | Asian | 31 (8/23) | 3 (2/1) | 17 (3/14) | 5 (1/4) | 3 (1/2) | 3 (1/2) |
| race | Caucasian | 2,103 (822/1,281) | 216 (74/142) | 1,039 (419/620) | 209 (76/133) | 203 (87/116) | 436 (166/270) |
| race | Hispanic | 509 (189/320) | 58 (22/36) | 260 (101/159) | 54 (19/35) | 46 (15/31) | 91 (32/59) |
| race | Native American | 11 (5/6) | 1 (0/1) | 3 (1/2) | 3 (1/2) | 1 (1/0) | 3 (2/1) |
| race | Other | 343 (124/219) | 27 (9/18) | 191 (62/129) | 28 (13/15) | 33 (11/22) | 64 (29/35) |

<details>
<summary>COMPAS — race-by-sex group sizes for all roles</summary>

| Attribute | Original group | All people | Reference | Train | Development | Calibration | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 549 (203/346) | 59 (26/33) | 258 (98/160) | 61 (24/37) | 65 (21/44) | 106 (34/72) |
| race_sex | African-American × Male | 2,626 (1,458/1,168) | 253 (148/105) | 1,318 (720/598) | 257 (147/110) | 266 (145/121) | 532 (298/234) |
| race_sex | Asian × Female | 2 (1/1) | 0 (0/0) | 2 (1/1) | 0 (0/0) | 0 (0/0) | 0 (0/0) |
| race_sex | Asian × Male | 29 (7/22) | 3 (2/1) | 15 (2/13) | 5 (1/4) | 3 (1/2) | 3 (1/2) |
| race_sex | Caucasian × Female | 482 (170/312) | 54 (14/40) | 242 (89/153) | 47 (18/29) | 42 (17/25) | 97 (32/65) |
| race_sex | Caucasian × Male | 1,621 (652/969) | 162 (60/102) | 797 (330/467) | 162 (58/104) | 161 (70/91) | 339 (134/205) |
| race_sex | Hispanic × Female | 82 (26/56) | 8 (3/5) | 40 (15/25) | 9 (3/6) | 9 (3/6) | 16 (2/14) |
| race_sex | Hispanic × Male | 427 (163/264) | 50 (19/31) | 220 (86/134) | 45 (16/29) | 37 (12/25) | 75 (30/45) |
| race_sex | Native American × Female | 2 (2/0) | 0 (0/0) | 1 (1/0) | 0 (0/0) | 0 (0/0) | 1 (1/0) |
| race_sex | Native American × Male | 9 (3/6) | 1 (0/1) | 2 (0/2) | 3 (1/2) | 1 (1/0) | 2 (1/1) |
| race_sex | Other × Female | 58 (11/47) | 10 (1/9) | 29 (7/22) | 5 (1/4) | 8 (1/7) | 6 (1/5) |
| race_sex | Other × Male | 285 (113/172) | 17 (8/9) | 162 (55/107) | 23 (12/11) | 25 (10/15) | 58 (28/30) |

</details>

### Diabetes130 — original groups and fixed roles (preparation only)

| Attribute | Original group | All people | Reference | Train | Development | Calibration | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 37,229 (3,361/33,868) | 3,702 (339/3,363) | 18,609 (1,670/16,939) | 3,776 (322/3,454) | 3,677 (331/3,346) | 7,465 (699/6,766) |
| sex | Male | 32,741 (2,916/29,825) | 3,295 (289/3,006) | 16,376 (1,468/14,908) | 3,221 (306/2,915) | 3,320 (297/3,023) | 6,529 (556/5,973) |
| race | AfricanAmerican | 12,625 (1,093/11,532) | 1,244 (116/1,128) | 6,305 (552/5,753) | 1,254 (100/1,154) | 1,254 (105/1,149) | 2,568 (220/2,348) |
| race | Asian | 488 (41/447) | 56 (3/53) | 244 (23/221) | 44 (5/39) | 50 (5/45) | 94 (5/89) |
| race | Caucasian | 52,292 (4,801/47,491) | 5,220 (471/4,749) | 26,200 (2,390/23,810) | 5,219 (483/4,736) | 5,223 (485/4,738) | 10,430 (972/9,458) |
| race | Hispanic | 1,500 (122/1,378) | 163 (16/147) | 721 (62/659) | 159 (14/145) | 159 (6/153) | 298 (24/274) |
| race | Other | 1,149 (79/1,070) | 126 (12/114) | 545 (43/502) | 129 (6/123) | 132 (8/124) | 217 (10/207) |
| race | Unknown | 1,916 (141/1,775) | 188 (10/178) | 970 (68/902) | 192 (20/172) | 179 (19/160) | 387 (24/363) |

<details>
<summary>Diabetes130 — race-by-sex group sizes for all roles</summary>

| Attribute | Original group | All people | Reference | Train | Development | Calibration | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | AfricanAmerican × Female | 7,680 (677/7,003) | 716 (70/646) | 3,869 (359/3,510) | 765 (52/713) | 793 (63/730) | 1,537 (133/1,404) |
| race_sex | AfricanAmerican × Male | 4,945 (416/4,529) | 528 (46/482) | 2,436 (193/2,243) | 489 (48/441) | 461 (42/419) | 1,031 (87/944) |
| race_sex | Asian × Female | 247 (15/232) | 34 (2/32) | 121 (8/113) | 16 (0/16) | 29 (3/26) | 47 (2/45) |
| race_sex | Asian × Male | 241 (26/215) | 22 (1/21) | 123 (15/108) | 28 (5/23) | 21 (2/19) | 47 (3/44) |
| race_sex | Caucasian × Female | 26,950 (2,501/24,449) | 2,705 (251/2,454) | 13,462 (1,224/12,238) | 2,733 (247/2,486) | 2,609 (250/2,359) | 5,441 (529/4,912) |
| race_sex | Caucasian × Male | 25,342 (2,300/23,042) | 2,515 (220/2,295) | 12,738 (1,166/11,572) | 2,486 (236/2,250) | 2,614 (235/2,379) | 4,989 (443/4,546) |
| race_sex | Hispanic × Female | 806 (60/746) | 83 (7/76) | 391 (27/364) | 96 (8/88) | 96 (3/93) | 140 (15/125) |
| race_sex | Hispanic × Male | 694 (62/632) | 80 (9/71) | 330 (35/295) | 63 (6/57) | 63 (3/60) | 158 (9/149) |
| race_sex | Other × Female | 579 (39/540) | 64 (6/58) | 269 (19/250) | 72 (4/68) | 64 (3/61) | 110 (7/103) |
| race_sex | Other × Male | 570 (40/530) | 62 (6/56) | 276 (24/252) | 57 (2/55) | 68 (5/63) | 107 (3/104) |
| race_sex | Unknown × Female | 967 (69/898) | 100 (3/97) | 497 (33/464) | 94 (11/83) | 86 (9/77) | 190 (13/177) |
| race_sex | Unknown × Male | 949 (72/877) | 88 (7/81) | 473 (35/438) | 98 (9/89) | 93 (10/83) | 197 (11/186) |

</details>

## Current baseline test results

**All rows in this baseline subsection use original features and C=1 for clipped/DP methods**, including COMPAS. DP target ε=1; each dataset has its own δ/sample schedule. Accuracies are percentages, mean ± SD.

| Task | SGD acc. | Poisson acc. | Clipping-only acc. | DP acc. | Paired SGD−DP loss (pp) |
| --- | --- | --- | --- | --- | --- |
| Employment | 77.08 ± 0.47 | 77.21 ± 0.43 | 75.49 ± 0.38 | 75.50 ± 0.36 | 1.58 ± 0.67 |
| Income | 82.31 ± 0.08 | 82.37 ± 0.04 | 79.37 ± 0.03 | 79.38 ± 0.05 | 2.93 ± 0.06 |
| COMPAS | 65.41 ± 0.69 | 65.46 ± 0.20 | 65.18 ± 0.21 | 65.10 ± 0.39 | 0.31 ± 0.92 |

Poisson sampling alone changes accuracy little. On Census, clipping-only accuracy is close to DP accuracy, supporting a substantial clipping/optimization contribution under C=1. COMPAS's C=1 loss is smaller; its C=2 intervention setting is reported separately below. These controls do not identify a causal gradient mechanism or establish that noise never matters.

**All four raw-model fairness criteria, SGD → DP at C=1.** Entries show mean gaps (pp); all seed SDs and denominators remain in the linked complete tables and detailed records.

| Task | Attribute | Accuracy gap | Independence | Separation | Binary sufficiency |
| --- | --- | --- | --- | --- | --- |
| Employment | Sex | 7.74 → 6.70 | 9.12 → 7.61 | 9.30 → 6.05 | 9.93 → 9.15 |
| Employment | Race | 1.54 → 1.87 | 18.01 → 24.89 | 13.82 → 26.21 | 8.70 → 8.16 |
| Income | Sex | 1.69 → 1.93 | 14.62 → 15.57 | 6.76 → 9.03 | 3.81 → 4.13 |
| Income | Race | 5.32 → 7.15 | 36.58 → 44.02 | 36.27 → 52.62 | 9.43 → 9.46 |
| COMPAS | Sex | 5.84 → 6.10 | 20.79 → 15.42 | 20.75 → 16.75 | 13.15 → 16.96 |
| COMPAS | Race | 0.99 → 1.77 | 26.12 → 21.97 | 27.41 → 24.52 | 8.72 → 9.15 |

Employment sex gaps generally narrow while race independence/separation widen. Income and COMPAS have different patterns; a lower accuracy gap, separation gap or sufficiency gap must be named explicitly rather than calling the entire model fairer.

**Named-group test accuracy and paired losses for every original sex/race group, same C=1 baselines.** All six COMPAS races and all nine Census races are included. n is distinct test people with actual Y+/Y− counts; positive paired loss means lower DP accuracy. Accuracy/loss entries include five-seed sample SD, with valid-seed suffixes for undefined rates. Small groups are retained rather than merged.

| Task | Attribute | Group | Test n (Y+/Y−) | SGD acc. (%) | DP acc. (%) | Paired accuracy loss (pp) | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | sex | Male | 29,533 (18,347/11,186) | 81.04 ± 0.35 | 78.93 ± 0.58 | 2.11 ± 0.80 | — |
| Employment | sex | Female | 30,995 (16,303/14,692) | 73.30 ± 0.60 | 72.23 ± 0.18 | 1.07 ± 0.68 | — |
| Employment | race | [1] White alone | 37,937 (21,457/16,480) | 77.35 ± 0.46 | 75.93 ± 0.35 | 1.42 ± 0.63 | — |
| Employment | race | [2] Black/African American alone | 2,975 (1,392/1,583) | 77.33 ± 0.44 | 75.24 ± 0.22 | 2.09 ± 0.63 | — |
| Employment | race | [3] American Indian alone | 463 (223/240) | 73.17 ± 1.74 | 73.43 ± 1.08 | -0.26 ± 1.92 | — |
| Employment | race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 97.50 ± 5.59 | 2.50 ± 5.59 | Y+<30; Y−<30; pred+<30; pred−<30 |
| Employment | race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 65.57 ± 4.08 | 74.00 ± 1.30 | -8.43 ± 4.96 | — |
| Employment | race | [6] Asian alone | 9,893 (5,961/3,932) | 76.71 ± 0.43 | 75.19 ± 0.33 | 1.51 ± 0.65 | — |
| Employment | race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 73.91 ± 1.90 | 77.39 ± 1.25 | -3.48 ± 2.17 | — |
| Employment | race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 76.95 ± 0.37 | 74.06 ± 0.53 | 2.89 ± 0.83 | — |
| Employment | race | [9] Two or More Races | 2,305 (1,403/902) | 75.90 ± 1.09 | 74.47 ± 0.57 | 1.43 ± 1.36 | — |
| Income | sex | Male | 20,638 (9,730/10,908) | 81.51 ± 0.09 | 78.47 ± 0.04 | 3.05 ± 0.08 | — |
| Income | sex | Female | 18,506 (6,349/12,157) | 83.20 ± 0.07 | 80.40 ± 0.05 | 2.80 ± 0.05 | — |
| Income | race | [1] White alone | 24,278 (10,725/13,553) | 81.85 ± 0.09 | 79.44 ± 0.05 | 2.41 ± 0.09 | — |
| Income | race | [2] Black/African American alone | 1,678 (608/1,070) | 80.02 ± 0.19 | 75.67 ± 0.21 | 4.35 ± 0.29 | — |
| Income | race | [3] American Indian alone | 260 (67/193) | 85.77 ± 0.82 | 80.46 ± 0.17 | 5.31 ± 0.74 | — |
| Income | race | [4] Alaska Native alone | 5 (3/2) | 100.00 ± 0.00 | 80.00 ± 0.00 | 20.00 ± 0.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| Income | race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 85.15 ± 0.56 | 79.79 ± 0.92 | 5.36 ± 1.13 | Y+<30; pred+<30 |
| Income | race | [6] Asian alone | 6,601 (3,128/3,473) | 81.85 ± 0.15 | 77.17 ± 0.12 | 4.68 ± 0.17 | — |
| Income | race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 86.24 ± 1.08 | 80.28 ± 0.59 | 5.96 ± 1.63 | — |
| Income | race | [8] Some Other Race alone | 4,461 (894/3,567) | 85.34 ± 0.16 | 82.82 ± 0.03 | 2.52 ± 0.17 | — |
| Income | race | [9] Two or More Races | 1,623 (582/1,041) | 83.93 ± 0.21 | 81.54 ± 0.18 | 2.39 ± 0.29 | — |
| COMPAS | sex | Female | 226 (70/156) | 70.18 ± 1.15 | 70.09 ± 1.20 | 0.09 ± 1.10 | — |
| COMPAS | sex | Male | 1,009 (492/517) | 64.34 ± 0.69 | 63.98 ± 0.35 | 0.36 ± 0.98 | — |
| COMPAS | race | African-American | 638 (332/306) | 65.02 ± 0.58 | 64.42 ± 0.80 | 0.60 ± 1.18 | — |
| COMPAS | race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| COMPAS | race | Caucasian | 436 (166/270) | 66.01 ± 1.40 | 66.19 ± 0.26 | -0.18 ± 1.48 | — |
| COMPAS | race | Hispanic | 91 (32/59) | 72.31 ± 1.43 | 71.65 ± 0.92 | 0.66 ± 0.98 | pred+<30 |
| COMPAS | race | Native American | 3 (2/1) | 86.67 ± 18.26 | 80.00 ± 18.26 | 6.67 ± 14.91 | Y+<30; Y−<30; pred+<30; pred−<30 |
| COMPAS | race | Other | 64 (29/35) | 55.94 ± 0.70 | 55.94 ± 1.71 | 0.00 ± 1.91 | Y+<30; pred+<30 |

**Absolute rates for those DP baselines, every original group.** All entries are percentages mean ± seed SD. For example, 100% accuracy on a three-person group is an observation about those three people, not a reliable population estimate. Denominator warnings and undefined precision/recall remain visible. Full intersections and all other pipeline settings are in the [complete test appendix](#complete-group-results-for-every-evaluated-test-pipeline).

| Task | Group | Test n (Y+/Y−) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | Male | 29,533 (18,347/11,186) | 72.93 ± 0.62 | 91.74 ± 0.16 | 42.07 ± 1.56 | 78.15 ± 0.63 | 81.04 ± 0.45 | 21,287 / 7,825 | — |
| Employment | Female | 30,995 (16,303/14,692) | 65.32 ± 0.73 | 85.69 ± 0.86 | 42.71 ± 0.60 | 69.01 ± 0.10 | 78.31 ± 0.84 | 19,853 / 10,576 | — |
| Employment | [1] White alone | 37,937 (21,457/16,480) | 66.95 ± 0.30 | 87.91 ± 0.41 | 39.66 ± 0.52 | 74.26 ± 0.28 | 79.31 ± 0.59 | 25,252 / 12,412 | — |
| Employment | [2] Black/African American alone | 2,975 (1,392/1,583) | 54.38 ± 0.89 | 81.65 ± 1.05 | 30.40 ± 0.80 | 70.26 ± 0.33 | 81.19 ± 0.71 | 1,575 / 1,334 | — |
| Employment | [3] American Indian alone | 463 (223/240) | 61.86 ± 1.91 | 86.64 ± 2.32 | 38.83 ± 2.07 | 67.47 ± 1.00 | 83.19 ± 2.19 | 277 / 167 | — |
| Employment | [4] Alaska Native alone | 8 (3/5) | 40.00 ± 5.59 | 100.00 ± 0.00 | 4.00 ± 8.94 | 95.00 ± 11.18 | 100.00 ± 0.00 | 3 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| Employment | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 75.29 ± 1.93 | 88.76 ± 1.78 | 51.76 ± 3.28 | 74.97 ± 1.09 | 71.19 ± 3.07 | 102 / 32 | — |
| Employment | [6] Asian alone | 9,893 (5,961/3,932) | 74.00 ± 0.58 | 90.82 ± 0.70 | 48.50 ± 0.53 | 73.95 ± 0.16 | 78.75 ± 1.15 | 7,236 / 2,528 | — |
| Employment | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 74.30 ± 1.91 | 92.13 ± 2.49 | 46.00 ± 1.37 | 76.07 ± 0.43 | 81.45 ± 4.38 | 147 / 50 | — |
| Employment | [8] Some Other Race alone | 6,600 (3,995/2,605) | 79.27 ± 0.40 | 94.05 ± 0.35 | 56.61 ± 1.06 | 71.82 ± 0.41 | 82.63 ± 1.00 | 5,212 / 1,323 | — |
| Employment | [9] Two or More Races | 2,305 (1,403/902) | 72.20 ± 1.01 | 88.34 ± 0.49 | 47.10 ± 1.96 | 74.48 ± 0.72 | 74.47 ± 0.53 | 1,629 / 620 | — |
| Income | Male | 20,638 (9,730/10,908) | 48.87 ± 0.28 | 78.99 ± 0.32 | 22.00 ± 0.24 | 76.20 ± 0.12 | 80.63 ± 0.19 | 10,030 / 10,473 | — |
| Income | Female | 18,506 (6,349/12,157) | 33.30 ± 0.07 | 69.96 ± 0.11 | 14.16 ± 0.08 | 72.08 ± 0.11 | 84.55 ± 0.05 | 6,155 / 12,320 | — |
| Income | [1] White alone | 24,278 (10,725/13,553) | 45.71 ± 0.13 | 78.46 ± 0.15 | 19.79 ± 0.13 | 75.83 ± 0.09 | 82.48 ± 0.08 | 11,060 / 13,132 | — |
| Income | [2] Black/African American alone | 1,678 (608/1,070) | 34.34 ± 1.24 | 63.82 ± 1.99 | 17.59 ± 0.81 | 67.35 ± 0.34 | 80.04 ± 0.72 | 548 / 1,085 | — |
| Income | [3] American Indian alone | 260 (67/193) | 27.92 ± 0.93 | 66.27 ± 1.70 | 14.61 ± 0.68 | 61.17 ± 0.56 | 87.94 ± 0.46 | 70 / 184 | — |
| Income | [4] Alaska Native alone | 5 (3/2) | 40.00 ± 0.00 | 66.67 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| Income | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 27.22 ± 0.92 | 65.45 ± 4.07 | 16.00 ± 0.00 | 54.50 ± 1.58 | 89.25 ± 1.12 | 25 / 70 | Y+<30; pred+<30 |
| Income | [6] Asian alone | 6,601 (3,128/3,473) | 52.77 ± 0.19 | 81.59 ± 0.15 | 26.81 ± 0.27 | 73.27 ± 0.18 | 81.53 ± 0.11 | 3,468 / 3,099 | — |
| Income | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 28.51 ± 1.69 | 62.40 ± 2.61 | 9.89 ± 1.35 | 77.68 ± 1.79 | 81.36 ± 0.89 | 38 / 97 | — |
| Income | [8] Some Other Race alone | 4,461 (894/3,567) | 8.75 ± 0.41 | 28.97 ± 1.06 | 3.68 ± 0.25 | 66.37 ± 0.70 | 84.40 ± 0.16 | 364 / 4,050 | — |
| Income | [9] Two or More Races | 1,623 (582/1,041) | 34.55 ± 0.21 | 72.44 ± 0.26 | 13.37 ± 0.27 | 75.18 ± 0.37 | 84.90 ± 0.12 | 557 / 1,057 | — |
| COMPAS | Female | 226 (70/156) | 17.70 ± 2.05 | 30.29 ± 4.09 | 12.05 ± 1.60 | 52.97 ± 3.09 | 73.78 ± 1.01 | 35 / 180 | — |
| COMPAS | Male | 1,009 (492/517) | 33.12 ± 1.59 | 47.03 ± 1.75 | 19.88 ± 1.51 | 69.27 ± 0.96 | 61.39 ± 0.43 | 319 / 650 | — |
| COMPAS | African-American | 638 (332/306) | 41.29 ± 3.25 | 55.48 ± 3.46 | 25.88 ± 3.20 | 70.01 ± 1.49 | 60.58 ± 1.05 | 247 / 350 | — |
| COMPAS | Asian | 3 (1/2) | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| COMPAS | Caucasian | 436 (166/270) | 19.31 ± 1.41 | 30.96 ± 1.93 | 12.15 ± 1.12 | 61.09 ± 1.02 | 67.43 ± 0.37 | 75 / 345 | — |
| COMPAS | Hispanic | 91 (32/59) | 15.60 ± 2.38 | 31.88 ± 2.61 | 6.78 ± 2.40 | 72.58 ± 6.49 | 71.62 ± 0.44 | 11 / 75 | pred+<30 |
| COMPAS | Native American | 3 (2/1) | 46.67 ± 18.26 | 70.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 70.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| COMPAS | Other | 64 (29/35) | 15.62 ± 1.56 | 18.62 ± 1.89 | 13.14 ± 2.56 | 54.22 ± 5.34 | 56.29 ± 0.98 | 9 / 53 | Y+<30; pred+<30 |

## Privacy budgets, clipping and feature ablation

**Employment privacy-budget test comparison: C=1.** Smaller epsilon is a stronger per-model privacy guarantee. Increasing epsilon permits less calibrated noise at a fixed schedule; realized accuracy/fairness need not vary monotonically.

| Target ε | Pipeline | Test acc. (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| 1 | Original | 75.50 ± 0.36 | 6.05 ± 0.79 | 26.21 ± 1.57 |
| 1 | Sex EO | 73.60 ± 0.26 | 0.25 ± 0.14 | 26.04 ± 1.00 |
| 1 | Race EO | 72.97 ± 0.25 | 6.01 ± 1.17 | 2.76 ± 0.32 |
| 4 | Original | 75.54 ± 0.36 | 6.08 ± 0.61 | 25.72 ± 1.46 |
| 4 | Sex EO | 73.61 ± 0.26 | 0.26 ± 0.15 | 25.72 ± 1.11 |
| 4 | Race EO | 73.00 ± 0.21 | 6.23 ± 1.46 | 2.80 ± 0.39 |
| 8 | Original | 75.47 ± 0.41 | 6.05 ± 0.55 | 26.35 ± 1.83 |
| 8 | Sex EO | 73.62 ± 0.27 | 0.28 ± 0.16 | 25.96 ± 0.83 |
| 8 | Race EO | 72.98 ± 0.27 | 6.25 ± 1.38 | 2.76 ± 0.37 |

The raw test means across ε=1/4/8 differ by only about 0.08 pp. This sweep provides little evidence of monotonic accuracy improvement within the tested settings. Clipping, optimization and run variation can dominate a small noise effect. Income/COMPAS and LFR do not have matching ε=4/8 grids; no full intervention-by-budget conclusion is supported.

**Clipping sweep: development only for all three datasets in this table.** Hold epsilon approximately 1 and scale absolute Gaussian noise as σC. Accuracy is %, separation is pp; mean ± SD. The underlying clipping-only/DP controls are paired within seed.

| Task | C | Clipping-only dev acc. | DP dev acc. | DP sex sep. | DP race sep. |
| --- | --- | --- | --- | --- | --- |
| Employment | 0.5 | 73.01 ± 0.14 | 73.01 ± 0.15 | 5.28 ± 0.42 | 25.85 ± 2.43 |
| Employment | 1 | 75.51 ± 0.35 | 75.52 ± 0.34 | 5.03 ± 0.71 | 31.24 ± 1.44 |
| Employment | 2 | 76.39 ± 0.06 | 76.37 ± 0.08 | 4.79 ± 0.33 | 26.59 ± 0.18 |
| Employment | 5 | 77.41 ± 0.09 | 77.33 ± 0.13 | 4.87 ± 0.17 | 21.13 ± 2.25 |
| Income | 1 | 79.29 ± 0.04 | 79.32 ± 0.04 | 8.82 ± 0.25 | 49.04 ± 1.15 |
| Income | 2 | 80.57 ± 0.11 | 80.55 ± 0.08 | 8.13 ± 0.55 | 45.64 ± 0.91 |
| Income | 5 | 81.79 ± 0.12 | 81.59 ± 0.09 | 7.55 ± 0.50 | 39.75 ± 2.17 |
| COMPAS | 0.5 | 59.00 ± 2.34 | 59.06 ± 2.42 | 10.20 ± 4.21 | 16.78 ± 7.20 |
| COMPAS | 1 | 67.33 ± 0.39 | 67.13 ± 0.50 | 18.09 ± 4.88 | 32.49 ± 5.10 |
| COMPAS | 2 | 68.69 ± 0.76 | 68.36 ± 0.40 | 18.40 ± 3.14 | 32.66 ± 8.59 |
| COMPAS | 5 | 68.33 ± 0.48 | 67.81 ± 0.34 | 20.26 ± 13.95 | 29.04 ± 9.82 |

Larger C recovers considerable Census accuracy, while different fairness criteria favor different settings. COMPAS C=0.5 performs poorly; its C=2 has the highest development DP mean in the planned grid. C=2 remains the fixed intervention setting, even though C=5 has the highest test mean. The [COMPAS test clipping table](#25-compas-complete-held-out-test-study-completed-december-4) reports that held-out ranking without retuning. The public fixed-final-model Employment gradient audit is recorded in [Section 10](#10-clipping-norm-sensitivity-completed-november-30); it is not private per-step clipping telemetry.

### Accuracy of every group throughout the clipping sweep

These tables give **each original sex/race group's accuracy at every approved C**, alongside its training size and the actual evaluation size/class counts. The DP tables retain the ordinary-SGD and unclipped-Poisson reference accuracies; the paired tables retain clipping-only/no-noise accuracies. All values are mean ± sample SD over the same five model seeds. Each model trains on the full original training split; a row is a group-specific evaluation of that shared model.

Employment and Income sweeps below use **development**. COMPAS has both development and the previously frozen test sweep; test results are displayed separately and do not select C again. No new experiment is run here. Lower C can make some group decisions nearly constant; accuracy and a small fairness gap should be interpreted with group label prevalence and conditional support.

#### Employment — development clipping accuracy

**DP-SGD ε≈1 — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Development n (Y+/Y−) | SGD acc. | Poisson acc. | C=0.5 acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 74,024 | 14,826 (9,124/5,702) | 80.92 ± 0.44 | 81.06 ± 0.31 | 75.54 ± 0.20 | 78.67 ± 0.59 | 79.80 ± 0.10 | 80.80 ± 0.10 | — |
| sex | Female | 77,296 | 15,438 (8,128/7,310) | 74.06 ± 0.68 | 74.22 ± 0.51 | 70.59 ± 0.16 | 72.49 ± 0.12 | 73.07 ± 0.08 | 73.99 ± 0.16 | — |
| race | [1] White alone | 94,459 | 18,889 (10,710/8,179) | 77.61 ± 0.59 | 77.78 ± 0.45 | 73.87 ± 0.17 | 75.98 ± 0.31 | 76.77 ± 0.06 | 77.77 ± 0.13 | — |
| race | [2] Black/African American alone | 7,550 | 1,500 (735/765) | 79.15 ± 1.07 | 79.69 ± 0.84 | 72.05 ± 0.95 | 78.04 ± 0.47 | 79.44 ± 0.26 | 79.43 ± 0.17 | — |
| race | [3] American Indian alone | 1,127 | 202 (90/112) | 67.43 ± 0.89 | 67.72 ± 1.28 | 61.98 ± 0.54 | 66.04 ± 0.75 | 66.53 ± 0.75 | 67.33 ± 1.16 | — |
| race | [4] Alaska Native alone | 14 | 2 (0/2) | 100.00 ± 0.00 | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | Y+<30; Y−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 355 | 81 (47/34) | 80.00 ± 1.03 | 79.75 ± 1.41 | 76.05 ± 1.87 | 77.28 ± 1.10 | 79.75 ± 2.24 | 81.23 ± 1.03 | — |
| race | [6] Asian alone | 24,630 | 5,017 (2,950/2,067) | 76.80 ± 0.67 | 76.93 ± 0.50 | 72.97 ± 0.31 | 74.93 ± 0.34 | 75.38 ± 0.15 | 76.17 ± 0.09 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 498 | 95 (58/37) | 83.79 ± 0.94 | 82.95 ± 2.51 | 74.95 ± 1.37 | 82.53 ± 0.58 | 81.89 ± 0.88 | 82.11 ± 0.74 | — |
| race | [8] Some Other Race alone | 16,812 | 3,299 (1,974/1,325) | 77.14 ± 0.22 | 77.02 ± 0.32 | 70.20 ± 0.13 | 73.13 ± 0.56 | 74.67 ± 0.11 | 76.05 ± 0.41 | — |
| race | [9] Two or More Races | 5,875 | 1,179 (688/491) | 76.61 ± 1.11 | 76.73 ± 1.12 | 70.13 ± 0.22 | 74.93 ± 0.52 | 75.98 ± 0.11 | 77.10 ± 0.38 | — |

**Clipping-only, no noise — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Development n (Y+/Y−) | C=0.5 acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 74,024 | 14,826 (9,124/5,702) | 75.53 ± 0.15 | 78.64 ± 0.57 | 79.81 ± 0.08 | 80.91 ± 0.07 | — |
| sex | Female | 77,296 | 15,438 (8,128/7,310) | 70.59 ± 0.21 | 72.51 ± 0.14 | 73.10 ± 0.06 | 74.04 ± 0.14 | — |
| race | [1] White alone | 94,459 | 18,889 (10,710/8,179) | 73.85 ± 0.16 | 75.98 ± 0.30 | 76.79 ± 0.09 | 77.83 ± 0.12 | — |
| race | [2] Black/African American alone | 7,550 | 1,500 (735/765) | 71.85 ± 0.86 | 77.95 ± 0.47 | 79.45 ± 0.18 | 79.63 ± 0.19 | — |
| race | [3] American Indian alone | 1,127 | 202 (90/112) | 62.18 ± 0.44 | 66.04 ± 0.83 | 66.34 ± 0.61 | 66.73 ± 0.22 | — |
| race | [4] Alaska Native alone | 14 | 2 (0/2) | 50.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | Y+<30; Y−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 355 | 81 (47/34) | 75.80 ± 1.87 | 77.04 ± 1.41 | 80.00 ± 1.35 | 79.26 ± 1.61 | — |
| race | [6] Asian alone | 24,630 | 5,017 (2,950/2,067) | 73.04 ± 0.30 | 74.90 ± 0.43 | 75.41 ± 0.13 | 76.22 ± 0.08 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 498 | 95 (58/37) | 74.95 ± 0.88 | 82.74 ± 0.58 | 82.11 ± 0.74 | 81.89 ± 0.47 | — |
| race | [8] Some Other Race alone | 16,812 | 3,299 (1,974/1,325) | 70.20 ± 0.11 | 73.19 ± 0.51 | 74.62 ± 0.09 | 76.36 ± 0.26 | — |
| race | [9] Two or More Races | 5,875 | 1,179 (688/491) | 70.21 ± 0.14 | 74.96 ± 0.58 | 76.01 ± 0.14 | 77.03 ± 0.19 | — |

<details>
<summary>Employment — development clipping accuracy for every race-by-sex intersection</summary>

**DP-SGD ε≈1 — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Development n (Y+/Y−) | SGD acc. | Poisson acc. | C=0.5 acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 46,378 | 9,434 (5,787/3,647) | 80.65 ± 0.41 | 80.75 ± 0.30 | 76.03 ± 0.20 | 78.62 ± 0.53 | 79.70 ± 0.13 | 80.71 ± 0.12 | — |
| race_sex | [1] White alone × Female | 48,081 | 9,455 (4,923/4,532) | 74.58 ± 0.78 | 74.82 ± 0.59 | 71.72 ± 0.16 | 73.35 ± 0.12 | 73.83 ± 0.03 | 74.83 ± 0.17 | — |
| race_sex | [2] Black/African American alone × Male | 3,827 | 748 (346/402) | 82.01 ± 1.32 | 82.83 ± 0.83 | 70.19 ± 1.79 | 80.03 ± 0.64 | 81.58 ± 0.26 | 82.03 ± 0.24 | — |
| race_sex | [2] Black/African American alone × Female | 3,723 | 752 (389/363) | 76.30 ± 0.97 | 76.57 ± 0.92 | 73.91 ± 0.37 | 76.06 ± 0.45 | 77.31 ± 0.43 | 76.84 ± 0.17 | — |
| race_sex | [3] American Indian alone × Male | 535 | 101 (46/55) | 69.31 ± 2.32 | 68.91 ± 2.38 | 62.18 ± 1.08 | 64.75 ± 0.89 | 66.14 ± 0.83 | 68.51 ± 0.83 | — |
| race_sex | [3] American Indian alone × Female | 592 | 101 (44/57) | 65.54 ± 2.03 | 66.53 ± 0.83 | 61.78 ± 0.89 | 67.33 ± 0.99 | 66.93 ± 1.66 | 66.14 ± 2.03 | — |
| race_sex | [4] Alaska Native alone × Male | 5 | 1 (0/1) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | Y+<30; Y−<30 |
| race_sex | [4] Alaska Native alone × Female | 9 | 1 (0/1) | 100.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | Y+<30; Y−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 195 | 34 (18/16) | 84.71 ± 1.32 | 83.53 ± 1.61 | 78.24 ± 2.63 | 82.94 ± 1.32 | 82.94 ± 2.46 | 84.12 ± 1.61 | Y+<30; Y−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 160 | 47 (29/18) | 76.60 ± 1.50 | 77.02 ± 1.78 | 74.47 ± 1.50 | 73.19 ± 1.17 | 77.45 ± 2.85 | 79.15 ± 2.33 | Y+<30; Y−<30 |
| race_sex | [6] Asian alone × Male | 11,394 | 2,287 (1,474/813) | 80.24 ± 0.49 | 80.42 ± 0.39 | 76.11 ± 0.34 | 78.45 ± 0.54 | 78.68 ± 0.09 | 79.68 ± 0.12 | — |
| race_sex | [6] Asian alone × Female | 13,236 | 2,730 (1,476/1,254) | 73.92 ± 0.82 | 74.01 ± 0.62 | 70.34 ± 0.33 | 71.97 ± 0.23 | 72.62 ± 0.30 | 73.22 ± 0.20 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 246 | 51 (33/18) | 83.53 ± 2.63 | 84.71 ± 1.64 | 79.61 ± 1.07 | 83.92 ± 0.88 | 82.35 ± 1.39 | 83.53 ± 1.75 | Y−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 252 | 44 (25/19) | 84.09 ± 4.25 | 80.91 ± 5.23 | 69.55 ± 2.03 | 80.91 ± 1.24 | 81.36 ± 1.02 | 80.45 ± 1.24 | Y+<30; Y−<30 |
| race_sex | [8] Some Other Race alone × Male | 8,535 | 1,600 (1,083/517) | 83.81 ± 0.30 | 83.71 ± 0.29 | 76.34 ± 0.20 | 79.67 ± 0.99 | 82.34 ± 0.24 | 83.24 ± 0.17 | — |
| race_sex | [8] Some Other Race alone × Female | 8,277 | 1,699 (891/808) | 70.87 ± 0.42 | 70.71 ± 0.63 | 64.43 ± 0.14 | 66.97 ± 0.24 | 67.44 ± 0.05 | 69.28 ± 0.71 | — |
| race_sex | [9] Two or More Races × Male | 2,909 | 570 (337/233) | 80.21 ± 0.53 | 80.56 ± 0.57 | 71.68 ± 0.20 | 77.33 ± 0.97 | 78.53 ± 0.36 | 80.04 ± 0.81 | — |
| race_sex | [9] Two or More Races × Female | 2,966 | 609 (351/258) | 73.23 ± 1.77 | 73.14 ± 1.67 | 68.67 ± 0.24 | 72.68 ± 0.19 | 73.60 ± 0.27 | 74.35 ± 0.37 | — |

**Clipping-only, no noise — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Development n (Y+/Y−) | C=0.5 acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 46,378 | 9,434 (5,787/3,647) | 76.02 ± 0.15 | 78.60 ± 0.47 | 79.72 ± 0.11 | 80.84 ± 0.12 | — |
| race_sex | [1] White alone × Female | 48,081 | 9,455 (4,923/4,532) | 71.70 ± 0.19 | 73.36 ± 0.15 | 73.87 ± 0.09 | 74.83 ± 0.14 | — |
| race_sex | [2] Black/African American alone × Male | 3,827 | 748 (346/402) | 69.84 ± 1.73 | 79.73 ± 0.71 | 81.58 ± 0.24 | 82.19 ± 0.35 | — |
| race_sex | [2] Black/African American alone × Female | 3,723 | 752 (389/363) | 73.86 ± 0.38 | 76.17 ± 0.34 | 77.34 ± 0.42 | 77.07 ± 0.18 | — |
| race_sex | [3] American Indian alone × Male | 535 | 101 (46/55) | 62.38 ± 0.99 | 64.95 ± 0.89 | 65.74 ± 1.13 | 67.92 ± 0.89 | — |
| race_sex | [3] American Indian alone × Female | 592 | 101 (44/57) | 61.98 ± 0.89 | 67.13 ± 0.83 | 66.93 ± 0.89 | 65.54 ± 0.83 | — |
| race_sex | [4] Alaska Native alone × Male | 5 | 1 (0/1) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | Y+<30; Y−<30 |
| race_sex | [4] Alaska Native alone × Female | 9 | 1 (0/1) | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | Y+<30; Y−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 195 | 34 (18/16) | 77.65 ± 2.63 | 82.94 ± 1.32 | 82.94 ± 1.32 | 82.94 ± 1.32 | Y+<30; Y−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 160 | 47 (29/18) | 74.47 ± 1.50 | 72.77 ± 1.78 | 77.87 ± 1.90 | 76.60 ± 2.13 | Y+<30; Y−<30 |
| race_sex | [6] Asian alone × Male | 11,394 | 2,287 (1,474/813) | 76.15 ± 0.17 | 78.41 ± 0.72 | 78.66 ± 0.10 | 79.80 ± 0.12 | — |
| race_sex | [6] Asian alone × Female | 13,236 | 2,730 (1,476/1,254) | 70.42 ± 0.45 | 71.96 ± 0.23 | 72.68 ± 0.21 | 73.23 ± 0.15 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 246 | 51 (33/18) | 79.22 ± 1.07 | 83.92 ± 0.88 | 82.35 ± 1.39 | 81.96 ± 0.88 | Y−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 252 | 44 (25/19) | 70.00 ± 1.02 | 81.36 ± 1.02 | 81.82 ± 0.00 | 81.82 ± 0.00 | Y+<30; Y−<30 |
| race_sex | [8] Some Other Race alone × Male | 8,535 | 1,600 (1,083/517) | 76.36 ± 0.05 | 79.74 ± 0.95 | 82.33 ± 0.21 | 83.45 ± 0.13 | — |
| race_sex | [8] Some Other Race alone × Female | 8,277 | 1,699 (891/808) | 64.39 ± 0.20 | 67.02 ± 0.20 | 67.37 ± 0.15 | 69.68 ± 0.58 | — |
| race_sex | [9] Two or More Races × Male | 2,909 | 570 (337/233) | 71.82 ± 0.16 | 77.26 ± 1.03 | 78.53 ± 0.20 | 79.82 ± 0.45 | — |
| race_sex | [9] Two or More Races × Female | 2,966 | 609 (351/258) | 68.70 ± 0.19 | 72.81 ± 0.19 | 73.66 ± 0.19 | 74.42 ± 0.24 | — |

</details>

#### Income — development clipping accuracy

**DP-SGD ε≈1 — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Development n (Y+/Y−) | SGD acc. | Poisson acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 51,654 | 10,281 (4,792/5,489) | 81.66 ± 0.06 | 81.72 ± 0.09 | 78.68 ± 0.04 | 79.86 ± 0.09 | 80.92 ± 0.16 | — |
| sex | Female | 46,135 | 9,313 (3,271/6,042) | 83.00 ± 0.05 | 83.08 ± 0.07 | 80.02 ± 0.06 | 81.31 ± 0.11 | 82.32 ± 0.07 | — |
| race | [1] White alone | 60,319 | 12,175 (5,433/6,742) | 81.96 ± 0.08 | 81.94 ± 0.09 | 79.16 ± 0.07 | 80.34 ± 0.11 | 81.16 ± 0.14 | — |
| race | [2] Black/African American alone | 4,311 | 860 (292/568) | 80.30 ± 0.34 | 80.58 ± 0.53 | 79.26 ± 0.21 | 80.60 ± 0.19 | 81.14 ± 0.32 | — |
| race | [3] American Indian alone | 654 | 106 (28/78) | 80.38 ± 1.23 | 80.94 ± 1.03 | 76.04 ± 1.08 | 76.60 ± 0.42 | 78.30 ± 1.49 | Y+<30 |
| race | [4] Alaska Native alone | 7 | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | no people; Y+<30; Y−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 213 | 50 (13/37) | 78.40 ± 0.89 | 78.40 ± 0.89 | 76.00 ± 0.00 | 77.20 ± 1.10 | 76.80 ± 1.10 | Y+<30 |
| race | [6] Asian alone | 16,346 | 3,281 (1,596/1,685) | 81.17 ± 0.10 | 81.50 ± 0.09 | 76.32 ± 0.10 | 78.26 ± 0.13 | 80.33 ± 0.24 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 316 | 67 (12/55) | 82.09 ± 1.06 | 82.69 ± 1.70 | 79.70 ± 0.82 | 79.10 ± 1.83 | 81.79 ± 1.95 | Y+<30 |
| race | [8] Some Other Race alone | 11,514 | 2,235 (413/1,822) | 85.76 ± 0.19 | 85.83 ± 0.18 | 84.03 ± 0.12 | 84.73 ± 0.14 | 85.43 ± 0.32 | — |
| race | [9] Two or More Races | 4,109 | 820 (276/544) | 84.95 ± 0.25 | 84.95 ± 0.44 | 81.44 ± 0.16 | 82.22 ± 0.29 | 83.56 ± 0.41 | — |

**Clipping-only, no noise — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Development n (Y+/Y−) | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 51,654 | 10,281 (4,792/5,489) | 78.66 ± 0.03 | 79.85 ± 0.10 | 81.15 ± 0.13 | — |
| sex | Female | 46,135 | 9,313 (3,271/6,042) | 79.99 ± 0.06 | 81.37 ± 0.13 | 82.49 ± 0.11 | — |
| race | [1] White alone | 60,319 | 12,175 (5,433/6,742) | 79.11 ± 0.07 | 80.36 ± 0.12 | 81.37 ± 0.15 | — |
| race | [2] Black/African American alone | 4,311 | 860 (292/568) | 79.23 ± 0.16 | 80.49 ± 0.34 | 81.12 ± 0.27 | — |
| race | [3] American Indian alone | 654 | 106 (28/78) | 75.85 ± 1.08 | 76.60 ± 0.79 | 79.06 ± 1.23 | Y+<30 |
| race | [4] Alaska Native alone | 7 | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | no people; Y+<30; Y−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 213 | 50 (13/37) | 76.00 ± 0.00 | 77.20 ± 1.10 | 76.40 ± 0.89 | Y+<30 |
| race | [6] Asian alone | 16,346 | 3,281 (1,596/1,685) | 76.35 ± 0.06 | 78.27 ± 0.14 | 80.54 ± 0.11 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 316 | 67 (12/55) | 79.40 ± 0.67 | 80.30 ± 0.67 | 81.19 ± 1.70 | Y+<30 |
| race | [8] Some Other Race alone | 11,514 | 2,235 (413/1,822) | 84.04 ± 0.05 | 84.77 ± 0.23 | 85.51 ± 0.07 | — |
| race | [9] Two or More Races | 4,109 | 820 (276/544) | 81.46 ± 0.19 | 82.27 ± 0.25 | 84.17 ± 0.28 | — |

<details>
<summary>Income — development clipping accuracy for every race-by-sex intersection</summary>

**DP-SGD ε≈1 — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Development n (Y+/Y−) | SGD acc. | Poisson acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 32,190 | 6,549 (3,325/3,224) | 81.70 ± 0.15 | 81.67 ± 0.13 | 78.96 ± 0.09 | 80.12 ± 0.15 | 80.91 ± 0.21 | — |
| race_sex | [1] White alone × Female | 28,129 | 5,626 (2,108/3,518) | 82.26 ± 0.07 | 82.25 ± 0.10 | 79.39 ± 0.06 | 80.60 ± 0.12 | 81.46 ± 0.14 | — |
| race_sex | [2] Black/African American alone × Male | 2,125 | 409 (154/255) | 80.24 ± 0.32 | 80.29 ± 0.78 | 78.58 ± 0.41 | 79.80 ± 0.48 | 80.34 ± 0.68 | — |
| race_sex | [2] Black/African American alone × Female | 2,186 | 451 (138/313) | 80.35 ± 0.46 | 80.84 ± 0.34 | 79.87 ± 0.33 | 81.33 ± 0.62 | 81.86 ± 0.55 | — |
| race_sex | [3] American Indian alone × Male | 324 | 53 (15/38) | 74.72 ± 1.03 | 75.09 ± 0.84 | 68.30 ± 1.58 | 70.94 ± 1.03 | 72.45 ± 1.03 | Y+<30 |
| race_sex | [3] American Indian alone × Female | 330 | 53 (13/40) | 86.04 ± 2.15 | 86.79 ± 1.89 | 83.77 ± 1.03 | 82.26 ± 1.03 | 84.15 ± 2.15 | Y+<30 |
| race_sex | [4] Alaska Native alone × Male | 3 | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | no people; Y+<30; Y−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | no people; Y+<30; Y−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 122 | 20 (7/13) | 80.00 ± 0.00 | 80.00 ± 0.00 | 85.00 ± 0.00 | 85.00 ± 0.00 | 81.00 ± 2.24 | Y+<30; Y−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 91 | 30 (6/24) | 77.33 ± 1.49 | 77.33 ± 1.49 | 70.00 ± 0.00 | 72.00 ± 1.83 | 74.00 ± 1.49 | Y+<30; Y−<30 |
| race_sex | [6] Asian alone × Male | 8,158 | 1,613 (857/756) | 81.50 ± 0.18 | 81.85 ± 0.29 | 76.45 ± 0.21 | 78.26 ± 0.14 | 80.61 ± 0.52 | — |
| race_sex | [6] Asian alone × Female | 8,188 | 1,668 (739/929) | 80.85 ± 0.28 | 81.16 ± 0.21 | 76.19 ± 0.18 | 78.26 ± 0.16 | 80.06 ± 0.31 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 164 | 38 (9/29) | 76.32 ± 1.86 | 76.32 ± 2.63 | 69.47 ± 1.44 | 69.47 ± 2.35 | 74.74 ± 3.00 | Y+<30; Y−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 152 | 29 (3/26) | 89.66 ± 0.00 | 91.03 ± 1.89 | 93.10 ± 0.00 | 91.72 ± 1.89 | 91.03 ± 1.89 | Y+<30; Y−<30 |
| race_sex | [8] Some Other Race alone × Male | 6,440 | 1,207 (268/939) | 82.35 ± 0.35 | 82.42 ± 0.27 | 80.31 ± 0.21 | 81.03 ± 0.28 | 81.94 ± 0.40 | — |
| race_sex | [8] Some Other Race alone × Female | 5,074 | 1,028 (145/883) | 89.77 ± 0.25 | 89.84 ± 0.22 | 88.39 ± 0.13 | 89.09 ± 0.14 | 89.53 ± 0.26 | — |
| race_sex | [9] Two or More Races × Male | 2,128 | 392 (157/235) | 82.60 ± 0.28 | 82.81 ± 0.29 | 80.10 ± 0.40 | 80.56 ± 0.49 | 81.58 ± 0.68 | — |
| race_sex | [9] Two or More Races × Female | 1,981 | 428 (119/309) | 87.10 ± 0.60 | 86.92 ± 0.83 | 82.66 ± 0.10 | 83.74 ± 0.54 | 85.37 ± 0.54 | — |

**Clipping-only, no noise — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Development n (Y+/Y−) | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 32,190 | 6,549 (3,325/3,224) | 78.95 ± 0.08 | 80.12 ± 0.13 | 81.11 ± 0.15 | — |
| race_sex | [1] White alone × Female | 28,129 | 5,626 (2,108/3,518) | 79.29 ± 0.12 | 80.64 ± 0.12 | 81.69 ± 0.16 | — |
| race_sex | [2] Black/African American alone × Male | 2,125 | 409 (154/255) | 78.68 ± 0.27 | 79.85 ± 0.59 | 80.44 ± 0.35 | — |
| race_sex | [2] Black/African American alone × Female | 2,186 | 451 (138/313) | 79.73 ± 0.20 | 81.06 ± 0.20 | 81.73 ± 0.25 | — |
| race_sex | [3] American Indian alone × Male | 324 | 53 (15/38) | 67.92 ± 1.89 | 70.57 ± 1.03 | 74.34 ± 1.69 | Y+<30 |
| race_sex | [3] American Indian alone × Female | 330 | 53 (13/40) | 83.77 ± 1.03 | 82.64 ± 0.84 | 83.77 ± 1.69 | Y+<30 |
| race_sex | [4] Alaska Native alone × Male | 3 | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | no people; Y+<30; Y−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | no people; Y+<30; Y−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 122 | 20 (7/13) | 85.00 ± 0.00 | 85.00 ± 0.00 | 81.00 ± 2.24 | Y+<30; Y−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 91 | 30 (6/24) | 70.00 ± 0.00 | 72.00 ± 1.83 | 73.33 ± 0.00 | Y+<30; Y−<30 |
| race_sex | [6] Asian alone × Male | 8,158 | 1,613 (857/756) | 76.35 ± 0.12 | 78.12 ± 0.29 | 80.95 ± 0.17 | — |
| race_sex | [6] Asian alone × Female | 8,188 | 1,668 (739/929) | 76.34 ± 0.07 | 78.42 ± 0.30 | 80.14 ± 0.12 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 164 | 38 (9/29) | 68.95 ± 1.18 | 71.05 ± 0.00 | 74.74 ± 3.00 | Y+<30; Y−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 152 | 29 (3/26) | 93.10 ± 0.00 | 92.41 ± 1.54 | 89.66 ± 0.00 | Y+<30; Y−<30 |
| race_sex | [8] Some Other Race alone × Male | 6,440 | 1,207 (268/939) | 80.33 ± 0.15 | 80.98 ± 0.38 | 82.14 ± 0.19 | — |
| race_sex | [8] Some Other Race alone × Female | 5,074 | 1,028 (145/883) | 88.40 ± 0.11 | 89.22 ± 0.16 | 89.47 ± 0.14 | — |
| race_sex | [9] Two or More Races × Male | 2,128 | 392 (157/235) | 80.05 ± 0.38 | 80.71 ± 0.23 | 82.04 ± 0.53 | — |
| race_sex | [9] Two or More Races × Female | 1,981 | 428 (119/309) | 82.76 ± 0.10 | 83.69 ± 0.56 | 86.12 ± 0.42 | — |

</details>

#### COMPAS — development clipping accuracy

**DP-SGD ε≈1 — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Development n (Y+/Y−) | SGD acc. | Poisson acc. | C=0.5 acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 572 | 122 (46/76) | 71.31 ± 0.82 | 71.80 ± 0.93 | 62.79 ± 1.24 | 69.18 ± 2.50 | 70.66 ± 0.90 | 69.34 ± 1.70 | — |
| sex | Male | 2,514 | 495 (235/260) | 67.31 ± 0.66 | 67.72 ± 0.44 | 58.14 ± 2.74 | 66.63 ± 0.26 | 67.80 ± 0.49 | 67.43 ± 0.75 | — |
| race | African-American | 1,576 | 318 (171/147) | 68.18 ± 0.52 | 68.18 ± 0.72 | 54.28 ± 3.50 | 65.97 ± 0.78 | 67.61 ± 1.20 | 66.79 ± 0.79 | — |
| race | Asian | 17 | 5 (1/4) | 80.00 ± 0.00 | 80.00 ± 0.00 | 80.00 ± 0.00 | 80.00 ± 0.00 | 80.00 ± 0.00 | 76.00 ± 8.94 | Y+<30; Y−<30 |
| race | Caucasian | 1,039 | 209 (76/133) | 67.27 ± 0.99 | 68.23 ± 0.64 | 64.40 ± 1.20 | 67.18 ± 0.80 | 67.85 ± 0.62 | 68.80 ± 1.04 | — |
| race | Hispanic | 260 | 54 (19/35) | 70.74 ± 2.41 | 71.85 ± 2.41 | 65.19 ± 3.04 | 73.70 ± 0.83 | 72.59 ± 1.55 | 68.52 ± 3.21 | Y+<30 |
| race | Native American | 3 | 3 (1/2) | 40.00 ± 14.91 | 40.00 ± 14.91 | 66.67 ± 0.00 | 40.00 ± 14.91 | 60.00 ± 14.91 | 53.33 ± 18.26 | Y+<30; Y−<30 |
| race | Other | 191 | 28 (13/15) | 69.29 ± 1.96 | 69.29 ± 1.96 | 57.14 ± 2.53 | 67.86 ± 4.37 | 71.43 ± 4.37 | 70.71 ± 2.99 | Y+<30; Y−<30 |

**Clipping-only, no noise — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Development n (Y+/Y−) | C=0.5 acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 572 | 122 (46/76) | 62.30 ± 0.82 | 69.18 ± 1.10 | 71.97 ± 1.47 | 71.64 ± 0.73 | — |
| sex | Male | 2,514 | 495 (235/260) | 58.18 ± 2.76 | 66.87 ± 0.59 | 67.88 ± 0.86 | 67.52 ± 0.63 | — |
| race | African-American | 1,576 | 318 (171/147) | 54.15 ± 3.39 | 65.91 ± 0.48 | 67.74 ± 1.27 | 67.80 ± 1.23 | — |
| race | Asian | 17 | 5 (1/4) | 80.00 ± 0.00 | 80.00 ± 0.00 | 80.00 ± 0.00 | 80.00 ± 0.00 | Y+<30; Y−<30 |
| race | Caucasian | 1,039 | 209 (76/133) | 64.40 ± 1.20 | 67.75 ± 0.64 | 68.80 ± 0.52 | 68.04 ± 0.62 | — |
| race | Hispanic | 260 | 54 (19/35) | 65.19 ± 3.04 | 73.33 ± 1.01 | 71.85 ± 1.55 | 71.85 ± 2.41 | Y+<30 |
| race | Native American | 3 | 3 (1/2) | 66.67 ± 0.00 | 40.00 ± 14.91 | 53.33 ± 18.26 | 40.00 ± 14.91 | Y+<30; Y−<30 |
| race | Other | 191 | 28 (13/15) | 57.14 ± 2.53 | 69.29 ± 5.42 | 72.14 ± 2.99 | 70.71 ± 2.99 | Y+<30; Y−<30 |

<details>
<summary>COMPAS — development clipping accuracy for every race-by-sex intersection</summary>

**DP-SGD ε≈1 — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Development n (Y+/Y−) | SGD acc. | Poisson acc. | C=0.5 acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 258 | 61 (24/37) | 72.13 ± 1.16 | 73.11 ± 0.90 | 62.30 ± 1.16 | 68.85 ± 3.84 | 70.16 ± 2.14 | 67.54 ± 2.69 | Y+<30 |
| race_sex | African-American × Male | 1,318 | 257 (147/110) | 67.24 ± 0.51 | 67.00 ± 0.93 | 52.37 ± 4.14 | 65.29 ± 0.43 | 67.00 ± 1.30 | 66.61 ± 0.93 | — |
| race_sex | Asian × Female | 2 | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | no people; Y+<30; Y−<30 |
| race_sex | Asian × Male | 15 | 5 (1/4) | 80.00 ± 0.00 | 80.00 ± 0.00 | 80.00 ± 0.00 | 80.00 ± 0.00 | 80.00 ± 0.00 | 76.00 ± 8.94 | Y+<30; Y−<30 |
| race_sex | Caucasian × Female | 242 | 47 (18/29) | 69.36 ± 1.17 | 69.36 ± 1.17 | 62.55 ± 1.90 | 68.51 ± 2.33 | 69.36 ± 1.17 | 69.36 ± 2.85 | Y+<30; Y−<30 |
| race_sex | Caucasian × Male | 797 | 162 (58/104) | 66.67 ± 0.98 | 67.90 ± 0.62 | 64.94 ± 1.01 | 66.79 ± 0.52 | 67.41 ± 0.80 | 68.64 ± 0.80 | — |
| race_sex | Hispanic × Female | 40 | 9 (3/6) | 66.67 ± 0.00 | 66.67 ± 0.00 | 57.78 ± 4.97 | 66.67 ± 0.00 | 66.67 ± 0.00 | 66.67 ± 0.00 | Y+<30; Y−<30 |
| race_sex | Hispanic × Male | 220 | 45 (16/29) | 71.56 ± 2.90 | 72.89 ± 2.90 | 66.67 ± 2.72 | 75.11 ± 0.99 | 73.78 ± 1.86 | 68.89 ± 3.85 | Y+<30; Y−<30 |
| race_sex | Native American × Female | 1 | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | no people; Y+<30; Y−<30 |
| race_sex | Native American × Male | 2 | 3 (1/2) | 40.00 ± 14.91 | 40.00 ± 14.91 | 66.67 ± 0.00 | 40.00 ± 14.91 | 60.00 ± 14.91 | 53.33 ± 18.26 | Y+<30; Y−<30 |
| race_sex | Other × Female | 29 | 5 (1/4) | 88.00 ± 10.95 | 88.00 ± 10.95 | 80.00 ± 0.00 | 84.00 ± 8.94 | 96.00 ± 8.94 | 96.00 ± 8.94 | Y+<30; Y−<30 |
| race_sex | Other × Male | 162 | 23 (12/11) | 65.22 ± 0.00 | 65.22 ± 0.00 | 52.17 ± 3.07 | 64.35 ± 3.64 | 66.09 ± 3.64 | 65.22 ± 3.07 | Y+<30; Y−<30 |

**Clipping-only, no noise — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Development n (Y+/Y−) | C=0.5 acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 258 | 61 (24/37) | 61.31 ± 0.90 | 68.20 ± 2.74 | 72.13 ± 2.01 | 72.79 ± 0.90 | Y+<30 |
| race_sex | African-American × Male | 1,318 | 257 (147/110) | 52.45 ± 4.12 | 65.37 ± 0.73 | 66.69 ± 1.50 | 66.61 ± 1.36 | — |
| race_sex | Asian × Female | 2 | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | no people; Y+<30; Y−<30 |
| race_sex | Asian × Male | 15 | 5 (1/4) | 80.00 ± 0.00 | 80.00 ± 0.00 | 80.00 ± 0.00 | 80.00 ± 0.00 | Y+<30; Y−<30 |
| race_sex | Caucasian × Female | 242 | 47 (18/29) | 62.55 ± 1.17 | 68.94 ± 1.17 | 70.21 ± 1.50 | 69.36 ± 1.17 | Y+<30; Y−<30 |
| race_sex | Caucasian × Male | 797 | 162 (58/104) | 64.94 ± 1.34 | 67.41 ± 0.80 | 68.40 ± 0.52 | 67.65 ± 0.55 | — |
| race_sex | Hispanic × Female | 40 | 9 (3/6) | 57.78 ± 4.97 | 66.67 ± 0.00 | 66.67 ± 0.00 | 66.67 ± 0.00 | Y+<30; Y−<30 |
| race_sex | Hispanic × Male | 220 | 45 (16/29) | 66.67 ± 2.72 | 74.67 ± 1.22 | 72.89 ± 1.86 | 72.89 ± 2.90 | Y+<30; Y−<30 |
| race_sex | Native American × Female | 1 | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | no people; Y+<30; Y−<30 |
| race_sex | Native American × Male | 2 | 3 (1/2) | 66.67 ± 0.00 | 40.00 ± 14.91 | 53.33 ± 18.26 | 40.00 ± 14.91 | Y+<30; Y−<30 |
| race_sex | Other × Female | 29 | 5 (1/4) | 80.00 ± 0.00 | 88.00 ± 10.95 | 96.00 ± 8.94 | 88.00 ± 10.95 | Y+<30; Y−<30 |
| race_sex | Other × Male | 162 | 23 (12/11) | 52.17 ± 3.07 | 65.22 ± 4.35 | 66.96 ± 2.38 | 66.96 ± 2.38 | Y+<30; Y−<30 |

</details>

#### COMPAS — frozen test clipping accuracy

**DP-SGD ε≈1 — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Test n (Y+/Y−) | SGD acc. | Poisson acc. | C=0.5 acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 572 | 226 (70/156) | 70.18 ± 1.15 | 70.44 ± 0.79 | 70.80 ± 1.04 | 70.09 ± 1.20 | 69.73 ± 0.80 | 69.65 ± 3.45 | — |
| sex | Male | 2,514 | 1,009 (492/517) | 64.34 ± 0.69 | 64.34 ± 0.25 | 57.17 ± 2.72 | 63.98 ± 0.35 | 64.04 ± 0.37 | 64.84 ± 0.99 | — |
| race | African-American | 1,576 | 638 (332/306) | 65.02 ± 0.58 | 64.89 ± 0.31 | 55.67 ± 3.56 | 64.42 ± 0.80 | 64.55 ± 0.62 | 64.95 ± 1.69 | — |
| race | Asian | 17 | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 60.00 ± 14.91 | 33.33 ± 0.00 | 33.33 ± 0.00 | 33.33 ± 0.00 | Y+<30; Y−<30 |
| race | Caucasian | 1,039 | 436 (166/270) | 66.01 ± 1.40 | 66.47 ± 0.41 | 63.85 ± 1.01 | 66.19 ± 0.26 | 65.87 ± 0.96 | 66.70 ± 1.15 | — |
| race | Hispanic | 260 | 91 (32/59) | 72.31 ± 1.43 | 71.87 ± 1.25 | 68.79 ± 2.28 | 71.65 ± 0.92 | 71.65 ± 0.49 | 70.99 ± 1.25 | — |
| race | Native American | 3 | 3 (2/1) | 86.67 ± 18.26 | 80.00 ± 18.26 | 60.00 ± 14.91 | 80.00 ± 18.26 | 93.33 ± 14.91 | 100.00 ± 0.00 | Y+<30; Y−<30 |
| race | Other | 191 | 64 (29/35) | 55.94 ± 0.70 | 55.94 ± 2.32 | 57.81 ± 2.21 | 55.94 ± 1.71 | 55.94 ± 2.04 | 59.06 ± 2.80 | Y+<30 |

**Clipping-only, no noise — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Test n (Y+/Y−) | C=0.5 acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 572 | 226 (70/156) | 70.80 ± 0.99 | 70.00 ± 1.01 | 70.97 ± 1.11 | 70.53 ± 0.67 | — |
| sex | Male | 2,514 | 1,009 (492/517) | 57.13 ± 3.05 | 64.10 ± 0.31 | 64.30 ± 0.36 | 64.44 ± 0.35 | — |
| race | African-American | 1,576 | 638 (332/306) | 55.71 ± 4.06 | 64.33 ± 0.28 | 64.95 ± 0.61 | 65.08 ± 0.59 | — |
| race | Asian | 17 | 3 (1/2) | 60.00 ± 14.91 | 33.33 ± 0.00 | 33.33 ± 0.00 | 33.33 ± 0.00 | Y+<30; Y−<30 |
| race | Caucasian | 1,039 | 436 (166/270) | 63.76 ± 1.05 | 66.47 ± 0.38 | 66.51 ± 0.40 | 66.51 ± 0.54 | — |
| race | Hispanic | 260 | 91 (32/59) | 68.57 ± 2.14 | 71.65 ± 0.92 | 71.43 ± 0.00 | 71.65 ± 0.92 | — |
| race | Native American | 3 | 3 (2/1) | 60.00 ± 14.91 | 80.00 ± 18.26 | 93.33 ± 14.91 | 80.00 ± 18.26 | Y+<30; Y−<30 |
| race | Other | 191 | 64 (29/35) | 57.81 ± 2.21 | 56.56 ± 2.04 | 56.25 ± 1.10 | 55.94 ± 2.32 | Y+<30 |

<details>
<summary>COMPAS — frozen test clipping accuracy for every race-by-sex intersection</summary>

**DP-SGD ε≈1 — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Test n (Y+/Y−) | SGD acc. | Poisson acc. | C=0.5 acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 258 | 106 (34/72) | 67.74 ± 2.53 | 68.49 ± 1.27 | 70.75 ± 1.63 | 68.11 ± 1.69 | 67.36 ± 1.71 | 66.60 ± 5.76 | — |
| race_sex | African-American × Male | 1,318 | 532 (298/234) | 64.47 ± 0.58 | 64.17 ± 0.21 | 52.67 ± 3.98 | 63.68 ± 0.74 | 63.98 ± 0.49 | 64.62 ± 1.64 | — |
| race_sex | Asian × Female | 2 | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | no people; Y+<30; Y−<30 |
| race_sex | Asian × Male | 15 | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 60.00 ± 14.91 | 33.33 ± 0.00 | 33.33 ± 0.00 | 33.33 ± 0.00 | Y+<30; Y−<30 |
| race_sex | Caucasian × Female | 242 | 97 (32/65) | 69.28 ± 0.46 | 69.28 ± 0.86 | 68.04 ± 0.73 | 68.87 ± 0.86 | 68.45 ± 0.56 | 69.07 ± 1.63 | — |
| race_sex | Caucasian × Male | 797 | 339 (134/205) | 65.07 ± 1.74 | 65.66 ± 0.61 | 62.65 ± 1.13 | 65.43 ± 0.32 | 65.13 ± 1.09 | 66.02 ± 1.37 | — |
| race_sex | Hispanic × Female | 40 | 16 (2/14) | 87.50 ± 0.00 | 87.50 ± 0.00 | 87.50 ± 0.00 | 87.50 ± 0.00 | 87.50 ± 0.00 | 86.25 ± 2.80 | Y+<30; Y−<30 |
| race_sex | Hispanic × Male | 220 | 75 (30/45) | 69.07 ± 1.74 | 68.53 ± 1.52 | 64.80 ± 2.76 | 68.27 ± 1.12 | 68.27 ± 0.60 | 67.73 ± 1.46 | — |
| race_sex | Native American × Female | 1 | 1 (1/0) | 60.00 ± 54.77 | 40.00 ± 54.77 | 0.00 ± 0.00 | 40.00 ± 54.77 | 80.00 ± 44.72 | 100.00 ± 0.00 | Y+<30; Y−<30 |
| race_sex | Native American × Male | 2 | 2 (1/1) | 100.00 ± 0.00 | 100.00 ± 0.00 | 90.00 ± 22.36 | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | Y+<30; Y−<30 |
| race_sex | Other × Female | 29 | 6 (1/5) | 83.33 ± 0.00 | 83.33 ± 0.00 | 83.33 ± 0.00 | 83.33 ± 0.00 | 83.33 ± 0.00 | 83.33 ± 0.00 | Y+<30; Y−<30 |
| race_sex | Other × Male | 162 | 58 (28/30) | 53.10 ± 0.77 | 53.10 ± 2.56 | 55.17 ± 2.44 | 53.10 ± 1.89 | 53.10 ± 2.25 | 56.55 ± 3.08 | Y+<30 |

**Clipping-only, no noise — accuracy %, mean ± seed SD.**

| Attribute | Group | Train n | Test n (Y+/Y−) | C=0.5 acc. | C=1 acc. | C=2 acc. | C=5 acc. | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 258 | 106 (34/72) | 70.94 ± 1.69 | 67.36 ± 1.27 | 69.25 ± 2.37 | 68.49 ± 1.43 | — |
| race_sex | African-American × Male | 1,318 | 532 (298/234) | 52.67 ± 4.58 | 63.72 ± 0.35 | 64.10 ± 0.44 | 64.40 ± 0.59 | — |
| race_sex | Asian × Female | 2 | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | no people; Y+<30; Y−<30 |
| race_sex | Asian × Male | 15 | 3 (1/2) | 60.00 ± 14.91 | 33.33 ± 0.00 | 33.33 ± 0.00 | 33.33 ± 0.00 | Y+<30; Y−<30 |
| race_sex | Caucasian × Female | 242 | 97 (32/65) | 67.84 ± 0.46 | 69.48 ± 0.56 | 69.28 ± 0.46 | 69.48 ± 1.18 | — |
| race_sex | Caucasian × Male | 797 | 339 (134/205) | 62.60 ± 1.22 | 65.60 ± 0.49 | 65.72 ± 0.57 | 65.66 ± 0.61 | — |
| race_sex | Hispanic × Female | 40 | 16 (2/14) | 87.50 ± 0.00 | 87.50 ± 0.00 | 87.50 ± 0.00 | 87.50 ± 0.00 | Y+<30; Y−<30 |
| race_sex | Hispanic × Male | 220 | 75 (30/45) | 64.53 ± 2.60 | 68.27 ± 1.12 | 68.00 ± 0.00 | 68.27 ± 1.12 | — |
| race_sex | Native American × Female | 1 | 1 (1/0) | 0.00 ± 0.00 | 40.00 ± 54.77 | 80.00 ± 44.72 | 40.00 ± 54.77 | Y+<30; Y−<30 |
| race_sex | Native American × Male | 2 | 2 (1/1) | 90.00 ± 22.36 | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | Y+<30; Y−<30 |
| race_sex | Other × Female | 29 | 6 (1/5) | 83.33 ± 0.00 | 83.33 ± 0.00 | 83.33 ± 0.00 | 83.33 ± 0.00 | Y+<30; Y−<30 |
| race_sex | Other × Male | 162 | 58 (28/30) | 55.17 ± 2.44 | 53.79 ± 2.25 | 53.45 ± 1.22 | 53.10 ± 2.56 | Y+<30 |

</details>

Sources: [Employment development groups](results/clipping_sensitivity/aggregate/group_seed_metrics.csv), [Income development groups](results/income_clipping/aggregate/group_seed_metrics.csv), [COMPAS development groups](results/compas_clipping/aggregate/group_seed_metrics.csv), [COMPAS frozen test groups](results/compas_final_test/aggregate/group_seed_metrics.csv). Group-specific paired changes/SDs remain in the adjacent aggregate group-paired files.

**Employment sensitive-feature ablation: development only, C=1.** Include/exclude are separate predictor policies using the same cohort/roles and matched seeds. This table covers all 60 controlled baseline/control runs.

| Inputs (development only) | Method | Accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| Include sex/race | sgd | 77.42 ± 0.55 | 7.75 ± 3.00 | 16.72 ± 2.77 |
| Include sex/race | poisson_unclipped | 77.57 ± 0.41 | 8.00 ± 2.26 | 18.04 ± 2.44 |
| Include sex/race | poisson_clipped | 75.51 ± 0.35 | 4.88 ± 0.65 | 30.80 ± 1.43 |
| Include sex/race | dp_epsilon_1 | 75.52 ± 0.34 | 5.03 ± 0.71 | 31.24 ± 1.44 |
| Include sex/race | dp_epsilon_4 | 75.55 ± 0.33 | 5.04 ± 0.64 | 30.79 ± 1.16 |
| Include sex/race | dp_epsilon_8 | 75.45 ± 0.35 | 5.01 ± 0.58 | 30.96 ± 1.44 |
| Exclude sex/race | sgd | 76.99 ± 0.11 | 12.09 ± 0.21 | 19.86 ± 1.65 |
| Exclude sex/race | poisson_unclipped | 76.93 ± 0.24 | 12.07 ± 0.41 | 20.48 ± 1.36 |
| Exclude sex/race | poisson_clipped | 75.71 ± 0.05 | 11.06 ± 0.27 | 25.08 ± 0.65 |
| Exclude sex/race | dp_epsilon_1 | 75.73 ± 0.09 | 11.17 ± 0.35 | 24.81 ± 0.83 |
| Exclude sex/race | dp_epsilon_4 | 75.73 ± 0.07 | 11.18 ± 0.30 | 25.07 ± 0.31 |
| Exclude sex/race | dp_epsilon_8 | 75.75 ± 0.10 | 11.22 ± 0.31 | 24.68 ± 0.71 |

Feature exclusion changes group losses and fairness patterns; excluding protected attributes does not establish independence or eliminate proxy information. The original group-specific comparison is retained in [Sections 1–3](#1-unequal-accuracy-losses-and-positive-prediction-shifts).

**Employment C=5 EO follow-up: development only.** The following DP comparison reuses C=1 results and fits the approved C=5 rules; it adds no test result or retraining for EO. All SGD/Poisson/clipped control variants remain in [Section 13](#13-employment-eo-at-c5-development-follow-up) and its source tables.

| C | DP development pipeline | Accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| 1 | Original | 75.52 ± 0.34 | 5.03 ± 0.71 | 31.24 ± 1.44 |
| 1 | Global threshold | 75.73 ± 0.27 | 5.87 ± 0.87 | 30.45 ± 0.54 |
| 1 | Sex EO | 73.63 ± 0.21 | 0.78 ± 0.22 | 29.88 ± 0.99 |
| 1 | Race EO | 73.02 ± 0.33 | 5.26 ± 1.12 | 3.49 ± 0.77 |
| 5 | Original | 77.33 ± 0.13 | 4.87 ± 0.17 | 21.13 ± 2.25 |
| 5 | Global threshold | 77.36 ± 0.06 | 5.48 ± 0.70 | 20.45 ± 0.99 |
| 5 | Sex EO | 74.73 ± 0.10 | 0.78 ± 0.15 | 20.66 ± 1.58 |
| 5 | Race EO | 75.44 ± 0.15 | 6.44 ± 0.66 | 4.33 ± 1.02 |

## Current EO and LFR test results

These tables use **DP ε≈1 at Census C=1 and COMPAS C=2**. Compare within task; these are different schedules, groups and representation objectives. EO/global rules use original-feature checkpoints. LFR w0 is a matched representation-only control, distinct for each target/objective. No combined LFR+EO was run. All cells show five-seed means ± SD; accuracy is % and fairness gaps are pp.

**Sex audit: all four criteria for every main DP test pipeline.**

| Task | DP pipeline | Acc. (%) | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Original | 75.50 ± 0.36 | 6.70 ± 0.43 | 7.61 ± 1.19 | 6.05 ± 0.79 | 9.15 ± 0.67 |
| Employment | Global threshold | 75.71 ± 0.31 | 7.33 ± 0.27 | 7.72 ± 1.07 | 7.09 ± 0.84 | 9.84 ± 0.52 |
| Employment | Sex EO | 73.60 ± 0.26 | 2.99 ± 0.27 | 4.23 ± 0.11 | 0.25 ± 0.14 | 7.73 ± 0.10 |
| Employment | Race EO | 72.97 ± 0.25 | 6.24 ± 0.29 | 7.28 ± 0.55 | 6.01 ± 1.17 | 9.32 ± 0.50 |
| Employment | Sex LFR w0 | 75.22 ± 0.02 | 6.65 ± 0.09 | 13.36 ± 0.21 | 11.43 ± 0.30 | 7.29 ± 0.03 |
| Employment | Sex LFR w10 | 75.22 ± 0.01 | 6.86 ± 0.09 | 1.22 ± 0.11 | 8.91 ± 0.08 | 11.79 ± 0.06 |
| Employment | Race LFR w0 | 75.23 ± 0.03 | 6.52 ± 0.02 | 11.95 ± 0.18 | 10.03 ± 0.18 | 7.68 ± 0.06 |
| Employment | Race LFR w1 | 74.78 ± 0.02 | 6.68 ± 0.09 | 13.58 ± 0.15 | 11.70 ± 0.26 | 7.30 ± 0.04 |
| Income | Original | 79.38 ± 0.05 | 1.93 ± 0.02 | 15.57 ± 0.29 | 9.03 ± 0.29 | 4.13 ± 0.19 |
| Income | Global threshold | 79.34 ± 0.06 | 1.68 ± 0.19 | 15.60 ± 0.32 | 10.28 ± 1.05 | 4.13 ± 0.13 |
| Income | Sex EO | 78.96 ± 0.10 | 1.63 ± 0.45 | 7.22 ± 0.13 | 0.23 ± 0.10 | 9.77 ± 0.40 |
| Income | Race EO | 74.26 ± 0.14 | 3.35 ± 0.07 | 14.18 ± 0.34 | 9.24 ± 0.80 | 6.92 ± 0.21 |
| Income | Sex LFR w0 | 78.53 ± 0.01 | 1.81 ± 0.03 | 18.06 ± 0.07 | 12.44 ± 0.04 | 3.34 ± 0.04 |
| Income | Sex LFR w10 | 77.24 ± 0.02 | 1.48 ± 0.06 | 0.64 ± 0.03 | 8.64 ± 0.03 | 13.25 ± 0.05 |
| Income | Race LFR w0 | 78.53 ± 0.02 | 1.70 ± 0.02 | 18.02 ± 0.03 | 12.56 ± 0.09 | 3.50 ± 0.02 |
| Income | Race LFR w10 | 76.93 ± 0.01 | 2.21 ± 0.02 | 22.92 ± 0.04 | 18.63 ± 0.08 | 1.17 ± 0.03 |
| COMPAS | Original | 65.09 ± 0.37 | 5.69 ± 0.77 | 18.95 ± 1.38 | 19.33 ± 2.99 | 14.64 ± 1.52 |
| COMPAS | Global threshold | 65.31 ± 0.19 | 5.52 ± 1.61 | 18.25 ± 2.10 | 18.48 ± 3.13 | 15.60 ± 1.50 |
| COMPAS | Sex EO | 64.49 ± 0.36 | 4.09 ± 1.61 | 0.78 ± 0.59 | 5.18 ± 0.84 | 23.63 ± 1.63 |
| COMPAS | Race EO | 64.08 ± 0.62 | 4.21 ± 1.33 | 15.64 ± 2.01 | 13.25 ± 1.72 | 15.88 ± 1.49 |
| COMPAS | Sex LFR w0 | 66.22 ± 0.33 | 7.88 ± 0.43 | 35.20 ± 0.98 | 36.35 ± 1.34 | 8.48 ± 0.47 |
| COMPAS | Sex LFR w1 | 63.94 ± 0.23 | 1.46 ± 1.23 | 6.94 ± 0.22 | 9.23 ± 2.67 | 23.76 ± 2.19 |
| COMPAS | Race LFR w0 | 66.11 ± 0.19 | 7.58 ± 1.25 | 24.31 ± 1.48 | 22.99 ± 2.32 | 11.80 ± 0.32 |
| COMPAS | Race LFR w1 | 65.65 ± 0.22 | 7.38 ± 0.55 | 15.54 ± 1.05 | 10.76 ± 1.09 | 14.11 ± 0.29 |

**Race audit: all four criteria for the same pipelines.**

| Task | DP pipeline | Acc. (%) | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Original | 75.50 ± 0.36 | 1.87 ± 0.21 | 24.89 ± 1.03 | 26.21 ± 1.57 | 8.16 ± 0.79 |
| Employment | Global threshold | 75.71 ± 0.31 | 1.75 ± 0.24 | 25.51 ± 1.18 | 25.43 ± 1.25 | 7.26 ± 0.85 |
| Employment | Sex EO | 73.60 ± 0.26 | 2.41 ± 0.07 | 23.41 ± 0.68 | 26.04 ± 1.00 | 9.12 ± 0.41 |
| Employment | Race EO | 72.97 ± 0.25 | 4.92 ± 0.87 | 6.70 ± 0.80 | 2.76 ± 0.32 | 12.33 ± 0.23 |
| Employment | Sex LFR w0 | 75.22 ± 0.02 | 2.76 ± 0.08 | 19.87 ± 0.16 | 17.12 ± 0.16 | 7.11 ± 0.12 |
| Employment | Sex LFR w10 | 75.22 ± 0.01 | 1.46 ± 0.12 | 21.71 ± 0.28 | 20.70 ± 0.14 | 7.00 ± 0.29 |
| Employment | Race LFR w0 | 75.23 ± 0.03 | 2.86 ± 0.09 | 21.16 ± 0.32 | 18.57 ± 0.44 | 7.27 ± 0.17 |
| Employment | Race LFR w1 | 74.78 ± 0.02 | 3.83 ± 0.11 | 6.94 ± 0.33 | 8.00 ± 0.37 | 16.05 ± 0.28 |
| Income | Original | 79.38 ± 0.05 | 7.15 ± 0.18 | 44.02 ± 0.53 | 52.62 ± 1.08 | 9.46 ± 0.73 |
| Income | Global threshold | 79.34 ± 0.06 | 6.83 ± 0.43 | 42.62 ± 1.34 | 53.18 ± 1.02 | 9.27 ± 0.67 |
| Income | Sex EO | 78.96 ± 0.10 | 6.09 ± 0.13 | 43.07 ± 1.07 | 54.81 ± 1.01 | 9.19 ± 0.68 |
| Income | Race EO | 74.26 ± 0.14 | 5.04 ± 1.05 | 13.34 ± 0.42 | 5.30 ± 0.89 | 28.68 ± 0.75 |
| Income | Sex LFR w0 | 78.53 ± 0.01 | 7.78 ± 0.05 | 43.86 ± 0.16 | 49.05 ± 0.11 | 12.38 ± 0.37 |
| Income | Sex LFR w10 | 77.24 ± 0.02 | 7.43 ± 0.05 | 45.13 ± 0.13 | 52.48 ± 0.07 | 18.14 ± 0.09 |
| Income | Race LFR w0 | 78.53 ± 0.02 | 7.91 ± 0.05 | 43.95 ± 0.08 | 49.12 ± 0.09 | 11.79 ± 0.28 |
| Income | Race LFR w10 | 76.93 ± 0.01 | 9.27 ± 0.07 | 2.80 ± 0.08 | 15.33 ± 0.16 | 38.44 ± 0.02 |
| COMPAS | Original | 65.09 ± 0.37 | 1.51 ± 1.16 | 24.02 ± 5.13 | 25.30 ± 6.68 | 9.29 ± 1.20 |
| COMPAS | Global threshold | 65.31 ± 0.19 | 1.50 ± 0.82 | 23.68 ± 3.57 | 24.64 ± 4.73 | 8.72 ± 0.87 |
| COMPAS | Sex EO | 64.49 ± 0.36 | 3.35 ± 0.61 | 18.90 ± 1.23 | 19.81 ± 1.89 | 9.22 ± 0.69 |
| COMPAS | Race EO | 64.08 ± 0.62 | 1.26 ± 0.57 | 2.85 ± 1.59 | 7.88 ± 1.26 | 15.41 ± 0.37 |
| COMPAS | Sex LFR w0 | 66.22 ± 0.33 | 1.56 ± 0.56 | 35.92 ± 2.98 | 36.45 ± 3.24 | 3.75 ± 1.79 |
| COMPAS | Sex LFR w1 | 63.94 ± 0.23 | 4.92 ± 0.41 | 37.60 ± 1.72 | 35.27 ± 1.76 | 6.11 ± 0.43 |
| COMPAS | Race LFR w0 | 66.11 ± 0.19 | 1.82 ± 0.50 | 29.14 ± 3.24 | 30.00 ± 3.54 | 5.39 ± 1.00 |
| COMPAS | Race LFR w1 | 65.65 ± 0.22 | 0.48 ± 0.34 | 2.29 ± 1.61 | 4.46 ± 1.20 | 17.13 ± 0.85 |

EO reduces its targeted separation on all three tasks, with group-specific error shifts and other costs. Race EO has smaller race separation than race LFR on both Census tasks, while race LFR retains higher accuracy. The COMPAS C=2 comparison favors race LFR over race EO in both accuracy and race separation. These are within-setting findings rather than a universally best method. LFR targets mean prototype-membership parity, so independence and separation need not improve equally.

### Accuracy of every group across the main fairness interventions

These test tables make all original groups directly comparable across the main DP intervention settings: Employment/Income ε≈1 at C=1; COMPAS ε≈1 at C=2. Every cell is accuracy % mean ± seed SD. The rows repeat the fixed test n and actual positive/negative counts; the larger all-role tables above show how many training/reference/calibration people each group has. The complete appendix below includes every conditional rate and every other tested method/budget/norm. Race-EO accuracy for untargeted groups uses unchanged original decisions; an LFR map is applied to every group.

#### Employment — all-group intervention accuracy

| Attribute | Group | Test n (Y+/Y−) | Original | Global | Sex EO | Race EO | Sex LFR w0 | Sex LFR fair | Race LFR w0 | Race LFR fair | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.93 ± 0.58 | 79.47 ± 0.43 | 75.13 ± 0.37 | 76.17 ± 0.35 | 78.63 ± 0.04 | 78.74 ± 0.05 | 78.57 ± 0.04 | 78.20 ± 0.03 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.23 ± 0.18 | 72.14 ± 0.22 | 72.14 ± 0.20 | 69.93 ± 0.20 | 71.98 ± 0.06 | 71.88 ± 0.04 | 72.05 ± 0.02 | 71.52 ± 0.06 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.93 ± 0.35 | 76.18 ± 0.27 | 74.06 ± 0.25 | 72.65 ± 0.34 | 75.65 ± 0.02 | 75.50 ± 0.02 | 75.64 ± 0.04 | 75.34 ± 0.02 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 75.24 ± 0.22 | 75.27 ± 0.39 | 73.60 ± 0.18 | 69.49 ± 0.76 | 72.89 ± 0.07 | 74.33 ± 0.06 | 72.78 ± 0.10 | 71.52 ± 0.11 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.43 ± 1.08 | 74.00 ± 0.84 | 71.45 ± 0.92 | 73.43 ± 1.08 | 70.02 ± 0.24 | 70.02 ± 0.28 | 69.89 ± 0.25 | 69.98 ± 0.00 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 97.50 ± 5.59 | 100.00 ± 0.00 | 88.69 ± 5.43 | 97.50 ± 5.59 | 100.00 ± 0.00 | 87.50 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | Y+<30; Y−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 74.00 ± 1.30 | 73.14 ± 1.30 | 72.05 ± 1.25 | 74.00 ± 1.30 | 72.14 ± 0.00 | 71.86 ± 0.39 | 72.14 ± 0.00 | 73.43 ± 0.78 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.19 ± 0.33 | 75.23 ± 0.38 | 73.44 ± 0.34 | 74.28 ± 0.41 | 75.47 ± 0.04 | 75.62 ± 0.05 | 75.51 ± 0.03 | 75.24 ± 0.09 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 77.39 ± 1.25 | 76.71 ± 1.97 | 74.43 ± 0.57 | 77.39 ± 1.25 | 74.11 ± 0.43 | 76.62 ± 0.26 | 74.88 ± 0.00 | 73.91 ± 0.00 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.06 ± 0.53 | 74.49 ± 0.42 | 71.65 ± 0.19 | 74.25 ± 0.33 | 74.28 ± 0.13 | 74.19 ± 0.13 | 74.31 ± 0.04 | 73.23 ± 0.12 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.47 ± 0.57 | 74.59 ± 0.36 | 72.60 ± 0.65 | 72.90 ± 0.41 | 74.13 ± 0.07 | 74.23 ± 0.05 | 74.20 ± 0.09 | 73.25 ± 0.09 | — |

#### Income — all-group intervention accuracy

| Attribute | Group | Test n (Y+/Y−) | Original | Global | Sex EO | Race EO | Sex LFR w0 | Sex LFR fair | Race LFR w0 | Race LFR fair | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 78.47 ± 0.04 | 78.55 ± 0.06 | 78.18 ± 0.29 | 72.68 ± 0.15 | 77.68 ± 0.02 | 76.54 ± 0.02 | 77.73 ± 0.01 | 75.88 ± 0.01 | — |
| sex | Female | 18,506 (6,349/12,157) | 80.40 ± 0.05 | 80.22 ± 0.15 | 79.82 ± 0.19 | 76.03 ± 0.13 | 79.49 ± 0.01 | 78.02 ± 0.05 | 79.43 ± 0.03 | 78.09 ± 0.03 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 79.44 ± 0.05 | 79.36 ± 0.10 | 78.81 ± 0.13 | 73.57 ± 0.19 | 78.86 ± 0.02 | 77.26 ± 0.01 | 78.85 ± 0.02 | 78.68 ± 0.02 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.67 ± 0.21 | 75.86 ± 0.34 | 76.35 ± 0.13 | 75.44 ± 0.37 | 75.92 ± 0.14 | 75.79 ± 0.08 | 76.11 ± 0.05 | 75.83 ± 0.07 | — |
| race | [3] American Indian alone | 260 (67/193) | 80.46 ± 0.17 | 80.15 ± 1.04 | 81.70 ± 0.34 | 80.46 ± 0.17 | 82.31 ± 0.00 | 76.77 ± 0.21 | 81.54 ± 0.00 | 80.08 ± 0.17 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 80.00 ± 0.00 | 76.00 ± 8.94 | 79.66 ± 0.07 | 80.00 ± 0.00 | 60.00 ± 0.00 | 100.00 ± 0.00 | 60.00 ± 0.00 | 80.00 ± 0.00 | Y+<30; Y−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 79.79 ± 0.92 | 79.79 ± 0.92 | 82.34 ± 0.83 | 79.79 ± 0.92 | 81.44 ± 0.00 | 79.38 ± 0.00 | 81.44 ± 0.00 | 76.08 ± 0.46 | Y+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 77.17 ± 0.12 | 77.33 ± 0.13 | 77.06 ± 0.10 | 72.97 ± 0.30 | 74.76 ± 0.02 | 73.95 ± 0.06 | 74.71 ± 0.03 | 74.43 ± 0.05 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 80.28 ± 0.59 | 80.85 ± 0.00 | 81.43 ± 0.93 | 80.28 ± 0.59 | 76.45 ± 0.32 | 78.72 ± 0.00 | 75.18 ± 0.00 | 76.74 ± 0.32 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.82 ± 0.03 | 82.69 ± 0.10 | 82.44 ± 0.09 | 78.01 ± 0.79 | 82.54 ± 0.06 | 81.37 ± 0.02 | 82.62 ± 0.03 | 70.38 ± 0.06 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 81.54 ± 0.18 | 81.32 ± 0.35 | 81.07 ± 0.34 | 76.41 ± 0.44 | 80.15 ± 0.05 | 80.16 ± 0.04 | 80.21 ± 0.05 | 79.65 ± 0.03 | — |

#### COMPAS — all-group intervention accuracy

| Attribute | Group | Test n (Y+/Y−) | Original | Global | Sex EO | Race EO | Sex LFR w0 | Sex LFR fair | Race LFR w0 | Race LFR fair | True-label support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 69.73 ± 0.80 | 69.82 ± 1.31 | 67.82 ± 1.16 | 67.52 ± 1.04 | 72.65 ± 0.48 | 62.74 ± 1.23 | 72.30 ± 1.11 | 71.68 ± 0.54 | — |
| sex | Male | 1,009 (492/517) | 64.04 ± 0.37 | 64.30 ± 0.37 | 63.74 ± 0.57 | 63.31 ± 0.74 | 64.78 ± 0.34 | 64.20 ± 0.08 | 64.72 ± 0.23 | 64.30 ± 0.23 | — |
| race | African-American | 638 (332/306) | 64.55 ± 0.62 | 64.73 ± 0.38 | 62.89 ± 0.46 | 63.74 ± 0.43 | 65.74 ± 0.24 | 62.01 ± 0.14 | 65.52 ± 0.29 | 65.55 ± 0.30 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 33.34 ± 0.01 | 33.33 ± 0.00 | 33.33 ± 0.00 | 33.33 ± 0.00 | 33.33 ± 0.00 | 33.33 ± 0.00 | Y+<30; Y−<30 |
| race | Caucasian | 436 (166/270) | 65.87 ± 0.96 | 66.24 ± 0.59 | 66.24 ± 0.50 | 64.21 ± 1.50 | 67.29 ± 0.58 | 66.93 ± 0.50 | 67.34 ± 0.31 | 65.60 ± 0.58 | — |
| race | Hispanic | 91 (32/59) | 71.65 ± 0.49 | 71.87 ± 0.60 | 71.96 ± 0.92 | 71.65 ± 0.49 | 71.21 ± 0.49 | 70.11 ± 0.49 | 70.77 ± 0.60 | 69.67 ± 0.60 | — |
| race | Native American | 3 (2/1) | 93.33 ± 14.91 | 93.33 ± 14.91 | 99.65 ± 0.61 | 93.33 ± 14.91 | 66.67 ± 0.00 | 100.00 ± 0.00 | 73.33 ± 14.91 | 100.00 ± 0.00 | Y+<30; Y−<30 |
| race | Other | 64 (29/35) | 55.94 ± 2.04 | 55.62 ± 2.37 | 57.60 ± 2.03 | 55.94 ± 2.04 | 58.12 ± 3.89 | 53.75 ± 0.86 | 58.12 ± 0.70 | 61.25 ± 1.31 | Y+<30 |

**What the LFR fairness penalty adds: fair minus matched weight 0, paired test changes (pp).** Negative accuracy changes are losses; negative gap changes indicate closer parity.

| Task | LFR target | Acc. change | Accuracy-gap change | Independence change | Separation change | Sufficiency change |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Sex | -0.00 ± 0.01 | +0.22 ± 0.18 | -12.13 ± 0.30 | -2.52 ± 0.34 | +4.50 ± 0.08 |
| Employment | Race | -0.45 ± 0.04 | +0.97 ± 0.10 | -14.21 ± 0.53 | -10.57 ± 0.58 | +8.77 ± 0.44 |
| Income | Sex | -1.29 ± 0.01 | -0.33 ± 0.08 | -17.42 ± 0.08 | -3.80 ± 0.03 | +9.91 ± 0.08 |
| Income | Race | -1.60 ± 0.01 | +1.36 ± 0.10 | -41.16 ± 0.14 | -33.79 ± 0.23 | +26.65 ± 0.30 |
| COMPAS | Sex | -2.28 ± 0.41 | -6.42 ± 1.24 | -28.26 ± 1.10 | -27.12 ± 3.51 | +15.29 ± 2.20 |
| COMPAS | Race | -0.45 ± 0.36 | -1.35 ± 0.48 | -26.85 ± 2.40 | -25.54 ± 4.10 | +11.74 ± 0.91 |

Race-LFR targeted independence/separation gains appear on all three test sets, while targeted sufficiency worsens. Census race LFR also worsens untargeted sex separation. COMPAS sex-LFR has a larger utility penalty on test than development suggested. These results show why the matched control and the evaluation population must both be named.

**Group-level costs:** Employment Black-alone FPR rises 31.93→43.06% under fair race LFR versus w0. Income Some Other Race-alone accuracy falls 82.62→70.38% and FPR rises 4.39→31.91%; PPV falls 63.73→38.45%. COMPAS sex LFR reduces Female accuracy 72.65→62.74% versus its own w0 control. Full selection/TPR/FPR/PPV/NPV, support, SD and paired group changes are in [Census Section 26](#26-employment-and-income-race-lfr-test-extensions-completed-december-5) and [COMPAS Section 25](#25-compas-complete-held-out-test-study-completed-december-4). Smaller aggregate gaps can therefore conceal concentrated costs.

**Additional DP accuracy cost: SGD minus DP within each representation, paired test mean ± SD (pp).**

| Task | Original | Sex LFR w0 | Sex LFR fair | Race LFR w0 | Race LFR fair |
| --- | --- | --- | --- | --- | --- |
| Employment | 1.58 ± 0.67 | -0.01 ± 0.03 | 0.00 ± 0.03 | 0.23 ± 0.07 | 0.01 ± 0.11 |
| Income | 2.93 ± 0.06 | 0.00 ± 0.03 | 0.05 ± 0.05 | -0.00 ± 0.03 | 0.14 ± 0.02 |
| COMPAS | 0.32 ± 0.60 | -0.10 ± 0.35 | 0.36 ± 0.33 | -0.06 ± 0.37 | -0.28 ± 0.53 |

Compression alone often reduces the extra SGD-to-DP loss, while lowering absolute accuracy. The fairness penalty adds a smaller or inconsistent change in that privacy cost. Its targeted parity benefit under DP is better supported than a claim that it universally eliminates disproportionate privacy damage.

![Census race-LFR test group costs](results/race_lfr_final_test/report_assets/race_LFR_test_group_changes.png)

![COMPAS frozen test interventions](results/compas_final_test/report_assets/test_DP_interventions.png)

## Public LFR pilots, stability and full-reference fits

These are reference-only internal prototype-head diagnostics, **not** downstream MLP or DP-SGD performance. Their tables and optimizer/collapse failures remain in the detailed sections; they are not mixed into five-MLP-seed test means.

| Study | Completed scope | Main quality/optimization finding | Detailed record |
| --- | --- | --- | --- |
| Employment sex pilot | Six K5/10 × w0/10/50 fits; source 42 | Both w50 fits collapse toward all-positive decisions; tiny gaps do not imply useful prediction | [5](#5-public-reference-lfr-pilot-completed-november-30) |
| Employment sex random-start stability | 12 fresh K5/10 × w0/10 × three source-seed fits | Three of six w10 fits collapse; all six w0 controls converge | [6](#6-lfr-initialization-stability-completed-november-30) |
| Employment sex warm starts | Six w10 fits initialized from matched w0 maps | All six avoid collapse; public utility still has criterion-specific trade-offs | [7](#7-lfr-warm-start-check-completed-november-30) |
| Employment/Income sex final maps | Two full-reference maps per task | All gates pass; final w10 warm-starts from w0; loss-reduction stopping is not proof of a global optimum | [8](#8-five-seed-downstream-lfr-mlps-completed-november-30), [12](#12-income-fairness-interventions-and-held-out-evaluation) |
| Census race pilot | Six joint-task K10 × w0/1/10 fits; source 42 | Five-group extension and matched race-balanced reconstruction control documented | [15](#15-race-targeted-lfr-public-pilot-completed-december-1) |
| Census race stability | 12 new plus six reused fits = 18; sources 42/123/285 | 17/18 quality pass; the flagged Employment w0 fit is retained; no collapse/cap | [16](#16-race-lfr-public-initialization-stability-completed-december-2) |
| Census race full-reference maps | Four selected maps, source 42 | All gates pass; Employment fair w1, Income fair w10; maps fixed before downstream fitting | [17](#17-race-lfr-downstream-development-comparison-december-2) |
| COMPAS sex/race pilot | 12 fits, K5/10 × w0/1/10 × two targets | 10/12 quality pass; two race holdout-BCE flags; no collapse | [21](#21-compas-lfr-reference-only-pilot-completed-december-4) |
| COMPAS stability | Eight new plus four reused outcomes = 12 | Selected sex K5/race K10 w0/1 pass at all three source seeds | [22](#22-compas-lfr-initialization-stability-completed-december-4) |
| COMPAS full-reference maps | Four maps, source 42 | All gates pass; sex fits 617 reference people, race fits 528 target-pair people and transforms everyone | [23](#23-compas-full-reference-lfr-transformations-completed-december-4) |

Warm starts, public source seeds, prototype counts and fairness weights were reviewed before downstream fitting. Three-source initialization SD is distinct from five-model training SD. Relative-loss stopping, optimizer success and passing utility gates do not establish a global optimum.

## Answers to the research questions

**RQ1 — Does DP-SGD deteriorate fairness?** Overall accuracy usually falls in the controlled raw comparisons, but gap directions vary by task/attribute/definition. Group losses are unequal; neither smaller groups nor all fairness notions have a uniform response. Clipping-only and Poisson controls show that the full SGD-to-DP difference includes sampling/clipping/optimization as well as calibrated noise.

**RQ2 — Can preprocessing or postprocessing help?** EO reliably improves its chosen separation target in these experiments. LFR improves targeted independence/separation under the selected maps, with matched-control accuracy/sufficiency and group-specific costs. Race/sex targeting and dataset choice alter the trade-off; improved absolute fairness under DP is separate from reducing an extra DP-specific loss. The group-rate tables are essential to interpreting the aggregate gaps.

**RQ3 — How do trade-offs change with privacy budget?** At fixed C=1, the Employment ε=1/4/8 test sweep is nearly flat. The clipping-norm sensitivity experiments show larger changes in our settings. This does not establish that epsilon is irrelevant: we did not run a matched full-budget intervention grid on all tasks. Keep stronger privacy (smaller epsilon) distinct from the observed ranking of accuracy means.

**Across datasets:** targeted race-LFR parity gains transfer, but utility costs and EO/LFR rankings differ. Census cohorts overlap and differ in outcome meaning/base rates; COMPAS is much smaller, uses a binary race objective and different C/batch/privacy schedule. Public/reference/calibration sizes and subgroup counts differ. These are plausible sources of different behavior, not experimentally isolated causes. COMPAS sex-LFR development/test differences demonstrate that development selection and seed SD alone cannot guarantee held-out utility.

## Privacy, verification and unfinished scope

Per-model guarantees concern training records conditional on fixed public auxiliary partitions. The latest conservative training-release ledger contains **143 private models/attempts**, basic-sum ε=252.94835301130433 and δ=0.0013769055066384867. This sum spans populations and is not each individual's cost. Nonprivate models/descriptive data and test statistics mean the repository is not an end-to-end DP release. Reused checkpoints/test evaluations add no private training charge. Private sampling/noise RNG state is not exported.

All 137 tests passed before the latest extension. Independent audits reconstruct inputs/maps/checkpoints/rules, expected EO confusions, group rates, accountants, paired effects, SDs and report tables; preservation/resume checks protect prior records. The latest extension verifies all 60 saved race-LFR models and preserves 5,144 prior artifacts. Auditor import/numeric-compatibility fixes are documented in [Sections 25–26](#25-compas-complete-held-out-test-study-completed-december-4); their frozen protocols/equations and scientific outputs are unchanged. This Markdown consolidation reads those saved results without altering any experiment artifact.

Limits: one split per task; five model seeds are not population or split uncertainty; one fixed selected reference map per final pipeline; small-group conditional denominators; no full continuous-score calibration result; household dependence/Census overlap; different dataset-specific targets/groups/schedules. Census race-LFR evaluation extends previously viewed tests. Later Census clipping/C5-EO studies remain development-only. Diabetes130 training, ten seeds, additional budgets/norms, combined LFR+EO and other optional datasets remain deferred. Final report/presentation/submission remain in [plan.md](plan.md).

## Archived initial Employment pilots

Before the controlled grid, V0 used one model initialization (285), 77 inputs with sex/race excluded, C=1, the original splits and 20-epoch MLP. These single-run development results are historical debugging evidence; they have no seed SD and are not pooled into the current five-seed conclusions. V0 remains in Git history rather than a restored folder.

| Archived V0 method | Achieved ε | Single-run dev acc. (%) |
| --- | --- | --- |
| SGD | — | 77.08 |
| DP target 1 | 0.999160 | 75.82 |
| DP target 4 | 3.999411 | 75.81 |
| DP target 8 | 7.999651 | 75.78 |

Settings and archived result files are recoverable from [commit 21d50cf](https://github.com/CiciAa777/privacy-fairness-tradeoffs/tree/21d50cf/V0), including [SETTINGS.txt](https://github.com/CiciAa777/privacy-fairness-tradeoffs/blob/21d50cf/V0/SETTINGS.txt). The controlled rerun changed the primary feature policy and added matched seeds plus Poisson/clipping controls while preserving cohort/target/splits.

## Detailed experiment index

The records below retain their original dates, development/reference/test scope and historical next-step statements. **Use the current overview above for completion status.** All tables, named-group analyses, plots, quality flags and provenance links are kept in this one document.

| Record | Detailed experiment/results tables |
| --- | --- |
| 1 | [Unequal accuracy losses and positive-prediction shifts](#1-unequal-accuracy-losses-and-positive-prediction-shifts) |
| 2 | [Different effects on fairness](#2-different-effects-on-fairness) |
| 3 | [Clipping and privacy-budget effects](#3-clipping-and-privacy-budget-effects) |
| 4 | [Equalized-odds intervention: completed November 30](#4-equalized-odds-intervention-completed-november-30) |
| 5 | [Public-reference LFR pilot: completed November 30](#5-public-reference-lfr-pilot-completed-november-30) |
| 6 | [LFR initialization stability: completed November 30](#6-lfr-initialization-stability-completed-november-30) |
| 7 | [LFR warm-start check: completed November 30](#7-lfr-warm-start-check-completed-november-30) |
| 8 | [Five-seed downstream LFR MLPs: completed November 30](#8-five-seed-downstream-lfr-mlps-completed-november-30) |
| 9 | [Held-out test results: completed November 30](#9-held-out-test-results-completed-november-30) |
| 10 | [Clipping-norm sensitivity: completed November 30](#10-clipping-norm-sensitivity-completed-november-30) |
| 11 | [Five-seed Income baselines: completed November 30](#11-five-seed-income-baselines-completed-november-30) |
| 12 | [Income fairness interventions and held-out evaluation](#12-income-fairness-interventions-and-held-out-evaluation) |
| 13 | [Employment EO at C=5: development follow-up](#13-employment-eo-at-c5-development-follow-up) |
| 14 | [Income clipping sensitivity: development follow-up](#14-income-clipping-sensitivity-development-follow-up) |
| 15 | [Race-targeted LFR public pilot: completed December 1](#15-race-targeted-lfr-public-pilot-completed-december-1) |
| 16 | [Race-LFR public initialization stability: completed December 2](#16-race-lfr-public-initialization-stability-completed-december-2) |
| 17 | [Race-LFR downstream development comparison: December 2](#17-race-lfr-downstream-development-comparison-december-2) |
| 18 | [COMPAS Phase 1 baselines completed December 3](#18-compas-phase-1-baselines-completed-december-3) |
| 19 | [COMPAS Phase 2 clipping sensitivity completed December 3](#19-compas-phase-2-clipping-sensitivity-completed-december-3) |
| 20 | [COMPAS equalized-odds comparison completed December 4](#20-compas-equalized-odds-comparison-completed-december-4) |
| 21 | [COMPAS LFR reference-only pilot (completed December 4)](#21-compas-lfr-reference-only-pilot-completed-december-4) |
| 22 | [COMPAS LFR initialization stability (completed December 4)](#22-compas-lfr-initialization-stability-completed-december-4) |
| 23 | [COMPAS full-reference LFR transformations (completed December 4)](#23-compas-full-reference-lfr-transformations-completed-december-4) |
| 24 | [COMPAS LFR downstream C=2 comparison (completed December 4)](#24-compas-lfr-downstream-c2-comparison-completed-december-4) |
| 25 | [COMPAS complete held-out test study (completed December 4)](#25-compas-complete-held-out-test-study-completed-december-4) |
| 26 | [Employment and Income race-LFR test extensions (completed December 5)](#26-employment-and-income-race-lfr-test-extensions-completed-december-5) |

## Complete group results for every evaluated test pipeline

The expandable sections below contain **all 108 distinct completed test pipeline settings**, summarized across their five seeds: Employment 36 settings/180 outcomes, Income 28/140 and COMPAS 44/220. Every setting includes both sexes, every original race and every race-by-sex intersection: **2,736 pipeline/group summaries**. This covers all tested methods/budgets, global/sex-EO/race-EO variants, sex/race-LFR controls and fair maps, and COMPAS's full clipping grid. It does not imply that deferred Census clipping/C5-EO follow-ups were evaluated on test.

**Reading support:** n and Y+/Y− come from the original fixed test metadata. Rates are % mean ± sample SD. A suffix **[k/5]** means the rate is defined in only k seeds; **— [0/5]** is undefined in every seed, not zero. A one-valid-seed SD is shown as —. Min pred+ / pred− gives the smallest predicted-positive/negative count over the seeds; EO uses expected fractional counts. Warnings flag any true/predicted denominator below 30; they identify unstable conditional-rate evidence even when accuracy itself is defined. Some rows have zero people and remain visible. Percentages are rounded here; source CSVs retain full precision, seed-specific confusion counts and paired statistics.

EO rates are calculated from expected randomized decisions, not thresholded EO probabilities; PPV/NPV are ratios of expected confusion counts. COMPAS race EO keeps the original decisions for the other four races. Race LFR applies its frozen shared transformation to every group; all groups remain in downstream MLP fitting. These additional reporting rows **do not change the prespecified headline fairness-group definitions**.

### Employment — all evaluated test settings

<details>
<summary>Employment — expand 36 test settings, all original groups and intersections</summary>

#### Employment — Sex LFR w0 · DP ε≈1 · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.63 ± 0.04 | 73.39 ± 0.19 | 91.87 ± 0.13 | 43.09 ± 0.29 | 77.76 ± 0.09 | 81.01 ± 0.17 | 21,614 / 7,781 | — |
| sex | Female | 30,995 (16,303/14,692) | 71.98 ± 0.06 | 60.04 ± 0.37 | 80.44 ± 0.40 | 37.40 ± 0.34 | 70.47 ± 0.09 | 74.25 ± 0.29 | 18,440 / 12,265 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.65 ± 0.02 | 64.74 ± 0.29 | 85.71 ± 0.25 | 37.44 ± 0.35 | 74.88 ± 0.12 | 77.07 ± 0.21 | 24,409 / 13,243 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 72.89 ± 0.07 | 53.65 ± 0.27 | 78.36 ± 0.33 | 31.91 ± 0.23 | 68.35 ± 0.09 | 78.16 ± 0.21 | 1,588 / 1,369 | — |
| race | [3] American Indian alone | 463 (223/240) | 70.02 ± 0.24 | 57.49 ± 0.24 | 78.57 ± 0.38 | 37.92 ± 0.29 | 65.82 ± 0.21 | 75.71 ± 0.33 | 265 / 195 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 72.14 ± 0.00 | 71.43 ± 0.00 | 84.27 ± 0.00 | 49.02 ± 0.00 | 75.00 ± 0.00 | 65.00 ± 0.00 | 100 / 40 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.47 ± 0.04 | 72.47 ± 0.22 | 89.77 ± 0.21 | 46.23 ± 0.22 | 74.65 ± 0.05 | 77.62 ± 0.29 | 7,144 / 2,695 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 74.11 ± 0.43 | 73.14 ± 0.43 | 88.50 ± 0.70 | 48.75 ± 0.00 | 74.24 ± 0.15 | 73.76 ± 1.17 | 150 / 55 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.28 ± 0.13 | 73.52 ± 0.33 | 89.48 ± 0.36 | 49.04 ± 0.30 | 73.67 ± 0.07 | 75.96 ± 0.53 | 4,819 / 1,728 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.13 ± 0.07 | 68.75 ± 0.28 | 85.23 ± 0.25 | 43.13 ± 0.35 | 75.45 ± 0.10 | 71.23 ± 0.25 | 1,574 / 715 | — |

<details>
<summary>Race-by-sex intersections — Sex LFR w0 · DP ε≈1 · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.58 ± 0.04 | 71.97 ± 0.20 | 90.95 ± 0.15 | 41.37 ± 0.29 | 78.00 ± 0.10 | 80.06 ± 0.20 | 13,428 / 5,187 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.80 ± 0.03 | 57.70 ± 0.40 | 79.60 ± 0.39 | 34.42 ± 0.41 | 71.09 ± 0.15 | 75.15 ± 0.24 | 10,981 / 8,056 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 74.20 ± 0.11 | 57.49 ± 0.34 | 86.04 ± 0.37 | 35.09 ± 0.35 | 65.81 ± 0.15 | 85.56 ± 0.27 | 839 / 619 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 71.62 ± 0.12 | 49.89 ± 0.24 | 71.72 ± 0.35 | 28.47 ± 0.15 | 71.20 ± 0.06 | 72.04 ± 0.22 | 748 / 749 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 72.77 ± 0.30 | 70.21 ± 0.30 | 89.15 ± 0.00 | 47.17 ± 0.67 | 69.70 ± 0.30 | 80.00 ± 0.20 | 164 / 69 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 67.19 ± 0.37 | 44.39 ± 0.37 | 64.04 ± 0.89 | 30.60 ± 0.00 | 59.48 ± 0.34 | 73.35 ± 0.48 | 100 / 126 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 78.69 ± 0.00 | 81.97 ± 0.00 | 93.02 ± 0.00 | 55.56 ± 0.00 | 80.00 ± 0.00 | 72.73 ± 0.00 | 50 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 67.09 ± 0.00 | 63.29 ± 0.00 | 76.09 ± 0.00 | 45.45 ± 0.00 | 70.00 ± 0.00 | 62.07 ± 0.00 | 50 / 29 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 78.47 ± 0.07 | 80.38 ± 0.13 | 94.75 ± 0.11 | 52.79 ± 0.22 | 77.51 ± 0.06 | 82.40 ± 0.28 | 3,657 / 888 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.90 ± 0.09 | 65.71 ± 0.29 | 84.74 ± 0.33 | 41.91 ± 0.25 | 71.66 ± 0.05 | 75.29 ± 0.33 | 3,487 / 1,807 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 75.00 ± 0.00 | 75.00 ± 0.00 | 90.91 ± 0.00 | 50.00 ± 0.00 | 74.07 ± 0.00 | 77.78 ± 0.00 | 81 / 27 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 73.13 ± 0.90 | 71.11 ± 0.90 | 85.90 ± 1.47 | 47.37 ± 0.00 | 74.43 ± 0.33 | 69.98 ± 2.14 | 69 / 28 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 81.94 ± 0.11 | 78.41 ± 0.16 | 94.64 ± 0.06 | 44.54 ± 0.41 | 81.59 ± 0.13 | 83.23 ± 0.09 | 2,570 / 702 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.68 ± 0.29 | 68.67 ± 0.51 | 83.02 ± 0.74 | 52.14 ± 0.26 | 64.72 ± 0.11 | 71.00 ± 0.79 | 2,249 / 1,021 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 77.72 ± 0.10 | 74.86 ± 0.26 | 91.78 ± 0.26 | 46.15 ± 0.32 | 77.15 ± 0.09 | 79.43 ± 0.44 | 823 / 276 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 70.83 ± 0.07 | 63.12 ± 0.31 | 78.78 ± 0.26 | 40.61 ± 0.39 | 73.60 ± 0.13 | 66.08 ± 0.16 | 751 / 439 | — |

</details>


#### Employment — Sex LFR w0 · Poisson, clipped/no noise · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.60 ± 0.03 | 73.47 ± 0.16 | 91.91 ± 0.11 | 43.23 ± 0.23 | 77.71 ± 0.07 | 81.05 ± 0.14 | 21,640 / 7,787 | — |
| sex | Female | 30,995 (16,303/14,692) | 71.99 ± 0.02 | 60.25 ± 0.24 | 80.65 ± 0.24 | 37.61 ± 0.23 | 70.41 ± 0.07 | 74.39 ± 0.16 | 18,557 / 12,263 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.63 ± 0.01 | 64.89 ± 0.18 | 85.82 ± 0.15 | 37.64 ± 0.22 | 74.80 ± 0.08 | 77.15 ± 0.13 | 24,515 / 13,263 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 72.82 ± 0.15 | 53.77 ± 0.31 | 78.42 ± 0.24 | 32.10 ± 0.40 | 68.23 ± 0.22 | 78.16 ± 0.13 | 1,586 / 1,365 | — |
| race | [3] American Indian alone | 463 (223/240) | 69.94 ± 0.10 | 57.58 ± 0.19 | 78.57 ± 0.20 | 38.08 ± 0.23 | 65.72 ± 0.11 | 75.66 ± 0.14 | 266 / 195 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 72.14 ± 0.00 | 71.43 ± 0.00 | 84.27 ± 0.00 | 49.02 ± 0.00 | 75.00 ± 0.00 | 65.00 ± 0.00 | 100 / 40 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.49 ± 0.03 | 72.60 ± 0.16 | 89.91 ± 0.15 | 46.37 ± 0.19 | 74.61 ± 0.05 | 77.80 ± 0.19 | 7,161 / 2,697 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 74.30 ± 0.22 | 73.33 ± 0.22 | 88.82 ± 0.35 | 48.75 ± 0.00 | 74.31 ± 0.08 | 74.28 ± 0.60 | 151 / 55 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.32 ± 0.05 | 73.69 ± 0.30 | 89.65 ± 0.28 | 49.21 ± 0.33 | 73.64 ± 0.07 | 76.20 ± 0.37 | 4,833 / 1,720 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.15 ± 0.08 | 68.91 ± 0.20 | 85.37 ± 0.21 | 43.30 ± 0.22 | 75.41 ± 0.06 | 71.37 ± 0.23 | 1,581 / 712 | — |

<details>
<summary>Race-by-sex intersections — Sex LFR w0 · Poisson, clipped/no noise · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.54 ± 0.01 | 72.05 ± 0.15 | 90.98 ± 0.11 | 41.51 ± 0.21 | 77.95 ± 0.07 | 80.07 ± 0.14 | 13,449 / 5,197 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.80 ± 0.02 | 57.92 ± 0.23 | 79.80 ± 0.21 | 34.66 ± 0.24 | 71.00 ± 0.09 | 75.27 ± 0.13 | 11,066 / 8,061 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 74.12 ± 0.30 | 57.69 ± 0.46 | 86.16 ± 0.39 | 35.33 ± 0.63 | 65.69 ± 0.36 | 85.62 ± 0.30 | 837 / 614 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 71.55 ± 0.06 | 49.96 ± 0.17 | 71.72 ± 0.21 | 28.61 ± 0.15 | 71.11 ± 0.07 | 72.00 ± 0.12 | 749 / 751 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 72.60 ± 0.23 | 70.38 ± 0.23 | 89.15 ± 0.00 | 47.55 ± 0.52 | 69.53 ± 0.23 | 79.88 ± 0.16 | 165 / 69 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 67.19 ± 0.20 | 44.39 ± 0.20 | 64.04 ± 0.48 | 30.60 ± 0.00 | 59.49 ± 0.18 | 73.34 ± 0.26 | 101 / 126 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 78.69 ± 0.00 | 81.97 ± 0.00 | 93.02 ± 0.00 | 55.56 ± 0.00 | 80.00 ± 0.00 | 72.73 ± 0.00 | 50 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 67.09 ± 0.00 | 63.29 ± 0.00 | 76.09 ± 0.00 | 45.45 ± 0.00 | 70.00 ± 0.00 | 62.07 ± 0.00 | 50 / 29 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 78.47 ± 0.03 | 80.44 ± 0.12 | 94.79 ± 0.08 | 52.88 ± 0.20 | 77.49 ± 0.05 | 82.50 ± 0.17 | 3,660 / 885 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.94 ± 0.04 | 65.91 ± 0.21 | 84.97 ± 0.22 | 42.09 ± 0.20 | 71.62 ± 0.05 | 75.50 ± 0.21 | 3,501 / 1,806 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 75.00 ± 0.00 | 75.00 ± 0.00 | 90.91 ± 0.00 | 50.00 ± 0.00 | 74.07 ± 0.00 | 77.78 ± 0.00 | 81 / 27 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 73.54 ± 0.45 | 71.52 ± 0.45 | 86.56 ± 0.73 | 47.37 ± 0.00 | 74.58 ± 0.16 | 70.94 ± 1.10 | 70 / 28 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 81.94 ± 0.09 | 78.49 ± 0.15 | 94.71 ± 0.09 | 44.68 ± 0.35 | 81.55 ± 0.11 | 83.36 ± 0.19 | 2,572 / 702 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.75 ± 0.13 | 68.93 ± 0.44 | 83.33 ± 0.53 | 52.34 ± 0.33 | 64.71 ± 0.01 | 71.28 ± 0.51 | 2,261 / 1,018 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 77.72 ± 0.14 | 74.97 ± 0.22 | 91.87 ± 0.28 | 46.29 ± 0.11 | 77.11 ± 0.02 | 79.56 ± 0.52 | 825 / 275 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 70.86 ± 0.10 | 63.32 ± 0.22 | 78.98 ± 0.16 | 40.81 ± 0.33 | 73.55 ± 0.13 | 66.21 ± 0.12 | 756 / 437 | — |

</details>


#### Employment — Sex LFR w0 · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.96 ± 0.10 | 72.00 ± 0.55 | 91.01 ± 0.36 | 40.81 ± 0.86 | 78.53 ± 0.29 | 80.07 ± 0.41 | 21,104 / 8,092 | — |
| sex | Female | 30,995 (16,303/14,692) | 71.64 ± 0.13 | 57.90 ± 0.80 | 78.08 ± 0.88 | 35.51 ± 0.71 | 70.93 ± 0.18 | 72.62 ± 0.59 | 17,718 / 12,729 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.60 ± 0.05 | 63.02 ± 0.65 | 84.14 ± 0.61 | 35.53 ± 0.70 | 75.51 ± 0.23 | 75.75 ± 0.51 | 23,694 / 13,752 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 73.22 ± 0.21 | 51.35 ± 0.97 | 76.26 ± 0.86 | 29.45 ± 1.08 | 69.49 ± 0.55 | 77.18 ± 0.38 | 1,495 / 1,410 | — |
| race | [3] American Indian alone | 463 (223/240) | 70.28 ± 0.39 | 56.03 ± 0.87 | 77.31 ± 1.25 | 36.25 ± 0.59 | 66.46 ± 0.22 | 75.16 ± 0.89 | 255 / 199 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 72.29 ± 0.32 | 70.71 ± 0.71 | 83.82 ± 0.62 | 47.84 ± 1.07 | 75.36 ± 0.34 | 64.89 ± 0.65 | 98 / 40 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.71 ± 0.07 | 70.81 ± 0.60 | 88.60 ± 0.44 | 43.83 ± 0.84 | 75.40 ± 0.26 | 76.48 ± 0.42 | 6,947 / 2,821 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 72.85 ± 0.53 | 70.53 ± 0.97 | 85.35 ± 1.19 | 47.00 ± 0.68 | 74.25 ± 0.15 | 69.55 ± 1.52 | 144 / 59 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 73.99 ± 0.10 | 71.35 ± 0.84 | 87.45 ± 0.76 | 46.66 ± 0.96 | 74.19 ± 0.23 | 73.51 ± 0.85 | 4,647 / 1,813 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.08 ± 0.06 | 67.33 ± 0.60 | 84.02 ± 0.50 | 41.37 ± 0.76 | 75.96 ± 0.23 | 70.23 ± 0.40 | 1,539 / 734 | — |

<details>
<summary>Race-by-sex intersections — Sex LFR w0 · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.71 ± 0.06 | 70.76 ± 0.51 | 90.07 ± 0.37 | 39.61 ± 0.73 | 78.58 ± 0.24 | 79.05 ± 0.43 | 13,152 / 5,353 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.56 ± 0.13 | 55.49 ± 0.79 | 77.22 ± 0.89 | 32.39 ± 0.69 | 71.71 ± 0.20 | 73.63 ± 0.57 | 10,542 / 8,369 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 74.98 ± 0.26 | 55.17 ± 0.86 | 84.27 ± 0.72 | 32.32 ± 0.98 | 67.18 ± 0.49 | 84.58 ± 0.42 | 796 / 643 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 71.51 ± 0.19 | 47.64 ± 1.08 | 69.33 ± 0.97 | 26.34 ± 1.20 | 72.11 ± 0.65 | 70.99 ± 0.35 | 699 / 767 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 73.28 ± 0.47 | 68.85 ± 0.97 | 88.37 ± 1.10 | 45.09 ± 1.03 | 70.46 ± 0.37 | 79.54 ± 1.34 | 159 / 71 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 67.19 ± 0.57 | 42.81 ± 0.80 | 62.13 ± 1.61 | 29.25 ± 0.33 | 59.83 ± 0.51 | 72.71 ± 0.80 | 96 / 128 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 79.02 ± 0.73 | 80.33 ± 1.64 | 92.09 ± 1.27 | 52.22 ± 3.04 | 80.83 ± 0.77 | 71.78 ± 2.51 | 48 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 67.09 ± 0.00 | 63.29 ± 0.00 | 76.09 ± 0.00 | 45.45 ± 0.00 | 70.00 ± 0.00 | 62.07 ± 0.00 | 50 / 29 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 79.31 ± 0.29 | 78.52 ± 0.59 | 93.97 ± 0.23 | 48.84 ± 1.28 | 78.70 ± 0.40 | 81.56 ± 0.22 | 3,551 / 950 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.63 ± 0.13 | 64.22 ± 0.61 | 83.16 ± 0.65 | 40.53 ± 0.57 | 71.95 ± 0.13 | 73.87 ± 0.57 | 3,396 / 1,871 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 74.81 ± 0.77 | 72.22 ± 1.13 | 88.48 ± 1.36 | 46.67 ± 1.30 | 74.87 ± 0.49 | 74.73 ± 2.19 | 77 / 28 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 70.71 ± 1.24 | 68.69 ± 1.24 | 81.97 ± 2.01 | 47.37 ± 0.00 | 73.52 ± 0.47 | 64.60 ± 2.64 | 67 / 29 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 82.47 ± 0.07 | 77.10 ± 0.51 | 94.07 ± 0.33 | 41.71 ± 0.89 | 82.47 ± 0.26 | 82.50 ± 0.58 | 2,513 / 732 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 65.58 ± 0.26 | 65.65 ± 1.18 | 79.18 ± 1.32 | 50.08 ± 1.02 | 64.56 ± 0.12 | 67.57 ± 0.98 | 2,134 / 1,081 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 78.07 ± 0.21 | 73.51 ± 0.59 | 90.98 ± 0.31 | 43.85 ± 1.07 | 77.89 ± 0.36 | 78.57 ± 0.28 | 807 / 285 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 70.41 ± 0.20 | 61.63 ± 0.62 | 77.17 ± 0.69 | 39.31 ± 0.51 | 73.83 ± 0.08 | 64.92 ± 0.50 | 732 / 449 | — |

</details>


#### Employment — Sex LFR w10 · DP ε≈1 · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.74 ± 0.05 | 67.58 ± 0.16 | 87.28 ± 0.11 | 35.27 ± 0.25 | 80.23 ± 0.09 | 75.62 ± 0.11 | 19,909 / 9,516 | — |
| sex | Female | 30,995 (16,303/14,692) | 71.88 ± 0.04 | 66.35 ± 0.26 | 86.34 ± 0.27 | 44.18 ± 0.25 | 68.44 ± 0.06 | 78.65 ± 0.26 | 20,473 / 10,317 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.50 ± 0.02 | 64.83 ± 0.18 | 85.65 ± 0.16 | 37.73 ± 0.20 | 74.72 ± 0.06 | 76.92 ± 0.14 | 24,516 / 13,261 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 74.33 ± 0.06 | 53.05 ± 0.57 | 79.25 ± 0.66 | 30.01 ± 0.49 | 69.90 ± 0.17 | 79.33 ± 0.41 | 1,564 / 1,369 | — |
| race | [3] American Indian alone | 463 (223/240) | 70.02 ± 0.28 | 59.57 ± 0.28 | 80.72 ± 0.00 | 39.92 ± 0.54 | 65.27 ± 0.31 | 77.03 ± 0.16 | 274 / 186 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 87.50 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 20.00 ± 0.00 | 75.00 ± 0.00 | 100.00 ± 0.00 | 4 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 71.86 ± 0.39 | 72.29 ± 0.93 | 84.72 ± 1.00 | 50.59 ± 0.88 | 74.51 ± 0.17 | 64.98 ± 1.14 | 99 / 38 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.62 ± 0.05 | 73.49 ± 0.21 | 90.75 ± 0.19 | 47.32 ± 0.25 | 74.41 ± 0.07 | 78.98 ± 0.27 | 7,248 / 2,601 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 76.62 ± 0.26 | 72.75 ± 0.26 | 90.24 ± 0.43 | 45.00 ± 0.00 | 76.10 ± 0.09 | 78.02 ± 0.76 | 150 / 56 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.19 ± 0.13 | 74.75 ± 0.30 | 90.43 ± 0.15 | 50.71 ± 0.54 | 73.23 ± 0.18 | 77.06 ± 0.09 | 4,914 / 1,636 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.23 ± 0.05 | 70.08 ± 0.21 | 86.40 ± 0.17 | 44.70 ± 0.29 | 75.04 ± 0.09 | 72.33 ± 0.17 | 1,611 / 682 | — |

<details>
<summary>Race-by-sex intersections — Sex LFR w10 · DP ε≈1 · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.42 ± 0.05 | 65.56 ± 0.14 | 85.63 ± 0.12 | 33.20 ± 0.19 | 80.62 ± 0.07 | 74.24 ± 0.11 | 12,237 / 6,414 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.65 ± 0.07 | 64.12 ± 0.22 | 85.68 ± 0.25 | 41.21 ± 0.21 | 68.85 ± 0.07 | 79.43 ± 0.23 | 12,279 / 6,847 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 76.09 ± 0.18 | 51.35 ± 0.59 | 81.21 ± 0.55 | 27.92 ± 0.64 | 69.54 ± 0.36 | 83.01 ± 0.31 | 748 / 700 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 72.60 ± 0.22 | 54.70 ± 0.56 | 77.56 ± 0.78 | 32.26 ± 0.37 | 70.24 ± 0.08 | 75.47 ± 0.56 | 816 / 669 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 73.53 ± 0.19 | 66.04 ± 0.19 | 86.05 ± 0.00 | 41.70 ± 0.42 | 71.52 ± 0.21 | 77.44 ± 0.13 | 155 / 79 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 66.40 ± 0.50 | 52.89 ± 0.50 | 73.40 ± 0.00 | 38.51 ± 0.85 | 57.22 ± 0.54 | 76.72 ± 0.25 | 119 / 106 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 83.33 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 25.00 ± 0.00 | 66.67 ± 0.00 | 100.00 ± 0.00 | 3 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 79.34 ± 0.90 | 72.79 ± 0.90 | 86.98 ± 1.27 | 38.89 ± 0.00 | 84.23 ± 0.19 | 66.32 ± 2.22 | 44 / 16 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 66.08 ± 0.57 | 71.90 ± 1.39 | 82.61 ± 1.54 | 56.97 ± 1.36 | 66.90 ± 0.32 | 64.02 ± 1.56 | 55 / 21 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 79.02 ± 0.09 | 74.89 ± 0.19 | 91.00 ± 0.15 | 43.97 ± 0.32 | 79.89 ± 0.10 | 76.43 ± 0.25 | 3,402 / 1,136 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.72 ± 0.03 | 72.29 ± 0.24 | 90.51 ± 0.23 | 49.52 ± 0.24 | 69.56 ± 0.05 | 80.97 ± 0.31 | 3,842 / 1,462 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 76.48 ± 0.51 | 70.93 ± 0.51 | 88.79 ± 0.83 | 42.86 ± 0.00 | 76.50 ± 0.17 | 76.45 ± 1.33 | 76 / 31 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 76.77 ± 0.00 | 74.75 ± 0.00 | 91.80 ± 0.00 | 47.37 ± 0.00 | 75.68 ± 0.00 | 80.00 ± 0.00 | 74 / 25 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 81.86 ± 0.18 | 74.86 ± 0.20 | 91.96 ± 0.02 | 39.19 ± 0.58 | 83.03 ± 0.21 | 78.38 ± 0.12 | 2,452 / 817 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.59 ± 0.08 | 74.65 ± 0.41 | 88.52 ± 0.32 | 58.68 ± 0.52 | 63.48 ± 0.12 | 75.77 ± 0.28 | 2,462 / 819 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 78.37 ± 0.04 | 71.25 ± 0.16 | 89.43 ± 0.13 | 40.39 ± 0.22 | 78.98 ± 0.07 | 76.86 ± 0.16 | 785 / 317 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 70.41 ± 0.09 | 69.01 ± 0.36 | 83.42 ± 0.27 | 48.29 ± 0.51 | 71.28 ± 0.16 | 68.46 ± 0.18 | 822 / 365 | — |

</details>


#### Employment — Sex LFR w10 · Poisson, clipped/no noise · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.77 ± 0.04 | 67.74 ± 0.17 | 87.43 ± 0.16 | 35.45 ± 0.20 | 80.18 ± 0.06 | 75.80 ± 0.18 | 19,959 / 9,471 | — |
| sex | Female | 30,995 (16,303/14,692) | 71.88 ± 0.02 | 66.53 ± 0.17 | 86.51 ± 0.16 | 44.36 ± 0.19 | 68.39 ± 0.05 | 78.80 ± 0.15 | 20,564 / 10,321 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.51 ± 0.02 | 65.00 ± 0.17 | 85.82 ± 0.16 | 37.90 ± 0.18 | 74.67 ± 0.06 | 77.08 ± 0.15 | 24,587 / 13,209 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 74.30 ± 0.10 | 53.30 ± 0.37 | 79.50 ± 0.40 | 30.27 ± 0.37 | 69.78 ± 0.17 | 79.46 ± 0.25 | 1,576 / 1,374 | — |
| race | [3] American Indian alone | 463 (223/240) | 70.02 ± 0.18 | 59.74 ± 0.25 | 80.90 ± 0.25 | 40.08 ± 0.35 | 65.22 ± 0.19 | 77.15 ± 0.22 | 275 / 185 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 87.50 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 20.00 ± 0.00 | 75.00 ± 0.00 | 100.00 ± 0.00 | 4 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 72.14 ± 0.51 | 72.86 ± 0.51 | 85.39 ± 0.79 | 50.98 ± 0.00 | 74.51 ± 0.18 | 65.81 ± 1.23 | 101 / 37 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.66 ± 0.03 | 73.66 ± 0.12 | 90.93 ± 0.12 | 47.49 ± 0.14 | 74.38 ± 0.03 | 79.24 ± 0.18 | 7,274 / 2,590 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 76.71 ± 0.22 | 72.85 ± 0.22 | 90.39 ± 0.35 | 45.00 ± 0.00 | 76.13 ± 0.07 | 78.30 ± 0.62 | 150 / 56 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.16 ± 0.07 | 74.90 ± 0.18 | 90.53 ± 0.11 | 50.93 ± 0.29 | 73.16 ± 0.09 | 77.16 ± 0.12 | 4,927 / 1,646 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.26 ± 0.05 | 70.23 ± 0.23 | 86.54 ± 0.22 | 44.86 ± 0.27 | 75.01 ± 0.07 | 72.49 ± 0.23 | 1,614 / 679 | — |

<details>
<summary>Race-by-sex intersections — Sex LFR w10 · Poisson, clipped/no noise · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.46 ± 0.04 | 65.71 ± 0.18 | 85.78 ± 0.18 | 33.35 ± 0.19 | 80.58 ± 0.06 | 74.40 ± 0.18 | 12,259 / 6,378 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.65 ± 0.05 | 64.31 ± 0.17 | 85.86 ± 0.16 | 41.39 ± 0.18 | 68.80 ± 0.06 | 79.58 ± 0.15 | 12,328 / 6,831 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 76.05 ± 0.15 | 51.61 ± 0.36 | 81.46 ± 0.35 | 28.19 ± 0.41 | 69.40 ± 0.24 | 83.15 ± 0.21 | 754 / 704 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 72.59 ± 0.11 | 54.95 ± 0.38 | 77.80 ± 0.46 | 32.53 ± 0.33 | 70.13 ± 0.11 | 75.59 ± 0.31 | 822 / 670 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 73.62 ± 0.00 | 66.30 ± 0.47 | 86.36 ± 0.42 | 41.89 ± 0.52 | 71.50 ± 0.15 | 77.78 ± 0.39 | 155 / 78 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 66.32 ± 0.37 | 52.98 ± 0.37 | 73.40 ± 0.00 | 38.66 ± 0.62 | 57.12 ± 0.39 | 76.68 ± 0.18 | 120 / 106 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 83.33 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 25.00 ± 0.00 | 66.67 ± 0.00 | 100.00 ± 0.00 | 3 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 80.00 ± 0.73 | 73.44 ± 0.73 | 87.91 ± 1.04 | 38.89 ± 0.00 | 84.37 ± 0.16 | 67.94 ± 1.81 | 44 / 16 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 66.08 ± 0.57 | 72.41 ± 0.57 | 83.04 ± 0.97 | 57.58 ± 0.00 | 66.78 ± 0.26 | 64.24 ± 1.36 | 57 / 21 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 79.10 ± 0.06 | 75.10 ± 0.12 | 91.21 ± 0.13 | 44.16 ± 0.12 | 79.86 ± 0.03 | 76.79 ± 0.24 | 3,417 / 1,127 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.72 ± 0.04 | 72.44 ± 0.13 | 90.64 ± 0.11 | 49.68 ± 0.16 | 69.52 ± 0.05 | 81.13 ± 0.14 | 3,857 / 1,463 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 76.67 ± 0.41 | 71.11 ± 0.41 | 89.09 ± 0.68 | 42.86 ± 0.00 | 76.56 ± 0.14 | 76.94 ± 1.08 | 76 / 31 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 76.77 ± 0.00 | 74.75 ± 0.00 | 91.80 ± 0.00 | 47.37 ± 0.00 | 75.68 ± 0.00 | 80.00 ± 0.00 | 74 / 25 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 81.78 ± 0.12 | 74.98 ± 0.13 | 91.99 ± 0.05 | 39.51 ± 0.38 | 82.92 ± 0.14 | 78.37 ± 0.14 | 2,459 / 816 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.61 ± 0.04 | 74.82 ± 0.24 | 88.69 ± 0.21 | 58.83 ± 0.28 | 63.46 ± 0.06 | 75.97 ± 0.23 | 2,468 / 828 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 78.43 ± 0.10 | 71.34 ± 0.19 | 89.54 ± 0.19 | 40.44 ± 0.27 | 78.99 ± 0.09 | 77.04 ± 0.28 | 786 / 315 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 70.41 ± 0.07 | 69.21 ± 0.30 | 83.59 ± 0.28 | 48.54 ± 0.33 | 71.22 ± 0.08 | 68.58 ± 0.25 | 827 / 364 | — |

</details>


#### Employment — Sex LFR w10 · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.74 ± 0.08 | 66.10 ± 0.65 | 86.09 ± 0.58 | 33.31 ± 0.78 | 80.91 ± 0.26 | 74.52 ± 0.57 | 19,328 / 9,762 | — |
| sex | Female | 30,995 (16,303/14,692) | 71.88 ± 0.03 | 64.57 ± 0.71 | 84.65 ± 0.67 | 42.29 ± 0.76 | 68.96 ± 0.22 | 77.22 ± 0.53 | 19,771 / 10,677 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.49 ± 0.04 | 63.35 ± 0.62 | 84.34 ± 0.57 | 36.03 ± 0.69 | 75.30 ± 0.23 | 75.83 ± 0.48 | 23,792 / 13,602 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 74.21 ± 0.14 | 50.99 ± 0.74 | 76.93 ± 0.77 | 28.19 ± 0.75 | 70.59 ± 0.36 | 77.97 ± 0.41 | 1,492 / 1,427 | — |
| race | [3] American Indian alone | 463 (223/240) | 69.94 ± 0.42 | 56.80 ± 1.34 | 77.76 ± 1.37 | 37.33 ± 1.43 | 65.94 ± 0.58 | 75.22 ± 0.85 | 256 / 192 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 87.50 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 20.00 ± 0.00 | 75.00 ± 0.00 | 100.00 ± 0.00 | 4 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 70.57 ± 0.60 | 68.43 ± 1.85 | 80.67 ± 1.85 | 47.06 ± 1.96 | 74.95 ± 0.43 | 61.15 ± 1.55 | 93 / 41 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.65 ± 0.07 | 71.66 ± 0.71 | 89.26 ± 0.63 | 44.99 ± 0.82 | 75.05 ± 0.21 | 77.17 ± 0.78 | 7,011 / 2,708 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 75.75 ± 0.40 | 71.69 ± 0.55 | 88.66 ± 0.70 | 44.75 ± 0.56 | 75.88 ± 0.22 | 75.44 ± 1.11 | 147 / 57 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.29 ± 0.10 | 72.91 ± 0.85 | 88.99 ± 0.76 | 48.25 ± 0.99 | 73.88 ± 0.23 | 75.42 ± 0.94 | 4,751 / 1,706 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.36 ± 0.27 | 68.18 ± 0.89 | 84.95 ± 0.54 | 42.11 ± 1.45 | 75.84 ± 0.52 | 71.21 ± 0.28 | 1,553 / 702 | — |

<details>
<summary>Race-by-sex intersections — Sex LFR w10 · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.36 ± 0.09 | 64.29 ± 0.61 | 84.55 ± 0.55 | 31.61 ± 0.70 | 81.18 ± 0.24 | 73.30 ± 0.51 | 11,922 / 6,537 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.70 ± 0.03 | 62.44 ± 0.64 | 84.09 ± 0.60 | 39.42 ± 0.68 | 69.40 ± 0.21 | 78.18 ± 0.45 | 11,870 / 7,065 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 76.23 ± 0.28 | 48.82 ± 0.90 | 78.48 ± 0.88 | 25.54 ± 0.98 | 70.70 ± 0.60 | 81.52 ± 0.46 | 703 / 733 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 72.23 ± 0.13 | 53.11 ± 0.59 | 75.58 ± 0.69 | 31.05 ± 0.51 | 70.49 ± 0.17 | 74.20 ± 0.41 | 789 / 694 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 73.45 ± 0.71 | 63.74 ± 1.42 | 83.88 ± 1.39 | 39.25 ± 1.84 | 72.24 ± 0.79 | 75.62 ± 1.37 | 146 / 81 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 66.32 ± 0.20 | 49.65 ± 1.26 | 69.36 ± 1.39 | 35.82 ± 1.18 | 57.60 ± 0.35 | 74.92 ± 0.53 | 110 / 111 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 83.33 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 25.00 ± 0.00 | 66.67 ± 0.00 | 100.00 ± 0.00 | 3 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 77.05 ± 1.64 | 69.18 ± 2.93 | 82.79 ± 3.12 | 36.67 ± 3.04 | 84.38 ± 0.81 | 60.89 ± 3.64 | 40 / 17 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 65.57 ± 0.57 | 67.85 ± 1.13 | 78.70 ± 0.97 | 52.73 ± 1.66 | 67.54 ± 0.57 | 61.42 ± 0.90 | 53 / 24 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 79.21 ± 0.10 | 72.88 ± 0.69 | 89.61 ± 0.57 | 40.76 ± 0.91 | 80.85 ± 0.25 | 74.83 ± 0.76 | 3,287 / 1,195 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.60 ± 0.05 | 70.62 ± 0.73 | 88.90 ± 0.69 | 47.78 ± 0.77 | 69.94 ± 0.17 | 79.02 ± 0.80 | 3,724 / 1,513 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 76.11 ± 0.41 | 70.19 ± 0.41 | 87.88 ± 0.00 | 42.38 ± 1.06 | 76.52 ± 0.46 | 75.15 ± 0.34 | 75 / 32 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 75.35 ± 0.90 | 73.33 ± 0.90 | 89.51 ± 1.47 | 47.37 ± 0.00 | 75.20 ± 0.30 | 75.83 ± 2.64 | 72 / 25 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 82.02 ± 0.15 | 73.37 ± 0.72 | 90.98 ± 0.64 | 36.66 ± 0.90 | 83.81 ± 0.24 | 77.12 ± 1.01 | 2,383 / 843 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.63 ± 0.10 | 72.46 ± 0.98 | 86.51 ± 0.91 | 56.27 ± 1.07 | 63.91 ± 0.20 | 73.80 ± 0.87 | 2,368 / 863 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 78.26 ± 0.12 | 70.16 ± 0.58 | 88.48 ± 0.40 | 39.07 ± 0.90 | 79.36 ± 0.31 | 75.70 ± 0.39 | 768 / 323 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 70.76 ± 0.44 | 66.36 ± 1.25 | 81.47 ± 0.73 | 44.63 ± 2.03 | 72.41 ± 0.73 | 67.53 ± 0.26 | 782 / 379 | — |

</details>


#### Employment — Race LFR w0 · DP ε≈1 · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.57 ± 0.04 | 73.02 ± 0.10 | 91.52 ± 0.05 | 42.68 ± 0.19 | 77.86 ± 0.07 | 80.47 ± 0.05 | 21,532 / 7,933 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.05 ± 0.02 | 61.07 ± 0.23 | 81.48 ± 0.21 | 38.42 ± 0.25 | 70.18 ± 0.08 | 74.98 ± 0.14 | 18,842 / 11,973 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.64 ± 0.04 | 64.81 ± 0.17 | 85.76 ± 0.12 | 37.52 ± 0.24 | 74.85 ± 0.09 | 77.11 ± 0.09 | 24,505 / 13,264 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 72.78 ± 0.10 | 53.55 ± 0.26 | 78.13 ± 0.24 | 31.93 ± 0.31 | 68.27 ± 0.17 | 77.97 ± 0.13 | 1,583 / 1,374 | — |
| race | [3] American Indian alone | 463 (223/240) | 69.89 ± 0.25 | 58.66 ± 0.25 | 79.64 ± 0.51 | 39.17 ± 0.00 | 65.39 ± 0.15 | 76.28 ± 0.45 | 270 / 190 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 72.14 ± 0.00 | 71.43 ± 0.00 | 84.27 ± 0.00 | 49.02 ± 0.00 | 75.00 ± 0.00 | 65.00 ± 0.00 | 100 / 40 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.51 ± 0.03 | 73.46 ± 0.12 | 90.63 ± 0.11 | 47.42 ± 0.15 | 74.34 ± 0.04 | 78.74 ± 0.15 | 7,249 / 2,611 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 74.88 ± 0.00 | 73.91 ± 0.00 | 89.76 ± 0.00 | 48.75 ± 0.00 | 74.51 ± 0.00 | 75.93 ± 0.00 | 153 / 54 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.31 ± 0.04 | 74.70 ± 0.27 | 90.49 ± 0.23 | 50.50 ± 0.36 | 73.32 ± 0.09 | 77.24 ± 0.29 | 4,899 / 1,656 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.20 ± 0.09 | 69.00 ± 0.20 | 85.49 ± 0.11 | 43.35 ± 0.35 | 75.42 ± 0.13 | 71.51 ± 0.08 | 1,584 / 710 | — |

<details>
<summary>Race-by-sex intersections — Race LFR w0 · DP ε≈1 · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.57 ± 0.04 | 71.26 ± 0.13 | 90.36 ± 0.08 | 40.46 ± 0.22 | 78.27 ± 0.08 | 79.30 ± 0.08 | 13,300 / 5,346 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.80 ± 0.05 | 58.52 ± 0.22 | 80.39 ± 0.18 | 35.27 ± 0.26 | 70.79 ± 0.11 | 75.64 ± 0.10 | 11,205 / 7,918 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 73.63 ± 0.21 | 56.81 ± 0.26 | 84.61 ± 0.14 | 34.99 ± 0.40 | 65.49 ± 0.25 | 84.33 ± 0.11 | 829 / 630 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 71.95 ± 0.12 | 50.36 ± 0.29 | 72.52 ± 0.39 | 28.61 ± 0.22 | 71.33 ± 0.09 | 72.58 ± 0.24 | 754 / 742 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 72.51 ± 0.23 | 69.96 ± 0.23 | 88.68 ± 0.42 | 47.17 ± 0.00 | 69.59 ± 0.10 | 79.32 ± 0.62 | 164 / 70 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 67.19 ± 0.37 | 47.02 ± 0.37 | 67.23 ± 0.89 | 32.84 ± 0.00 | 58.95 ± 0.32 | 74.51 ± 0.51 | 106 / 120 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 78.69 ± 0.00 | 81.97 ± 0.00 | 93.02 ± 0.00 | 55.56 ± 0.00 | 80.00 ± 0.00 | 72.73 ± 0.00 | 50 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 67.09 ± 0.00 | 63.29 ± 0.00 | 76.09 ± 0.00 | 45.45 ± 0.00 | 70.00 ± 0.00 | 62.07 ± 0.00 | 50 / 29 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 78.42 ± 0.02 | 80.65 ± 0.08 | 94.91 ± 0.05 | 53.26 ± 0.13 | 77.38 ± 0.04 | 82.72 ± 0.11 | 3,673 / 876 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 73.03 ± 0.05 | 67.31 ± 0.21 | 86.30 ± 0.21 | 43.57 ± 0.23 | 71.23 ± 0.07 | 76.72 ± 0.21 | 3,575 / 1,728 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 75.00 ± 0.00 | 75.00 ± 0.00 | 90.91 ± 0.00 | 50.00 ± 0.00 | 74.07 ± 0.00 | 77.78 ± 0.00 | 81 / 27 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 74.75 ± 0.00 | 72.73 ± 0.00 | 88.52 ± 0.00 | 47.37 ± 0.00 | 75.00 ± 0.00 | 74.07 ± 0.00 | 72 / 27 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 81.84 ± 0.05 | 79.25 ± 0.05 | 95.19 ± 0.02 | 46.01 ± 0.15 | 81.18 ± 0.05 | 84.34 ± 0.05 | 2,602 / 680 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.85 ± 0.05 | 70.19 ± 0.54 | 84.60 ± 0.50 | 53.60 ± 0.60 | 64.52 ± 0.13 | 72.35 ± 0.39 | 2,295 / 975 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 77.63 ± 0.18 | 74.27 ± 0.27 | 91.24 ± 0.10 | 45.46 ± 0.59 | 77.31 ± 0.21 | 78.57 ± 0.14 | 817 / 282 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.04 ± 0.11 | 64.14 ± 0.33 | 79.83 ± 0.19 | 41.59 ± 0.53 | 73.39 ± 0.20 | 66.84 ± 0.03 | 762 / 428 | — |

</details>


#### Employment — Race LFR w0 · Poisson, clipped/no noise · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.54 ± 0.03 | 73.15 ± 0.11 | 91.60 ± 0.07 | 42.89 ± 0.17 | 77.79 ± 0.06 | 80.56 ± 0.10 | 21,563 / 7,899 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.06 ± 0.03 | 61.29 ± 0.39 | 81.70 ± 0.39 | 38.64 ± 0.39 | 70.11 ± 0.11 | 75.14 ± 0.28 | 18,787 / 11,914 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.63 ± 0.03 | 64.95 ± 0.18 | 85.88 ± 0.16 | 37.71 ± 0.21 | 74.78 ± 0.07 | 77.21 ± 0.15 | 24,544 / 13,238 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 72.84 ± 0.15 | 53.78 ± 0.26 | 78.45 ± 0.41 | 32.09 ± 0.15 | 68.25 ± 0.08 | 78.18 ± 0.30 | 1,587 / 1,368 | — |
| race | [3] American Indian alone | 463 (223/240) | 69.94 ± 0.47 | 58.96 ± 0.67 | 80.00 ± 1.17 | 39.42 ± 0.23 | 65.35 ± 0.23 | 76.54 ± 1.00 | 269 / 186 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 72.57 ± 0.39 | 71.86 ± 0.39 | 84.94 ± 0.62 | 49.02 ± 0.00 | 75.15 ± 0.14 | 66.00 ± 0.91 | 100 / 39 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.47 ± 0.06 | 73.70 ± 0.34 | 90.80 ± 0.28 | 47.77 ± 0.46 | 74.24 ± 0.13 | 78.93 ± 0.37 | 7,232 / 2,580 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 74.78 ± 0.22 | 73.82 ± 0.22 | 89.61 ± 0.35 | 48.75 ± 0.00 | 74.48 ± 0.07 | 75.65 ± 0.62 | 152 / 54 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.32 ± 0.06 | 74.92 ± 0.54 | 90.67 ± 0.42 | 50.76 ± 0.74 | 73.26 ± 0.20 | 77.49 ± 0.51 | 4,882 / 1,627 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.18 ± 0.14 | 69.18 ± 0.33 | 85.62 ± 0.29 | 43.61 ± 0.47 | 75.33 ± 0.17 | 71.60 ± 0.32 | 1,581 / 705 | — |

<details>
<summary>Race-by-sex intersections — Race LFR w0 · Poisson, clipped/no noise · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.54 ± 0.04 | 71.37 ± 0.10 | 90.42 ± 0.06 | 40.63 ± 0.17 | 78.21 ± 0.06 | 79.36 ± 0.08 | 13,326 / 5,337 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.80 ± 0.04 | 58.71 ± 0.27 | 80.58 ± 0.28 | 35.47 ± 0.27 | 70.72 ± 0.09 | 75.76 ± 0.19 | 11,207 / 7,901 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 73.64 ± 0.19 | 57.05 ± 0.21 | 84.89 ± 0.36 | 35.19 ± 0.22 | 65.44 ± 0.16 | 84.53 ± 0.31 | 834 / 628 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 72.06 ± 0.24 | 50.60 ± 0.36 | 72.87 ± 0.60 | 28.74 ± 0.12 | 71.34 ± 0.09 | 72.80 ± 0.41 | 753 / 740 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 72.60 ± 0.23 | 70.04 ± 0.23 | 88.84 ± 0.42 | 47.17 ± 0.00 | 69.62 ± 0.10 | 79.55 ± 0.62 | 164 / 70 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 67.19 ± 0.78 | 47.54 ± 1.14 | 67.87 ± 2.31 | 33.28 ± 0.41 | 58.85 ± 0.62 | 74.77 ± 1.28 | 105 / 116 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 78.69 ± 0.00 | 81.97 ± 0.00 | 93.02 ± 0.00 | 55.56 ± 0.00 | 80.00 ± 0.00 | 72.73 ± 0.00 | 50 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 67.85 ± 0.69 | 64.05 ± 0.69 | 77.39 ± 1.19 | 45.45 ± 0.00 | 70.35 ± 0.32 | 63.40 ± 1.21 | 50 / 28 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 78.37 ± 0.07 | 80.90 ± 0.22 | 95.07 ± 0.12 | 53.68 ± 0.42 | 77.27 ± 0.11 | 83.03 ± 0.23 | 3,674 / 862 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.99 ± 0.08 | 67.55 ± 0.48 | 86.49 ± 0.47 | 43.88 ± 0.52 | 71.13 ± 0.14 | 76.87 ± 0.45 | 3,558 / 1,718 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 75.00 ± 0.00 | 75.00 ± 0.00 | 90.91 ± 0.00 | 50.00 ± 0.00 | 74.07 ± 0.00 | 77.78 ± 0.00 | 81 / 27 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 74.55 ± 0.45 | 72.53 ± 0.45 | 88.20 ± 0.73 | 47.37 ± 0.00 | 74.93 ± 0.16 | 73.54 ± 1.18 | 71 / 27 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 81.80 ± 0.06 | 79.32 ± 0.12 | 95.21 ± 0.07 | 46.18 ± 0.26 | 81.13 ± 0.08 | 84.34 ± 0.15 | 2,601 / 675 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.90 ± 0.08 | 70.56 ± 0.99 | 84.98 ± 0.86 | 53.94 ± 1.13 | 64.48 ± 0.26 | 72.72 ± 0.63 | 2,281 / 950 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 77.54 ± 0.18 | 74.50 ± 0.18 | 91.35 ± 0.19 | 45.90 ± 0.36 | 77.16 ± 0.14 | 78.65 ± 0.38 | 821 / 280 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.08 ± 0.12 | 64.27 ± 0.50 | 79.97 ± 0.45 | 41.71 ± 0.60 | 73.37 ± 0.19 | 66.95 ± 0.31 | 760 / 425 | — |

</details>


#### Employment — Race LFR w0 · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.90 ± 0.14 | 71.66 ± 0.73 | 90.70 ± 0.48 | 40.44 ± 1.14 | 78.63 ± 0.38 | 79.62 ± 0.53 | 20,969 / 8,114 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.18 ± 0.21 | 55.62 ± 1.38 | 76.42 ± 1.50 | 32.53 ± 1.26 | 72.28 ± 0.39 | 72.08 ± 0.91 | 16,778 / 13,259 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.82 ± 0.06 | 62.18 ± 0.97 | 83.60 ± 0.89 | 34.30 ± 1.08 | 76.04 ± 0.38 | 75.48 ± 0.71 | 23,240 / 13,937 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 73.17 ± 0.12 | 51.45 ± 1.18 | 76.31 ± 1.24 | 29.59 ± 1.14 | 69.41 ± 0.48 | 77.18 ± 0.64 | 1,488 / 1,408 | — |
| race | [3] American Indian alone | 463 (223/240) | 69.24 ± 0.19 | 55.77 ± 0.97 | 75.96 ± 0.93 | 37.00 ± 1.04 | 65.61 ± 0.38 | 73.84 ± 0.46 | 254 / 199 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 69.43 ± 0.32 | 67.29 ± 0.32 | 78.88 ± 0.50 | 47.06 ± 0.00 | 74.52 ± 0.12 | 58.96 ± 0.58 | 94 / 45 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.84 ± 0.06 | 69.15 ± 1.10 | 87.33 ± 0.89 | 41.58 ± 1.41 | 76.11 ± 0.43 | 75.28 ± 0.87 | 6,720 / 2,935 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 71.88 ± 0.63 | 67.44 ± 2.01 | 82.05 ± 2.04 | 44.25 ± 2.09 | 74.65 ± 0.50 | 66.26 ± 1.86 | 136 / 62 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.80 ± 0.22 | 66.74 ± 1.58 | 84.32 ± 1.45 | 39.79 ± 1.81 | 76.48 ± 0.52 | 71.50 ± 1.29 | 4,287 / 2,075 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.55 ± 0.10 | 66.90 ± 0.66 | 84.05 ± 0.56 | 40.22 ± 0.85 | 76.47 ± 0.27 | 70.68 ± 0.46 | 1,525 / 744 | — |

<details>
<summary>Race-by-sex intersections — Race LFR w0 · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.79 ± 0.09 | 70.05 ± 0.69 | 89.56 ± 0.49 | 38.58 ± 1.01 | 78.92 ± 0.34 | 78.49 ± 0.53 | 13,001 / 5,440 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.94 ± 0.16 | 54.53 ± 1.26 | 76.65 ± 1.36 | 31.01 ± 1.15 | 72.44 ± 0.39 | 73.55 ± 0.82 | 10,239 / 8,452 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 74.17 ± 0.27 | 55.04 ± 1.00 | 83.22 ± 0.90 | 32.93 ± 1.10 | 66.49 ± 0.52 | 83.59 ± 0.52 | 790 / 645 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 72.19 ± 0.21 | 47.94 ± 1.38 | 70.32 ± 1.56 | 25.97 ± 1.20 | 72.67 ± 0.49 | 71.78 ± 0.75 | 698 / 762 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 72.34 ± 0.30 | 68.26 ± 1.23 | 86.98 ± 1.01 | 45.47 ± 1.55 | 69.96 ± 0.50 | 77.51 ± 0.94 | 158 / 71 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 66.05 ± 0.24 | 42.89 ± 0.72 | 60.85 ± 0.89 | 30.30 ± 0.67 | 58.49 ± 0.33 | 71.74 ± 0.32 | 96 / 128 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 77.38 ± 0.73 | 80.66 ± 0.73 | 91.16 ± 1.04 | 55.56 ± 0.00 | 79.67 ± 0.18 | 67.88 ± 2.71 | 49 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 63.29 ± 0.00 | 56.96 ± 0.00 | 67.39 ± 0.00 | 42.42 ± 0.00 | 68.89 ± 0.00 | 55.88 ± 0.00 | 45 / 34 | — |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 79.08 ± 0.23 | 78.96 ± 0.72 | 94.14 ± 0.37 | 49.83 ± 1.38 | 78.39 ± 0.40 | 81.70 ± 0.56 | 3,568 / 920 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 73.07 ± 0.18 | 60.76 ± 1.43 | 80.45 ± 1.43 | 36.15 ± 1.45 | 73.57 ± 0.44 | 72.35 ± 1.02 | 3,152 / 2,012 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 76.11 ± 1.21 | 72.41 ± 1.21 | 89.70 ± 0.68 | 45.24 ± 2.92 | 75.72 ± 1.18 | 77.16 ± 1.55 | 77 / 28 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 67.27 ± 1.83 | 62.02 ± 2.91 | 73.77 ± 3.84 | 43.16 ± 1.44 | 73.28 ± 0.41 | 57.63 ± 3.08 | 59 / 34 | — |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 82.34 ± 0.20 | 77.71 ± 0.90 | 94.43 ± 0.52 | 42.85 ± 1.70 | 82.13 ± 0.50 | 83.13 ± 0.91 | 2,522 / 699 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 67.32 ± 0.58 | 55.87 ± 2.29 | 71.66 ± 2.64 | 37.68 ± 1.92 | 68.67 ± 0.37 | 65.68 ± 1.43 | 1,765 / 1,376 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 77.92 ± 0.28 | 73.22 ± 0.54 | 90.63 ± 0.29 | 43.66 ± 1.05 | 77.90 ± 0.37 | 77.99 ± 0.38 | 803 / 289 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.44 ± 0.26 | 61.07 ± 0.79 | 77.57 ± 0.88 | 37.36 ± 0.70 | 74.90 ± 0.16 | 66.03 ± 0.64 | 722 / 455 | — |

</details>


#### Employment — Race LFR w1 · DP ε≈1 · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.20 ± 0.03 | 73.64 ± 0.31 | 91.73 ± 0.24 | 43.98 ± 0.44 | 77.38 ± 0.13 | 80.50 ± 0.34 | 21,687 / 7,624 | — |
| sex | Female | 30,995 (16,303/14,692) | 71.52 ± 0.06 | 60.06 ± 0.45 | 80.02 ± 0.48 | 37.91 ± 0.43 | 70.08 ± 0.11 | 73.69 ± 0.34 | 18,523 / 12,133 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.34 ± 0.02 | 66.02 ± 0.38 | 86.56 ± 0.33 | 39.27 ± 0.45 | 74.16 ± 0.15 | 77.64 ± 0.30 | 24,952 / 12,637 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 71.52 ± 0.11 | 64.13 ± 0.31 | 88.10 ± 0.32 | 43.06 ± 0.34 | 64.28 ± 0.13 | 84.48 ± 0.29 | 1,901 / 1,051 | — |
| race | [3] American Indian alone | 463 (223/240) | 69.98 ± 0.00 | 59.27 ± 0.19 | 80.36 ± 0.20 | 39.67 ± 0.19 | 65.31 ± 0.05 | 76.78 ± 0.13 | 274 / 187 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 73.43 ± 0.78 | 71.57 ± 1.28 | 85.39 ± 1.59 | 47.45 ± 0.88 | 75.85 ± 0.22 | 67.41 ± 2.12 | 98 / 37 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.24 ± 0.09 | 67.39 ± 0.43 | 85.37 ± 0.42 | 40.12 ± 0.46 | 76.34 ± 0.12 | 72.98 ± 0.43 | 6,633 / 3,152 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 73.91 ± 0.00 | 70.05 ± 0.00 | 85.83 ± 0.00 | 45.00 ± 0.00 | 75.17 ± 0.00 | 70.97 ± 0.00 | 145 / 62 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 73.23 ± 0.12 | 71.08 ± 0.51 | 86.60 ± 0.51 | 47.27 ± 0.50 | 73.75 ± 0.09 | 71.97 ± 0.58 | 4,657 / 1,866 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 73.25 ± 0.09 | 66.41 ± 0.38 | 82.58 ± 0.38 | 41.26 ± 0.40 | 75.69 ± 0.10 | 68.43 ± 0.33 | 1,521 / 760 | — |

<details>
<summary>Race-by-sex intersections — Race LFR w1 · DP ε≈1 · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.20 ± 0.04 | 73.42 ± 0.31 | 91.82 ± 0.23 | 43.76 ± 0.45 | 77.19 ± 0.14 | 81.00 ± 0.32 | 13,700 / 4,869 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.56 ± 0.03 | 58.81 ± 0.45 | 80.44 ± 0.45 | 35.82 ± 0.46 | 70.48 ± 0.15 | 75.53 ± 0.29 | 11,249 / 7,768 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 69.79 ± 0.18 | 67.19 ± 0.33 | 92.04 ± 0.21 | 47.68 ± 0.45 | 60.24 ± 0.18 | 89.34 ± 0.19 | 983 / 474 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 73.21 ± 0.15 | 61.16 ± 0.30 | 84.69 ± 0.42 | 38.05 ± 0.24 | 68.60 ± 0.10 | 80.48 ± 0.39 | 918 / 577 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 72.34 ± 0.00 | 71.49 ± 0.00 | 89.92 ± 0.00 | 49.06 ± 0.00 | 69.05 ± 0.00 | 80.60 ± 0.00 | 168 / 67 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 67.54 ± 0.00 | 46.67 ± 0.39 | 67.23 ± 0.48 | 32.24 ± 0.33 | 59.40 ± 0.08 | 74.67 ± 0.18 | 106 / 120 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 79.02 ± 0.73 | 79.67 ± 1.47 | 91.63 ± 1.27 | 51.11 ± 2.48 | 81.08 ± 0.62 | 71.08 ± 2.66 | 48 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 69.11 ± 1.44 | 65.32 ± 1.44 | 79.57 ± 2.48 | 45.45 ± 0.00 | 70.92 ± 0.65 | 65.78 ± 2.71 | 50 / 26 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 79.28 ± 0.06 | 75.47 ± 0.44 | 91.63 ± 0.34 | 44.45 ± 0.65 | 79.83 ± 0.18 | 77.57 ± 0.52 | 3,420 / 1,086 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 71.80 ± 0.15 | 60.48 ± 0.46 | 79.05 ± 0.54 | 37.27 ± 0.37 | 72.62 ± 0.07 | 70.55 ± 0.42 | 3,208 / 2,066 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 77.78 ± 0.00 | 72.22 ± 0.00 | 90.91 ± 0.00 | 42.86 ± 0.00 | 76.92 ± 0.00 | 80.00 ± 0.00 | 78 / 30 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 69.70 ± 0.00 | 67.68 ± 0.00 | 80.33 ± 0.00 | 47.37 ± 0.00 | 73.13 ± 0.00 | 62.50 ± 0.00 | 67 / 32 | — |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 81.23 ± 0.09 | 76.05 ± 0.22 | 92.37 ± 0.18 | 42.01 ± 0.34 | 82.10 ± 0.10 | 78.48 ± 0.35 | 2,491 / 777 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 65.30 ± 0.23 | 66.15 ± 0.80 | 79.38 ± 0.96 | 50.91 ± 0.62 | 64.24 ± 0.05 | 67.41 ± 0.75 | 2,166 / 1,089 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 77.20 ± 0.10 | 71.48 ± 0.36 | 88.68 ± 0.33 | 42.29 ± 0.44 | 78.07 ± 0.13 | 75.02 ± 0.43 | 786 / 309 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 69.61 ± 0.11 | 61.73 ± 0.42 | 76.58 ± 0.44 | 40.41 ± 0.39 | 73.14 ± 0.08 | 63.91 ± 0.29 | 735 / 451 | — |

</details>


#### Employment — Race LFR w1 · Poisson, clipped/no noise · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.20 ± 0.04 | 73.75 ± 0.16 | 91.81 ± 0.11 | 44.13 ± 0.25 | 77.34 ± 0.08 | 80.61 ± 0.15 | 21,724 / 7,691 | — |
| sex | Female | 30,995 (16,303/14,692) | 71.53 ± 0.03 | 60.23 ± 0.29 | 80.19 ± 0.30 | 38.08 ± 0.29 | 70.03 ± 0.09 | 73.80 ± 0.20 | 18,581 / 12,189 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.35 ± 0.03 | 66.15 ± 0.20 | 86.69 ± 0.16 | 39.41 ± 0.26 | 74.12 ± 0.09 | 77.76 ± 0.14 | 24,995 / 12,744 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 71.48 ± 0.08 | 64.26 ± 0.19 | 88.19 ± 0.16 | 43.21 ± 0.23 | 64.22 ± 0.10 | 84.54 ± 0.14 | 1,907 / 1,055 | — |
| race | [3] American Indian alone | 463 (223/240) | 69.98 ± 0.15 | 59.27 ± 0.12 | 80.36 ± 0.20 | 39.67 ± 0.19 | 65.31 ± 0.13 | 76.78 ± 0.20 | 274 / 188 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 73.29 ± 0.39 | 71.71 ± 0.81 | 85.39 ± 0.79 | 47.84 ± 1.07 | 75.70 ± 0.33 | 67.19 ± 0.97 | 99 / 38 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.24 ± 0.03 | 67.54 ± 0.23 | 85.50 ± 0.21 | 40.31 ± 0.26 | 76.28 ± 0.07 | 73.08 ± 0.20 | 6,658 / 3,182 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 73.91 ± 0.00 | 70.05 ± 0.00 | 85.83 ± 0.00 | 45.00 ± 0.00 | 75.17 ± 0.00 | 70.97 ± 0.00 | 145 / 62 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 73.21 ± 0.06 | 71.29 ± 0.48 | 86.75 ± 0.44 | 47.57 ± 0.56 | 73.66 ± 0.13 | 72.08 ± 0.46 | 4,672 / 1,842 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 73.26 ± 0.10 | 66.49 ± 0.26 | 82.65 ± 0.26 | 41.35 ± 0.31 | 75.66 ± 0.10 | 68.49 ± 0.25 | 1,526 / 764 | — |

<details>
<summary>Race-by-sex intersections — Race LFR w1 · Poisson, clipped/no noise · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.21 ± 0.06 | 73.52 ± 0.16 | 91.90 ± 0.10 | 43.87 ± 0.26 | 77.16 ± 0.09 | 81.11 ± 0.13 | 13,719 / 4,917 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.57 ± 0.04 | 58.98 ± 0.25 | 80.62 ± 0.25 | 35.98 ± 0.27 | 70.43 ± 0.09 | 75.65 ± 0.16 | 11,276 / 7,827 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 69.68 ± 0.20 | 67.32 ± 0.19 | 92.07 ± 0.07 | 47.90 ± 0.34 | 60.14 ± 0.17 | 89.33 ± 0.11 | 986 / 476 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 73.24 ± 0.12 | 61.26 ± 0.19 | 84.83 ± 0.27 | 38.13 ± 0.17 | 68.59 ± 0.09 | 80.60 ± 0.27 | 920 / 579 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 72.34 ± 0.00 | 71.49 ± 0.00 | 89.92 ± 0.00 | 49.06 ± 0.00 | 69.05 ± 0.00 | 80.60 ± 0.00 | 168 / 67 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 67.54 ± 0.31 | 46.67 ± 0.24 | 67.23 ± 0.48 | 32.24 ± 0.33 | 59.40 ± 0.33 | 74.67 ± 0.31 | 106 / 121 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 78.36 ± 0.73 | 79.67 ± 1.47 | 91.16 ± 1.04 | 52.22 ± 3.04 | 80.67 ± 0.81 | 69.42 ± 2.16 | 48 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 69.37 ± 0.57 | 65.57 ± 0.57 | 80.00 ± 0.97 | 45.45 ± 0.00 | 71.04 ± 0.25 | 66.19 ± 1.06 | 51 / 27 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 79.27 ± 0.04 | 75.64 ± 0.21 | 91.75 ± 0.18 | 44.70 ± 0.28 | 79.76 ± 0.07 | 77.74 ± 0.30 | 3,434 / 1,102 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 71.80 ± 0.03 | 60.62 ± 0.29 | 79.18 ± 0.28 | 37.42 ± 0.30 | 72.57 ± 0.09 | 70.62 ± 0.19 | 3,218 / 2,077 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 77.78 ± 0.00 | 72.22 ± 0.00 | 90.91 ± 0.00 | 42.86 ± 0.00 | 76.92 ± 0.00 | 80.00 ± 0.00 | 78 / 30 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 69.70 ± 0.00 | 67.68 ± 0.00 | 80.33 ± 0.00 | 47.37 ± 0.00 | 73.13 ± 0.00 | 62.50 ± 0.00 | 67 / 32 | — |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 81.22 ± 0.06 | 76.17 ± 0.21 | 92.45 ± 0.17 | 42.20 ± 0.31 | 82.04 ± 0.09 | 78.60 ± 0.31 | 2,496 / 772 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 65.26 ± 0.09 | 66.45 ± 0.76 | 79.62 ± 0.79 | 51.29 ± 0.74 | 64.14 ± 0.11 | 67.49 ± 0.52 | 2,176 / 1,070 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 77.16 ± 0.08 | 71.56 ± 0.18 | 88.71 ± 0.16 | 42.44 ± 0.24 | 78.01 ± 0.08 | 75.02 ± 0.23 | 789 / 312 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 69.66 ± 0.14 | 61.82 ± 0.35 | 76.69 ± 0.37 | 40.45 ± 0.38 | 73.15 ± 0.13 | 64.00 ± 0.27 | 737 / 452 | — |

</details>


#### Employment — Race LFR w1 · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.48 ± 0.06 | 72.01 ± 0.65 | 90.63 ± 0.48 | 41.46 ± 0.93 | 78.20 ± 0.29 | 79.23 ± 0.59 | 21,064 / 8,052 | — |
| sex | Female | 30,995 (16,303/14,692) | 71.27 ± 0.21 | 57.36 ± 1.04 | 77.21 ± 1.18 | 35.32 ± 0.88 | 70.81 ± 0.20 | 71.91 ± 0.78 | 17,403 / 12,811 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.43 ± 0.06 | 64.02 ± 0.78 | 84.88 ± 0.71 | 36.86 ± 0.87 | 74.99 ± 0.29 | 76.24 ± 0.61 | 23,981 / 13,284 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 72.12 ± 0.22 | 62.53 ± 0.66 | 87.03 ± 0.48 | 40.99 ± 0.82 | 65.12 ± 0.33 | 83.80 ± 0.32 | 1,838 / 1,093 | — |
| race | [3] American Indian alone | 463 (223/240) | 69.50 ± 0.35 | 57.24 ± 1.05 | 77.76 ± 1.33 | 38.17 ± 0.86 | 65.44 ± 0.28 | 74.97 ± 0.93 | 259 / 191 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 71.29 ± 1.28 | 69.14 ± 1.28 | 81.80 ± 2.01 | 47.06 ± 0.00 | 75.20 ± 0.45 | 62.59 ± 2.74 | 96 / 40 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.04 ± 0.23 | 64.89 ± 0.87 | 83.13 ± 0.90 | 37.23 ± 0.86 | 77.20 ± 0.23 | 71.07 ± 0.83 | 6,327 / 3,374 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 73.14 ± 0.43 | 69.08 ± 0.48 | 84.41 ± 0.66 | 44.75 ± 0.56 | 74.97 ± 0.26 | 69.07 ± 0.90 | 142 / 63 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 73.07 ± 0.29 | 67.90 ± 1.35 | 83.84 ± 1.34 | 43.45 ± 1.39 | 74.75 ± 0.32 | 69.57 ± 1.23 | 4,354 / 2,021 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 72.82 ± 0.25 | 64.57 ± 0.77 | 80.71 ± 0.83 | 39.47 ± 0.69 | 76.08 ± 0.14 | 66.88 ± 0.72 | 1,467 / 792 | — |

<details>
<summary>Race-by-sex intersections — Race LFR w1 · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.49 ± 0.08 | 71.91 ± 0.67 | 90.82 ± 0.48 | 41.40 ± 0.97 | 77.97 ± 0.31 | 79.84 ± 0.58 | 13,322 / 5,117 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.46 ± 0.14 | 56.34 ± 0.90 | 77.95 ± 0.99 | 33.37 ± 0.81 | 71.30 ± 0.24 | 73.98 ± 0.65 | 10,656 / 8,167 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 71.06 ± 0.51 | 65.41 ± 0.59 | 91.46 ± 0.13 | 44.96 ± 0.98 | 61.49 ± 0.49 | 89.14 ± 0.12 | 952 / 497 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 73.16 ± 0.10 | 59.72 ± 0.73 | 83.19 ± 0.80 | 36.68 ± 0.67 | 69.00 ± 0.20 | 79.34 ± 0.61 | 886 / 595 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 72.77 ± 0.30 | 70.55 ± 0.55 | 89.46 ± 0.69 | 47.55 ± 0.52 | 69.60 ± 0.18 | 80.36 ± 0.94 | 164 / 68 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 66.14 ± 0.65 | 43.51 ± 1.65 | 61.70 ± 2.49 | 30.75 ± 1.23 | 58.47 ± 0.65 | 72.07 ± 1.09 | 95 / 123 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 79.02 ± 0.73 | 79.02 ± 0.73 | 91.16 ± 1.04 | 50.00 ± 0.00 | 81.33 ± 0.17 | 70.38 ± 2.58 | 48 / 12 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 65.32 ± 1.70 | 61.52 ± 1.70 | 73.04 ± 2.92 | 45.45 ± 0.00 | 69.12 ± 0.82 | 59.31 ± 2.78 | 48 / 28 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 79.39 ± 0.15 | 73.07 ± 0.83 | 89.90 ± 0.69 | 40.77 ± 1.13 | 80.90 ± 0.32 | 75.35 ± 0.94 | 3,287 / 1,186 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 71.32 ± 0.35 | 57.90 ± 0.92 | 76.30 ± 1.13 | 34.91 ± 0.68 | 73.21 ± 0.14 | 68.73 ± 0.82 | 3,040 / 2,188 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 77.78 ± 0.00 | 72.22 ± 0.00 | 90.91 ± 0.00 | 42.86 ± 0.00 | 76.92 ± 0.00 | 80.00 ± 0.00 | 78 / 30 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 68.08 ± 0.90 | 65.66 ± 1.01 | 77.38 ± 1.37 | 46.84 ± 1.18 | 72.61 ± 0.58 | 59.44 ± 1.47 | 64 / 33 | — |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 81.38 ± 0.09 | 74.63 ± 0.46 | 91.43 ± 0.40 | 39.59 ± 0.60 | 82.81 ± 0.16 | 77.17 ± 0.65 | 2,438 / 816 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 64.83 ± 0.50 | 61.23 ± 2.28 | 74.34 ± 2.56 | 46.12 ± 1.98 | 65.00 ± 0.25 | 64.64 ± 1.43 | 1,916 / 1,202 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 77.03 ± 0.09 | 70.27 ± 0.54 | 87.59 ± 0.45 | 40.88 ± 0.70 | 78.44 ± 0.21 | 73.73 ± 0.49 | 771 / 322 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 68.92 ± 0.47 | 59.32 ± 1.02 | 73.95 ± 1.26 | 38.29 ± 0.68 | 73.51 ± 0.07 | 62.26 ± 0.90 | 696 / 470 | — |

</details>


#### Employment — Original features · DP ε≈1 · C=1 · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 75.13 ± 0.37 | 70.71 ± 1.03 | 86.90 ± 1.09 | 44.17 ± 0.98 | 76.34 ± 0.22 | 72.24 ± 1.33 | 20,455.07 / 8,341.77 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.14 ± 0.20 | 66.48 ± 1.05 | 86.72 ± 1.06 | 44.03 ± 1.07 | 68.61 ± 0.29 | 79.18 ± 1.01 | 20,141.59 / 10,049.32 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 74.06 ± 0.25 | 66.57 ± 0.97 | 85.92 ± 1.02 | 41.37 ± 0.95 | 73.00 ± 0.25 | 76.20 ± 1.03 | 24,726.96 / 12,334.22 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 73.60 ± 0.18 | 54.97 ± 1.30 | 80.53 ± 1.53 | 32.48 ± 1.12 | 68.56 ± 0.36 | 79.79 ± 1.00 | 1,574.30 / 1,295.44 | — |
| race | [3] American Indian alone | 463 (223/240) | 71.45 ± 0.92 | 61.92 ± 3.08 | 84.65 ± 3.05 | 40.81 ± 3.35 | 65.88 ± 1.24 | 80.72 ± 2.37 | 271.30 / 160.18 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 88.69 ± 5.43 | 47.22 ± 5.56 | 97.87 ± 0.23 | 16.83 ± 8.80 | 78.75 ± 10.85 | 98.49 ± 0.11 | 2.98 / 4.01 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 72.05 ± 1.25 | 74.65 ± 1.76 | 86.73 ± 2.01 | 53.58 ± 2.28 | 73.86 ± 0.78 | 66.84 ± 3.13 | 100.31 / 33.29 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 73.44 ± 0.34 | 73.08 ± 1.17 | 88.60 ± 1.19 | 49.54 ± 1.21 | 73.06 ± 0.26 | 74.55 ± 1.54 | 7,068.57 / 2,534.93 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 74.43 ± 0.57 | 74.00 ± 3.31 | 89.47 ± 3.07 | 49.45 ± 3.77 | 74.20 ± 0.83 | 75.54 ± 3.86 | 143.08 / 46.05 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 71.65 ± 0.19 | 78.38 ± 1.15 | 91.32 ± 1.03 | 58.53 ± 1.36 | 70.53 ± 0.27 | 75.78 ± 1.60 | 5,079.08 / 1,334.45 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 72.60 ± 0.65 | 71.61 ± 1.11 | 86.31 ± 0.91 | 48.73 ± 1.83 | 73.37 ± 0.65 | 70.67 ± 1.16 | 1,625.65 / 617.41 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=1 · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 75.09 ± 0.38 | 69.41 ± 1.05 | 86.05 ± 1.12 | 42.58 ± 0.99 | 76.53 ± 0.23 | 71.88 ± 1.29 | 12,706.66 / 5,538.66 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 73.06 ± 0.18 | 63.80 ± 0.89 | 85.77 ± 0.90 | 40.45 ± 0.92 | 69.27 ± 0.29 | 79.75 ± 0.79 | 12,020.30 / 6,790.23 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 74.18 ± 0.33 | 54.49 ± 1.12 | 82.59 ± 1.43 | 32.43 ± 0.96 | 66.66 ± 0.39 | 83.20 ± 0.97 | 774.33 / 648.85 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 73.05 ± 0.13 | 55.43 ± 1.50 | 78.75 ± 1.62 | 32.55 ± 1.39 | 70.38 ± 0.47 | 76.40 ± 0.99 | 799.97 / 646.59 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 71.74 ± 0.91 | 68.33 ± 2.46 | 86.50 ± 1.70 | 46.22 ± 3.56 | 69.53 ± 1.29 | 76.65 ± 1.32 | 153.51 / 67.93 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 71.15 ± 1.32 | 55.33 ± 3.77 | 82.11 ± 4.94 | 36.54 ± 3.33 | 61.23 ± 1.40 | 83.69 ± 3.24 | 116.94 / 92.25 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 94.32 ± 0.51 | 49.31 ± 0.17 | 93.62 ± 0.68 | 4.99 ± 0.35 | 94.94 ± 0.37 | 93.71 ± 0.65 | 0.98 / 1.01 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 86.81 ± 7.38 | 46.53 ± 7.38 | 100.00 ± 0.00 | 19.79 ± 11.07 | 73.52 ± 14.80 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 75.86 ± 1.11 | 76.29 ± 1.16 | 86.99 ± 1.16 | 50.73 ± 2.67 | 80.38 ± 0.85 | 61.33 ± 2.45 | 45.32 / 13.84 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 69.10 ± 1.44 | 73.39 ± 2.34 | 86.49 ± 2.82 | 55.13 ± 2.49 | 68.62 ± 0.87 | 70.65 ± 3.86 | 54.98 / 19.11 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 74.58 ± 0.51 | 75.97 ± 0.93 | 88.44 ± 1.07 | 52.02 ± 0.77 | 76.55 ± 0.16 | 68.42 ± 1.70 | 3,405.81 / 1,049.29 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.47 ± 0.32 | 70.60 ± 1.39 | 88.77 ± 1.34 | 47.90 ± 1.53 | 69.86 ± 0.40 | 78.82 ± 1.53 | 3,662.76 / 1,485.63 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 72.67 ± 1.61 | 73.69 ± 2.85 | 87.93 ± 1.27 | 51.32 ± 5.61 | 72.98 ± 1.95 | 71.92 ± 1.42 | 75.08 / 25.10 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 76.35 ± 2.54 | 74.34 ± 3.83 | 91.14 ± 5.14 | 47.38 ± 1.88 | 75.52 ± 0.50 | 79.78 ± 8.94 | 68 / 20.95 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 77.08 ± 0.21 | 77.53 ± 1.16 | 90.40 ± 0.98 | 50.69 ± 1.58 | 78.81 ± 0.35 | 71.18 ± 1.45 | 2,499.32 / 693.85 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.26 ± 0.20 | 79.22 ± 1.15 | 92.48 ± 1.10 | 63.95 ± 1.25 | 62.49 ± 0.22 | 80.70 ± 1.78 | 2,579.76 / 640.59 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 74.30 ± 1.09 | 72.35 ± 1.47 | 87.07 ± 0.90 | 47.37 ± 3.14 | 75.75 ± 1.16 | 70.56 ± 1.48 | 787.86 / 279.86 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.03 ± 0.31 | 70.92 ± 0.96 | 85.57 ± 0.95 | 49.87 ± 1.08 | 71.15 ± 0.28 | 70.76 ± 1.00 | 833 / 337.55 | — |

</details>


#### Employment — Original features · DP ε≈1 · C=1 · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 76.17 ± 0.35 | 70.80 ± 3.69 | 87.81 ± 2.74 | 42.91 ± 5.26 | 77.11 ± 1.68 | 74.30 ± 2.48 | 19,284.66 / 7,611.96 | — |
| sex | Female | 30,995 (16,303/14,692) | 69.93 ± 0.20 | 63.53 ± 4.09 | 81.80 ± 3.88 | 43.25 ± 4.32 | 67.79 ± 1.21 | 73.98 ± 2.59 | 17,801.76 / 9,968.25 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 72.65 ± 0.34 | 66.87 ± 3.96 | 84.94 ± 3.26 | 43.35 ± 4.88 | 71.91 ± 1.57 | 74.52 ± 2.43 | 23,121.40 / 11,055.48 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 69.49 ± 0.76 | 61.92 ± 4.60 | 83.57 ± 4.16 | 42.88 ± 5.00 | 63.25 ± 1.65 | 80.06 ± 2.65 | 1,646.16 / 991.04 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.43 ± 1.08 | 61.86 ± 1.91 | 86.64 ± 2.32 | 38.83 ± 2.07 | 67.47 ± 1.00 | 83.19 ± 2.19 | 277 / 167 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 97.50 ± 5.59 | 40.00 ± 5.59 | 100.00 ± 0.00 | 4.00 ± 8.94 | 95.00 ± 11.18 | 100.00 ± 0.00 | 3 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 74.00 ± 1.30 | 75.29 ± 1.93 | 88.76 ± 1.78 | 51.76 ± 3.28 | 74.97 ± 1.09 | 71.19 ± 3.07 | 102 / 32 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 74.28 ± 0.41 | 68.56 ± 3.82 | 85.55 ± 3.47 | 42.80 ± 4.36 | 75.24 ± 1.19 | 72.61 ± 3.14 | 6,214.66 / 2,736.22 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 77.39 ± 1.25 | 74.30 ± 1.91 | 92.13 ± 2.49 | 46.00 ± 1.37 | 76.07 ± 0.43 | 81.45 ± 4.38 | 147 / 50 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.25 ± 0.33 | 68.25 ± 3.93 | 85.10 ± 3.31 | 42.40 ± 4.93 | 75.55 ± 1.51 | 71.87 ± 2.75 | 4,119.52 / 1,855.88 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 72.90 ± 0.41 | 67.32 ± 3.74 | 83.04 ± 3.26 | 42.87 ± 4.52 | 75.14 ± 1.29 | 68.63 ± 2.38 | 1,425.68 / 659.60 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=1 · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 75.16 ± 0.47 | 70.44 ± 4.03 | 86.94 ± 2.95 | 43.84 ± 5.80 | 76.27 ± 1.87 | 72.98 ± 2.40 | 12,049.07 / 4,834.09 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 70.21 ± 0.25 | 63.40 ± 3.90 | 82.61 ± 3.63 | 42.98 ± 4.20 | 67.20 ± 1.24 | 75.72 ± 2.44 | 11,072.33 / 6,221.39 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 69.84 ± 1.52 | 61.45 ± 4.72 | 85.58 ± 3.70 | 42.52 ± 5.55 | 61.37 ± 2.21 | 83.75 ± 2.20 | 801.82 / 497.73 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 69.16 ± 0.49 | 62.38 ± 4.51 | 81.83 ± 4.56 | 43.28 ± 4.52 | 65.05 ± 1.21 | 76.37 ± 3.12 | 844.34 / 493.30 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 75.57 ± 1.40 | 69.79 ± 1.35 | 91.32 ± 1.01 | 43.58 ± 2.78 | 71.85 ± 1.33 | 84.23 ± 1.67 | 161 / 66 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 71.23 ± 0.91 | 53.68 ± 3.23 | 80.21 ± 4.16 | 35.07 ± 2.79 | 61.63 ± 1.09 | 82.52 ± 2.51 | 114 / 98 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 96.67 ± 7.45 | 36.67 ± 7.45 | 100.00 ± 0.00 | 5.00 ± 11.18 | 93.33 ± 14.91 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 80.00 ± 0.73 | 79.34 ± 2.20 | 92.09 ± 1.27 | 48.89 ± 4.65 | 81.84 ± 1.23 | 73.12 ± 1.80 | 47 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 69.37 ± 1.88 | 72.15 ± 1.79 | 85.65 ± 2.48 | 53.33 ± 2.71 | 69.13 ± 1.25 | 70.10 ± 3.96 | 55 / 21 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 77.66 ± 0.22 | 74.33 ± 3.44 | 89.54 ± 2.73 | 45.14 ± 4.81 | 79.25 ± 1.29 | 73.54 ± 3.19 | 3,153.33 / 1,029.24 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 71.39 ± 0.60 | 63.62 ± 4.17 | 81.51 ± 4.25 | 41.26 ± 4.08 | 71.23 ± 1.02 | 72.05 ± 3.16 | 3,061.33 / 1,706.98 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 78.52 ± 0.41 | 74.81 ± 1.01 | 93.64 ± 0.68 | 45.24 ± 1.68 | 76.49 ± 0.57 | 84.59 ± 1.05 | 79 / 26 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 76.16 ± 2.43 | 73.74 ± 3.19 | 90.49 ± 4.55 | 46.84 ± 1.18 | 75.60 ± 0.59 | 78.42 ± 7.62 | 68 / 23 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 82.48 ± 0.40 | 72.25 ± 2.08 | 90.49 ± 1.69 | 34.22 ± 2.98 | 84.67 ± 0.92 | 76.97 ± 2.40 | 2,278.53 / 842.54 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.09 ± 0.35 | 64.28 ± 5.79 | 78.36 ± 5.36 | 48.05 ± 6.30 | 65.37 ± 1.56 | 67.92 ± 2.72 | 1,840.98 / 1,013.33 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 76.44 ± 0.40 | 69.80 ± 3.68 | 86.74 ± 3.05 | 41.05 ± 4.80 | 78.26 ± 1.45 | 72.64 ± 2.84 | 709.90 / 294.36 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 69.64 ± 0.46 | 65.03 ± 3.82 | 79.40 ± 3.48 | 44.38 ± 4.35 | 72.05 ± 1.13 | 65.44 ± 2.05 | 715.78 / 365.24 | — |

</details>


#### Employment — Original features · DP ε≈1 · C=1 · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 79.47 ± 0.43 | 70.10 ± 0.24 | 89.90 ± 0.21 | 37.63 ± 0.85 | 79.67 ± 0.39 | 79.01 ± 0.54 | 20,616 / 8,729 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.14 ± 0.22 | 62.38 ± 0.90 | 82.81 ± 1.04 | 39.71 ± 0.77 | 69.83 ± 0.17 | 75.98 ± 0.87 | 18,936 / 11,375 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 76.18 ± 0.27 | 63.99 ± 0.47 | 85.51 ± 0.61 | 35.98 ± 0.36 | 75.58 ± 0.14 | 77.25 ± 0.68 | 24,096 / 13,396 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 75.27 ± 0.39 | 51.16 ± 1.16 | 78.25 ± 1.63 | 27.34 ± 0.76 | 71.57 ± 0.20 | 79.18 ± 1.06 | 1,473 / 1,415 | — |
| race | [3] American Indian alone | 463 (223/240) | 74.00 ± 0.84 | 57.84 ± 1.79 | 83.05 ± 1.99 | 34.42 ± 1.97 | 69.17 ± 0.99 | 80.68 ± 1.57 | 255 / 188 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 73.14 ± 1.30 | 72.43 ± 2.29 | 85.84 ± 1.70 | 49.02 ± 4.16 | 75.37 ± 1.42 | 67.39 ± 2.28 | 96 / 36 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.23 ± 0.38 | 71.25 ± 0.43 | 88.58 ± 0.65 | 44.99 ± 0.27 | 74.90 ± 0.16 | 76.06 ± 1.02 | 6,990 / 2,786 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 76.71 ± 1.97 | 71.30 ± 1.95 | 89.13 ± 3.12 | 43.00 ± 1.12 | 76.68 ± 0.79 | 77.03 ± 5.01 | 141 / 55 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.49 ± 0.42 | 76.67 ± 0.18 | 92.26 ± 0.42 | 52.77 ± 0.52 | 72.84 ± 0.27 | 79.92 ± 0.99 | 5,045 / 1,526 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.59 ± 0.36 | 69.80 ± 0.80 | 86.47 ± 0.45 | 43.88 ± 1.41 | 75.41 ± 0.52 | 72.73 ± 0.36 | 1,586 / 672 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=1 · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 79.33 ± 0.39 | 68.38 ± 0.26 | 88.65 ± 0.27 | 35.70 ± 0.75 | 80.02 ± 0.36 | 77.84 ± 0.54 | 12,750 / 5,858 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 73.11 ± 0.15 | 59.72 ± 0.93 | 81.85 ± 1.03 | 36.19 ± 0.83 | 70.63 ± 0.23 | 76.80 ± 0.78 | 11,246 / 7,529 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 78.18 ± 0.14 | 52.32 ± 0.40 | 84.67 ± 0.52 | 26.93 ± 0.35 | 71.17 ± 0.18 | 85.87 ± 0.37 | 761 / 693 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 72.44 ± 0.70 | 50.03 ± 1.92 | 72.68 ± 2.62 | 27.79 ± 1.27 | 71.97 ± 0.29 | 72.97 ± 1.53 | 712 / 722 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 77.45 ± 1.41 | 66.21 ± 1.99 | 89.77 ± 2.01 | 37.55 ± 2.94 | 74.44 ± 1.40 | 83.45 ± 2.58 | 149 / 74 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 70.44 ± 1.01 | 49.21 ± 1.68 | 73.83 ± 2.45 | 31.94 ± 1.62 | 61.86 ± 1.10 | 78.78 ± 1.42 | 106 / 113 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 79.67 ± 1.87 | 76.39 ± 3.77 | 89.77 ± 2.08 | 44.44 ± 8.78 | 82.93 ± 2.60 | 69.47 ± 2.94 | 43 / 12 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 68.10 ± 1.06 | 69.37 ± 1.65 | 82.17 ± 1.82 | 51.52 ± 2.14 | 68.98 ± 0.81 | 66.17 ± 2.12 | 53 / 23 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 78.67 ± 0.36 | 76.77 ± 0.17 | 92.17 ± 0.25 | 47.23 ± 0.68 | 78.93 ± 0.27 | 77.82 ± 0.73 | 3,487 / 1,050 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.29 ± 0.42 | 66.54 ± 0.84 | 84.95 ± 1.08 | 43.53 ± 0.62 | 70.93 ± 0.19 | 75.03 ± 1.18 | 3,486 / 1,727 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 80.00 ± 0.83 | 72.96 ± 1.01 | 93.33 ± 1.36 | 40.95 ± 1.06 | 78.17 ± 0.45 | 85.00 ± 2.44 | 77 / 28 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 73.13 ± 3.32 | 69.49 ± 3.23 | 84.59 ± 5.26 | 45.26 ± 1.18 | 74.96 ± 1.30 | 69.49 ± 7.51 | 64 / 26 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 82.48 ± 0.92 | 77.94 ± 0.77 | 94.70 ± 0.12 | 43.00 ± 2.61 | 82.12 ± 0.91 | 83.72 ± 0.91 | 2,529 / 689 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.57 ± 0.13 | 75.41 ± 0.95 | 89.21 ± 0.81 | 59.52 ± 1.12 | 63.33 ± 0.24 | 76.54 ± 0.85 | 2,459 / 787 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 78.23 ± 0.85 | 72.19 ± 1.44 | 90.06 ± 0.60 | 41.85 ± 3.03 | 78.52 ± 1.13 | 77.50 ± 0.59 | 778 / 289 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.24 ± 0.17 | 67.61 ± 0.69 | 82.94 ± 0.70 | 45.57 ± 0.70 | 72.34 ± 0.16 | 68.96 ± 0.63 | 802 / 377 | — |

</details>


#### Employment — Original features · DP ε≈1 · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.93 ± 0.58 | 72.93 ± 0.62 | 91.74 ± 0.16 | 42.07 ± 1.56 | 78.15 ± 0.63 | 81.04 ± 0.45 | 21,287 / 7,825 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.23 ± 0.18 | 65.32 ± 0.73 | 85.69 ± 0.86 | 42.71 ± 0.60 | 69.01 ± 0.10 | 78.31 ± 0.84 | 19,853 / 10,576 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.93 ± 0.35 | 66.95 ± 0.30 | 87.91 ± 0.41 | 39.66 ± 0.52 | 74.26 ± 0.28 | 79.31 ± 0.59 | 25,252 / 12,412 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 75.24 ± 0.22 | 54.38 ± 0.89 | 81.65 ± 1.05 | 30.40 ± 0.80 | 70.26 ± 0.33 | 81.19 ± 0.71 | 1,575 / 1,334 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.43 ± 1.08 | 61.86 ± 1.91 | 86.64 ± 2.32 | 38.83 ± 2.07 | 67.47 ± 1.00 | 83.19 ± 2.19 | 277 / 167 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 97.50 ± 5.59 | 40.00 ± 5.59 | 100.00 ± 0.00 | 4.00 ± 8.94 | 95.00 ± 11.18 | 100.00 ± 0.00 | 3 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 74.00 ± 1.30 | 75.29 ± 1.93 | 88.76 ± 1.78 | 51.76 ± 3.28 | 74.97 ± 1.09 | 71.19 ± 3.07 | 102 / 32 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.19 ± 0.33 | 74.00 ± 0.58 | 90.82 ± 0.70 | 48.50 ± 0.53 | 73.95 ± 0.16 | 78.75 ± 1.15 | 7,236 / 2,528 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 77.39 ± 1.25 | 74.30 ± 1.91 | 92.13 ± 2.49 | 46.00 ± 1.37 | 76.07 ± 0.43 | 81.45 ± 4.38 | 147 / 50 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.06 ± 0.53 | 79.27 ± 0.40 | 94.05 ± 0.35 | 56.61 ± 1.06 | 71.82 ± 0.41 | 82.63 ± 1.00 | 5,212 / 1,323 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.47 ± 0.57 | 72.20 ± 1.01 | 88.34 ± 0.49 | 47.10 ± 1.96 | 74.48 ± 0.72 | 74.47 ± 0.53 | 1,629 / 620 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.82 ± 0.58 | 71.40 ± 0.63 | 90.68 ± 0.15 | 40.31 ± 1.56 | 78.40 ± 0.65 | 79.88 ± 0.43 | 13,190 / 5,245 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 73.12 ± 0.13 | 62.62 ± 0.70 | 84.67 ± 0.80 | 39.17 ± 0.60 | 69.68 ± 0.13 | 78.88 ± 0.69 | 11,822 / 7,075 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 77.48 ± 0.27 | 54.79 ± 0.53 | 86.69 ± 0.55 | 29.74 ± 0.62 | 69.58 ± 0.37 | 87.05 ± 0.40 | 793 / 654 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 73.05 ± 0.28 | 53.98 ± 1.31 | 77.29 ± 1.49 | 31.11 ± 1.16 | 70.93 ± 0.42 | 75.58 ± 0.91 | 782 / 677 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 75.57 ± 1.40 | 69.79 ± 1.35 | 91.32 ± 1.01 | 43.58 ± 2.78 | 71.85 ± 1.33 | 84.23 ± 1.67 | 161 / 66 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 71.23 ± 0.91 | 53.68 ± 3.23 | 80.21 ± 4.16 | 35.07 ± 2.79 | 61.63 ± 1.09 | 82.52 ± 2.51 | 114 / 98 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 96.67 ± 7.45 | 36.67 ± 7.45 | 100.00 ± 0.00 | 5.00 ± 11.18 | 93.33 ± 14.91 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 80.00 ± 0.73 | 79.34 ± 2.20 | 92.09 ± 1.27 | 48.89 ± 4.65 | 81.84 ± 1.23 | 73.12 ± 1.80 | 47 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 69.37 ± 1.88 | 72.15 ± 1.79 | 85.65 ± 2.48 | 53.33 ± 2.71 | 69.13 ± 1.25 | 70.10 ± 3.96 | 55 / 21 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 78.25 ± 0.47 | 79.21 ± 0.42 | 93.69 ± 0.27 | 51.40 ± 1.20 | 77.78 ± 0.41 | 80.05 ± 0.84 | 3,579 / 930 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.58 ± 0.30 | 69.55 ± 1.03 | 87.92 ± 1.16 | 46.59 ± 0.89 | 70.23 ± 0.17 | 78.00 ± 1.34 | 3,617 / 1,585 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 78.52 ± 0.41 | 74.81 ± 1.01 | 93.64 ± 0.68 | 45.24 ± 1.68 | 76.49 ± 0.57 | 84.59 ± 1.05 | 79 / 26 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 76.16 ± 2.43 | 73.74 ± 3.19 | 90.49 ± 4.55 | 46.84 ± 1.18 | 75.60 ± 0.59 | 78.42 ± 7.62 | 68 / 23 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 81.70 ± 0.78 | 80.38 ± 0.94 | 95.92 ± 0.18 | 47.96 ± 2.65 | 80.67 ± 0.85 | 85.94 ± 0.45 | 2,595 / 612 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.48 ± 0.30 | 78.18 ± 0.62 | 91.71 ± 0.79 | 62.58 ± 0.53 | 62.80 ± 0.15 | 79.70 ± 1.38 | 2,563 / 697 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 78.05 ± 1.01 | 74.97 ± 2.02 | 92.13 ± 0.83 | 45.85 ± 4.08 | 77.36 ± 1.43 | 80.23 ± 0.61 | 797 / 258 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.18 ± 0.24 | 69.64 ± 0.46 | 84.61 ± 0.53 | 48.13 ± 0.46 | 71.64 ± 0.15 | 70.12 ± 0.61 | 827 / 358 | — |

</details>


#### Employment — Original features · DP ε≈4 · C=1 · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 75.15 ± 0.36 | 70.66 ± 0.62 | 86.87 ± 0.75 | 44.08 ± 0.51 | 76.37 ± 0.15 | 72.21 ± 1.02 | 20,673.77 / 8,449.99 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.15 ± 0.21 | 66.43 ± 0.58 | 86.68 ± 0.66 | 43.97 ± 0.56 | 68.63 ± 0.17 | 79.14 ± 0.69 | 20,405.84 / 10,172.84 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 74.08 ± 0.24 | 66.51 ± 0.59 | 85.88 ± 0.68 | 41.29 ± 0.53 | 73.04 ± 0.15 | 76.17 ± 0.75 | 24,985.61 / 12,433.04 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 73.53 ± 0.27 | 55.12 ± 0.98 | 80.61 ± 1.13 | 32.69 ± 0.91 | 68.44 ± 0.37 | 79.80 ± 0.76 | 1,601.76 / 1,300.32 | — |
| race | [3] American Indian alone | 463 (223/240) | 71.34 ± 1.11 | 62.04 ± 2.13 | 84.65 ± 2.68 | 41.02 ± 2.14 | 65.73 ± 0.98 | 80.62 ± 2.46 | 271.90 / 167.37 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 93.58 ± 6.82 | 42.33 ± 6.86 | 97.87 ± 0.14 | 9.00 ± 10.94 | 88.46 ± 13.49 | 98.60 ± 0.16 | 2.98 / 4.01 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 71.70 ± 1.08 | 74.62 ± 1.82 | 86.43 ± 1.80 | 54.00 ± 2.65 | 73.65 ± 0.82 | 66.10 ± 2.56 | 100.61 / 33.12 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 73.45 ± 0.29 | 73.07 ± 0.65 | 88.61 ± 0.76 | 49.52 ± 0.53 | 73.07 ± 0.11 | 74.53 ± 1.08 | 7,137.49 / 2,584.89 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 74.59 ± 0.80 | 73.82 ± 2.50 | 89.45 ± 2.62 | 49.00 ± 2.42 | 74.35 ± 0.45 | 75.57 ± 3.72 | 145.99 / 47.46 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 71.65 ± 0.36 | 78.29 ± 0.63 | 91.25 ± 0.63 | 58.41 ± 0.88 | 70.55 ± 0.27 | 75.62 ± 1.19 | 5,110.76 / 1,377.91 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 72.74 ± 0.50 | 71.32 ± 0.46 | 86.20 ± 0.51 | 48.19 ± 0.94 | 73.56 ± 0.41 | 70.71 ± 0.87 | 1,630.60 / 647.96 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈4 · C=1 · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 75.11 ± 0.37 | 69.33 ± 0.66 | 86.00 ± 0.80 | 42.44 ± 0.55 | 76.57 ± 0.16 | 71.84 ± 1.02 | 12,841.21 / 5,585.99 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 73.08 ± 0.16 | 63.76 ± 0.52 | 85.74 ± 0.55 | 40.39 ± 0.53 | 69.30 ± 0.18 | 79.73 ± 0.52 | 12,143.59 / 6,847.05 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 74.04 ± 0.35 | 54.61 ± 0.88 | 82.58 ± 1.01 | 32.66 ± 0.89 | 66.50 ± 0.45 | 83.13 ± 0.69 | 787.58 / 651.09 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 73.04 ± 0.23 | 55.61 ± 1.11 | 78.92 ± 1.26 | 32.73 ± 0.99 | 70.30 ± 0.34 | 76.49 ± 0.82 | 814.18 / 649.22 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 71.72 ± 0.94 | 68.53 ± 1.34 | 86.66 ± 1.31 | 46.46 ± 2.01 | 69.43 ± 0.86 | 76.76 ± 1.64 | 156.96 / 69.82 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 70.95 ± 1.48 | 55.35 ± 3.12 | 81.90 ± 4.61 | 36.73 ± 2.62 | 61.02 ± 1.37 | 83.44 ± 3.20 | 114.94 / 94.90 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 94.31 ± 0.34 | 49.30 ± 0.09 | 93.61 ± 0.42 | 5.00 ± 0.27 | 94.93 ± 0.28 | 93.70 ± 0.40 | 0.98 / 1.01 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 93.33 ± 9.13 | 40.00 ± 9.13 | 100.00 ± 0.00 | 10.00 ± 13.69 | 86.67 ± 18.26 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 75.68 ± 1.35 | 76.22 ± 0.84 | 86.81 ± 1.37 | 50.91 ± 1.96 | 80.29 ± 0.76 | 60.96 ± 3.00 | 45.61 / 14.07 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 68.63 ± 1.05 | 73.38 ± 2.69 | 86.08 ± 2.47 | 55.68 ± 3.46 | 68.32 ± 0.97 | 69.69 ± 2.81 | 55 / 19 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 74.56 ± 0.46 | 76.02 ± 0.54 | 88.46 ± 0.71 | 52.14 ± 0.55 | 76.51 ± 0.21 | 68.38 ± 1.29 | 3,440.90 / 1,057.21 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.51 ± 0.26 | 70.55 ± 0.81 | 88.75 ± 0.86 | 47.79 ± 0.81 | 69.90 ± 0.21 | 78.80 ± 1.04 | 3,694.61 / 1,527.69 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 72.99 ± 1.44 | 73.35 ± 2.23 | 87.91 ± 1.03 | 50.47 ± 4.54 | 73.28 ± 1.60 | 72.25 ± 1.55 | 76.07 / 25.55 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 76.34 ± 2.75 | 74.33 ± 2.80 | 91.12 ± 4.51 | 47.38 ± 0.07 | 75.51 ± 0.90 | 79.43 ± 8.58 | 69.92 / 21.90 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 77.15 ± 0.30 | 77.39 ± 0.73 | 90.35 ± 0.62 | 50.37 ± 1.13 | 78.91 ± 0.30 | 71.17 ± 1.03 | 2,512.92 / 719.59 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.19 ± 0.45 | 79.17 ± 0.67 | 92.37 ± 0.70 | 63.97 ± 0.93 | 62.45 ± 0.32 | 80.41 ± 1.38 | 2,597.84 / 658.32 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 74.50 ± 0.77 | 72.27 ± 0.95 | 87.16 ± 0.56 | 46.99 ± 2.14 | 75.90 ± 0.82 | 70.85 ± 1.04 | 783.36 / 293.74 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.13 ± 0.27 | 70.45 ± 0.40 | 85.26 ± 0.57 | 49.18 ± 0.17 | 71.36 ± 0.08 | 70.59 ± 0.74 | 839.86 / 347.74 | — |

</details>


#### Employment — Original features · DP ε≈4 · C=1 · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 76.21 ± 0.34 | 70.65 ± 4.17 | 87.72 ± 3.11 | 42.67 ± 5.90 | 77.22 ± 1.88 | 74.31 ± 2.79 | 19,154.97 / 7,617.52 | — |
| sex | Female | 30,995 (16,303/14,692) | 69.95 ± 0.21 | 63.18 ± 4.78 | 81.49 ± 4.56 | 42.86 ± 5.03 | 67.93 ± 1.40 | 73.87 ± 2.99 | 17,535.96 / 9,975.65 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 72.67 ± 0.32 | 66.61 ± 4.55 | 84.72 ± 3.78 | 43.03 ± 5.57 | 72.04 ± 1.78 | 74.42 ± 2.77 | 22,877.99 / 11,061.05 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 69.61 ± 0.81 | 61.72 ± 5.30 | 83.48 ± 4.81 | 42.58 ± 5.74 | 63.42 ± 1.88 | 80.14 ± 3.01 | 1,630.24 / 990.28 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.48 ± 1.28 | 61.73 ± 1.48 | 86.55 ± 2.39 | 38.67 ± 1.48 | 67.53 ± 0.96 | 83.13 ± 2.47 | 275 / 172 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 97.50 ± 5.59 | 40.00 ± 5.59 | 100.00 ± 0.00 | 4.00 ± 8.94 | 95.00 ± 11.18 | 100.00 ± 0.00 | 3 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 73.57 ± 1.43 | 75.43 ± 1.86 | 88.54 ± 2.16 | 52.55 ± 2.56 | 74.63 ± 0.89 | 70.50 ± 3.70 | 102 / 31 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 74.30 ± 0.47 | 68.30 ± 4.49 | 85.34 ± 4.08 | 42.45 ± 5.12 | 75.37 ± 1.41 | 72.55 ± 3.64 | 6,137.75 / 2,728.76 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 76.81 ± 1.53 | 74.11 ± 1.59 | 91.50 ± 2.45 | 46.50 ± 1.05 | 75.74 ± 0.62 | 80.06 ± 4.64 | 149 / 50 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.32 ± 0.36 | 68.02 ± 4.53 | 84.98 ± 3.91 | 42.03 ± 5.52 | 75.70 ± 1.66 | 71.92 ± 3.26 | 4,064.43 / 1,862.17 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 73.03 ± 0.33 | 67.18 ± 4.00 | 83.03 ± 3.40 | 42.53 ± 4.98 | 75.30 ± 1.47 | 68.76 ± 2.39 | 1,421.52 / 663.91 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈4 · C=1 · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 75.18 ± 0.46 | 70.23 ± 4.59 | 86.79 ± 3.37 | 43.53 ± 6.55 | 76.39 ± 2.10 | 72.93 ± 2.68 | 11,946.14 / 4,840.44 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 70.22 ± 0.28 | 63.09 ± 4.53 | 82.32 ± 4.25 | 42.65 ± 4.85 | 67.32 ± 1.42 | 75.59 ± 2.81 | 10,931.86 / 6,220.61 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 70.00 ± 1.69 | 61.17 ± 5.30 | 85.44 ± 4.14 | 42.12 ± 6.22 | 61.59 ± 2.48 | 83.76 ± 2.39 | 794.23 / 503.10 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 69.24 ± 0.37 | 62.25 ± 5.35 | 81.78 ± 5.40 | 43.08 ± 5.32 | 65.17 ± 1.37 | 76.50 ± 3.61 | 836.01 / 487.18 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 76.09 ± 0.92 | 69.62 ± 0.65 | 91.63 ± 0.85 | 42.83 ± 1.43 | 72.25 ± 0.76 | 84.88 ± 1.44 | 162 / 70 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 70.79 ± 1.77 | 53.60 ± 2.76 | 79.57 ± 4.60 | 35.37 ± 2.28 | 61.21 ± 1.58 | 81.98 ± 3.18 | 113 / 99 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 96.67 ± 7.45 | 36.67 ± 7.45 | 100.00 ± 0.00 | 5.00 ± 11.18 | 93.33 ± 14.91 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 79.34 ± 1.47 | 80.00 ± 1.80 | 92.09 ± 2.08 | 51.11 ± 2.48 | 81.15 ± 0.73 | 72.40 ± 4.64 | 47 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 69.11 ± 1.92 | 71.90 ± 2.08 | 85.22 ± 2.83 | 53.33 ± 2.71 | 69.02 ± 1.23 | 69.53 ± 4.22 | 55 / 20 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 77.67 ± 0.24 | 74.31 ± 3.84 | 89.53 ± 3.03 | 45.10 ± 5.39 | 79.28 ± 1.45 | 73.62 ± 3.53 | 3,137.07 / 1,029.73 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 71.41 ± 0.72 | 63.16 ± 5.07 | 81.11 ± 5.17 | 40.71 ± 4.96 | 71.43 ± 1.25 | 71.93 ± 3.78 | 3,000.68 / 1,699.03 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 78.15 ± 0.51 | 75.19 ± 0.77 | 93.64 ± 0.68 | 46.19 ± 1.30 | 76.11 ± 0.47 | 84.35 ± 1.27 | 80 / 26 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 75.35 ± 2.73 | 72.93 ± 3.15 | 89.18 ± 4.72 | 46.84 ± 1.18 | 75.32 ± 0.88 | 76.11 ± 8.06 | 69 / 23 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 82.56 ± 0.44 | 72.21 ± 2.41 | 90.51 ± 2.05 | 34.03 ± 3.19 | 84.75 ± 0.94 | 77.12 ± 2.94 | 2,268.54 / 844.83 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.15 ± 0.39 | 63.88 ± 6.66 | 78.05 ± 6.24 | 47.56 ± 7.17 | 65.55 ± 1.78 | 67.92 ± 3.16 | 1,795.90 / 1,017.33 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 76.56 ± 0.33 | 70.07 ± 3.83 | 87.04 ± 3.03 | 41.25 ± 5.22 | 78.25 ± 1.61 | 73.05 ± 2.82 | 716.00 / 285.42 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 69.77 ± 0.40 | 64.52 ± 4.18 | 79.08 ± 3.77 | 43.59 ± 4.80 | 72.34 ± 1.30 | 65.43 ± 2.11 | 705.52 / 378.49 | — |

</details>


#### Employment — Original features · DP ε≈4 · C=1 · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 79.50 ± 0.41 | 69.99 ± 0.52 | 89.83 ± 0.41 | 37.44 ± 1.03 | 79.74 ± 0.43 | 78.95 ± 0.66 | 20,452 / 8,698 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.12 ± 0.23 | 62.16 ± 1.07 | 82.59 ± 1.18 | 39.50 ± 0.98 | 69.89 ± 0.25 | 75.82 ± 0.97 | 18,942 / 11,335 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 76.20 ± 0.26 | 63.86 ± 0.69 | 85.42 ± 0.72 | 35.80 ± 0.75 | 75.65 ± 0.29 | 77.18 ± 0.72 | 23,884 / 13,353 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 75.31 ± 0.40 | 51.07 ± 1.34 | 78.19 ± 1.72 | 27.23 ± 1.08 | 71.64 ± 0.45 | 79.17 ± 1.10 | 1,483 / 1,412 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.87 ± 0.94 | 57.88 ± 2.32 | 82.96 ± 2.26 | 34.58 ± 2.68 | 69.06 ± 1.32 | 80.57 ± 1.67 | 252 / 182 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 72.14 ± 2.26 | 71.43 ± 4.46 | 84.27 ± 5.09 | 49.02 ± 3.92 | 75.01 ± 0.89 | 65.59 ± 5.21 | 89 / 36 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.16 ± 0.43 | 71.08 ± 0.60 | 88.37 ± 0.79 | 44.87 ± 0.52 | 74.91 ± 0.21 | 75.79 ± 1.19 | 6,971 / 2,791 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 76.71 ± 2.30 | 71.11 ± 2.25 | 88.98 ± 3.69 | 42.75 ± 0.56 | 76.75 ± 0.81 | 76.95 ± 5.97 | 140 / 54 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.46 ± 0.44 | 76.42 ± 0.74 | 92.03 ± 0.66 | 52.48 ± 1.15 | 72.90 ± 0.39 | 79.56 ± 1.20 | 4,961 / 1,513 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.81 ± 0.23 | 69.22 ± 0.74 | 86.17 ± 0.70 | 42.86 ± 0.89 | 75.77 ± 0.27 | 72.67 ± 0.78 | 1,584 / 681 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈4 · C=1 · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 79.35 ± 0.38 | 68.33 ± 0.52 | 88.63 ± 0.42 | 35.60 ± 0.98 | 80.06 ± 0.42 | 77.84 ± 0.61 | 12,641 / 5,818 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 73.13 ± 0.16 | 59.51 ± 1.05 | 81.67 ± 1.11 | 35.95 ± 1.01 | 70.72 ± 0.32 | 76.69 ± 0.81 | 11,242 / 7,535 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 78.18 ± 0.34 | 52.29 ± 0.75 | 84.64 ± 0.81 | 26.90 ± 0.83 | 71.18 ± 0.51 | 85.85 ± 0.55 | 757 / 687 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 72.51 ± 0.64 | 49.88 ± 1.98 | 72.60 ± 2.58 | 27.58 ± 1.45 | 72.11 ± 0.46 | 72.97 ± 1.50 | 722 / 722 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 77.19 ± 1.43 | 66.30 ± 2.32 | 89.61 ± 2.23 | 37.92 ± 3.30 | 74.23 ± 1.49 | 83.18 ± 2.74 | 148 / 72 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 70.44 ± 1.14 | 49.21 ± 2.37 | 73.83 ± 2.45 | 31.94 ± 2.66 | 61.90 ± 1.61 | 78.78 ± 1.22 | 104 / 110 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 78.69 ± 2.01 | 76.07 ± 5.26 | 88.84 ± 4.16 | 45.56 ± 9.13 | 82.45 ± 2.50 | 67.69 ± 4.92 | 41 / 12 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 67.09 ± 2.97 | 67.85 ± 4.06 | 80.00 ± 6.03 | 50.91 ± 1.36 | 68.60 ± 1.15 | 64.35 ± 5.67 | 48 / 23 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 78.65 ± 0.41 | 76.67 ± 0.37 | 92.07 ± 0.39 | 47.11 ± 0.86 | 78.96 ± 0.32 | 77.64 ± 0.92 | 3,473 / 1,041 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.18 ± 0.46 | 66.31 ± 0.95 | 84.64 ± 1.23 | 43.39 ± 0.69 | 70.92 ± 0.18 | 74.70 ± 1.32 | 3,478 / 1,743 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 80.00 ± 0.83 | 72.96 ± 1.01 | 93.33 ± 1.36 | 40.95 ± 1.06 | 78.17 ± 0.45 | 85.00 ± 2.44 | 77 / 28 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 73.13 ± 4.02 | 69.09 ± 4.02 | 84.26 ± 6.52 | 44.74 ± 0.00 | 75.08 ± 1.45 | 69.59 ± 9.36 | 63 / 25 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 82.54 ± 0.85 | 77.64 ± 0.87 | 94.52 ± 0.39 | 42.44 ± 2.53 | 82.29 ± 0.86 | 83.44 ± 1.11 | 2,524 / 689 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.45 ± 0.14 | 75.21 ± 1.23 | 88.91 ± 1.13 | 59.43 ± 1.37 | 63.28 ± 0.26 | 76.09 ± 1.25 | 2,437 / 784 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 78.66 ± 0.17 | 71.32 ± 0.72 | 89.71 ± 0.60 | 40.10 ± 0.97 | 79.16 ± 0.31 | 77.44 ± 0.77 | 778 / 308 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.26 ± 0.34 | 67.29 ± 0.93 | 82.69 ± 1.00 | 45.16 ± 0.94 | 72.46 ± 0.25 | 68.81 ± 0.97 | 798 / 373 | — |

</details>


#### Employment — Original features · DP ε≈4 · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 79.01 ± 0.58 | 72.80 ± 0.64 | 91.69 ± 0.09 | 41.80 ± 1.60 | 78.25 ± 0.64 | 81.02 ± 0.36 | 21,271 / 7,813 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.24 ± 0.19 | 65.22 ± 0.44 | 85.61 ± 0.59 | 42.59 ± 0.28 | 69.04 ± 0.04 | 78.24 ± 0.62 | 20,002 / 10,615 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.99 ± 0.33 | 66.84 ± 0.18 | 87.86 ± 0.21 | 39.46 ± 0.55 | 74.35 ± 0.30 | 79.30 ± 0.40 | 25,273 / 12,515 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 75.24 ± 0.18 | 54.42 ± 0.54 | 81.70 ± 0.74 | 30.44 ± 0.39 | 70.24 ± 0.12 | 81.21 ± 0.53 | 1,593 / 1,341 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.48 ± 1.28 | 61.73 ± 1.48 | 86.55 ± 2.39 | 38.67 ± 1.48 | 67.53 ± 0.96 | 83.13 ± 2.47 | 275 / 172 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 97.50 ± 5.59 | 40.00 ± 5.59 | 100.00 ± 0.00 | 4.00 ± 8.94 | 95.00 ± 11.18 | 100.00 ± 0.00 | 3 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 73.57 ± 1.43 | 75.43 ± 1.86 | 88.54 ± 2.16 | 52.55 ± 2.56 | 74.63 ± 0.89 | 70.50 ± 3.70 | 102 / 31 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.17 ± 0.36 | 73.95 ± 0.39 | 90.76 ± 0.53 | 48.46 ± 0.50 | 73.95 ± 0.22 | 78.64 ± 0.96 | 7,273 / 2,534 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 76.81 ± 1.53 | 74.11 ± 1.59 | 91.50 ± 2.45 | 46.50 ± 1.05 | 75.74 ± 0.62 | 80.06 ± 4.64 | 149 / 50 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.14 ± 0.55 | 79.00 ± 0.37 | 93.90 ± 0.32 | 56.15 ± 1.09 | 71.95 ± 0.43 | 82.40 ± 0.99 | 5,186 / 1,358 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.44 ± 0.54 | 72.06 ± 0.90 | 88.20 ± 0.38 | 46.96 ± 1.80 | 74.50 ± 0.67 | 74.28 ± 0.40 | 1,627 / 629 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈4 · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.92 ± 0.56 | 71.24 ± 0.63 | 90.63 ± 0.09 | 39.97 ± 1.54 | 78.53 ± 0.64 | 79.89 ± 0.34 | 13,187 / 5,240 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 73.14 ± 0.15 | 62.55 ± 0.34 | 84.63 ± 0.47 | 39.07 ± 0.22 | 69.73 ± 0.06 | 78.86 ± 0.45 | 11,923 / 7,126 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 77.49 ± 0.16 | 54.83 ± 0.16 | 86.75 ± 0.21 | 29.77 ± 0.23 | 69.58 ± 0.17 | 87.10 ± 0.18 | 803 / 661 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 73.04 ± 0.25 | 54.02 ± 1.02 | 77.32 ± 1.21 | 31.16 ± 0.87 | 70.90 ± 0.30 | 75.58 ± 0.76 | 790 / 675 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 76.09 ± 0.92 | 69.62 ± 0.65 | 91.63 ± 0.85 | 42.83 ± 1.43 | 72.25 ± 0.76 | 84.88 ± 1.44 | 162 / 70 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 70.79 ± 1.77 | 53.60 ± 2.76 | 79.57 ± 4.60 | 35.37 ± 2.28 | 61.21 ± 1.58 | 81.98 ± 3.18 | 113 / 99 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 96.67 ± 7.45 | 36.67 ± 7.45 | 100.00 ± 0.00 | 5.00 ± 11.18 | 93.33 ± 14.91 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 79.34 ± 1.47 | 80.00 ± 1.80 | 92.09 ± 2.08 | 51.11 ± 2.48 | 81.15 ± 0.73 | 72.40 ± 4.64 | 47 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 69.11 ± 1.92 | 71.90 ± 2.08 | 85.22 ± 2.83 | 53.33 ± 2.71 | 69.02 ± 1.23 | 69.53 ± 4.22 | 55 / 20 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 78.22 ± 0.55 | 79.22 ± 0.54 | 93.68 ± 0.21 | 51.47 ± 1.54 | 77.75 ± 0.52 | 79.99 ± 0.77 | 3,578 / 918 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.57 ± 0.27 | 69.44 ± 0.76 | 87.81 ± 0.90 | 46.48 ± 0.62 | 70.25 ± 0.12 | 77.85 ± 1.07 | 3,638 / 1,598 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 78.15 ± 0.51 | 75.19 ± 0.77 | 93.64 ± 0.68 | 46.19 ± 1.30 | 76.11 ± 0.47 | 84.35 ± 1.27 | 80 / 26 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 75.35 ± 2.73 | 72.93 ± 3.15 | 89.18 ± 4.72 | 46.84 ± 1.18 | 75.32 ± 0.88 | 76.11 ± 8.06 | 69 / 23 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 81.81 ± 0.87 | 80.12 ± 1.06 | 95.81 ± 0.22 | 47.40 ± 2.96 | 80.84 ± 0.95 | 85.75 ± 0.54 | 2,586 / 614 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.54 ± 0.28 | 77.89 ± 0.58 | 91.50 ± 0.77 | 62.21 ± 0.44 | 62.89 ± 0.13 | 79.45 ± 1.35 | 2,563 / 701 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 77.99 ± 0.96 | 74.77 ± 1.78 | 91.93 ± 0.67 | 45.66 ± 3.68 | 77.39 ± 1.31 | 79.87 ± 0.36 | 797 / 264 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.16 ± 0.22 | 69.56 ± 0.26 | 84.53 ± 0.34 | 48.05 ± 0.31 | 71.65 ± 0.14 | 70.03 ± 0.46 | 830 / 361 | — |

</details>


#### Employment — Original features · DP ε≈8 · C=1 · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 75.17 ± 0.40 | 70.76 ± 0.72 | 86.97 ± 0.90 | 44.18 ± 0.45 | 76.35 ± 0.06 | 72.33 ± 1.21 | 20,570.73 / 8,431.53 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.15 ± 0.16 | 66.54 ± 0.76 | 86.78 ± 0.86 | 44.09 ± 0.66 | 68.60 ± 0.12 | 79.24 ± 0.87 | 20,250.10 / 10,159.32 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 74.10 ± 0.27 | 66.61 ± 0.69 | 85.98 ± 0.84 | 41.38 ± 0.52 | 73.01 ± 0.08 | 76.27 ± 0.92 | 24,871.70 / 12,413.62 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 73.62 ± 0.15 | 55.00 ± 1.56 | 80.58 ± 1.71 | 32.51 ± 1.44 | 68.56 ± 0.52 | 79.84 ± 1.06 | 1,563.34 / 1,289.39 | — |
| race | [3] American Indian alone | 463 (223/240) | 71.13 ± 1.17 | 62.01 ± 2.62 | 84.41 ± 2.88 | 41.21 ± 2.86 | 65.58 ± 1.22 | 80.33 ± 2.46 | 270.90 / 162.87 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 91.23 ± 6.69 | 44.70 ± 6.75 | 97.90 ± 0.17 | 12.78 ± 10.75 | 83.74 ± 13.30 | 98.57 ± 0.14 | 2.98 / 4.01 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 71.81 ± 0.85 | 75.02 ± 2.04 | 86.84 ± 1.65 | 54.40 ± 3.18 | 73.60 ± 0.92 | 66.56 ± 2.01 | 100.03 / 32.95 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 73.47 ± 0.33 | 73.26 ± 0.76 | 88.77 ± 0.90 | 49.73 ± 0.58 | 73.02 ± 0.07 | 74.73 ± 1.27 | 7,124.11 / 2,561.76 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 74.72 ± 0.39 | 73.81 ± 2.96 | 89.55 ± 2.58 | 48.82 ± 3.61 | 74.46 ± 0.89 | 75.80 ± 3.24 | 143.95 / 47.69 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 71.67 ± 0.23 | 78.35 ± 0.83 | 91.32 ± 0.85 | 58.47 ± 0.80 | 70.55 ± 0.12 | 75.77 ± 1.45 | 5,095.68 / 1,369.05 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 72.55 ± 0.58 | 71.60 ± 0.79 | 86.27 ± 0.67 | 48.78 ± 1.44 | 73.34 ± 0.55 | 70.58 ± 0.99 | 1,630.72 / 634.34 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈8 · C=1 · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 75.15 ± 0.42 | 69.43 ± 0.73 | 86.11 ± 0.92 | 42.52 ± 0.43 | 76.56 ± 0.07 | 71.97 ± 1.18 | 12,787.26 / 5,578.80 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 73.07 ± 0.14 | 63.86 ± 0.67 | 85.84 ± 0.75 | 40.50 ± 0.61 | 69.26 ± 0.15 | 79.82 ± 0.70 | 12,084.44 / 6,802.60 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 74.17 ± 0.22 | 54.42 ± 1.28 | 82.50 ± 1.46 | 32.37 ± 1.17 | 66.68 ± 0.45 | 83.14 ± 0.93 | 770.09 / 648.78 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 73.08 ± 0.19 | 55.58 ± 1.86 | 78.92 ± 1.94 | 32.66 ± 1.81 | 70.36 ± 0.66 | 76.54 ± 1.15 | 793.25 / 640.61 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 71.80 ± 1.24 | 68.15 ± 1.91 | 86.38 ± 1.50 | 45.95 ± 3.07 | 69.61 ± 1.27 | 76.56 ± 1.72 | 155.00 / 68.89 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 70.44 ± 1.30 | 55.70 ± 3.48 | 81.70 ± 4.90 | 37.46 ± 2.85 | 60.49 ± 1.22 | 83.15 ± 3.31 | 115.90 / 93.93 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 94.39 ± 0.40 | 49.32 ± 0.11 | 93.71 ± 0.51 | 4.93 ± 0.29 | 95.00 ± 0.31 | 93.80 ± 0.49 | 0.98 / 1.01 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 90.17 ± 8.98 | 43.16 ± 8.98 | 100.00 ± 0.00 | 14.74 ± 13.47 | 80.23 ± 18.05 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 75.95 ± 0.85 | 76.44 ± 1.58 | 87.16 ± 0.96 | 50.83 ± 3.63 | 80.39 ± 1.04 | 61.57 ± 1.58 | 45.03 / 13.42 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 68.62 ± 1.05 | 73.92 ± 2.63 | 86.53 ± 2.39 | 56.35 ± 3.44 | 68.18 ± 0.98 | 70.07 ± 2.72 | 55 / 18.98 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 74.58 ± 0.51 | 76.18 ± 0.63 | 88.60 ± 0.84 | 52.35 ± 0.47 | 76.47 ± 0.18 | 68.55 ± 1.48 | 3,430.35 / 1,048.84 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.52 ± 0.24 | 70.76 ± 0.90 | 88.95 ± 0.97 | 48.02 ± 0.85 | 69.84 ± 0.18 | 79.03 ± 1.18 | 3,693.76 / 1,512.92 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 73.04 ± 1.90 | 73.49 ± 2.88 | 88.07 ± 1.03 | 50.58 ± 6.06 | 73.30 ± 2.18 | 72.41 ± 1.57 | 74.94 / 25.76 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 76.55 ± 2.40 | 74.16 ± 3.10 | 91.15 ± 4.44 | 46.88 ± 1.18 | 75.72 ± 0.61 | 79.66 ± 8.15 | 69.01 / 21.93 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 77.15 ± 0.27 | 77.53 ± 0.88 | 90.45 ± 0.83 | 50.60 ± 1.02 | 78.85 ± 0.20 | 71.31 ± 1.35 | 2,507.21 / 710.77 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.24 ± 0.22 | 79.16 ± 0.83 | 92.41 ± 0.91 | 63.91 ± 0.77 | 62.49 ± 0.12 | 80.55 ± 1.58 | 2,588.47 / 652.28 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 74.28 ± 0.94 | 72.53 ± 1.15 | 87.19 ± 0.73 | 47.64 ± 2.55 | 75.66 ± 0.98 | 70.65 ± 1.31 | 782.52 / 292.48 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 70.96 ± 0.31 | 70.74 ± 0.74 | 85.36 ± 0.71 | 49.73 ± 0.92 | 71.15 ± 0.28 | 70.51 ± 0.78 | 837.14 / 339.13 | — |

</details>


#### Employment — Original features · DP ε≈8 · C=1 · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 76.19 ± 0.35 | 70.77 ± 3.99 | 87.79 ± 3.04 | 42.84 ± 5.59 | 77.15 ± 1.76 | 74.36 ± 2.83 | 19,230.70 / 7,659.21 | — |
| sex | Female | 30,995 (16,303/14,692) | 69.92 ± 0.26 | 63.26 ± 4.57 | 81.54 ± 4.41 | 42.98 ± 4.76 | 67.87 ± 1.31 | 73.86 ± 2.94 | 17,602.77 / 10,072.11 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 72.65 ± 0.33 | 66.72 ± 4.35 | 84.80 ± 3.65 | 43.18 ± 5.26 | 71.98 ± 1.67 | 74.46 ± 2.76 | 22,975.21 / 11,153.87 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 69.49 ± 0.79 | 61.73 ± 4.93 | 83.36 ± 4.46 | 42.70 ± 5.35 | 63.30 ± 1.75 | 79.94 ± 2.78 | 1,640.52 / 998.57 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.13 ± 1.40 | 62.42 ± 1.99 | 86.91 ± 1.99 | 39.67 ± 2.75 | 67.09 ± 1.45 | 83.26 ± 1.97 | 274 / 166 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 97.50 ± 5.59 | 40.00 ± 5.59 | 100.00 ± 0.00 | 4.00 ± 8.94 | 95.00 ± 11.18 | 100.00 ± 0.00 | 3 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 73.71 ± 1.37 | 75.57 ± 1.85 | 88.76 ± 2.10 | 52.55 ± 2.56 | 74.67 ± 0.87 | 70.91 ± 3.54 | 102 / 31 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 74.33 ± 0.58 | 68.42 ± 4.21 | 85.47 ± 3.92 | 42.57 ± 4.66 | 75.33 ± 1.24 | 72.67 ± 3.65 | 6,178.10 / 2,758.78 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 76.91 ± 1.50 | 74.40 ± 1.90 | 91.81 ± 2.70 | 46.75 ± 1.12 | 75.71 ± 0.51 | 80.66 ± 4.95 | 148 / 50 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.24 ± 0.38 | 67.99 ± 4.50 | 84.89 ± 3.83 | 42.09 ± 5.56 | 75.66 ± 1.70 | 71.77 ± 3.16 | 4,062.57 / 1,868.60 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 72.95 ± 0.49 | 67.27 ± 4.07 | 83.03 ± 3.60 | 42.74 ± 4.86 | 75.20 ± 1.37 | 68.71 ± 2.69 | 1,419.08 / 664.50 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈8 · C=1 · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 75.18 ± 0.47 | 70.37 ± 4.38 | 86.89 ± 3.26 | 43.72 ± 6.21 | 76.32 ± 1.98 | 73.00 ± 2.70 | 12,013.47 / 4,867.33 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 70.19 ± 0.25 | 63.17 ± 4.32 | 82.37 ± 4.12 | 42.75 ± 4.56 | 67.27 ± 1.31 | 75.59 ± 2.78 | 10,961.74 / 6,286.53 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 69.84 ± 1.60 | 61.25 ± 4.99 | 85.35 ± 3.89 | 42.33 ± 5.87 | 61.43 ± 2.34 | 83.60 ± 2.24 | 798.30 / 502.59 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 69.15 ± 0.37 | 62.20 ± 4.90 | 81.65 ± 4.97 | 43.11 ± 4.86 | 65.10 ± 1.25 | 76.29 ± 3.33 | 842.22 / 495.98 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 75.23 ± 1.69 | 70.47 ± 1.87 | 91.63 ± 0.85 | 44.72 ± 3.81 | 71.41 ± 1.73 | 84.42 ± 1.43 | 160 / 65 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 70.96 ± 1.29 | 54.12 ± 2.61 | 80.43 ± 3.58 | 35.67 ± 2.44 | 61.29 ± 1.35 | 82.49 ± 2.35 | 114 / 100 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 96.67 ± 7.45 | 36.67 ± 7.45 | 100.00 ± 0.00 | 5.00 ± 11.18 | 93.33 ± 14.91 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 79.34 ± 1.47 | 80.00 ± 1.80 | 92.09 ± 2.08 | 51.11 ± 2.48 | 81.15 ± 0.73 | 72.40 ± 4.64 | 47 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 69.37 ± 1.65 | 72.15 ± 2.00 | 85.65 ± 2.48 | 53.33 ± 2.71 | 69.13 ± 1.12 | 70.12 ± 3.64 | 55 / 20 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 77.73 ± 0.36 | 74.42 ± 3.66 | 89.66 ± 3.00 | 45.17 ± 4.94 | 79.27 ± 1.29 | 73.84 ± 3.75 | 3,152.75 / 1,029.52 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 71.42 ± 0.77 | 63.29 ± 4.68 | 81.24 ± 4.85 | 40.85 ± 4.49 | 71.38 ± 1.09 | 71.98 ± 3.61 | 3,025.35 / 1,729.25 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 77.96 ± 0.41 | 75.37 ± 0.83 | 93.64 ± 0.68 | 46.67 ± 1.30 | 75.92 ± 0.44 | 84.23 ± 1.20 | 80 / 26 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 75.76 ± 2.86 | 73.33 ± 3.47 | 89.84 ± 5.11 | 46.84 ± 1.18 | 75.46 ± 0.82 | 77.40 ± 8.63 | 68 / 23 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 82.45 ± 0.49 | 72.22 ± 2.42 | 90.45 ± 2.06 | 34.22 ± 3.23 | 84.67 ± 0.96 | 76.95 ± 2.93 | 2,261.14 / 848.48 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.10 ± 0.57 | 63.80 ± 6.56 | 77.93 ± 6.04 | 47.53 ± 7.21 | 65.53 ± 1.90 | 67.78 ± 3.03 | 1,801.43 / 1,020.13 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 76.61 ± 0.35 | 69.86 ± 3.76 | 86.93 ± 3.14 | 40.90 ± 4.85 | 78.36 ± 1.46 | 73.00 ± 3.02 | 712.06 / 295.29 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 69.57 ± 0.65 | 64.87 ± 4.38 | 79.20 ± 4.06 | 44.28 ± 4.92 | 72.06 ± 1.29 | 65.32 ± 2.43 | 707.02 / 369.21 | — |

</details>


#### Employment — Original features · DP ε≈8 · C=1 · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 79.48 ± 0.43 | 70.12 ± 0.42 | 89.92 ± 0.34 | 37.65 ± 0.98 | 79.67 ± 0.42 | 79.05 ± 0.62 | 20,510 / 8,677 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.13 ± 0.21 | 62.30 ± 1.01 | 82.72 ± 1.14 | 39.63 ± 0.89 | 69.85 ± 0.20 | 75.92 ± 0.94 | 18,931 / 11,369 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 76.17 ± 0.28 | 63.99 ± 0.53 | 85.50 ± 0.61 | 35.98 ± 0.56 | 75.57 ± 0.23 | 77.24 ± 0.67 | 24,001 / 13,440 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 75.28 ± 0.37 | 51.05 ± 1.60 | 78.13 ± 2.04 | 27.23 ± 1.24 | 71.63 ± 0.44 | 79.13 ± 1.26 | 1,455 / 1,402 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.87 ± 1.13 | 58.06 ± 2.26 | 83.14 ± 2.26 | 34.75 ± 2.74 | 69.01 ± 1.43 | 80.69 ± 1.74 | 252 / 183 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 72.43 ± 2.12 | 71.43 ± 4.04 | 84.49 ± 4.59 | 48.63 ± 3.77 | 75.21 ± 0.96 | 65.99 ± 4.91 | 90 / 37 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.20 ± 0.42 | 71.32 ± 0.58 | 88.60 ± 0.77 | 45.12 ± 0.49 | 74.86 ± 0.20 | 76.07 ± 1.18 | 6,996 / 2,751 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 76.81 ± 2.34 | 71.21 ± 2.28 | 89.13 ± 3.75 | 42.75 ± 0.56 | 76.78 ± 0.82 | 77.22 ± 6.05 | 140 / 54 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.51 ± 0.42 | 76.50 ± 0.70 | 92.14 ± 0.73 | 52.53 ± 0.95 | 72.90 ± 0.31 | 79.76 ± 1.38 | 4,970 / 1,513 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.83 ± 0.20 | 69.41 ± 0.52 | 86.34 ± 0.46 | 43.08 ± 0.72 | 75.71 ± 0.24 | 72.83 ± 0.51 | 1,587 / 688 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈8 · C=1 · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 79.32 ± 0.42 | 68.46 ± 0.45 | 88.70 ± 0.34 | 35.82 ± 1.00 | 79.98 ± 0.45 | 77.88 ± 0.57 | 12,673 / 5,804 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 73.11 ± 0.14 | 59.65 ± 0.93 | 81.78 ± 1.00 | 36.11 ± 0.86 | 70.66 ± 0.25 | 76.75 ± 0.75 | 11,247 / 7,562 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 78.19 ± 0.18 | 52.28 ± 0.82 | 84.64 ± 0.81 | 26.88 ± 0.86 | 71.20 ± 0.47 | 85.86 ± 0.51 | 756 / 687 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 72.44 ± 0.79 | 49.84 ± 2.41 | 72.49 ± 3.18 | 27.61 ± 1.70 | 72.06 ± 0.46 | 72.90 ± 1.82 | 699 / 715 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 77.11 ± 1.42 | 66.72 ± 2.30 | 89.92 ± 2.26 | 38.49 ± 3.23 | 74.01 ± 1.47 | 83.48 ± 2.79 | 148 / 73 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 70.53 ± 1.14 | 49.12 ± 2.30 | 73.83 ± 2.45 | 31.79 ± 2.56 | 62.01 ± 1.57 | 78.82 ± 1.25 | 104 / 110 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 79.02 ± 2.14 | 75.74 ± 5.11 | 88.84 ± 4.16 | 44.44 ± 8.78 | 82.79 ± 2.41 | 68.13 ± 5.18 | 41 / 12 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 67.34 ± 2.43 | 68.10 ± 3.51 | 80.43 ± 5.10 | 50.91 ± 1.36 | 68.74 ± 0.87 | 64.71 ± 4.91 | 49 / 23 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 78.65 ± 0.43 | 76.92 ± 0.28 | 92.26 ± 0.39 | 47.48 ± 0.75 | 78.86 ± 0.30 | 77.95 ± 1.00 | 3,491 / 1,038 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.25 ± 0.42 | 66.53 ± 0.95 | 84.91 ± 1.19 | 43.56 ± 0.73 | 70.90 ± 0.18 | 74.97 ± 1.28 | 3,500 / 1,713 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 80.00 ± 0.83 | 72.96 ± 1.01 | 93.33 ± 1.36 | 40.95 ± 1.06 | 78.17 ± 0.45 | 85.00 ± 2.44 | 77 / 28 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 73.33 ± 4.08 | 69.29 ± 4.08 | 84.59 ± 6.62 | 44.74 ± 0.00 | 75.15 ± 1.48 | 70.07 ± 9.45 | 63 / 25 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 82.51 ± 0.84 | 77.70 ± 0.88 | 94.54 ± 0.38 | 42.57 ± 2.53 | 82.25 ± 0.86 | 83.45 ± 1.10 | 2,523 / 687 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.57 ± 0.05 | 75.32 ± 1.38 | 89.12 ± 1.27 | 59.42 ± 1.51 | 63.35 ± 0.26 | 76.47 ± 1.44 | 2,447 / 764 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 78.81 ± 0.28 | 71.61 ± 0.68 | 90.06 ± 0.53 | 40.29 ± 1.08 | 79.14 ± 0.38 | 77.97 ± 0.73 | 781 / 305 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.16 ± 0.22 | 67.39 ± 0.72 | 82.69 ± 0.74 | 45.41 ± 0.74 | 72.35 ± 0.19 | 68.71 ± 0.68 | 798 / 378 | — |

</details>


#### Employment — Original features · DP ε≈8 · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.86 ± 0.64 | 73.19 ± 0.81 | 91.90 ± 0.18 | 42.51 ± 1.91 | 78.01 ± 0.75 | 81.22 ± 0.33 | 21,312 / 7,666 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.23 ± 0.22 | 65.48 ± 0.39 | 85.85 ± 0.52 | 42.89 ± 0.33 | 68.96 ± 0.14 | 78.44 ± 0.57 | 20,116 / 10,579 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.90 ± 0.41 | 67.17 ± 0.46 | 88.07 ± 0.21 | 39.95 ± 0.97 | 74.16 ± 0.46 | 79.45 ± 0.35 | 25,262 / 12,206 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 75.29 ± 0.20 | 54.57 ± 0.84 | 81.91 ± 1.05 | 30.52 ± 0.69 | 70.24 ± 0.24 | 81.38 ± 0.73 | 1,581 / 1,330 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.13 ± 1.40 | 62.42 ± 1.99 | 86.91 ± 1.99 | 39.67 ± 2.75 | 67.09 ± 1.45 | 83.26 ± 1.97 | 274 / 166 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 97.50 ± 5.59 | 40.00 ± 5.59 | 100.00 ± 0.00 | 4.00 ± 8.94 | 95.00 ± 11.18 | 100.00 ± 0.00 | 3 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 73.71 ± 1.37 | 75.57 ± 1.85 | 88.76 ± 2.10 | 52.55 ± 2.56 | 74.67 ± 0.87 | 70.91 ± 3.54 | 102 / 31 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.17 ± 0.40 | 74.26 ± 0.30 | 91.01 ± 0.42 | 48.86 ± 0.62 | 73.85 ± 0.29 | 78.97 ± 0.86 | 7,304 / 2,510 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 76.91 ± 1.50 | 74.40 ± 1.90 | 91.81 ± 2.70 | 46.75 ± 1.12 | 75.71 ± 0.51 | 80.66 ± 4.95 | 148 / 50 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 73.98 ± 0.57 | 79.41 ± 0.56 | 94.11 ± 0.34 | 56.88 ± 1.34 | 71.73 ± 0.49 | 82.67 ± 0.93 | 5,209 / 1,301 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.45 ± 0.56 | 72.33 ± 1.01 | 88.42 ± 0.53 | 47.29 ± 1.93 | 74.42 ± 0.70 | 74.54 ± 0.58 | 1,628 / 622 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈8 · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.75 ± 0.67 | 71.68 ± 0.89 | 90.85 ± 0.21 | 40.76 ± 2.03 | 78.25 ± 0.81 | 80.06 ± 0.31 | 13,205 / 5,113 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 73.12 ± 0.20 | 62.78 ± 0.30 | 84.84 ± 0.38 | 39.33 ± 0.34 | 69.64 ± 0.17 | 79.01 ± 0.39 | 11,999 / 7,093 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 77.55 ± 0.15 | 54.94 ± 0.44 | 86.93 ± 0.54 | 29.82 ± 0.41 | 69.59 ± 0.20 | 87.25 ± 0.41 | 796 / 658 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 73.09 ± 0.32 | 54.21 ± 1.25 | 77.56 ± 1.52 | 31.29 ± 1.01 | 70.88 ± 0.31 | 75.75 ± 0.97 | 785 / 672 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 75.23 ± 1.69 | 70.47 ± 1.87 | 91.63 ± 0.85 | 44.72 ± 3.81 | 71.41 ± 1.73 | 84.42 ± 1.43 | 160 / 65 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 70.96 ± 1.29 | 54.12 ± 2.61 | 80.43 ± 3.58 | 35.67 ± 2.44 | 61.29 ± 1.35 | 82.49 ± 2.35 | 114 / 100 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 96.67 ± 7.45 | 36.67 ± 7.45 | 100.00 ± 0.00 | 5.00 ± 11.18 | 93.33 ± 14.91 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 79.34 ± 1.47 | 80.00 ± 1.80 | 92.09 ± 2.08 | 51.11 ± 2.48 | 81.15 ± 0.73 | 72.40 ± 4.64 | 47 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 69.37 ± 1.65 | 72.15 ± 2.00 | 85.65 ± 2.48 | 53.33 ± 2.71 | 69.13 ± 1.12 | 70.12 ± 3.64 | 55 / 20 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 78.21 ± 0.56 | 79.47 ± 0.65 | 93.86 ± 0.23 | 51.84 ± 1.72 | 77.66 ± 0.56 | 80.33 ± 0.68 | 3,582 / 893 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.57 ± 0.30 | 69.80 ± 0.61 | 88.13 ± 0.77 | 46.89 ± 0.49 | 70.15 ± 0.14 | 78.18 ± 0.97 | 3,672 / 1,580 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 77.96 ± 0.41 | 75.37 ± 0.83 | 93.64 ± 0.68 | 46.67 ± 1.30 | 75.92 ± 0.44 | 84.23 ± 1.20 | 80 / 26 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 75.76 ± 2.86 | 73.33 ± 3.47 | 89.84 ± 5.11 | 46.84 ± 1.18 | 75.46 ± 0.82 | 77.40 ± 8.63 | 68 / 23 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 81.54 ± 0.97 | 80.58 ± 1.16 | 95.96 ± 0.22 | 48.53 ± 3.27 | 80.50 ± 1.05 | 85.91 ± 0.60 | 2,590 / 598 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.49 ± 0.21 | 78.25 ± 0.64 | 91.79 ± 0.67 | 62.65 ± 0.66 | 62.80 ± 0.15 | 79.82 ± 1.11 | 2,571 / 695 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 78.03 ± 1.02 | 75.14 ± 1.93 | 92.24 ± 0.79 | 46.10 ± 3.94 | 77.28 ± 1.39 | 80.39 ± 0.68 | 799 / 259 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.14 ± 0.21 | 69.74 ± 0.45 | 84.67 ± 0.51 | 48.29 ± 0.47 | 71.59 ± 0.14 | 70.13 ± 0.58 | 829 / 355 | — |

</details>


#### Employment — Original features · Poisson, clipped/no noise · C=1 · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 75.22 ± 0.38 | 70.98 ± 0.64 | 87.18 ± 0.77 | 44.41 ± 0.56 | 76.30 ± 0.18 | 72.58 ± 1.08 | 20,735.48 / 8,370.12 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.14 ± 0.21 | 66.76 ± 0.64 | 86.97 ± 0.75 | 44.33 ± 0.55 | 68.53 ± 0.14 | 79.40 ± 0.80 | 20,458.35 / 10,087.47 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 74.10 ± 0.27 | 66.85 ± 0.58 | 86.20 ± 0.70 | 41.65 ± 0.50 | 72.93 ± 0.15 | 76.46 ± 0.80 | 25,117.11 / 12,310.09 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 73.56 ± 0.28 | 55.49 ± 1.37 | 81.05 ± 1.34 | 33.02 ± 1.44 | 68.35 ± 0.61 | 80.10 ± 0.82 | 1,604.63 / 1,275.83 | — |
| race | [3] American Indian alone | 463 (223/240) | 71.20 ± 1.22 | 62.46 ± 2.50 | 84.95 ± 2.73 | 41.57 ± 2.81 | 65.52 ± 1.22 | 80.78 ± 2.42 | 274.06 / 159.83 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 93.62 ± 6.80 | 42.34 ± 6.86 | 97.95 ± 0.14 | 8.98 ± 10.93 | 88.50 ± 13.48 | 98.65 ± 0.13 | 2.99 / 4.01 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 71.83 ± 0.92 | 74.64 ± 2.10 | 86.55 ± 1.86 | 53.85 ± 3.04 | 73.73 ± 0.86 | 66.37 ± 2.32 | 99.85 / 32.82 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 73.53 ± 0.34 | 73.33 ± 0.81 | 88.88 ± 0.92 | 49.75 ± 0.71 | 73.04 ± 0.14 | 74.92 ± 1.31 | 7,137.35 / 2,542.02 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 74.83 ± 0.76 | 74.16 ± 2.51 | 89.93 ± 2.54 | 49.14 ± 2.59 | 74.41 ± 0.54 | 76.36 ± 3.62 | 146.42 / 47.39 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 71.67 ± 0.28 | 78.56 ± 0.65 | 91.49 ± 0.67 | 58.73 ± 0.74 | 70.49 ± 0.18 | 76.01 ± 1.23 | 5,136.60 / 1,354.84 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 72.70 ± 0.60 | 71.76 ± 0.74 | 86.52 ± 0.69 | 48.80 ± 1.36 | 73.39 ± 0.53 | 70.96 ± 1.08 | 1,633.06 / 630.03 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=1 · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 75.17 ± 0.40 | 69.68 ± 0.63 | 86.33 ± 0.79 | 42.83 ± 0.53 | 76.48 ± 0.18 | 72.19 ± 1.06 | 12,894.07 / 5,545.00 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 73.06 ± 0.17 | 64.09 ± 0.53 | 86.04 ± 0.61 | 40.75 ± 0.49 | 69.18 ± 0.15 | 79.97 ± 0.60 | 12,223.04 / 6,765.09 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 74.07 ± 0.44 | 54.84 ± 1.17 | 82.87 ± 1.16 | 32.84 ± 1.29 | 66.46 ± 0.65 | 83.33 ± 0.74 | 786.00 / 643.21 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 73.07 ± 0.18 | 56.13 ± 1.57 | 79.47 ± 1.53 | 33.21 ± 1.63 | 70.15 ± 0.63 | 76.85 ± 0.91 | 818.63 / 632.62 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 71.62 ± 1.06 | 68.85 ± 1.71 | 86.86 ± 1.54 | 46.94 ± 2.53 | 69.27 ± 1.01 | 76.89 ± 1.82 | 158.16 / 66.83 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 70.77 ± 1.44 | 55.88 ± 3.49 | 82.31 ± 4.44 | 37.33 ± 3.31 | 60.78 ± 1.55 | 83.63 ± 2.98 | 115.91 / 93 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 94.48 ± 0.34 | 49.36 ± 0.08 | 93.84 ± 0.41 | 4.88 ± 0.27 | 95.06 ± 0.28 | 93.92 ± 0.39 | 0.99 / 1.01 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 93.33 ± 9.13 | 40.00 ± 9.13 | 100.00 ± 0.00 | 10.00 ± 13.69 | 86.67 ± 18.26 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 76.00 ± 0.91 | 76.22 ± 1.56 | 87.04 ± 1.44 | 50.37 ± 2.66 | 80.51 ± 0.73 | 61.65 ± 2.19 | 44.85 / 13.82 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 68.61 ± 1.06 | 73.41 ± 2.69 | 86.08 ± 2.48 | 55.75 ± 3.46 | 68.30 ± 0.97 | 69.67 ± 2.83 | 55 / 19 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 74.68 ± 0.51 | 76.29 ± 0.66 | 88.76 ± 0.82 | 52.35 ± 0.72 | 76.50 ± 0.25 | 68.86 ± 1.48 | 3,444.30 / 1,039.53 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.54 ± 0.27 | 70.80 ± 0.99 | 89.01 ± 1.04 | 48.04 ± 0.98 | 69.85 ± 0.24 | 79.11 ± 1.25 | 3,693.05 / 1,502.50 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 73.08 ± 1.63 | 73.66 ± 2.28 | 88.24 ± 0.81 | 50.74 ± 4.93 | 73.25 ± 1.77 | 72.65 ± 1.55 | 76.42 / 25.39 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 76.74 ± 2.78 | 74.72 ± 2.78 | 91.75 ± 4.51 | 47.36 ± 0.01 | 75.64 ± 0.92 | 80.66 ± 8.64 | 70 / 22 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 77.28 ± 0.18 | 77.64 ± 0.70 | 90.62 ± 0.59 | 50.55 ± 0.99 | 78.90 ± 0.23 | 71.69 ± 0.93 | 2,526.20 / 707.46 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.11 ± 0.39 | 79.48 ± 0.65 | 92.58 ± 0.78 | 64.39 ± 0.70 | 62.35 ± 0.24 | 80.68 ± 1.54 | 2,608.11 / 647.37 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 74.49 ± 0.85 | 72.68 ± 1.04 | 87.48 ± 0.72 | 47.56 ± 2.24 | 75.75 ± 0.86 | 71.16 ± 1.30 | 784.81 / 293.96 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.05 ± 0.42 | 70.91 ± 0.74 | 85.58 ± 0.75 | 49.84 ± 0.99 | 71.16 ± 0.35 | 70.78 ± 0.92 | 841.21 / 335.93 | — |

</details>


#### Employment — Original features · Poisson, clipped/no noise · C=1 · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 76.25 ± 0.39 | 70.92 ± 3.61 | 87.96 ± 2.66 | 42.97 ± 5.19 | 77.12 ± 1.67 | 74.52 ± 2.36 | 19,320.71 / 7,797.69 | — |
| sex | Female | 30,995 (16,303/14,692) | 69.98 ± 0.28 | 63.70 ± 3.89 | 82.01 ± 3.65 | 43.37 ± 4.18 | 67.78 ± 1.20 | 74.14 ± 2.38 | 17,905.36 / 10,228.24 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 72.72 ± 0.39 | 67.01 ± 3.85 | 85.12 ± 3.14 | 43.42 ± 4.79 | 71.92 ± 1.56 | 74.70 ± 2.29 | 23,193.39 / 11,348.75 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 69.59 ± 0.76 | 62.10 ± 4.27 | 83.87 ± 3.78 | 42.96 ± 4.70 | 63.28 ± 1.59 | 80.29 ± 2.32 | 1,656.61 / 1,020.94 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.13 ± 1.36 | 62.51 ± 1.77 | 87.00 ± 2.15 | 39.75 ± 2.29 | 67.05 ± 1.27 | 83.34 ± 2.23 | 276 / 165 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 95.00 ± 6.85 | 42.50 ± 6.85 | 100.00 ± 0.00 | 8.00 ± 10.95 | 90.00 ± 13.69 | 100.00 ± 0.00 | 3 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 73.86 ± 1.39 | 75.71 ± 1.89 | 88.99 ± 2.16 | 52.55 ± 2.56 | 74.72 ± 0.87 | 71.33 ± 3.62 | 102 / 31 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 74.34 ± 0.39 | 68.70 ± 3.68 | 85.72 ± 3.32 | 42.90 ± 4.23 | 75.23 ± 1.17 | 72.79 ± 2.98 | 6,243.68 / 2,810.81 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 77.10 ± 1.43 | 74.20 ± 1.79 | 91.81 ± 2.53 | 46.25 ± 1.25 | 75.91 ± 0.55 | 80.77 ± 4.63 | 148 / 50 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.28 ± 0.27 | 68.39 ± 3.81 | 85.25 ± 3.15 | 42.54 ± 4.85 | 75.52 ± 1.50 | 71.99 ± 2.54 | 4,132.60 / 1,889.85 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 73.04 ± 0.41 | 67.56 ± 3.37 | 83.35 ± 2.93 | 43.00 ± 4.10 | 75.14 ± 1.18 | 68.93 ± 2.14 | 1,439.79 / 682.43 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=1 · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 75.24 ± 0.53 | 70.56 ± 3.95 | 87.10 ± 2.84 | 43.89 ± 5.76 | 76.28 ± 1.87 | 73.19 ± 2.21 | 12,074.67 / 4,942.71 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 70.27 ± 0.34 | 63.55 ± 3.77 | 82.81 ± 3.50 | 43.07 ± 4.09 | 67.21 ± 1.23 | 75.89 ± 2.32 | 11,118.72 / 6,373.72 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 69.98 ± 1.50 | 61.56 ± 4.46 | 85.85 ± 3.39 | 42.49 ± 5.31 | 61.46 ± 2.16 | 83.99 ± 1.92 | 805.05 / 512.92 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 69.22 ± 0.45 | 62.63 ± 4.10 | 82.15 ± 4.12 | 43.47 ± 4.12 | 65.03 ± 1.11 | 76.57 ± 2.76 | 851.56 / 508.02 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 75.15 ± 1.64 | 70.55 ± 1.55 | 91.63 ± 0.85 | 44.91 ± 3.38 | 71.32 ± 1.58 | 84.37 ± 1.62 | 162 / 65 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 71.05 ± 1.35 | 54.21 ± 2.78 | 80.64 ± 4.01 | 35.67 ± 2.44 | 61.34 ± 1.34 | 82.68 ± 2.69 | 114 / 98 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 93.33 ± 9.13 | 40.00 ± 9.13 | 100.00 ± 0.00 | 10.00 ± 13.69 | 86.67 ± 18.26 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 79.34 ± 1.47 | 80.00 ± 1.80 | 92.09 ± 2.08 | 51.11 ± 2.48 | 81.15 ± 0.73 | 72.40 ± 4.64 | 47 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 69.62 ± 1.55 | 72.41 ± 2.08 | 86.09 ± 2.48 | 53.33 ± 2.71 | 69.24 ± 1.05 | 70.77 ± 3.49 | 55 / 20 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 77.73 ± 0.26 | 74.47 ± 3.44 | 89.70 ± 2.73 | 45.24 ± 4.81 | 79.24 ± 1.29 | 73.81 ± 3.23 | 3,156.50 / 1,053.37 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 71.45 ± 0.53 | 63.77 ± 3.89 | 81.70 ± 3.93 | 41.36 ± 3.86 | 71.22 ± 0.98 | 72.18 ± 2.87 | 3,087.18 / 1,757.35 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 78.33 ± 0.83 | 75.00 ± 0.93 | 93.64 ± 0.68 | 45.71 ± 1.99 | 76.30 ± 0.78 | 84.45 ± 1.37 | 80 / 26 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 75.76 ± 2.58 | 73.33 ± 3.24 | 89.84 ± 4.69 | 46.84 ± 1.18 | 75.46 ± 0.69 | 77.28 ± 7.99 | 68 / 23 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 82.53 ± 0.38 | 72.28 ± 2.14 | 90.54 ± 1.78 | 34.19 ± 2.93 | 84.69 ± 0.88 | 77.09 ± 2.50 | 2,272.37 / 856.58 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.11 ± 0.42 | 64.54 ± 5.49 | 78.62 ± 4.87 | 48.31 ± 6.21 | 65.32 ± 1.65 | 68.00 ± 2.29 | 1,860.23 / 1,033.27 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 76.64 ± 0.37 | 70.00 ± 3.29 | 87.06 ± 2.74 | 41.04 ± 4.27 | 78.31 ± 1.28 | 73.08 ± 2.61 | 719.12 / 303.14 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 69.71 ± 0.45 | 65.30 ± 3.46 | 79.69 ± 3.13 | 44.63 ± 3.98 | 72.00 ± 1.07 | 65.63 ± 1.81 | 720.66 / 379.29 | — |

</details>


#### Employment — Original features · Poisson, clipped/no noise · C=1 · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 79.50 ± 0.41 | 69.94 ± 0.39 | 89.79 ± 0.37 | 37.38 ± 0.85 | 79.76 ± 0.37 | 78.91 ± 0.66 | 20,498 / 8,750 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.13 ± 0.25 | 62.22 ± 1.16 | 82.65 ± 1.31 | 39.54 ± 1.01 | 69.88 ± 0.23 | 75.87 ± 1.08 | 18,819 / 11,320 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 76.20 ± 0.27 | 63.87 ± 0.66 | 85.42 ± 0.75 | 35.81 ± 0.64 | 75.65 ± 0.23 | 77.19 ± 0.77 | 23,968 / 13,368 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 75.31 ± 0.42 | 51.05 ± 1.61 | 78.18 ± 2.11 | 27.20 ± 1.20 | 71.66 ± 0.40 | 79.17 ± 1.33 | 1,461 / 1,397 | — |
| race | [3] American Indian alone | 463 (223/240) | 74.00 ± 0.96 | 57.93 ± 2.27 | 83.14 ± 2.30 | 34.50 ± 2.59 | 69.16 ± 1.28 | 80.76 ± 1.73 | 252 / 183 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 72.29 ± 1.78 | 71.00 ± 3.83 | 84.04 ± 4.31 | 48.24 ± 3.28 | 75.26 ± 0.61 | 65.46 ± 4.28 | 90 / 37 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.19 ± 0.46 | 71.04 ± 0.75 | 88.36 ± 0.98 | 44.79 ± 0.49 | 74.94 ± 0.14 | 75.82 ± 1.41 | 6,932 / 2,781 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 76.91 ± 2.35 | 71.30 ± 2.28 | 89.29 ± 3.76 | 42.75 ± 0.56 | 76.81 ± 0.83 | 77.48 ± 6.00 | 140 / 55 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.51 ± 0.42 | 76.44 ± 0.59 | 92.09 ± 0.62 | 52.45 ± 0.88 | 72.92 ± 0.32 | 79.68 ± 1.22 | 4,978 / 1,528 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.66 ± 0.39 | 69.43 ± 0.74 | 86.22 ± 0.55 | 43.33 ± 1.23 | 75.58 ± 0.46 | 72.56 ± 0.65 | 1,586 / 683 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=1 · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 79.36 ± 0.38 | 68.25 ± 0.44 | 88.57 ± 0.39 | 35.49 ± 0.87 | 80.10 ± 0.39 | 77.78 ± 0.60 | 12,653 / 5,851 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 73.12 ± 0.18 | 59.60 ± 1.09 | 81.75 ± 1.20 | 36.05 ± 0.99 | 70.69 ± 0.28 | 76.74 ± 0.90 | 11,189 / 7,517 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 78.16 ± 0.13 | 52.25 ± 0.91 | 84.58 ± 1.08 | 26.88 ± 0.80 | 71.19 ± 0.36 | 85.81 ± 0.73 | 755 / 681 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 72.54 ± 0.74 | 49.88 ± 2.36 | 72.63 ± 3.07 | 27.55 ± 1.70 | 72.14 ± 0.48 | 73.01 ± 1.75 | 706 / 716 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 77.36 ± 1.29 | 66.47 ± 2.34 | 89.92 ± 2.26 | 37.92 ± 3.16 | 74.29 ± 1.39 | 83.61 ± 2.70 | 148 / 73 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 70.53 ± 1.14 | 49.12 ± 2.30 | 73.83 ± 2.45 | 31.79 ± 2.56 | 62.01 ± 1.57 | 78.82 ± 1.25 | 104 / 110 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 79.34 ± 1.87 | 75.41 ± 4.78 | 88.84 ± 4.16 | 43.33 ± 7.24 | 83.13 ± 1.92 | 68.64 ± 5.13 | 41 / 13 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 66.84 ± 2.08 | 67.59 ± 3.18 | 79.57 ± 4.51 | 50.91 ± 1.36 | 68.51 ± 0.71 | 63.60 ± 4.10 | 49 / 24 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 78.66 ± 0.42 | 76.65 ± 0.25 | 92.06 ± 0.47 | 47.07 ± 0.45 | 78.97 ± 0.22 | 77.64 ± 1.11 | 3,480 / 1,055 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.22 ± 0.49 | 66.25 ± 1.20 | 84.63 ± 1.50 | 43.28 ± 0.86 | 70.97 ± 0.15 | 74.74 ± 1.57 | 3,449 / 1,726 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 80.00 ± 0.83 | 72.96 ± 1.01 | 93.33 ± 1.36 | 40.95 ± 1.06 | 78.17 ± 0.45 | 85.00 ± 2.44 | 77 / 28 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 73.54 ± 4.07 | 69.49 ± 4.07 | 84.92 ± 6.60 | 44.74 ± 0.00 | 75.22 ± 1.49 | 70.50 ± 9.09 | 63 / 26 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 82.54 ± 0.86 | 77.62 ± 0.87 | 94.51 ± 0.27 | 42.40 ± 2.61 | 82.30 ± 0.89 | 83.40 ± 0.91 | 2,528 / 688 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.54 ± 0.07 | 75.27 ± 1.34 | 89.05 ± 1.21 | 59.39 ± 1.49 | 63.34 ± 0.27 | 76.36 ± 1.33 | 2,445 / 771 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 78.44 ± 0.71 | 71.68 ± 1.05 | 89.83 ± 0.54 | 40.88 ± 2.23 | 78.87 ± 0.85 | 77.40 ± 0.81 | 778 / 298 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.16 ± 0.20 | 67.36 ± 0.78 | 82.66 ± 0.82 | 45.37 ± 0.75 | 72.36 ± 0.15 | 68.69 ± 0.75 | 800 / 376 | — |

</details>


#### Employment — Original features · Poisson, clipped/no noise · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 78.93 ± 0.60 | 73.08 ± 0.66 | 91.86 ± 0.11 | 42.28 ± 1.66 | 78.09 ± 0.67 | 81.22 ± 0.39 | 21,271 / 7,741 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.21 ± 0.21 | 65.62 ± 0.52 | 85.96 ± 0.67 | 43.04 ± 0.39 | 68.91 ± 0.09 | 78.53 ± 0.69 | 20,077 / 10,497 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.94 ± 0.36 | 67.19 ± 0.29 | 88.13 ± 0.26 | 39.92 ± 0.68 | 74.19 ± 0.34 | 79.54 ± 0.44 | 25,292 / 12,380 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 75.19 ± 0.21 | 54.85 ± 0.88 | 82.10 ± 0.99 | 30.89 ± 0.82 | 70.04 ± 0.35 | 81.46 ± 0.67 | 1,597 / 1,308 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.13 ± 1.36 | 62.51 ± 1.77 | 87.00 ± 2.15 | 39.75 ± 2.29 | 67.05 ± 1.27 | 83.34 ± 2.23 | 276 / 165 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 95.00 ± 6.85 | 42.50 ± 6.85 | 100.00 ± 0.00 | 8.00 ± 10.95 | 90.00 ± 13.69 | 100.00 ± 0.00 | 3 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 73.86 ± 1.39 | 75.71 ± 1.89 | 88.99 ± 2.16 | 52.55 ± 2.56 | 74.72 ± 0.87 | 71.33 ± 3.62 | 102 / 31 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 75.15 ± 0.36 | 74.21 ± 0.38 | 90.95 ± 0.61 | 48.81 ± 0.09 | 73.85 ± 0.12 | 78.88 ± 1.10 | 7,278 / 2,522 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 77.10 ± 1.43 | 74.20 ± 1.79 | 91.81 ± 2.53 | 46.25 ± 1.25 | 75.91 ± 0.55 | 80.77 ± 4.63 | 148 / 50 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 74.04 ± 0.55 | 79.37 ± 0.27 | 94.12 ± 0.25 | 56.75 ± 1.02 | 71.78 ± 0.42 | 82.74 ± 0.93 | 5,214 / 1,343 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.42 ± 0.61 | 72.36 ± 1.04 | 88.42 ± 0.62 | 47.36 ± 1.96 | 74.39 ± 0.72 | 74.52 ± 0.82 | 1,626 / 617 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.86 ± 0.59 | 71.54 ± 0.69 | 90.82 ± 0.15 | 40.44 ± 1.66 | 78.37 ± 0.68 | 80.09 ± 0.37 | 13,179 / 5,181 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 73.11 ± 0.16 | 62.95 ± 0.40 | 84.99 ± 0.51 | 39.52 ± 0.32 | 69.57 ± 0.10 | 79.13 ± 0.48 | 11,985 / 7,031 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 77.35 ± 0.28 | 55.09 ± 0.39 | 86.87 ± 0.32 | 30.13 ± 0.55 | 69.35 ± 0.36 | 87.15 ± 0.25 | 803 / 651 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 73.08 ± 0.26 | 54.62 ± 1.41 | 77.96 ± 1.58 | 31.71 ± 1.28 | 70.71 ± 0.45 | 75.97 ± 0.98 | 794 / 657 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 75.15 ± 1.64 | 70.55 ± 1.55 | 91.63 ± 0.85 | 44.91 ± 3.38 | 71.32 ± 1.58 | 84.37 ± 1.62 | 162 / 65 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 71.05 ± 1.35 | 54.21 ± 2.78 | 80.64 ± 4.01 | 35.67 ± 2.44 | 61.34 ± 1.34 | 82.68 ± 2.69 | 114 / 98 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 93.33 ± 9.13 | 40.00 ± 9.13 | 100.00 ± 0.00 | 10.00 ± 13.69 | 86.67 ± 18.26 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 79.34 ± 1.47 | 80.00 ± 1.80 | 92.09 ± 2.08 | 51.11 ± 2.48 | 81.15 ± 0.73 | 72.40 ± 4.64 | 47 / 11 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 69.62 ± 1.55 | 72.41 ± 2.08 | 86.09 ± 2.48 | 53.33 ± 2.71 | 69.24 ± 1.05 | 70.77 ± 3.49 | 55 / 20 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 78.17 ± 0.51 | 79.41 ± 0.36 | 93.78 ± 0.18 | 51.81 ± 1.23 | 77.66 ± 0.43 | 80.13 ± 0.79 | 3,603 / 917 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 72.57 ± 0.32 | 69.76 ± 0.91 | 88.10 ± 1.05 | 46.84 ± 0.80 | 70.16 ± 0.18 | 78.16 ± 1.25 | 3,637 / 1,573 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 78.33 ± 0.83 | 75.00 ± 0.93 | 93.64 ± 0.68 | 45.71 ± 1.99 | 76.30 ± 0.78 | 84.45 ± 1.37 | 80 / 26 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 75.76 ± 2.58 | 73.33 ± 3.24 | 89.84 ± 4.69 | 46.84 ± 1.18 | 75.46 ± 0.69 | 77.28 ± 7.99 | 68 / 23 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 81.70 ± 0.93 | 80.43 ± 1.08 | 95.96 ± 0.14 | 48.04 ± 3.10 | 80.65 ± 1.00 | 86.02 ± 0.43 | 2,586 / 609 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 66.45 ± 0.28 | 78.33 ± 0.57 | 91.83 ± 0.71 | 62.78 ± 0.52 | 62.76 ± 0.15 | 79.84 ± 1.27 | 2,580 / 686 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 78.07 ± 1.08 | 75.17 ± 1.88 | 92.30 ± 0.78 | 46.10 ± 3.93 | 77.29 ± 1.40 | 80.50 ± 0.89 | 797 / 258 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 71.06 ± 0.29 | 69.76 ± 0.64 | 84.61 ± 0.65 | 48.41 ± 0.78 | 71.52 ± 0.25 | 70.00 ± 0.72 | 829 / 351 | — |

</details>


#### Employment — Original features · Poisson, unclipped · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 76.20 ± 0.08 | 69.81 ± 1.07 | 87.03 ± 0.92 | 41.57 ± 1.34 | 77.45 ± 0.37 | 73.34 ± 0.96 | 20,266.62 / 8,400.14 | — |
| sex | Female | 30,995 (16,303/14,692) | 73.65 ± 0.16 | 64.99 ± 1.08 | 86.73 ± 0.90 | 40.87 ± 1.28 | 70.20 ± 0.44 | 80.08 ± 0.76 | 19,771.46 / 10,318.63 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.19 ± 0.07 | 65.94 ± 0.92 | 86.36 ± 0.80 | 39.35 ± 1.07 | 74.08 ± 0.34 | 77.37 ± 0.74 | 24,614.85 / 12,366.60 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 75.23 ± 0.18 | 56.65 ± 1.04 | 84.08 ± 1.14 | 32.54 ± 0.99 | 69.44 ± 0.39 | 82.83 ± 0.82 | 1,646.24 / 1,260.45 | — |
| race | [3] American Indian alone | 463 (223/240) | 71.83 ± 0.34 | 58.18 ± 2.18 | 81.16 ± 2.52 | 36.83 ± 1.89 | 67.20 ± 0.49 | 78.37 ± 1.76 | 256.80 / 182.12 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 90.86 ± 6.84 | 44.70 ± 6.86 | 97.41 ± 0.18 | 13.07 ± 10.95 | 83.38 ± 13.53 | 98.22 ± 0.23 | 2.97 / 4.02 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 71.05 ± 0.95 | 70.68 ± 2.64 | 82.82 ± 2.19 | 49.50 ± 3.89 | 74.52 ± 1.14 | 62.83 ± 2.00 | 94.00 / 37.39 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 74.69 ± 0.16 | 71.64 ± 1.39 | 88.45 ± 1.05 | 46.16 ± 1.92 | 74.40 ± 0.56 | 75.50 ± 1.10 | 6,981.12 / 2,571.44 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 74.70 ± 0.47 | 73.69 ± 1.21 | 89.44 ± 1.36 | 48.68 ± 0.98 | 74.47 ± 0.11 | 75.45 ± 2.06 | 149.25 / 51.02 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 73.71 ± 0.22 | 72.98 ± 1.71 | 88.56 ± 1.26 | 49.08 ± 2.40 | 73.47 ± 0.68 | 74.44 ± 1.27 | 4,680.69 / 1,611.71 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.58 ± 0.22 | 70.71 ± 1.16 | 87.21 ± 1.10 | 45.05 ± 1.27 | 75.07 ± 0.30 | 73.45 ± 1.27 | 1,604.37 / 633.61 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, unclipped · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 76.01 ± 0.06 | 69.20 ± 1.01 | 86.62 ± 0.86 | 41.11 ± 1.25 | 77.27 ± 0.36 | 73.21 ± 0.88 | 12,740.31 / 5,450.00 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 74.40 ± 0.14 | 62.77 ± 0.84 | 86.06 ± 0.76 | 38.00 ± 0.94 | 70.66 ± 0.34 | 80.72 ± 0.62 | 11,874.54 / 6,916.60 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 75.10 ± 0.10 | 54.05 ± 1.28 | 83.15 ± 1.53 | 31.21 ± 1.08 | 67.66 ± 0.37 | 83.90 ± 1.01 | 772.61 / 654.60 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 75.36 ± 0.32 | 59.19 ± 0.87 | 84.88 ± 0.89 | 33.98 ± 0.96 | 71.04 ± 0.44 | 81.66 ± 0.73 | 873.63 / 599.30 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 73.36 ± 0.46 | 64.51 ± 2.09 | 84.49 ± 1.61 | 40.18 ± 2.71 | 71.93 ± 1.03 | 76.06 ± 1.14 | 144.22 / 78.13 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 70.26 ± 0.72 | 51.65 ± 3.38 | 76.58 ± 4.88 | 34.17 ± 2.36 | 61.13 ± 0.36 | 80.17 ± 2.69 | 105.83 / 102.87 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 93.43 ± 0.33 | 48.79 ± 0.21 | 92.22 ± 0.54 | 5.35 ± 0.13 | 94.51 ± 0.15 | 92.41 ± 0.50 | 0.97 / 1.02 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 90.00 ± 9.13 | 43.33 ± 9.13 | 100.00 ± 0.00 | 15.00 ± 13.69 | 80.00 ± 18.26 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 75.14 ± 1.13 | 73.45 ± 2.06 | 84.46 ± 2.12 | 47.13 ± 2.45 | 81.07 ± 0.61 | 58.90 ± 2.67 | 43.00 / 14.80 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 67.89 ± 2.32 | 68.55 ± 3.22 | 81.29 ± 3.28 | 50.79 ± 4.91 | 69.09 ± 1.94 | 65.46 ± 4.06 | 50.99 / 22.17 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 75.79 ± 0.12 | 73.85 ± 1.43 | 87.75 ± 1.10 | 47.17 ± 2.08 | 78.13 ± 0.54 | 69.25 ± 1.16 | 3,305.55 / 1,083.79 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 73.75 ± 0.26 | 69.75 ± 1.38 | 89.15 ± 1.02 | 45.50 ± 1.84 | 71.02 ± 0.58 | 80.12 ± 1.03 | 3,673.56 / 1,487.65 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 70.98 ± 0.76 | 74.19 ± 1.12 | 86.96 ± 0.50 | 54.13 ± 2.33 | 71.64 ± 0.81 | 69.10 ± 0.85 | 78.94 / 26.04 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 78.77 ± 1.61 | 73.14 ± 1.58 | 92.12 ± 2.49 | 42.67 ± 1.16 | 77.60 ± 0.67 | 82.13 ± 4.62 | 69.93 / 24.99 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 78.87 ± 0.05 | 74.61 ± 0.99 | 89.56 ± 0.75 | 43.44 ± 1.48 | 81.14 ± 0.39 | 72.23 ± 0.95 | 2,414.52 / 782.11 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 68.59 ± 0.44 | 71.36 ± 2.46 | 87.31 ± 1.93 | 52.98 ± 3.08 | 65.52 ± 0.82 | 76.40 ± 1.68 | 2,266.16 / 829.61 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 75.75 ± 0.56 | 70.57 ± 0.99 | 86.80 ± 1.21 | 43.01 ± 0.69 | 77.41 ± 0.14 | 71.83 ± 1.69 | 765.67 / 309.65 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 73.51 ± 0.44 | 70.84 ± 1.42 | 87.60 ± 1.18 | 46.74 ± 1.93 | 72.93 ± 0.60 | 74.97 ± 1.28 | 834.56 / 323.96 | — |

</details>


#### Employment — Original features · Poisson, unclipped · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 79.09 ± 0.08 | 67.35 ± 0.80 | 87.38 ± 0.63 | 34.50 ± 1.11 | 80.60 ± 0.39 | 76.00 ± 0.60 | 19,557.92 / 9,370.01 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.16 ± 0.18 | 59.00 ± 1.93 | 79.62 ± 1.85 | 36.12 ± 2.03 | 71.00 ± 0.71 | 73.89 ± 1.10 | 17,261.91 / 12,327.98 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.17 ± 0.09 | 62.89 ± 1.42 | 83.65 ± 1.27 | 35.87 ± 1.61 | 75.24 ± 0.57 | 75.11 ± 0.95 | 22,955.09 / 13,705.62 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 72.64 ± 0.37 | 57.88 ± 1.57 | 82.61 ± 1.34 | 36.14 ± 1.80 | 66.80 ± 0.77 | 80.70 ± 0.75 | 1,648.63 / 1,218.23 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.74 ± 1.20 | 48.34 ± 5.26 | 72.91 ± 6.67 | 25.50 ± 3.97 | 72.78 ± 1.45 | 75.03 ± 3.43 | 185 / 220 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 97.50 ± 5.59 | 40.00 ± 5.59 | 100.00 ± 0.00 | 4.00 ± 8.94 | 95.00 ± 11.18 | 100.00 ± 0.00 | 3 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 67.00 ± 4.98 | 57.71 ± 11.75 | 69.44 ± 13.14 | 37.25 ± 9.40 | 76.70 ± 1.47 | 55.49 ± 6.58 | 57 / 47 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 76.95 ± 0.11 | 64.82 ± 1.36 | 84.66 ± 1.13 | 34.75 ± 1.72 | 78.71 ± 0.62 | 73.75 ± 0.90 | 6,193.04 / 3,375.40 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 74.49 ± 1.65 | 67.54 ± 3.57 | 84.25 ± 4.17 | 41.00 ± 2.85 | 76.55 ± 0.64 | 70.64 ± 4.77 | 129 / 58 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 77.11 ± 0.24 | 64.50 ± 1.30 | 84.37 ± 1.20 | 34.03 ± 1.50 | 79.18 ± 0.52 | 73.38 ± 1.04 | 4,110.75 / 2,285.21 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 75.70 ± 0.44 | 64.12 ± 1.34 | 82.71 ± 1.31 | 35.20 ± 1.54 | 78.53 ± 0.55 | 70.71 ± 1.17 | 1,426.31 / 802.71 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, unclipped · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.11 ± 0.05 | 66.96 ± 0.88 | 86.50 ± 0.71 | 35.43 ± 1.17 | 79.75 ± 0.40 | 74.80 ± 0.64 | 12,280.40 / 6,017.08 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.32 ± 0.14 | 58.94 ± 2.02 | 80.33 ± 1.99 | 36.20 ± 2.06 | 70.25 ± 0.70 | 75.36 ± 1.22 | 10,674.70 / 7,615.62 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 74.70 ± 0.34 | 54.30 ± 1.46 | 82.98 ± 1.36 | 31.79 ± 1.56 | 67.22 ± 0.74 | 83.64 ± 0.79 | 768.19 / 651.78 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 70.62 ± 0.46 | 61.38 ± 1.76 | 82.29 ± 1.40 | 40.85 ± 2.14 | 66.43 ± 0.83 | 77.32 ± 0.77 | 880.44 / 562.35 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 77.79 ± 1.71 | 56.34 ± 5.10 | 81.09 ± 6.07 | 26.23 ± 4.08 | 79.10 ± 1.59 | 76.65 ± 4.77 | 115 / 92 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 69.56 ± 1.22 | 40.09 ± 5.70 | 61.70 ± 8.31 | 24.93 ± 3.90 | 63.52 ± 0.78 | 73.87 ± 3.00 | 70 / 125 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 96.67 ± 7.45 | 36.67 ± 7.45 | 100.00 ± 0.00 | 5.00 ± 11.18 | 93.33 ± 14.91 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 71.80 ± 4.69 | 63.28 ± 9.10 | 74.88 ± 9.64 | 35.56 ± 8.43 | 83.60 ± 2.04 | 52.96 ± 6.64 | 30 / 18 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 63.29 ± 5.37 | 53.42 ± 13.88 | 64.35 ± 16.53 | 38.18 ± 10.19 | 70.19 ± 0.27 | 57.08 ± 6.92 | 27 / 29 | pred+<30; pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 80.57 ± 0.16 | 69.87 ± 0.80 | 88.35 ± 0.66 | 34.38 ± 1.11 | 83.15 ± 0.36 | 74.60 ± 0.78 | 3,143.28 / 1,333.34 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 73.85 ± 0.24 | 60.51 ± 2.02 | 80.92 ± 1.87 | 34.99 ± 2.24 | 74.32 ± 0.83 | 73.21 ± 1.20 | 3,040.23 / 2,042.06 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 77.22 ± 0.51 | 71.30 ± 3.27 | 89.70 ± 2.49 | 42.38 ± 4.58 | 76.94 ± 1.48 | 78.31 ± 2.80 | 72 / 27 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 71.52 ± 3.74 | 63.43 ± 4.00 | 78.36 ± 6.07 | 39.47 ± 2.63 | 76.07 ± 1.69 | 64.06 ± 6.71 | 57 / 31 | — |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 84.88 ± 0.28 | 73.10 ± 0.46 | 92.89 ± 0.39 | 31.83 ± 0.84 | 85.89 ± 0.30 | 82.14 ± 0.74 | 2,381.84 / 868.42 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 69.40 ± 0.40 | 55.98 ± 2.32 | 73.70 ± 2.34 | 35.56 ± 2.35 | 70.51 ± 0.79 | 68.07 ± 1.16 | 1,728.91 / 1,389.93 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 79.12 ± 0.56 | 66.13 ± 1.16 | 85.95 ± 1.07 | 32.48 ± 1.65 | 81.80 ± 0.67 | 73.92 ± 1.25 | 712.69 / 358.40 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 72.56 ± 0.45 | 62.27 ± 1.63 | 79.53 ± 1.70 | 37.47 ± 1.57 | 75.32 ± 0.44 | 68.05 ± 1.27 | 713.62 / 437.77 | — |

</details>


#### Employment — Original features · Poisson, unclipped · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 81.26 ± 0.08 | 68.41 ± 1.43 | 89.98 ± 1.15 | 33.04 ± 1.90 | 81.72 ± 0.66 | 80.34 ± 1.41 | 19,744 / 8,676 | — |
| sex | Female | 30,995 (16,303/14,692) | 73.77 ± 0.10 | 59.94 ± 1.29 | 82.05 ± 1.23 | 35.42 ± 1.38 | 72.00 ± 0.48 | 76.45 ± 0.88 | 18,285 / 11,735 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 77.64 ± 0.08 | 62.88 ± 1.44 | 85.82 ± 1.27 | 33.01 ± 1.68 | 77.20 ± 0.62 | 78.43 ± 1.12 | 23,269 / 13,217 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 77.67 ± 0.12 | 51.64 ± 1.37 | 81.32 ± 1.51 | 25.55 ± 1.27 | 73.69 ± 0.60 | 81.95 ± 0.96 | 1,490 / 1,379 | — |
| race | [3] American Indian alone | 463 (223/240) | 74.25 ± 0.74 | 50.76 ± 2.91 | 75.96 ± 3.45 | 27.33 ± 2.54 | 72.13 ± 1.08 | 76.58 ± 2.02 | 219 / 210 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 97.50 ± 5.59 | 40.00 ± 5.59 | 100.00 ± 0.00 | 4.00 ± 8.94 | 95.00 ± 11.18 | 100.00 ± 0.00 | 3 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 68.71 ± 2.44 | 62.29 ± 4.88 | 74.38 ± 5.70 | 41.18 ± 3.67 | 75.93 ± 0.64 | 57.21 ± 3.93 | 78 / 47 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 77.10 ± 0.13 | 67.96 ± 1.43 | 87.39 ± 1.18 | 38.50 ± 1.83 | 77.49 ± 0.59 | 76.34 ± 1.23 | 6,604 / 2,930 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 75.36 ± 0.68 | 69.37 ± 2.45 | 86.46 ± 2.39 | 42.25 ± 2.71 | 76.48 ± 0.73 | 73.04 ± 2.73 | 137 / 56 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 77.22 ± 0.12 | 70.45 ± 1.05 | 89.38 ± 0.81 | 41.41 ± 1.42 | 76.80 ± 0.45 | 78.27 ± 0.91 | 4,591 / 1,851 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 76.82 ± 0.26 | 67.24 ± 1.11 | 86.19 ± 1.02 | 37.76 ± 1.32 | 78.03 ± 0.42 | 74.37 ± 1.06 | 1,523 / 717 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, unclipped · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 81.00 ± 0.07 | 67.78 ± 1.64 | 89.51 ± 1.33 | 32.73 ± 2.14 | 81.53 ± 0.76 | 79.96 ± 1.55 | 12,311 / 5,577 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 74.37 ± 0.10 | 58.12 ± 1.29 | 81.53 ± 1.23 | 33.24 ± 1.35 | 72.29 ± 0.50 | 77.29 ± 0.84 | 10,958 / 7,640 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 79.99 ± 0.30 | 48.90 ± 1.51 | 82.85 ± 1.49 | 22.26 ± 1.55 | 74.52 ± 0.99 | 85.26 ± 0.85 | 696 / 722 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 75.41 ± 0.31 | 54.32 ± 1.39 | 80.00 ± 1.63 | 29.11 ± 1.19 | 72.97 ± 0.45 | 78.34 ± 1.14 | 794 / 657 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 78.38 ± 1.02 | 58.13 ± 2.49 | 83.26 ± 2.66 | 27.55 ± 2.70 | 78.66 ± 1.31 | 78.15 ± 2.36 | 132 / 92 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 70.00 ± 0.50 | 43.16 ± 3.81 | 65.96 ± 5.05 | 27.16 ± 2.97 | 63.06 ± 0.84 | 75.41 ± 2.00 | 86 / 118 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 96.67 ± 7.45 | 36.67 ± 7.45 | 100.00 ± 0.00 | 5.00 ± 11.18 | 93.33 ± 14.91 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 73.77 ± 2.01 | 67.21 ± 3.48 | 79.07 ± 3.68 | 38.89 ± 3.93 | 82.95 ± 1.10 | 55.24 ± 3.61 | 38 / 18 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 64.81 ± 3.15 | 58.48 ± 6.60 | 70.00 ± 8.33 | 42.42 ± 4.29 | 69.65 ± 0.79 | 58.50 ± 4.54 | 38 / 29 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 80.76 ± 0.14 | 72.06 ± 1.43 | 90.16 ± 1.14 | 37.30 ± 1.99 | 82.28 ± 0.58 | 76.92 ± 1.59 | 3,223 / 1,164 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 73.98 ± 0.25 | 64.46 ± 1.46 | 84.60 ± 1.26 | 39.30 ± 1.77 | 72.92 ± 0.61 | 75.95 ± 1.05 | 3,375 / 1,766 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 77.78 ± 1.73 | 72.96 ± 2.01 | 91.52 ± 1.73 | 43.81 ± 3.98 | 76.68 ± 1.58 | 80.88 ± 3.13 | 76 / 26 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 72.73 ± 2.37 | 65.45 ± 2.98 | 80.98 ± 4.11 | 40.53 ± 2.35 | 76.23 ± 1.13 | 66.38 ± 4.86 | 61 / 30 | — |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 84.84 ± 0.11 | 76.12 ± 0.70 | 95.09 ± 0.48 | 36.54 ± 1.16 | 84.44 ± 0.35 | 86.13 ± 0.99 | 2,474 / 750 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 69.67 ± 0.17 | 64.82 ± 1.55 | 82.22 ± 1.33 | 44.78 ± 1.81 | 67.91 ± 0.53 | 72.97 ± 0.84 | 2,097 / 1,101 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 80.13 ± 0.43 | 69.02 ± 1.26 | 89.05 ± 1.03 | 35.02 ± 1.83 | 81.20 ± 0.66 | 77.79 ± 1.28 | 751 / 326 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 73.76 ± 0.37 | 65.59 ± 1.11 | 83.37 ± 1.17 | 40.04 ± 1.09 | 74.95 ± 0.30 | 71.53 ± 1.14 | 772 / 391 | — |

</details>


#### Employment — Original features · Poisson, unclipped · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 81.10 ± 0.30 | 66.81 ± 3.76 | 88.56 ± 3.25 | 31.13 ± 4.59 | 82.43 ± 1.69 | 78.89 ± 3.40 | 17,987 / 8,963 | — |
| sex | Female | 30,995 (16,303/14,692) | 73.51 ± 0.57 | 57.15 ± 5.18 | 79.15 ± 5.43 | 32.74 ± 4.92 | 72.97 ± 1.73 | 74.73 ± 3.33 | 15,232 / 11,793 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 77.45 ± 0.43 | 60.74 ± 4.53 | 83.76 ± 4.35 | 30.76 ± 4.77 | 78.11 ± 1.87 | 76.92 ± 3.33 | 20,376 / 13,355 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 77.41 ± 0.41 | 49.57 ± 4.50 | 78.84 ± 5.19 | 23.84 ± 3.90 | 74.56 ± 2.08 | 80.57 ± 2.87 | 1,253 / 1,402 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.74 ± 1.20 | 48.34 ± 5.26 | 72.91 ± 6.67 | 25.50 ± 3.97 | 72.78 ± 1.45 | 75.03 ± 3.43 | 185 / 220 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 97.50 ± 5.59 | 40.00 ± 5.59 | 100.00 ± 0.00 | 4.00 ± 8.94 | 95.00 ± 11.18 | 100.00 ± 0.00 | 3 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 67.00 ± 4.98 | 57.71 ± 11.75 | 69.44 ± 13.14 | 37.25 ± 9.40 | 76.70 ± 1.47 | 55.49 ± 6.58 | 57 / 47 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 76.88 ± 0.41 | 65.73 ± 3.97 | 85.36 ± 3.63 | 35.98 ± 4.49 | 78.31 ± 1.46 | 74.55 ± 3.22 | 5,914 / 3,065 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 74.49 ± 1.65 | 67.54 ± 3.57 | 84.25 ± 4.17 | 41.00 ± 2.85 | 76.55 ± 0.64 | 70.64 ± 4.77 | 129 / 58 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 77.16 ± 0.35 | 67.82 ± 4.76 | 87.16 ± 4.08 | 38.17 ± 5.82 | 77.89 ± 1.93 | 76.28 ± 3.73 | 3,981 / 1,869 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 76.13 ± 0.97 | 65.02 ± 4.75 | 83.81 ± 4.67 | 35.81 ± 4.89 | 78.53 ± 1.46 | 72.24 ± 3.89 | 1,321 / 719 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, unclipped · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 80.87 ± 0.30 | 66.18 ± 3.98 | 88.11 ± 3.44 | 30.81 ± 4.85 | 82.27 ± 1.81 | 78.62 ± 3.47 | 11,219 / 5,732 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 74.13 ± 0.55 | 55.45 ± 5.08 | 78.70 ± 5.42 | 30.73 ± 4.73 | 73.27 ± 1.78 | 75.66 ± 3.25 | 9,157 / 7,623 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 79.88 ± 0.35 | 47.22 ± 4.14 | 80.80 ± 4.56 | 20.85 ± 3.83 | 75.44 ± 2.66 | 84.16 ± 2.41 | 592 / 731 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 75.01 ± 0.84 | 51.87 ± 4.91 | 77.13 ± 5.79 | 27.08 ± 4.05 | 73.78 ± 1.59 | 76.73 ± 3.32 | 661 / 659 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 77.79 ± 1.71 | 56.34 ± 5.10 | 81.09 ± 6.07 | 26.23 ± 4.08 | 79.10 ± 1.59 | 76.65 ± 4.77 | 115 / 92 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 69.56 ± 1.22 | 40.09 ± 5.70 | 61.70 ± 8.31 | 24.93 ± 3.90 | 63.52 ± 0.78 | 73.87 ± 3.00 | 70 / 125 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 96.67 ± 7.45 | 36.67 ± 7.45 | 100.00 ± 0.00 | 5.00 ± 11.18 | 93.33 ± 14.91 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 71.80 ± 4.69 | 63.28 ± 9.10 | 74.88 ± 9.64 | 35.56 ± 8.43 | 83.60 ± 2.04 | 52.96 ± 6.64 | 30 / 18 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 63.29 ± 5.37 | 53.42 ± 13.88 | 64.35 ± 16.53 | 38.18 ± 10.19 | 70.19 ± 0.27 | 57.08 ± 6.92 | 27 / 29 | pred+<30; pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 80.53 ± 0.38 | 70.40 ± 3.10 | 88.73 ± 2.64 | 35.21 ± 3.98 | 82.91 ± 1.22 | 75.22 ± 3.10 | 2,996 / 1,215 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 73.75 ± 0.45 | 61.75 ± 4.78 | 81.95 ± 4.69 | 36.49 ± 4.88 | 73.83 ± 1.56 | 74.12 ± 3.37 | 2,918 / 1,800 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 77.22 ± 0.51 | 71.30 ± 3.27 | 89.70 ± 2.49 | 42.38 ± 4.58 | 76.94 ± 1.48 | 78.31 ± 2.80 | 72 / 27 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 71.52 ± 3.74 | 63.43 ± 4.00 | 78.36 ± 6.07 | 39.47 ± 2.63 | 76.07 ± 1.69 | 64.06 ± 6.71 | 57 / 31 | — |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 84.80 ± 0.12 | 74.76 ± 2.79 | 94.06 ± 2.07 | 34.52 ± 4.31 | 85.08 ± 1.35 | 84.39 ± 3.48 | 2,307 / 758 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 69.59 ± 0.61 | 60.95 ± 6.73 | 78.52 ± 6.62 | 40.70 ± 6.89 | 69.14 ± 1.99 | 71.06 ± 3.62 | 1,674 / 1,111 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 79.58 ± 1.01 | 67.00 ± 4.92 | 87.01 ± 4.69 | 33.02 ± 5.35 | 81.83 ± 1.72 | 75.80 ± 4.79 | 655 / 322 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 72.94 ± 0.97 | 63.20 ± 4.62 | 80.65 ± 4.68 | 38.13 ± 4.56 | 75.32 ± 1.24 | 69.32 ± 3.25 | 666 / 397 | — |

</details>


#### Employment — Original features · SGD · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 76.14 ± 0.06 | 69.12 ± 0.75 | 86.43 ± 0.59 | 40.72 ± 1.02 | 77.69 ± 0.32 | 72.71 ± 0.53 | 20,156.19 / 8,804.48 | — |
| sex | Female | 30,995 (16,303/14,692) | 73.67 ± 0.13 | 64.25 ± 0.84 | 86.04 ± 0.70 | 40.06 ± 1.00 | 70.44 ± 0.35 | 79.47 ± 0.56 | 19,598.06 / 10,701.92 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.17 ± 0.08 | 65.22 ± 0.65 | 85.70 ± 0.54 | 38.55 ± 0.79 | 74.32 ± 0.27 | 76.75 ± 0.46 | 24,496.32 / 12,837.70 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 75.46 ± 0.23 | 56.18 ± 0.87 | 83.81 ± 0.96 | 31.89 ± 0.85 | 69.80 ± 0.37 | 82.72 ± 0.69 | 1,632.28 / 1,271.14 | — |
| race | [3] American Indian alone | 463 (223/240) | 71.65 ± 0.46 | 57.22 ± 1.72 | 79.98 ± 2.06 | 36.08 ± 1.48 | 67.32 ± 0.48 | 77.50 ± 1.47 | 253.09 / 187.76 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 90.84 ± 6.80 | 44.61 ± 6.83 | 97.26 ± 0.09 | 13.02 ± 10.90 | 83.41 ± 13.48 | 98.13 ± 0.20 | 2.97 / 4.02 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 69.31 ± 1.50 | 69.42 ± 2.35 | 80.46 ± 2.25 | 50.16 ± 3.72 | 73.70 ± 1.32 | 59.43 ± 2.46 | 92.91 / 39.85 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 74.68 ± 0.06 | 70.88 ± 1.06 | 87.80 ± 0.84 | 45.22 ± 1.40 | 74.65 ± 0.41 | 74.79 ± 0.81 | 6,877.72 / 2,741.43 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 74.31 ± 0.75 | 72.85 ± 1.44 | 88.43 ± 1.36 | 48.11 ± 2.04 | 74.49 ± 0.67 | 73.92 ± 1.90 | 147.01 / 52.56 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 73.67 ± 0.31 | 72.17 ± 1.46 | 87.87 ± 0.98 | 48.09 ± 2.22 | 73.71 ± 0.69 | 73.65 ± 0.75 | 4,621.97 / 1,721.06 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 74.63 ± 0.20 | 70.30 ± 1.14 | 86.91 ± 1.06 | 44.46 ± 1.28 | 75.25 ± 0.32 | 73.20 ± 1.14 | 1,582.35 / 650.71 | — |

<details>
<summary>Race-by-sex intersections — Original features · SGD · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 75.95 ± 0.06 | 68.49 ± 0.61 | 85.99 ± 0.49 | 40.25 ± 0.81 | 77.51 ± 0.25 | 72.57 ± 0.44 | 12,705.83 / 5,727.41 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 74.40 ± 0.14 | 62.04 ± 0.69 | 85.36 ± 0.64 | 37.25 ± 0.77 | 70.90 ± 0.29 | 80.13 ± 0.52 | 11,790.48 / 7,110.30 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 75.21 ± 0.16 | 53.48 ± 1.24 | 82.63 ± 1.34 | 30.61 ± 1.17 | 67.95 ± 0.51 | 83.59 ± 0.81 | 755.52 / 665.62 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 75.70 ± 0.37 | 58.81 ± 0.59 | 84.83 ± 0.74 | 33.27 ± 0.66 | 71.45 ± 0.36 | 81.76 ± 0.67 | 876.76 / 605.52 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 73.43 ± 0.47 | 64.26 ± 1.26 | 84.33 ± 0.87 | 39.84 ± 1.83 | 72.05 ± 0.76 | 75.94 ± 0.60 | 146.69 / 80.66 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 69.82 ± 1.26 | 49.97 ± 2.96 | 74.00 ± 4.21 | 33.11 ± 2.51 | 61.08 ± 1.27 | 78.67 ± 2.34 | 102.95 / 107.10 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 93.16 ± 0.12 | 48.63 ± 0.16 | 91.79 ± 0.27 | 5.48 ± 0.10 | 94.37 ± 0.09 | 92.01 ± 0.24 | 0.97 / 1.02 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 90.06 ± 9.07 | 43.27 ± 9.07 | 100.00 ± 0.00 | 14.91 ± 13.61 | 80.08 ± 18.18 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 74.14 ± 1.62 | 72.77 ± 1.78 | 83.27 ± 2.24 | 47.68 ± 2.20 | 80.67 ± 0.80 | 56.83 ± 3.12 | 42.92 / 15.63 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 65.57 ± 1.88 | 66.83 ± 2.90 | 77.83 ± 2.39 | 51.51 ± 4.80 | 67.85 ± 1.84 | 61.06 ± 2.56 | 49.99 / 23.98 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 75.78 ± 0.07 | 72.99 ± 1.24 | 87.09 ± 0.94 | 45.92 ± 1.82 | 78.46 ± 0.49 | 68.60 ± 0.86 | 3,254.25 / 1,160.52 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 73.74 ± 0.12 | 69.08 ± 0.96 | 88.53 ± 0.77 | 44.76 ± 1.20 | 71.21 ± 0.37 | 79.41 ± 0.75 | 3,623.48 / 1,580.91 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 70.96 ± 0.94 | 73.72 ± 1.08 | 86.56 ± 0.25 | 53.56 ± 2.57 | 71.76 ± 0.94 | 68.71 ± 1.07 | 78.52 / 26.51 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 77.97 ± 1.30 | 71.89 ± 2.18 | 90.46 ± 2.68 | 42.08 ± 1.85 | 77.53 ± 0.57 | 79.34 ± 4.22 | 67.95 / 26.05 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 78.73 ± 0.17 | 74.08 ± 0.81 | 89.07 ± 0.48 | 42.83 ± 1.49 | 81.27 ± 0.45 | 71.50 ± 0.40 | 2,401.36 / 812.13 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 68.66 ± 0.44 | 70.27 ± 2.16 | 86.37 ± 1.64 | 51.74 ± 2.76 | 65.81 ± 0.80 | 75.51 ± 1.18 | 2,220.61 / 908.93 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 75.64 ± 0.20 | 70.24 ± 0.84 | 86.45 ± 0.81 | 42.71 ± 0.90 | 77.46 ± 0.21 | 71.38 ± 0.93 | 765.41 / 314.61 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 73.70 ± 0.32 | 70.35 ± 1.49 | 87.35 ± 1.37 | 45.91 ± 1.74 | 73.23 ± 0.47 | 74.90 ± 1.46 | 816.93 / 336.10 | — |

</details>


#### Employment — Original features · SGD · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 79.16 ± 0.05 | 66.67 ± 1.45 | 86.89 ± 1.20 | 33.52 ± 1.88 | 80.97 ± 0.64 | 75.60 ± 1.23 | 19,403.27 / 9,095.37 | — |
| sex | Female | 30,995 (16,303/14,692) | 72.19 ± 0.15 | 59.29 ± 2.45 | 79.93 ± 2.22 | 36.40 ± 2.70 | 70.93 ± 0.92 | 74.13 ± 1.43 | 17,930.03 / 11,282.51 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 75.25 ± 0.04 | 62.74 ± 1.93 | 83.59 ± 1.68 | 35.60 ± 2.27 | 75.37 ± 0.78 | 75.14 ± 1.35 | 23,252.60 / 12,844.97 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 72.88 ± 0.54 | 57.91 ± 2.53 | 82.91 ± 2.23 | 35.93 ± 2.83 | 67.02 ± 1.13 | 81.06 ± 1.46 | 1,669.02 / 1,121.07 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.17 ± 1.74 | 46.39 ± 5.53 | 70.31 ± 7.46 | 24.17 ± 3.82 | 73.10 ± 1.21 | 73.65 ± 3.95 | 187 / 221 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 65.57 ± 4.08 | 56.57 ± 9.36 | 67.42 ± 10.57 | 37.65 ± 7.26 | 75.85 ± 0.77 | 53.18 ± 5.13 | 61 / 48 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 76.89 ± 0.08 | 64.60 ± 1.83 | 84.42 ± 1.47 | 34.54 ± 2.37 | 78.77 ± 0.83 | 73.54 ± 1.22 | 6,291.19 / 3,180.44 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 73.91 ± 1.90 | 65.60 ± 3.70 | 82.20 ± 4.37 | 39.25 ± 3.14 | 76.89 ± 0.88 | 68.62 ± 4.51 | 126 / 64 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 77.14 ± 0.21 | 64.37 ± 1.96 | 84.29 ± 1.57 | 33.83 ± 2.57 | 79.28 ± 0.92 | 73.36 ± 1.31 | 4,165.75 / 2,122.88 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 75.75 ± 0.18 | 63.86 ± 1.97 | 82.53 ± 1.74 | 34.81 ± 2.33 | 78.69 ± 0.75 | 70.65 ± 1.43 | 1,439.28 / 753.52 | — |

<details>
<summary>Race-by-sex intersections — Original features · SGD · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 78.25 ± 0.06 | 66.39 ± 1.42 | 86.15 ± 1.19 | 34.50 ± 1.78 | 80.12 ± 0.59 | 74.61 ± 1.17 | 12,211.05 / 5,827.67 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 72.34 ± 0.13 | 59.19 ± 2.47 | 80.60 ± 2.28 | 36.44 ± 2.66 | 70.19 ± 0.90 | 75.57 ± 1.52 | 11,041.55 / 7,017.29 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 75.06 ± 0.56 | 54.07 ± 2.29 | 83.11 ± 2.16 | 31.27 ± 2.45 | 67.64 ± 1.15 | 83.88 ± 1.35 | 762.23 / 617.64 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 70.76 ± 0.56 | 61.66 ± 2.86 | 82.73 ± 2.44 | 40.99 ± 3.32 | 66.50 ± 1.13 | 77.78 ± 1.66 | 898.22 / 503.43 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 77.53 ± 2.22 | 53.87 ± 5.75 | 78.60 ± 6.90 | 23.77 ± 4.78 | 80.24 ± 2.10 | 75.02 ± 5.06 | 110 / 93 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 68.68 ± 1.41 | 38.68 ± 5.59 | 58.94 ± 8.46 | 24.48 ± 3.59 | 62.82 ± 0.38 | 72.62 ± 3.15 | 72 / 127 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 71.80 ± 4.24 | 61.97 ± 7.28 | 73.95 ± 8.12 | 33.33 ± 5.56 | 84.19 ± 0.98 | 52.58 ± 5.71 | 33 / 19 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 60.76 ± 4.56 | 52.41 ± 11.38 | 61.30 ± 13.61 | 40.00 ± 8.41 | 68.07 ± 0.98 | 53.65 ± 5.47 | 28 / 29 | pred+<30; pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 80.35 ± 0.12 | 68.91 ± 1.63 | 87.46 ± 1.27 | 33.31 ± 2.32 | 83.46 ± 0.75 | 73.53 ± 1.37 | 3,065.70 / 1,295.56 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 73.93 ± 0.19 | 60.91 ± 2.14 | 81.35 ± 1.83 | 35.35 ± 2.54 | 74.23 ± 0.91 | 73.55 ± 1.24 | 3,176.47 / 1,884.88 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 77.78 ± 0.65 | 69.26 ± 2.88 | 88.48 ± 2.30 | 39.05 ± 3.98 | 78.12 ± 1.32 | 77.29 ± 2.57 | 72 / 29 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 69.70 ± 3.64 | 61.62 ± 4.95 | 75.41 ± 6.86 | 39.47 ± 2.63 | 75.36 ± 1.25 | 61.11 ± 6.00 | 54 / 33 | — |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 84.89 ± 0.20 | 72.23 ± 1.17 | 92.25 ± 0.91 | 30.48 ± 1.75 | 86.33 ± 0.56 | 81.19 ± 1.50 | 2,344.86 / 848.05 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 69.45 ± 0.24 | 56.57 ± 2.84 | 74.31 ± 2.53 | 36.14 ± 3.22 | 70.36 ± 1.10 | 68.39 ± 1.16 | 1,820.89 / 1,274.83 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 78.92 ± 0.24 | 65.26 ± 1.60 | 85.11 ± 1.22 | 31.58 ± 2.29 | 82.08 ± 0.85 | 73.05 ± 1.03 | 708.81 / 354.45 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 72.82 ± 0.38 | 62.56 ± 2.45 | 80.00 ± 2.39 | 37.50 ± 2.55 | 75.42 ± 0.69 | 68.60 ± 1.84 | 725.19 / 399.07 | — |

</details>


#### Employment — Original features · SGD · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 81.33 ± 0.10 | 68.28 ± 0.89 | 89.93 ± 0.71 | 32.77 ± 1.20 | 81.82 ± 0.43 | 80.30 ± 0.83 | 19,834 / 9,053 | — |
| sex | Female | 30,995 (16,303/14,692) | 73.72 ± 0.11 | 61.05 ± 1.74 | 83.05 ± 1.69 | 36.64 ± 1.79 | 71.57 ± 0.58 | 77.16 ± 1.29 | 18,398 / 11,380 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 77.66 ± 0.08 | 63.25 ± 1.38 | 86.17 ± 1.24 | 33.41 ± 1.55 | 77.06 ± 0.56 | 78.75 ± 1.13 | 23,501 / 13,311 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 77.67 ± 0.13 | 52.48 ± 1.09 | 82.23 ± 1.08 | 26.33 ± 1.10 | 73.32 ± 0.56 | 82.51 ± 0.67 | 1,534 / 1,367 | — |
| race | [3] American Indian alone | 463 (223/240) | 74.38 ± 0.64 | 51.58 ± 1.91 | 76.95 ± 1.73 | 28.00 ± 2.23 | 71.89 ± 1.22 | 77.10 ± 0.91 | 230 / 210 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 97.50 ± 5.59 | 40.00 ± 5.59 | 100.00 ± 0.00 | 4.00 ± 8.94 | 95.00 ± 11.18 | 100.00 ± 0.00 | 3 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 69.00 ± 1.64 | 63.71 ± 3.17 | 75.73 ± 3.78 | 42.75 ± 2.15 | 75.56 ± 0.19 | 57.67 ± 2.79 | 82 / 46 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 77.07 ± 0.16 | 68.69 ± 1.41 | 87.97 ± 1.17 | 39.46 ± 1.79 | 77.18 ± 0.58 | 76.89 ± 1.23 | 6,609 / 2,924 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 75.65 ± 1.73 | 69.86 ± 2.68 | 87.09 ± 3.32 | 42.50 ± 2.50 | 76.49 ± 0.92 | 74.03 ± 4.86 | 139 / 54 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 77.15 ± 0.14 | 71.09 ± 1.17 | 89.85 ± 0.88 | 42.32 ± 1.63 | 76.51 ± 0.51 | 78.78 ± 0.99 | 4,610 / 1,792 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 76.93 ± 0.15 | 68.10 ± 1.45 | 86.99 ± 1.31 | 38.71 ± 1.66 | 77.76 ± 0.48 | 75.22 ± 1.40 | 1,528 / 688 | — |

<details>
<summary>Race-by-sex intersections — Original features · SGD · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 81.06 ± 0.12 | 67.56 ± 1.13 | 89.38 ± 0.88 | 32.36 ± 1.55 | 81.68 ± 0.57 | 79.82 ± 0.97 | 12,367 / 5,799 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 74.36 ± 0.15 | 59.06 ± 1.69 | 82.42 ± 1.75 | 34.22 ± 1.64 | 71.93 ± 0.54 | 77.92 ± 1.31 | 11,109 / 7,512 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 79.93 ± 0.07 | 49.23 ± 0.57 | 83.16 ± 0.62 | 22.60 ± 0.53 | 74.28 ± 0.31 | 85.41 ± 0.38 | 716 / 733 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 75.47 ± 0.21 | 55.66 ± 1.69 | 81.42 ± 1.58 | 30.37 ± 1.82 | 72.48 ± 0.81 | 79.28 ± 0.99 | 818 / 634 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 79.32 ± 0.98 | 58.38 ± 1.33 | 84.34 ± 0.85 | 26.79 ± 2.37 | 79.32 ± 1.39 | 79.35 ± 0.81 | 134 / 93 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 69.30 ± 0.98 | 44.56 ± 3.56 | 66.81 ± 3.79 | 28.96 ± 3.56 | 61.90 ± 1.67 | 75.38 ± 1.35 | 93 / 113 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 96.67 ± 7.45 | 36.67 ± 7.45 | 100.00 ± 0.00 | 5.00 ± 11.18 | 93.33 ± 14.91 | 100.00 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 74.43 ± 0.90 | 67.87 ± 1.87 | 80.00 ± 1.27 | 38.89 ± 3.93 | 83.12 ± 1.29 | 56.12 ± 1.33 | 40 / 18 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 64.81 ± 3.28 | 60.51 ± 4.33 | 71.74 ± 6.52 | 44.85 ± 1.36 | 68.96 ± 1.44 | 58.74 ± 4.72 | 42 / 28 | pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 80.85 ± 0.27 | 72.04 ± 0.65 | 90.22 ± 0.55 | 37.13 ± 0.99 | 82.35 ± 0.34 | 77.01 ± 0.81 | 3,241 / 1,244 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 73.84 ± 0.12 | 65.83 ± 2.09 | 85.70 ± 1.87 | 40.99 ± 2.38 | 72.35 ± 0.73 | 76.82 ± 1.62 | 3,368 / 1,680 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 77.41 ± 0.83 | 72.96 ± 2.11 | 91.21 ± 1.27 | 44.29 ± 3.61 | 76.42 ± 1.27 | 80.21 ± 1.46 | 76 / 27 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 73.74 ± 3.64 | 66.46 ± 3.67 | 82.62 ± 5.75 | 40.53 ± 2.35 | 76.56 ± 1.64 | 68.74 ± 8.00 | 63 / 27 | pred−<30 |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 84.95 ± 0.09 | 76.05 ± 0.53 | 95.13 ± 0.35 | 36.26 ± 0.92 | 84.55 ± 0.29 | 86.26 ± 0.69 | 2,473 / 771 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 69.42 ± 0.28 | 66.17 ± 1.96 | 83.25 ± 1.67 | 46.51 ± 2.32 | 67.36 ± 0.66 | 73.54 ± 1.15 | 2,117 / 1,021 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 80.18 ± 0.28 | 69.04 ± 0.74 | 89.11 ± 0.76 | 34.98 ± 0.80 | 81.22 ± 0.25 | 77.88 ± 1.03 | 753 / 334 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 73.93 ± 0.28 | 67.22 ± 2.24 | 84.89 ± 2.08 | 41.83 ± 2.49 | 74.48 ± 0.67 | 72.93 ± 1.96 | 775 / 353 | — |

</details>


#### Employment — Original features · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 29,533 (18,347/11,186) | 81.04 ± 0.35 | 65.10 ± 3.85 | 87.13 ± 3.36 | 28.95 ± 4.65 | 83.24 ± 1.73 | 77.40 ± 3.43 | 17,959 / 9,015 | — |
| sex | Female | 30,995 (16,303/14,692) | 73.30 ± 0.60 | 55.97 ± 5.91 | 77.83 ± 6.16 | 31.72 ± 5.63 | 73.30 ± 1.97 | 73.92 ± 3.82 | 15,184 / 11,556 | — |
| race | [1] White alone | 37,937 (21,457/16,480) | 77.35 ± 0.46 | 59.27 ± 4.92 | 82.38 ± 4.73 | 29.19 ± 5.17 | 78.74 ± 2.04 | 75.88 ± 3.61 | 20,390 / 13,255 | — |
| race | [2] Black/African American alone | 2,975 (1,392/1,583) | 77.33 ± 0.44 | 48.39 ± 4.71 | 77.49 ± 5.47 | 22.80 ± 4.05 | 75.08 ± 2.08 | 79.81 ± 3.06 | 1,271 / 1,386 | — |
| race | [3] American Indian alone | 463 (223/240) | 73.17 ± 1.74 | 46.39 ± 5.53 | 70.31 ± 7.46 | 24.17 ± 3.82 | 73.10 ± 1.21 | 73.65 ± 3.95 | 187 / 221 | — |
| race | [4] Alaska Native alone | 8 (3/5) | 100.00 ± 0.00 | 37.50 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 140 (89/51) | 65.57 ± 4.08 | 56.57 ± 9.36 | 67.42 ± 10.57 | 37.65 ± 7.26 | 75.85 ± 0.77 | 53.18 ± 5.13 | 61 / 48 | — |
| race | [6] Asian alone | 9,893 (5,961/3,932) | 76.71 ± 0.43 | 64.36 ± 4.81 | 84.08 ± 4.31 | 34.46 ± 5.58 | 78.83 ± 1.87 | 73.48 ± 3.69 | 5,878 / 2,988 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 207 (127/80) | 73.91 ± 1.90 | 65.60 ± 3.70 | 82.20 ± 4.37 | 39.25 ± 3.14 | 76.89 ± 0.88 | 68.62 ± 4.51 | 126 / 64 | — |
| race | [8] Some Other Race alone | 6,600 (3,995/2,605) | 76.95 ± 0.37 | 66.40 ± 4.88 | 85.81 ± 4.29 | 36.63 ± 5.80 | 78.34 ± 1.88 | 74.90 ± 3.98 | 4,035 / 1,886 | — |
| race | [9] Two or More Races | 2,305 (1,403/902) | 75.90 ± 1.09 | 63.58 ± 4.96 | 82.44 ± 4.96 | 34.26 ± 4.98 | 79.01 ± 1.44 | 71.12 ± 4.32 | 1,332 / 718 | — |

<details>
<summary>Race-by-sex intersections — Original features · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 18,708 (11,548/7,160) | 80.81 ± 0.35 | 64.38 ± 4.01 | 86.61 ± 3.48 | 28.53 ± 4.87 | 83.13 ± 1.85 | 77.10 ± 3.41 | 11,243 / 5,770 | — |
| race_sex | [1] White alone × Female | 19,229 (9,909/9,320) | 73.99 ± 0.59 | 54.31 ± 5.84 | 77.45 ± 6.22 | 29.70 ± 5.44 | 73.67 ± 2.06 | 74.96 ± 3.77 | 9,108 / 7,485 | — |
| race_sex | [2] Black/African American alone × Male | 1,469 (646/823) | 80.10 ± 0.23 | 45.47 ± 4.18 | 79.07 ± 4.57 | 19.10 ± 3.88 | 76.67 ± 2.72 | 83.27 ± 2.35 | 598 / 746 | — |
| race_sex | [2] Black/African American alone × Female | 1,506 (746/760) | 74.63 ± 1.03 | 51.24 ± 5.35 | 76.11 ± 6.37 | 26.82 ± 4.38 | 73.72 ± 1.61 | 76.07 ± 3.78 | 666 / 640 | — |
| race_sex | [3] American Indian alone × Male | 235 (129/106) | 77.53 ± 2.22 | 53.87 ± 5.75 | 78.60 ± 6.90 | 23.77 ± 4.78 | 80.24 ± 2.10 | 75.02 ± 5.06 | 110 / 93 | — |
| race_sex | [3] American Indian alone × Female | 228 (94/134) | 68.68 ± 1.41 | 38.68 ± 5.59 | 58.94 ± 8.46 | 24.48 ± 3.59 | 62.82 ± 0.38 | 72.62 ± 3.15 | 72 / 127 | — |
| race_sex | [4] Alaska Native alone × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 6 (2/4) | 100.00 ± 0.00 | 33.33 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 61 (43/18) | 71.80 ± 4.24 | 61.97 ± 7.28 | 73.95 ± 8.12 | 33.33 ± 5.56 | 84.19 ± 0.98 | 52.58 ± 5.71 | 33 / 19 | Y−<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 79 (46/33) | 60.76 ± 4.56 | 52.41 ± 11.38 | 61.30 ± 13.61 | 40.00 ± 8.41 | 68.07 ± 0.98 | 53.65 ± 5.47 | 28 / 29 | pred+<30; pred−<30 |
| race_sex | [6] Asian alone × Male | 4,558 (2,997/1,561) | 80.34 ± 0.48 | 68.78 ± 3.73 | 87.35 ± 3.18 | 33.12 ± 4.81 | 83.57 ± 1.52 | 73.70 ± 3.47 | 2,929 / 1,252 | — |
| race_sex | [6] Asian alone × Female | 5,335 (2,964/2,371) | 73.60 ± 0.46 | 60.58 ± 5.80 | 80.76 ± 5.53 | 35.34 ± 6.15 | 74.23 ± 2.04 | 73.34 ± 3.87 | 2,894 / 1,736 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 108 (66/42) | 77.78 ± 0.65 | 69.26 ± 2.88 | 88.48 ± 2.30 | 39.05 ± 3.98 | 78.12 ± 1.32 | 77.29 ± 2.57 | 72 / 29 | pred−<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 99 (61/38) | 69.70 ± 3.64 | 61.62 ± 4.95 | 75.41 ± 6.86 | 39.47 ± 2.63 | 75.36 ± 1.25 | 61.11 ± 6.00 | 54 / 33 | — |
| race_sex | [8] Some Other Race alone × Male | 3,286 (2,221/1,065) | 84.88 ± 0.28 | 73.57 ± 2.76 | 93.24 ± 2.18 | 32.56 ± 3.97 | 85.69 ± 1.22 | 83.01 ± 3.71 | 2,306 / 770 | — |
| race_sex | [8] Some Other Race alone × Female | 3,314 (1,774/1,540) | 69.09 ± 0.51 | 59.28 ± 7.05 | 76.51 ± 6.99 | 39.44 ± 7.12 | 69.27 ± 1.97 | 69.64 ± 3.84 | 1,696 / 1,116 | — |
| race_sex | [9] Two or More Races × Male | 1,106 (696/410) | 79.20 ± 1.11 | 65.06 ± 4.50 | 85.17 ± 4.44 | 30.93 ± 4.62 | 82.46 ± 1.44 | 73.76 ± 4.57 | 667 / 333 | — |
| race_sex | [9] Two or More Races × Female | 1,199 (707/492) | 72.86 ± 1.14 | 62.22 ± 5.47 | 79.75 ± 5.57 | 37.03 ± 5.36 | 75.67 ± 1.42 | 68.87 ± 4.17 | 664 / 385 | — |

</details>


</details>

### Income — all evaluated test settings

<details>
<summary>Income — expand 28 test settings, all original groups and intersections</summary>

#### Income — Sex LFR w0 · DP ε≈1 · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 77.68 ± 0.02 | 50.65 ± 0.19 | 80.04 ± 0.20 | 24.43 ± 0.19 | 74.51 ± 0.10 | 80.93 ± 0.12 | 10,411 / 10,129 | — |
| sex | Female | 18,506 (6,349/12,157) | 79.49 ± 0.01 | 32.59 ± 0.13 | 67.60 ± 0.21 | 14.31 ± 0.09 | 71.16 ± 0.07 | 83.51 ± 0.08 | 6,008 / 12,440 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 78.86 ± 0.02 | 46.35 ± 0.19 | 78.53 ± 0.21 | 20.89 ± 0.17 | 74.84 ± 0.10 | 82.32 ± 0.12 | 11,210 / 12,958 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.92 ± 0.14 | 35.47 ± 0.13 | 65.72 ± 0.36 | 18.28 ± 0.05 | 67.14 ± 0.14 | 80.75 ± 0.17 | 592 / 1,080 | — |
| race | [3] American Indian alone | 260 (67/193) | 82.31 ± 0.00 | 28.08 ± 0.00 | 70.15 ± 0.00 | 13.47 ± 0.00 | 64.38 ± 0.00 | 89.30 ± 0.00 | 73 / 187 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 60.00 ± 0.00 | 20.00 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 50.00 ± 0.00 | 1 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 81.44 ± 0.00 | 24.74 ± 0.00 | 63.64 ± 0.00 | 13.33 ± 0.00 | 58.33 ± 0.00 | 89.04 ± 0.00 | 24 / 73 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 74.76 ± 0.02 | 53.68 ± 0.20 | 80.01 ± 0.19 | 29.97 ± 0.20 | 70.63 ± 0.09 | 79.55 ± 0.11 | 3,533 / 3,038 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 76.45 ± 0.32 | 32.06 ± 0.32 | 62.00 ± 0.00 | 15.60 ± 0.49 | 68.59 ± 0.67 | 80.17 ± 0.09 | 45 / 95 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.54 ± 0.06 | 9.83 ± 0.10 | 30.96 ± 0.15 | 4.53 ± 0.09 | 63.14 ± 0.40 | 84.66 ± 0.02 | 434 / 4,016 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 80.15 ± 0.05 | 31.36 ± 0.12 | 66.05 ± 0.23 | 11.97 ± 0.05 | 75.52 ± 0.03 | 82.26 ± 0.09 | 507 / 1,112 | — |

<details>
<summary>Race-by-sex intersections — Sex LFR w0 · DP ε≈1 · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.25 ± 0.02 | 55.53 ± 0.24 | 83.14 ± 0.24 | 26.83 ± 0.24 | 76.31 ± 0.11 | 80.68 ± 0.17 | 7,201 / 5,745 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 79.55 ± 0.02 | 35.74 ± 0.13 | 71.05 ± 0.17 | 15.60 ± 0.10 | 72.21 ± 0.08 | 83.64 ± 0.07 | 4,009 / 7,213 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 76.00 ± 0.19 | 41.46 ± 0.20 | 73.18 ± 0.49 | 22.30 ± 0.11 | 66.47 ± 0.17 | 82.75 ± 0.26 | 333 / 473 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 75.85 ± 0.10 | 29.88 ± 0.10 | 58.22 ± 0.30 | 14.69 ± 0.00 | 68.00 ± 0.11 | 79.20 ± 0.12 | 259 / 607 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 81.21 ± 0.00 | 31.54 ± 0.00 | 72.09 ± 0.00 | 15.09 ± 0.00 | 65.96 ± 0.00 | 88.24 ± 0.00 | 47 / 102 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 83.78 ± 0.00 | 23.42 ± 0.00 | 66.67 ± 0.00 | 11.49 ± 0.00 | 61.54 ± 0.00 | 90.59 ± 0.00 | 26 / 85 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 50.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 50.00 ± 0.00 | 0 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 75.56 ± 0.00 | 40.00 ± 0.00 | 81.82 ± 0.00 | 26.47 ± 0.00 | 50.00 ± 0.00 | 92.59 ± 0.00 | 18 / 27 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 86.54 ± 0.00 | 11.54 ± 0.00 | 45.45 ± 0.00 | 2.44 ± 0.00 | 83.33 ± 0.00 | 86.96 ± 0.00 | 6 / 46 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 74.95 ± 0.05 | 65.10 ± 0.12 | 87.11 ± 0.07 | 39.30 ± 0.18 | 72.21 ± 0.08 | 80.08 ± 0.05 | 2,133 / 1,139 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 74.57 ± 0.02 | 42.39 ± 0.27 | 70.74 ± 0.35 | 22.78 ± 0.22 | 68.23 ± 0.10 | 79.24 ± 0.15 | 1,400 / 1,899 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 69.07 ± 0.60 | 41.60 ± 0.60 | 63.33 ± 0.00 | 27.11 ± 0.99 | 60.91 ± 0.86 | 74.88 ± 0.26 | 31 / 43 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 84.85 ± 0.00 | 21.21 ± 0.00 | 60.00 ± 0.00 | 4.35 ± 0.00 | 85.71 ± 0.00 | 84.62 ± 0.00 | 14 / 52 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 77.97 ± 0.10 | 13.67 ± 0.14 | 33.32 ± 0.09 | 7.10 ± 0.16 | 61.08 ± 0.48 | 80.64 ± 0.02 | 332 / 2,110 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 88.12 ± 0.04 | 5.14 ± 0.06 | 25.79 ± 0.30 | 1.80 ± 0.03 | 69.83 ± 0.27 | 89.11 ± 0.04 | 102 / 1,906 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 80.47 ± 0.06 | 39.40 ± 0.17 | 75.09 ± 0.26 | 16.00 ± 0.11 | 75.47 ± 0.08 | 83.72 ± 0.13 | 315 / 485 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 79.83 ± 0.07 | 23.49 ± 0.07 | 55.15 ± 0.21 | 8.45 ± 0.00 | 75.60 ± 0.07 | 81.13 ± 0.07 | 192 / 627 | — |

</details>


#### Income — Sex LFR w0 · Poisson, clipped/no noise · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 77.67 ± 0.04 | 50.67 ± 0.24 | 80.05 ± 0.22 | 24.46 ± 0.26 | 74.49 ± 0.15 | 80.94 ± 0.12 | 10,380 / 10,121 | — |
| sex | Female | 18,506 (6,349/12,157) | 79.47 ± 0.05 | 32.59 ± 0.22 | 67.58 ± 0.39 | 14.31 ± 0.14 | 71.15 ± 0.08 | 83.50 ± 0.14 | 5,961 / 12,435 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 78.85 ± 0.02 | 46.37 ± 0.24 | 78.54 ± 0.28 | 20.91 ± 0.21 | 74.83 ± 0.13 | 82.32 ± 0.15 | 11,160 / 12,956 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.90 ± 0.12 | 35.45 ± 0.17 | 65.66 ± 0.39 | 18.28 ± 0.05 | 67.11 ± 0.10 | 80.72 ± 0.17 | 590 / 1,081 | — |
| race | [3] American Indian alone | 260 (67/193) | 82.38 ± 0.17 | 28.00 ± 0.17 | 70.15 ± 0.00 | 13.37 ± 0.23 | 64.56 ± 0.40 | 89.32 ± 0.03 | 72 / 187 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 60.00 ± 0.00 | 20.00 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 50.00 ± 0.00 | 1 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 81.44 ± 0.00 | 24.74 ± 0.00 | 63.64 ± 0.00 | 13.33 ± 0.00 | 58.33 ± 0.00 | 89.04 ± 0.00 | 24 / 73 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 74.75 ± 0.03 | 53.71 ± 0.25 | 80.03 ± 0.28 | 30.00 ± 0.22 | 70.61 ± 0.08 | 79.55 ± 0.18 | 3,519 / 3,037 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 76.45 ± 0.32 | 31.77 ± 0.78 | 61.60 ± 0.89 | 15.38 ± 0.78 | 68.77 ± 0.86 | 80.04 ± 0.27 | 43 / 95 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.52 ± 0.09 | 9.84 ± 0.18 | 30.94 ± 0.29 | 4.55 ± 0.16 | 63.04 ± 0.65 | 84.65 ± 0.04 | 427 / 4,013 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 80.16 ± 0.04 | 31.37 ± 0.18 | 66.08 ± 0.31 | 11.97 ± 0.11 | 75.53 ± 0.08 | 82.28 ± 0.12 | 505 / 1,110 | — |

<details>
<summary>Race-by-sex intersections — Sex LFR w0 · Poisson, clipped/no noise · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.24 ± 0.02 | 55.55 ± 0.27 | 83.16 ± 0.25 | 26.87 ± 0.28 | 76.28 ± 0.14 | 80.69 ± 0.17 | 7,180 / 5,747 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 79.55 ± 0.04 | 35.74 ± 0.22 | 71.04 ± 0.34 | 15.60 ± 0.16 | 72.20 ± 0.11 | 83.63 ± 0.14 | 3,980 / 7,209 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 76.02 ± 0.20 | 41.48 ± 0.29 | 73.25 ± 0.64 | 22.30 ± 0.11 | 66.49 ± 0.15 | 82.79 ± 0.33 | 332 / 472 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 75.78 ± 0.05 | 29.82 ± 0.05 | 58.02 ± 0.15 | 14.69 ± 0.00 | 67.93 ± 0.06 | 79.12 ± 0.06 | 258 / 609 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 81.21 ± 0.00 | 31.54 ± 0.00 | 72.09 ± 0.00 | 15.09 ± 0.00 | 65.96 ± 0.00 | 88.24 ± 0.00 | 47 / 102 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 83.96 ± 0.40 | 23.24 ± 0.40 | 66.67 ± 0.00 | 11.26 ± 0.51 | 62.03 ± 1.10 | 90.61 ± 0.05 | 25 / 85 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 50.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 50.00 ± 0.00 | 0 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 75.56 ± 0.00 | 40.00 ± 0.00 | 81.82 ± 0.00 | 26.47 ± 0.00 | 50.00 ± 0.00 | 92.59 ± 0.00 | 18 / 27 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 86.54 ± 0.00 | 11.54 ± 0.00 | 45.45 ± 0.00 | 2.44 ± 0.00 | 83.33 ± 0.00 | 86.96 ± 0.00 | 6 / 46 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 74.97 ± 0.06 | 65.12 ± 0.12 | 87.15 ± 0.06 | 39.31 ± 0.19 | 72.21 ± 0.09 | 80.12 ± 0.05 | 2,132 / 1,139 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 74.53 ± 0.10 | 42.42 ± 0.38 | 70.73 ± 0.57 | 22.83 ± 0.25 | 68.18 ± 0.08 | 79.22 ± 0.27 | 1,387 / 1,898 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 69.33 ± 0.94 | 41.33 ± 0.94 | 63.33 ± 0.00 | 26.67 ± 1.57 | 61.32 ± 1.40 | 74.99 ± 0.40 | 30 / 43 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 84.55 ± 0.68 | 20.91 ± 0.68 | 59.00 ± 2.24 | 4.35 ± 0.00 | 85.49 ± 0.49 | 84.30 ± 0.71 | 13 / 52 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 77.93 ± 0.17 | 13.68 ± 0.26 | 33.26 ± 0.21 | 7.14 ± 0.29 | 60.93 ± 0.84 | 80.62 ± 0.03 | 326 / 2,107 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 88.13 ± 0.06 | 5.15 ± 0.08 | 25.86 ± 0.48 | 1.80 ± 0.03 | 69.88 ± 0.43 | 89.12 ± 0.06 | 101 / 1,906 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 80.50 ± 0.07 | 39.43 ± 0.23 | 75.16 ± 0.22 | 16.00 ± 0.24 | 75.49 ± 0.22 | 83.76 ± 0.09 | 314 / 484 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 79.83 ± 0.14 | 23.49 ± 0.14 | 55.15 ± 0.43 | 8.45 ± 0.00 | 75.60 ± 0.14 | 81.13 ± 0.15 | 191 / 626 | — |

</details>


#### Income — Sex LFR w0 · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 77.55 ± 0.01 | 48.86 ± 0.20 | 78.01 ± 0.20 | 22.86 ± 0.19 | 75.27 ± 0.11 | 79.73 ± 0.11 | 10,037 / 10,503 | — |
| sex | Female | 18,506 (6,349/12,157) | 79.64 ± 0.05 | 31.64 ± 0.33 | 66.44 ± 0.55 | 13.47 ± 0.22 | 72.03 ± 0.17 | 83.16 ± 0.19 | 5,776 / 12,567 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 78.84 ± 0.02 | 45.25 ± 0.29 | 77.26 ± 0.32 | 19.91 ± 0.27 | 75.43 ± 0.17 | 81.66 ± 0.16 | 10,894 / 13,200 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 76.13 ± 0.11 | 32.88 ± 0.21 | 62.43 ± 0.38 | 16.09 ± 0.15 | 68.79 ± 0.16 | 79.72 ± 0.15 | 546 / 1,123 | — |
| race | [3] American Indian alone | 260 (67/193) | 83.85 ± 0.27 | 25.77 ± 0.61 | 68.66 ± 1.49 | 10.88 ± 0.37 | 68.66 ± 0.51 | 89.12 ± 0.43 | 65 / 191 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 60.00 ± 0.00 | 20.00 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 50.00 ± 0.00 | 1 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 78.35 ± 0.00 | 21.65 ± 0.00 | 50.00 ± 0.00 | 13.33 ± 0.00 | 52.38 ± 0.00 | 85.53 ± 0.00 | 21 / 76 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 74.75 ± 0.09 | 52.36 ± 0.30 | 78.61 ± 0.40 | 28.72 ± 0.22 | 71.14 ± 0.07 | 78.73 ± 0.27 | 3,435 / 3,115 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 78.16 ± 0.32 | 28.94 ± 0.32 | 60.00 ± 0.00 | 11.87 ± 0.49 | 73.54 ± 0.82 | 80.04 ± 0.09 | 40 / 100 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.56 ± 0.04 | 7.63 ± 0.09 | 25.53 ± 0.26 | 3.15 ± 0.06 | 67.04 ± 0.33 | 83.84 ± 0.04 | 336 / 4,115 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 80.06 ± 0.19 | 29.33 ± 0.25 | 63.09 ± 0.59 | 10.45 ± 0.11 | 77.14 ± 0.19 | 81.27 ± 0.24 | 471 / 1,142 | — |

<details>
<summary>Race-by-sex intersections — Sex LFR w0 · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.06 ± 0.03 | 54.10 ± 0.23 | 81.55 ± 0.22 | 25.56 ± 0.25 | 76.83 ± 0.13 | 79.52 ± 0.14 | 7,008 / 5,938 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 79.74 ± 0.02 | 35.01 ± 0.36 | 70.30 ± 0.49 | 14.88 ± 0.28 | 72.94 ± 0.24 | 83.40 ± 0.18 | 3,886 / 7,262 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 76.22 ± 0.22 | 38.57 ± 0.22 | 69.64 ± 0.37 | 19.80 ± 0.28 | 67.99 ± 0.33 | 81.39 ± 0.19 | 310 / 495 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 76.04 ± 0.22 | 27.58 ± 0.24 | 55.18 ± 0.63 | 12.78 ± 0.08 | 69.84 ± 0.25 | 78.40 ± 0.24 | 236 / 627 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 83.89 ± 0.00 | 28.86 ± 0.00 | 72.09 ± 0.00 | 11.32 ± 0.00 | 72.09 ± 0.00 | 88.68 ± 0.00 | 43 / 106 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 83.78 ± 0.64 | 21.62 ± 1.42 | 62.50 ± 4.17 | 10.34 ± 0.81 | 62.51 ± 1.33 | 89.67 ± 0.97 | 22 / 85 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 50.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 50.00 ± 0.00 | 0 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 68.89 ± 0.00 | 33.33 ± 0.00 | 54.55 ± 0.00 | 26.47 ± 0.00 | 40.00 ± 0.00 | 83.33 ± 0.00 | 15 / 30 | Y+<30; pred+<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 86.54 ± 0.00 | 11.54 ± 0.00 | 45.45 ± 0.00 | 2.44 ± 0.00 | 83.33 ± 0.00 | 86.96 ± 0.00 | 6 / 46 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 74.95 ± 0.08 | 63.72 ± 0.14 | 85.84 ± 0.19 | 37.80 ± 0.10 | 72.69 ± 0.04 | 78.94 ± 0.20 | 2,087 / 1,186 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 74.55 ± 0.13 | 41.13 ± 0.48 | 69.18 ± 0.72 | 21.73 ± 0.32 | 68.77 ± 0.12 | 78.60 ± 0.33 | 1,348 / 1,929 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 73.60 ± 0.60 | 37.07 ± 0.60 | 63.33 ± 0.00 | 19.56 ± 0.99 | 68.36 ± 1.12 | 76.69 ± 0.22 | 27 / 47 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 83.33 ± 0.00 | 19.70 ± 0.00 | 55.00 ± 0.00 | 4.35 ± 0.00 | 84.62 ± 0.00 | 83.02 ± 0.00 | 13 / 53 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 77.86 ± 0.14 | 10.30 ± 0.16 | 26.38 ± 0.38 | 4.92 ± 0.15 | 64.19 ± 0.73 | 79.43 ± 0.08 | 248 / 2,193 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 88.28 ± 0.08 | 4.38 ± 0.04 | 23.64 ± 0.16 | 1.26 ± 0.06 | 75.23 ± 1.06 | 88.88 ± 0.03 | 87 / 1,922 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 79.88 ± 0.14 | 36.86 ± 0.20 | 71.13 ± 0.41 | 14.39 ± 0.09 | 76.42 ± 0.11 | 81.89 ± 0.20 | 294 / 505 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 80.24 ± 0.24 | 21.95 ± 0.30 | 53.41 ± 0.80 | 7.01 ± 0.13 | 78.33 ± 0.33 | 80.78 ± 0.26 | 177 / 637 | — |

</details>


#### Income — Sex LFR w10 · DP ε≈1 · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 76.54 ± 0.02 | 42.15 ± 0.12 | 69.82 ± 0.14 | 17.47 ± 0.10 | 78.10 ± 0.07 | 75.41 ± 0.07 | 8,670 / 11,900 | — |
| sex | Female | 18,506 (6,349/12,157) | 78.02 ± 0.05 | 41.51 ± 0.15 | 78.46 ± 0.16 | 22.21 ± 0.15 | 64.85 ± 0.11 | 87.37 ± 0.06 | 7,652 / 10,778 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 77.26 ± 0.01 | 45.50 ± 0.14 | 75.77 ± 0.16 | 21.55 ± 0.13 | 73.56 ± 0.08 | 80.36 ± 0.08 | 11,006 / 13,178 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.79 ± 0.08 | 36.72 ± 0.14 | 67.27 ± 0.12 | 19.36 ± 0.17 | 66.38 ± 0.16 | 81.26 ± 0.03 | 614 / 1,058 | — |
| race | [3] American Indian alone | 260 (67/193) | 76.77 ± 0.21 | 27.15 ± 0.21 | 57.61 ± 0.82 | 16.58 ± 0.00 | 54.67 ± 0.35 | 85.01 ± 0.25 | 70 / 189 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 100.00 ± 0.00 | 60.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 79.38 ± 0.00 | 28.87 ± 0.00 | 68.18 ± 0.00 | 17.33 ± 0.00 | 53.57 ± 0.00 | 89.86 ± 0.00 | 28 / 69 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 73.95 ± 0.06 | 54.95 ± 0.18 | 80.49 ± 0.13 | 31.94 ± 0.23 | 69.41 ± 0.12 | 79.48 ± 0.06 | 3,615 / 2,954 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 78.72 ± 0.00 | 26.95 ± 0.00 | 58.00 ± 0.00 | 9.89 ± 0.00 | 76.32 ± 0.00 | 79.61 ± 0.00 | 38 / 103 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 81.37 ± 0.02 | 9.81 ± 0.05 | 28.01 ± 0.10 | 5.25 ± 0.04 | 57.20 ± 0.12 | 84.00 ± 0.01 | 436 / 4,019 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 80.16 ± 0.04 | 31.62 ± 0.13 | 66.43 ± 0.23 | 12.16 ± 0.09 | 75.33 ± 0.08 | 82.39 ± 0.09 | 512 / 1,106 | — |

<details>
<summary>Race-by-sex intersections — Sex LFR w10 · DP ε≈1 · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 76.67 ± 0.02 | 46.43 ± 0.12 | 72.67 ± 0.14 | 19.17 ± 0.11 | 79.76 ± 0.06 | 73.99 ± 0.07 | 6,028 / 6,951 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 77.95 ± 0.03 | 44.42 ± 0.16 | 80.80 ± 0.18 | 23.68 ± 0.15 | 66.06 ± 0.09 | 87.45 ± 0.08 | 4,978 / 6,227 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 75.19 ± 0.12 | 32.35 ± 0.25 | 60.00 ± 0.23 | 15.64 ± 0.28 | 69.85 ± 0.32 | 77.74 ± 0.07 | 260 / 545 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 76.36 ± 0.05 | 40.81 ± 0.05 | 74.59 ± 0.00 | 22.69 ± 0.08 | 63.81 ± 0.08 | 85.01 ± 0.01 | 354 / 513 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 75.57 ± 0.37 | 21.88 ± 0.37 | 45.58 ± 1.27 | 12.26 ± 0.00 | 60.11 ± 0.67 | 79.90 ± 0.38 | 32 / 116 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 78.38 ± 0.00 | 34.23 ± 0.00 | 79.17 ± 0.00 | 21.84 ± 0.00 | 50.00 ± 0.00 | 93.15 ± 0.00 | 38 / 73 | Y+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 73.33 ± 0.00 | 37.78 ± 0.00 | 72.73 ± 0.00 | 26.47 ± 0.00 | 47.06 ± 0.00 | 89.29 ± 0.00 | 17 / 28 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 84.62 ± 0.00 | 21.15 ± 0.00 | 63.64 ± 0.00 | 9.76 ± 0.00 | 63.64 ± 0.00 | 90.24 ± 0.00 | 11 / 41 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 75.64 ± 0.03 | 55.69 ± 0.15 | 79.03 ± 0.15 | 28.33 ± 0.16 | 76.58 ± 0.07 | 74.46 ± 0.10 | 1,822 / 1,447 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 72.27 ± 0.12 | 54.22 ± 0.22 | 82.39 ± 0.13 | 34.73 ± 0.29 | 62.13 ± 0.16 | 84.27 ± 0.04 | 1,793 / 1,507 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 73.33 ± 0.00 | 24.00 ± 0.00 | 46.67 ± 0.00 | 8.89 ± 0.00 | 77.78 ± 0.00 | 71.93 ± 0.00 | 18 / 57 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 84.85 ± 0.00 | 30.30 ± 0.00 | 75.00 ± 0.00 | 10.87 ± 0.00 | 75.00 ± 0.00 | 89.13 ± 0.00 | 20 / 46 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 76.96 ± 0.02 | 9.61 ± 0.06 | 23.19 ± 0.15 | 5.07 ± 0.04 | 60.49 ± 0.11 | 78.70 ± 0.03 | 234 / 2,212 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 86.75 ± 0.04 | 10.06 ± 0.04 | 38.57 ± 0.00 | 5.45 ± 0.05 | 53.36 ± 0.23 | 90.49 ± 0.00 | 202 / 1,807 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 78.85 ± 0.06 | 32.15 ± 0.06 | 63.90 ± 0.14 | 11.34 ± 0.00 | 78.70 ± 0.04 | 78.93 ± 0.06 | 258 / 544 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 81.44 ± 0.05 | 31.10 ± 0.21 | 69.47 ± 0.34 | 12.88 ± 0.16 | 71.92 ± 0.17 | 85.73 ± 0.12 | 254 / 562 | — |

</details>


#### Income — Sex LFR w10 · Poisson, clipped/no noise · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 76.53 ± 0.03 | 42.09 ± 0.24 | 69.75 ± 0.28 | 17.43 ± 0.20 | 78.12 ± 0.12 | 75.37 ± 0.13 | 8,628 / 11,880 | — |
| sex | Female | 18,506 (6,349/12,157) | 78.03 ± 0.09 | 41.45 ± 0.28 | 78.38 ± 0.28 | 22.16 ± 0.28 | 64.89 ± 0.20 | 87.34 ± 0.11 | 7,603 / 10,767 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 77.26 ± 0.02 | 45.43 ± 0.26 | 75.69 ± 0.28 | 21.49 ± 0.25 | 73.60 ± 0.16 | 80.32 ± 0.13 | 10,950 / 13,160 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.79 ± 0.05 | 36.67 ± 0.31 | 67.20 ± 0.47 | 19.33 ± 0.21 | 66.40 ± 0.10 | 81.24 ± 0.18 | 609 / 1,055 | — |
| race | [3] American Indian alone | 260 (67/193) | 76.62 ± 0.17 | 27.15 ± 0.34 | 57.31 ± 0.82 | 16.68 ± 0.23 | 54.39 ± 0.31 | 84.90 ± 0.23 | 70 / 188 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 100.00 ± 0.00 | 60.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 79.18 ± 0.46 | 28.66 ± 0.46 | 67.27 ± 2.03 | 17.33 ± 0.00 | 53.23 ± 0.77 | 89.60 ± 0.57 | 27 / 69 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 73.95 ± 0.10 | 54.89 ± 0.33 | 80.43 ± 0.24 | 31.88 ± 0.41 | 69.44 ± 0.21 | 79.44 ± 0.10 | 3,596 / 2,948 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 78.72 ± 0.00 | 26.95 ± 0.00 | 58.00 ± 0.00 | 9.89 ± 0.00 | 76.32 ± 0.00 | 79.61 ± 0.00 | 38 / 103 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 81.36 ± 0.03 | 9.80 ± 0.11 | 27.94 ± 0.24 | 5.25 ± 0.08 | 57.14 ± 0.19 | 83.99 ± 0.04 | 432 / 4,016 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 80.15 ± 0.07 | 31.56 ± 0.25 | 66.32 ± 0.44 | 12.12 ± 0.14 | 75.36 ± 0.10 | 82.36 ± 0.17 | 506 / 1,106 | — |

<details>
<summary>Race-by-sex intersections — Sex LFR w10 · Poisson, clipped/no noise · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 76.66 ± 0.04 | 46.37 ± 0.24 | 72.60 ± 0.27 | 19.11 ± 0.21 | 79.79 ± 0.12 | 73.96 ± 0.14 | 6,001 / 6,939 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 77.96 ± 0.08 | 44.35 ± 0.29 | 80.70 ± 0.30 | 23.61 ± 0.29 | 66.10 ± 0.20 | 87.41 ± 0.13 | 4,949 / 6,221 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 75.11 ± 0.07 | 32.22 ± 0.38 | 59.74 ± 0.49 | 15.60 ± 0.33 | 69.81 ± 0.28 | 77.63 ± 0.15 | 257 / 545 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 76.43 ± 0.10 | 40.83 ± 0.25 | 74.72 ± 0.50 | 22.65 ± 0.13 | 63.88 ± 0.06 | 85.09 ± 0.23 | 352 / 510 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 75.30 ± 0.30 | 21.88 ± 0.60 | 45.12 ± 1.27 | 12.45 ± 0.42 | 59.51 ± 0.66 | 79.73 ± 0.33 | 32 / 115 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 78.38 ± 0.00 | 34.23 ± 0.00 | 79.17 ± 0.00 | 21.84 ± 0.00 | 50.00 ± 0.00 | 93.15 ± 0.00 | 38 / 73 | Y+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 72.89 ± 0.99 | 37.33 ± 0.99 | 70.91 ± 4.07 | 26.47 ± 0.00 | 46.40 ± 1.48 | 88.67 ± 1.38 | 16 / 28 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 84.62 ± 0.00 | 21.15 ± 0.00 | 63.64 ± 0.00 | 9.76 ± 0.00 | 63.64 ± 0.00 | 90.24 ± 0.00 | 11 / 41 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 75.61 ± 0.03 | 55.62 ± 0.30 | 78.94 ± 0.30 | 28.30 ± 0.30 | 76.58 ± 0.12 | 74.39 ± 0.19 | 1,813 / 1,443 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 72.32 ± 0.22 | 54.15 ± 0.36 | 82.37 ± 0.17 | 34.64 ± 0.49 | 62.19 ± 0.28 | 84.28 ± 0.03 | 1,783 / 1,505 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 73.33 ± 0.00 | 24.00 ± 0.00 | 46.67 ± 0.00 | 8.89 ± 0.00 | 77.78 ± 0.00 | 71.93 ± 0.00 | 18 / 57 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 84.85 ± 0.00 | 30.30 ± 0.00 | 75.00 ± 0.00 | 10.87 ± 0.00 | 75.00 ± 0.00 | 89.13 ± 0.00 | 20 / 46 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 76.96 ± 0.02 | 9.61 ± 0.13 | 23.19 ± 0.25 | 5.07 ± 0.09 | 60.49 ± 0.21 | 78.71 ± 0.04 | 233 / 2,209 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 86.72 ± 0.04 | 10.03 ± 0.10 | 38.36 ± 0.32 | 5.45 ± 0.07 | 53.22 ± 0.19 | 90.46 ± 0.04 | 199 / 1,807 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 78.85 ± 0.10 | 32.15 ± 0.10 | 63.90 ± 0.26 | 11.34 ± 0.00 | 78.70 ± 0.07 | 78.93 ± 0.12 | 257 / 544 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 81.41 ± 0.07 | 30.98 ± 0.40 | 69.24 ± 0.68 | 12.81 ± 0.27 | 71.97 ± 0.24 | 85.65 ± 0.23 | 249 / 562 | — |

</details>


#### Income — Sex LFR w10 · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 76.72 ± 0.06 | 42.32 ± 0.39 | 70.19 ± 0.47 | 17.46 ± 0.32 | 78.20 ± 0.20 | 75.63 ± 0.22 | 8,626 / 11,797 | — |
| sex | Female | 18,506 (6,349/12,157) | 77.92 ± 0.15 | 41.88 ± 0.41 | 78.86 ± 0.38 | 22.57 ± 0.43 | 64.60 ± 0.32 | 87.52 ± 0.14 | 7,654 / 10,643 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 77.30 ± 0.02 | 45.84 ± 0.41 | 76.20 ± 0.45 | 21.82 ± 0.38 | 73.43 ± 0.23 | 80.59 ± 0.22 | 11,001 / 13,005 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.82 ± 0.11 | 36.77 ± 0.46 | 67.37 ± 0.70 | 19.38 ± 0.34 | 66.39 ± 0.20 | 81.30 ± 0.27 | 606 / 1,051 | — |
| race | [3] American Indian alone | 260 (67/193) | 76.85 ± 0.50 | 27.23 ± 0.74 | 57.91 ± 0.67 | 16.58 ± 0.82 | 54.82 ± 1.04 | 85.10 ± 0.14 | 68 / 187 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 100.00 ± 0.00 | 60.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 79.38 ± 0.00 | 28.87 ± 0.00 | 68.18 ± 0.00 | 17.33 ± 0.00 | 53.57 ± 0.00 | 89.86 ± 0.00 | 28 / 69 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 73.83 ± 0.13 | 55.42 ± 0.50 | 80.87 ± 0.39 | 32.51 ± 0.59 | 69.14 ± 0.28 | 79.66 ± 0.20 | 3,614 / 2,898 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 78.58 ± 0.32 | 27.09 ± 0.32 | 58.00 ± 0.00 | 10.11 ± 0.49 | 75.92 ± 0.88 | 79.57 ± 0.09 | 38 / 102 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 81.66 ± 0.04 | 9.54 ± 0.19 | 28.03 ± 0.38 | 4.90 ± 0.14 | 58.91 ± 0.38 | 84.06 ± 0.05 | 416 / 4,027 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 80.31 ± 0.17 | 31.67 ± 0.41 | 66.70 ± 0.37 | 12.08 ± 0.44 | 75.53 ± 0.57 | 82.53 ± 0.10 | 506 / 1,099 | — |

<details>
<summary>Race-by-sex intersections — Sex LFR w10 · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 76.86 ± 0.11 | 46.68 ± 0.38 | 73.10 ± 0.47 | 19.23 ± 0.28 | 79.80 ± 0.14 | 74.29 ± 0.27 | 6,013 / 6,876 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 77.82 ± 0.15 | 44.87 ± 0.45 | 81.23 ± 0.42 | 24.13 ± 0.47 | 65.76 ± 0.33 | 87.63 ± 0.17 | 4,988 / 6,129 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 74.91 ± 0.06 | 32.17 ± 0.51 | 59.41 ± 0.63 | 15.72 ± 0.43 | 69.54 ± 0.37 | 77.47 ± 0.18 | 254 / 545 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 76.66 ± 0.19 | 41.06 ± 0.44 | 75.38 ± 0.79 | 22.65 ± 0.31 | 64.09 ± 0.22 | 85.42 ± 0.37 | 352 / 506 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 75.70 ± 0.88 | 22.01 ± 1.29 | 46.05 ± 1.04 | 12.26 ± 1.49 | 60.48 ± 2.56 | 80.03 ± 0.22 | 30 / 114 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 78.38 ± 0.00 | 34.23 ± 0.00 | 79.17 ± 0.00 | 21.84 ± 0.00 | 50.00 ± 0.00 | 93.15 ± 0.00 | 38 / 73 | Y+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 73.33 ± 0.00 | 37.78 ± 0.00 | 72.73 ± 0.00 | 26.47 ± 0.00 | 47.06 ± 0.00 | 89.29 ± 0.00 | 17 / 28 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 84.62 ± 0.00 | 21.15 ± 0.00 | 63.64 ± 0.00 | 9.76 ± 0.00 | 63.64 ± 0.00 | 90.24 ± 0.00 | 11 / 41 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 75.68 ± 0.08 | 56.12 ± 0.48 | 79.47 ± 0.51 | 28.76 ± 0.46 | 76.41 ± 0.17 | 74.75 ± 0.36 | 1,821 / 1,418 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 72.00 ± 0.31 | 54.73 ± 0.51 | 82.70 ± 0.24 | 35.39 ± 0.69 | 61.78 ± 0.40 | 84.37 ± 0.05 | 1,793 / 1,480 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 73.07 ± 0.60 | 24.27 ± 0.60 | 46.67 ± 0.00 | 9.33 ± 0.99 | 76.96 ± 1.83 | 71.83 ± 0.22 | 18 / 56 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 84.85 ± 0.00 | 30.30 ± 0.00 | 75.00 ± 0.00 | 10.87 ± 0.00 | 75.00 ± 0.00 | 89.13 ± 0.00 | 20 / 46 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 77.39 ± 0.04 | 9.26 ± 0.27 | 23.36 ± 0.51 | 4.54 ± 0.20 | 63.24 ± 0.54 | 78.83 ± 0.08 | 219 / 2,217 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 86.86 ± 0.06 | 9.88 ± 0.09 | 38.29 ± 0.16 | 5.28 ± 0.09 | 53.98 ± 0.36 | 90.47 ± 0.02 | 196 / 1,810 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 79.15 ± 0.24 | 31.81 ± 0.39 | 63.84 ± 0.22 | 10.80 ± 0.52 | 79.49 ± 0.73 | 79.00 ± 0.06 | 252 / 543 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 81.44 ± 0.13 | 31.54 ± 0.44 | 70.15 ± 0.56 | 13.20 ± 0.39 | 71.62 ± 0.46 | 85.96 ± 0.18 | 254 / 556 | — |

</details>


#### Income — Race LFR w0 · DP ε≈1 · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 77.73 ± 0.01 | 50.58 ± 0.15 | 80.02 ± 0.16 | 24.32 ± 0.14 | 74.59 ± 0.07 | 80.94 ± 0.09 | 10,401 / 10,169 | — |
| sex | Female | 18,506 (6,349/12,157) | 79.43 ± 0.03 | 32.56 ± 0.14 | 67.46 ± 0.24 | 14.33 ± 0.09 | 71.09 ± 0.06 | 83.45 ± 0.09 | 5,991 / 12,459 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 78.85 ± 0.02 | 46.27 ± 0.16 | 78.44 ± 0.20 | 20.82 ± 0.13 | 74.88 ± 0.07 | 82.27 ± 0.11 | 11,187 / 13,007 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 76.11 ± 0.05 | 35.69 ± 0.19 | 66.28 ± 0.23 | 18.30 ± 0.18 | 67.30 ± 0.15 | 81.00 ± 0.08 | 594 / 1,076 | — |
| race | [3] American Indian alone | 260 (67/193) | 81.54 ± 0.00 | 28.85 ± 0.00 | 70.15 ± 0.00 | 14.51 ± 0.00 | 62.67 ± 0.00 | 89.19 ± 0.00 | 75 / 185 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 60.00 ± 0.00 | 20.00 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 50.00 ± 0.00 | 1 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 81.44 ± 0.00 | 24.74 ± 0.00 | 63.64 ± 0.00 | 13.33 ± 0.00 | 58.33 ± 0.00 | 89.04 ± 0.00 | 24 / 73 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 74.71 ± 0.03 | 53.63 ± 0.15 | 79.90 ± 0.17 | 29.97 ± 0.13 | 70.60 ± 0.05 | 79.46 ± 0.11 | 3,527 / 3,052 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 75.18 ± 0.00 | 33.33 ± 0.00 | 62.00 ± 0.00 | 17.58 ± 0.00 | 65.96 ± 0.00 | 79.79 ± 0.00 | 47 / 94 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.62 ± 0.03 | 9.68 ± 0.08 | 30.78 ± 0.15 | 4.39 ± 0.06 | 63.73 ± 0.26 | 84.64 ± 0.02 | 427 / 4,025 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 80.21 ± 0.05 | 31.47 ± 0.05 | 66.29 ± 0.14 | 12.01 ± 0.00 | 75.53 ± 0.04 | 82.36 ± 0.06 | 510 / 1,111 | — |

<details>
<summary>Race-by-sex intersections — Race LFR w0 · DP ε≈1 · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.31 ± 0.02 | 55.44 ± 0.17 | 83.10 ± 0.18 | 26.68 ± 0.16 | 76.40 ± 0.07 | 80.68 ± 0.14 | 7,193 / 5,782 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 79.49 ± 0.02 | 35.67 ± 0.15 | 70.87 ± 0.23 | 15.60 ± 0.11 | 72.16 ± 0.07 | 83.55 ± 0.09 | 3,994 / 7,225 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 76.20 ± 0.10 | 41.70 ± 0.27 | 73.77 ± 0.46 | 22.34 ± 0.17 | 66.61 ± 0.09 | 83.06 ± 0.22 | 335 / 470 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 76.04 ± 0.14 | 30.07 ± 0.14 | 58.75 ± 0.00 | 14.69 ± 0.22 | 68.20 ± 0.32 | 79.41 ± 0.04 | 259 / 606 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 80.54 ± 0.00 | 32.21 ± 0.00 | 72.09 ± 0.00 | 16.04 ± 0.00 | 64.58 ± 0.00 | 88.12 ± 0.00 | 48 / 101 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 82.88 ± 0.00 | 24.32 ± 0.00 | 66.67 ± 0.00 | 12.64 ± 0.00 | 59.26 ± 0.00 | 90.48 ± 0.00 | 27 / 84 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 50.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 50.00 ± 0.00 | 0 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 75.56 ± 0.00 | 40.00 ± 0.00 | 81.82 ± 0.00 | 26.47 ± 0.00 | 50.00 ± 0.00 | 92.59 ± 0.00 | 18 / 27 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 86.54 ± 0.00 | 11.54 ± 0.00 | 45.45 ± 0.00 | 2.44 ± 0.00 | 83.33 ± 0.00 | 86.96 ± 0.00 | 6 / 46 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 74.99 ± 0.05 | 65.06 ± 0.11 | 87.11 ± 0.07 | 39.22 ± 0.17 | 72.25 ± 0.07 | 80.10 ± 0.06 | 2,131 / 1,143 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 74.43 ± 0.08 | 42.33 ± 0.19 | 70.49 ± 0.32 | 22.85 ± 0.11 | 68.09 ± 0.04 | 79.08 ± 0.16 | 1,396 / 1,909 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 66.67 ± 0.00 | 44.00 ± 0.00 | 63.33 ± 0.00 | 31.11 ± 0.00 | 57.58 ± 0.00 | 73.81 ± 0.00 | 33 / 42 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 84.85 ± 0.00 | 21.21 ± 0.00 | 60.00 ± 0.00 | 4.35 ± 0.00 | 85.71 ± 0.00 | 84.62 ± 0.00 | 14 / 52 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 78.10 ± 0.06 | 13.38 ± 0.11 | 33.00 ± 0.15 | 6.82 ± 0.10 | 61.81 ± 0.31 | 80.61 ± 0.03 | 324 / 2,119 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 88.13 ± 0.02 | 5.17 ± 0.05 | 25.93 ± 0.20 | 1.81 ± 0.03 | 69.81 ± 0.29 | 89.12 ± 0.02 | 103 / 1,906 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 80.57 ± 0.00 | 39.60 ± 0.00 | 75.47 ± 0.00 | 16.08 ± 0.00 | 75.47 ± 0.00 | 83.92 ± 0.00 | 318 / 485 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 79.85 ± 0.10 | 23.51 ± 0.10 | 55.23 ± 0.32 | 8.45 ± 0.00 | 75.62 ± 0.11 | 81.15 ± 0.11 | 192 / 626 | — |

</details>


#### Income — Race LFR w0 · Poisson, clipped/no noise · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 77.70 ± 0.02 | 50.64 ± 0.22 | 80.06 ± 0.22 | 24.39 ± 0.21 | 74.54 ± 0.11 | 80.95 ± 0.13 | 10,376 / 10,142 | — |
| sex | Female | 18,506 (6,349/12,157) | 79.44 ± 0.03 | 32.61 ± 0.19 | 67.57 ± 0.33 | 14.36 ± 0.12 | 71.08 ± 0.08 | 83.49 ± 0.12 | 5,979 / 12,429 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 78.86 ± 0.01 | 46.33 ± 0.22 | 78.51 ± 0.26 | 20.87 ± 0.18 | 74.86 ± 0.10 | 82.31 ± 0.14 | 11,161 / 12,973 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 76.08 ± 0.09 | 35.74 ± 0.20 | 66.32 ± 0.39 | 18.37 ± 0.11 | 67.22 ± 0.07 | 81.01 ± 0.16 | 594 / 1,075 | — |
| race | [3] American Indian alone | 260 (67/193) | 81.54 ± 0.00 | 28.85 ± 0.00 | 70.15 ± 0.00 | 14.51 ± 0.00 | 62.67 ± 0.00 | 89.19 ± 0.00 | 75 / 185 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 60.00 ± 0.00 | 20.00 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 50.00 ± 0.00 | 1 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 81.24 ± 0.46 | 24.95 ± 0.46 | 63.64 ± 0.00 | 13.60 ± 0.60 | 57.87 ± 1.04 | 89.01 ± 0.07 | 24 / 72 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 74.70 ± 0.03 | 53.69 ± 0.23 | 79.96 ± 0.26 | 30.04 ± 0.20 | 70.57 ± 0.07 | 79.49 ± 0.17 | 3,519 / 3,042 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 75.18 ± 0.50 | 33.33 ± 0.50 | 62.00 ± 0.00 | 17.58 ± 0.78 | 65.97 ± 0.99 | 79.79 ± 0.15 | 46 / 93 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.58 ± 0.07 | 9.75 ± 0.12 | 30.87 ± 0.16 | 4.46 ± 0.12 | 63.45 ± 0.50 | 84.65 ± 0.02 | 427 / 4,019 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 80.22 ± 0.12 | 31.51 ± 0.15 | 66.36 ± 0.37 | 12.03 ± 0.04 | 75.52 ± 0.07 | 82.39 ± 0.16 | 508 / 1,108 | — |

<details>
<summary>Race-by-sex intersections — Race LFR w0 · Poisson, clipped/no noise · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.29 ± 0.03 | 55.50 ± 0.24 | 83.14 ± 0.25 | 26.76 ± 0.23 | 76.35 ± 0.11 | 80.70 ± 0.18 | 7,175 / 5,765 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 79.52 ± 0.04 | 35.73 ± 0.20 | 70.99 ± 0.30 | 15.62 ± 0.14 | 72.17 ± 0.11 | 83.61 ± 0.12 | 3,986 / 7,208 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 76.22 ± 0.11 | 41.78 ± 0.24 | 73.90 ± 0.44 | 22.38 ± 0.14 | 66.61 ± 0.09 | 83.12 ± 0.22 | 335 / 470 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 75.94 ± 0.10 | 30.12 ± 0.17 | 58.68 ± 0.36 | 14.80 ± 0.10 | 68.02 ± 0.11 | 79.36 ± 0.13 | 259 / 605 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 80.54 ± 0.00 | 32.21 ± 0.00 | 72.09 ± 0.00 | 16.04 ± 0.00 | 64.58 ± 0.00 | 88.12 ± 0.00 | 48 / 101 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 82.88 ± 0.00 | 24.32 ± 0.00 | 66.67 ± 0.00 | 12.64 ± 0.00 | 59.26 ± 0.00 | 90.48 ± 0.00 | 27 / 84 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 50.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 50.00 ± 0.00 | 0 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 75.11 ± 0.99 | 40.44 ± 0.99 | 81.82 ± 0.00 | 27.06 ± 1.32 | 49.47 ± 1.18 | 92.54 ± 0.13 | 18 / 26 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 86.54 ± 0.00 | 11.54 ± 0.00 | 45.45 ± 0.00 | 2.44 ± 0.00 | 83.33 ± 0.00 | 86.96 ± 0.00 | 6 / 46 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 74.94 ± 0.05 | 65.11 ± 0.19 | 87.10 ± 0.15 | 39.32 ± 0.24 | 72.19 ± 0.09 | 80.06 ± 0.12 | 2,126 / 1,140 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 74.46 ± 0.08 | 42.40 ± 0.27 | 70.63 ± 0.42 | 22.88 ± 0.17 | 68.10 ± 0.05 | 79.15 ± 0.20 | 1,393 / 1,902 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 66.93 ± 0.60 | 43.73 ± 0.60 | 63.33 ± 0.00 | 30.67 ± 0.99 | 57.94 ± 0.80 | 73.93 ± 0.27 | 32 / 42 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 84.55 ± 0.68 | 21.52 ± 0.68 | 60.00 ± 0.00 | 4.78 ± 0.97 | 84.57 ± 2.56 | 84.56 ± 0.13 | 14 / 51 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 78.07 ± 0.12 | 13.48 ± 0.17 | 33.13 ± 0.15 | 6.91 ± 0.19 | 61.60 ± 0.59 | 80.63 ± 0.03 | 325 / 2,114 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 88.09 ± 0.03 | 5.21 ± 0.08 | 25.93 ± 0.32 | 1.86 ± 0.05 | 69.28 ± 0.38 | 89.12 ± 0.04 | 102 / 1,905 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 80.55 ± 0.14 | 39.58 ± 0.14 | 75.41 ± 0.34 | 16.08 ± 0.00 | 75.46 ± 0.08 | 83.88 ± 0.19 | 316 / 484 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 79.90 ± 0.10 | 23.61 ± 0.18 | 55.45 ± 0.43 | 8.49 ± 0.08 | 75.62 ± 0.11 | 81.23 ± 0.14 | 192 / 624 | — |

</details>


#### Income — Race LFR w0 · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 77.55 ± 0.03 | 48.78 ± 0.18 | 77.92 ± 0.20 | 22.78 ± 0.17 | 75.31 ± 0.09 | 79.67 ± 0.11 | 10,018 / 10,518 | — |
| sex | Female | 18,506 (6,349/12,157) | 79.62 ± 0.05 | 31.70 ± 0.33 | 66.50 ± 0.55 | 13.53 ± 0.22 | 71.96 ± 0.16 | 83.17 ± 0.19 | 5,787 / 12,550 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 78.84 ± 0.03 | 45.21 ± 0.28 | 77.23 ± 0.33 | 19.88 ± 0.24 | 75.46 ± 0.14 | 81.64 ± 0.17 | 10,885 / 13,211 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 76.21 ± 0.15 | 33.04 ± 0.22 | 62.76 ± 0.49 | 16.15 ± 0.10 | 68.83 ± 0.14 | 79.85 ± 0.20 | 549 / 1,119 | — |
| race | [3] American Indian alone | 260 (67/193) | 83.77 ± 0.17 | 26.62 ± 0.17 | 70.15 ± 0.00 | 11.50 ± 0.23 | 67.92 ± 0.44 | 89.52 ± 0.02 | 69 / 190 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 60.00 ± 0.00 | 20.00 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 50.00 ± 0.00 | 1 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 78.56 ± 0.46 | 21.86 ± 0.46 | 50.91 ± 2.03 | 13.33 ± 0.00 | 52.81 ± 0.97 | 85.75 ± 0.51 | 21 / 75 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 74.70 ± 0.06 | 52.27 ± 0.35 | 78.46 ± 0.42 | 28.68 ± 0.30 | 71.13 ± 0.11 | 78.62 ± 0.26 | 3,426 / 3,112 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 77.02 ± 0.63 | 30.64 ± 1.27 | 60.80 ± 1.10 | 14.07 ± 1.43 | 70.43 ± 1.75 | 79.96 ± 0.27 | 42 / 95 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.47 ± 0.04 | 7.57 ± 0.06 | 25.15 ± 0.15 | 3.17 ± 0.06 | 66.55 ± 0.37 | 83.77 ± 0.02 | 334 / 4,120 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 80.26 ± 0.15 | 29.53 ± 0.21 | 63.64 ± 0.50 | 10.45 ± 0.08 | 77.30 ± 0.13 | 81.50 ± 0.20 | 474 / 1,140 | — |

<details>
<summary>Race-by-sex intersections — Race LFR w0 · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.11 ± 0.03 | 53.99 ± 0.20 | 81.49 ± 0.20 | 25.41 ± 0.20 | 76.92 ± 0.10 | 79.50 ± 0.14 | 6,995 / 5,956 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 79.69 ± 0.04 | 35.06 ± 0.36 | 70.30 ± 0.53 | 14.95 ± 0.26 | 72.84 ± 0.20 | 83.39 ± 0.21 | 3,890 / 7,255 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 76.27 ± 0.18 | 38.77 ± 0.28 | 69.97 ± 0.55 | 19.92 ± 0.18 | 67.96 ± 0.19 | 81.53 ± 0.26 | 311 / 493 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 76.15 ± 0.18 | 27.70 ± 0.24 | 55.51 ± 0.59 | 12.78 ± 0.08 | 69.97 ± 0.18 | 78.52 ± 0.22 | 238 / 625 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 83.76 ± 0.30 | 28.99 ± 0.30 | 72.09 ± 0.00 | 11.51 ± 0.42 | 71.77 ± 0.73 | 88.66 ± 0.05 | 43 / 105 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 83.78 ± 0.00 | 23.42 ± 0.00 | 66.67 ± 0.00 | 11.49 ± 0.00 | 61.54 ± 0.00 | 90.59 ± 0.00 | 26 / 85 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 50.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 50.00 ± 0.00 | 0 / 4 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 69.33 ± 0.99 | 33.78 ± 0.99 | 56.36 ± 4.07 | 26.47 ± 0.00 | 40.75 ± 1.68 | 83.91 ± 1.29 | 15 / 29 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 86.54 ± 0.00 | 11.54 ± 0.00 | 45.45 ± 0.00 | 2.44 ± 0.00 | 83.33 ± 0.00 | 86.96 ± 0.00 | 6 / 46 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 74.90 ± 0.08 | 63.50 ± 0.21 | 85.58 ± 0.26 | 37.62 ± 0.17 | 72.73 ± 0.05 | 78.68 ± 0.27 | 2,078 / 1,187 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 74.51 ± 0.06 | 41.16 ± 0.51 | 69.17 ± 0.66 | 21.79 ± 0.41 | 68.70 ± 0.20 | 78.58 ± 0.28 | 1,348 / 1,925 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 71.20 ± 1.19 | 39.47 ± 1.19 | 63.33 ± 0.00 | 23.56 ± 1.99 | 64.24 ± 1.90 | 75.76 ± 0.48 | 29 / 44 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 83.64 ± 0.68 | 20.61 ± 1.36 | 57.00 ± 2.74 | 4.78 ± 0.97 | 83.91 ± 2.24 | 83.60 ± 0.80 | 13 / 51 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 77.67 ± 0.07 | 10.22 ± 0.08 | 25.83 ± 0.15 | 5.00 ± 0.09 | 63.34 ± 0.42 | 79.30 ± 0.03 | 248 / 2,197 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 88.31 ± 0.07 | 4.35 ± 0.07 | 23.64 ± 0.39 | 1.22 ± 0.05 | 75.75 ± 0.80 | 88.89 ± 0.05 | 86 / 1,922 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 80.05 ± 0.16 | 37.04 ± 0.14 | 71.57 ± 0.36 | 14.39 ± 0.09 | 76.53 ± 0.16 | 82.12 ± 0.19 | 296 / 504 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 80.46 ± 0.18 | 22.17 ± 0.30 | 54.09 ± 0.73 | 7.01 ± 0.13 | 78.55 ± 0.21 | 81.01 ± 0.23 | 178 / 636 | — |

</details>


#### Income — Race LFR w10 · DP ε≈1 · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 75.88 ± 0.01 | 53.22 ± 0.11 | 80.87 ± 0.12 | 28.56 ± 0.10 | 71.64 ± 0.04 | 80.72 ± 0.08 | 10,961 / 9,616 | — |
| sex | Female | 18,506 (6,349/12,157) | 78.09 ± 0.03 | 30.30 ± 0.09 | 62.24 ± 0.15 | 13.63 ± 0.07 | 70.46 ± 0.06 | 81.41 ± 0.05 | 5,586 / 12,875 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 78.68 ± 0.02 | 42.49 ± 0.09 | 73.95 ± 0.12 | 17.59 ± 0.07 | 76.89 ± 0.04 | 79.99 ± 0.06 | 10,288 / 13,928 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.83 ± 0.07 | 42.07 ± 0.09 | 74.70 ± 0.21 | 23.53 ± 0.04 | 64.33 ± 0.06 | 84.18 ± 0.11 | 704 / 970 | — |
| race | [3] American Indian alone | 260 (67/193) | 80.08 ± 0.17 | 36.62 ± 0.17 | 82.39 ± 0.67 | 20.73 ± 0.00 | 57.98 ± 0.20 | 92.84 ± 0.25 | 95 / 164 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 80.00 ± 0.00 | 40.00 ± 0.00 | 66.67 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 76.08 ± 0.46 | 34.23 ± 0.46 | 72.73 ± 0.00 | 22.93 ± 0.60 | 48.20 ± 0.64 | 90.60 ± 0.07 | 33 / 63 | Y+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 74.43 ± 0.05 | 42.63 ± 0.13 | 68.00 ± 0.15 | 19.78 ± 0.12 | 75.59 ± 0.08 | 73.57 ± 0.07 | 2,803 / 3,777 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 76.74 ± 0.32 | 41.70 ± 0.32 | 76.00 ± 0.00 | 22.86 ± 0.49 | 64.63 ± 0.50 | 85.40 ± 0.08 | 58 / 82 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 70.38 ± 0.06 | 41.45 ± 0.14 | 79.53 ± 0.21 | 31.91 ± 0.13 | 38.45 ± 0.04 | 92.99 ± 0.06 | 1,845 / 2,601 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 79.65 ± 0.03 | 44.25 ± 0.07 | 83.33 ± 0.12 | 22.40 ± 0.04 | 67.53 ± 0.03 | 89.28 ± 0.07 | 717 / 903 | — |

<details>
<summary>Race-by-sex intersections — Race LFR w10 · DP ε≈1 · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.07 ± 0.01 | 52.82 ± 0.10 | 80.31 ± 0.11 | 24.25 ± 0.09 | 77.49 ± 0.04 | 78.73 ± 0.07 | 6,864 / 6,123 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 79.37 ± 0.02 | 30.53 ± 0.09 | 63.63 ± 0.14 | 11.65 ± 0.06 | 75.70 ± 0.05 | 80.98 ± 0.05 | 3,424 / 7,805 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 74.00 ± 0.11 | 48.89 ± 0.17 | 80.39 ± 0.36 | 29.86 ± 0.09 | 61.92 ± 0.08 | 85.56 ± 0.22 | 394 / 412 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 77.53 ± 0.08 | 35.71 ± 0.08 | 68.98 ± 0.23 | 17.88 ± 0.00 | 67.42 ± 0.07 | 83.15 ± 0.11 | 309 / 557 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 80.54 ± 0.00 | 40.27 ± 0.00 | 86.05 ± 0.00 | 21.70 ± 0.00 | 61.67 ± 0.00 | 93.26 ± 0.00 | 60 / 89 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 79.46 ± 0.40 | 31.71 ± 0.40 | 75.83 ± 1.86 | 19.54 ± 0.00 | 51.70 ± 0.60 | 92.35 ± 0.55 | 35 / 75 | Y+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 75.00 ± 0.00 | 25.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 1 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 64.00 ± 0.99 | 51.56 ± 0.99 | 81.82 ± 0.00 | 41.76 ± 1.32 | 38.80 ± 0.73 | 90.82 ± 0.19 | 23 / 21 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 86.54 ± 0.00 | 19.23 ± 0.00 | 63.64 ± 0.00 | 7.32 ± 0.00 | 70.00 ± 0.00 | 90.48 ± 0.00 | 10 / 42 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 76.39 ± 0.07 | 56.47 ± 0.11 | 80.44 ± 0.12 | 28.37 ± 0.14 | 76.87 ± 0.08 | 75.76 ± 0.10 | 1,849 / 1,423 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 72.50 ± 0.07 | 28.94 ± 0.15 | 51.76 ± 0.23 | 13.16 ± 0.12 | 73.12 ± 0.13 | 72.24 ± 0.08 | 954 / 2,353 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 69.60 ± 0.60 | 51.73 ± 0.60 | 76.67 ± 0.00 | 35.11 ± 0.99 | 59.28 ± 0.69 | 80.66 ± 0.24 | 38 / 36 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 84.85 ± 0.00 | 30.30 ± 0.00 | 75.00 ± 0.00 | 10.87 ± 0.00 | 75.00 ± 0.00 | 89.13 ± 0.00 | 20 / 46 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 63.49 ± 0.05 | 53.18 ± 0.16 | 83.26 ± 0.29 | 43.13 ± 0.13 | 39.23 ± 0.05 | 91.04 ± 0.13 | 1,300 / 1,140 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 78.79 ± 0.10 | 27.16 ± 0.12 | 71.36 ± 0.16 | 20.01 ± 0.13 | 36.58 ± 0.14 | 94.52 ± 0.03 | 544 / 1,461 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 78.43 ± 0.06 | 53.45 ± 0.14 | 90.25 ± 0.22 | 29.32 ± 0.09 | 66.87 ± 0.04 | 91.71 ± 0.17 | 428 / 372 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 80.85 ± 0.00 | 35.24 ± 0.00 | 75.00 ± 0.00 | 16.37 ± 0.00 | 68.51 ± 0.00 | 87.57 ± 0.00 | 289 / 531 | — |

</details>


#### Income — Race LFR w10 · Poisson, clipped/no noise · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 75.89 ± 0.02 | 53.12 ± 0.19 | 80.77 ± 0.17 | 28.46 ± 0.20 | 71.68 ± 0.10 | 80.66 ± 0.10 | 10,903 / 9,630 | — |
| sex | Female | 18,506 (6,349/12,157) | 78.08 ± 0.03 | 30.19 ± 0.26 | 62.06 ± 0.42 | 13.55 ± 0.19 | 70.53 ± 0.15 | 81.35 ± 0.13 | 5,505 / 12,871 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 78.67 ± 0.01 | 42.38 ± 0.22 | 73.83 ± 0.25 | 17.49 ± 0.20 | 76.96 ± 0.14 | 79.94 ± 0.12 | 10,200 / 13,934 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.79 ± 0.09 | 41.99 ± 0.26 | 74.54 ± 0.47 | 23.50 ± 0.14 | 64.32 ± 0.04 | 84.10 ± 0.22 | 698 / 968 | — |
| race | [3] American Indian alone | 260 (67/193) | 80.08 ± 0.17 | 36.62 ± 0.17 | 82.39 ± 0.67 | 20.73 ± 0.00 | 57.98 ± 0.20 | 92.84 ± 0.25 | 95 / 164 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 80.00 ± 0.00 | 40.00 ± 0.00 | 66.67 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 76.08 ± 0.46 | 34.23 ± 0.46 | 72.73 ± 0.00 | 22.93 ± 0.60 | 48.20 ± 0.64 | 90.60 ± 0.07 | 33 / 63 | Y+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 74.40 ± 0.05 | 42.50 ± 0.24 | 67.83 ± 0.30 | 19.68 ± 0.19 | 75.63 ± 0.10 | 73.49 ± 0.14 | 2,781 / 3,777 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 76.74 ± 0.59 | 41.70 ± 0.59 | 76.00 ± 0.00 | 22.86 ± 0.92 | 64.64 ± 0.92 | 85.40 ± 0.15 | 58 / 81 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 70.44 ± 0.11 | 41.35 ± 0.24 | 79.42 ± 0.34 | 31.81 ± 0.22 | 38.49 ± 0.06 | 92.97 ± 0.09 | 1,827 / 2,605 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 79.63 ± 0.07 | 44.15 ± 0.13 | 83.16 ± 0.21 | 22.34 ± 0.11 | 67.54 ± 0.09 | 89.19 ± 0.11 | 713 / 905 | — |

<details>
<summary>Race-by-sex intersections — Race LFR w10 · Poisson, clipped/no noise · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.08 ± 0.03 | 52.73 ± 0.20 | 80.23 ± 0.18 | 24.14 ± 0.22 | 77.55 ± 0.12 | 78.68 ± 0.10 | 6,826 / 6,128 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 79.36 ± 0.03 | 30.41 ± 0.26 | 63.45 ± 0.38 | 11.57 ± 0.19 | 75.78 ± 0.19 | 80.92 ± 0.13 | 3,374 / 7,806 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 73.95 ± 0.00 | 48.84 ± 0.21 | 80.26 ± 0.27 | 29.86 ± 0.17 | 61.88 ± 0.05 | 85.47 ± 0.14 | 394 / 412 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 77.51 ± 0.17 | 35.60 ± 0.35 | 68.78 ± 0.72 | 17.81 ± 0.16 | 67.44 ± 0.11 | 83.08 ± 0.30 | 304 / 556 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 80.54 ± 0.00 | 40.27 ± 0.00 | 86.05 ± 0.00 | 21.70 ± 0.00 | 61.67 ± 0.00 | 93.26 ± 0.00 | 60 / 89 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 79.46 ± 0.40 | 31.71 ± 0.40 | 75.83 ± 1.86 | 19.54 ± 0.00 | 51.70 ± 0.60 | 92.35 ± 0.55 | 35 / 75 | Y+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 75.00 ± 0.00 | 25.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 1 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 64.00 ± 0.99 | 51.56 ± 0.99 | 81.82 ± 0.00 | 41.76 ± 1.32 | 38.80 ± 0.73 | 90.82 ± 0.19 | 23 / 21 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 86.54 ± 0.00 | 19.23 ± 0.00 | 63.64 ± 0.00 | 7.32 ± 0.00 | 70.00 ± 0.00 | 90.48 ± 0.00 | 10 / 42 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 76.34 ± 0.07 | 56.36 ± 0.15 | 80.30 ± 0.16 | 28.30 ± 0.17 | 76.88 ± 0.09 | 75.65 ± 0.12 | 1,843 / 1,426 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 72.48 ± 0.09 | 28.79 ± 0.33 | 51.55 ± 0.51 | 13.05 ± 0.21 | 73.21 ± 0.14 | 72.18 ± 0.16 | 938 / 2,351 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 69.60 ± 1.12 | 51.73 ± 1.12 | 76.67 ± 0.00 | 35.11 ± 1.86 | 59.30 ± 1.27 | 80.65 ± 0.45 | 38 / 35 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 84.85 ± 0.00 | 30.30 ± 0.00 | 75.00 ± 0.00 | 10.87 ± 0.00 | 75.00 ± 0.00 | 89.13 ± 0.00 | 20 / 46 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 63.55 ± 0.07 | 53.07 ± 0.25 | 83.16 ± 0.36 | 43.01 ± 0.21 | 39.27 ± 0.02 | 91.01 ± 0.14 | 1,290 / 1,144 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 78.83 ± 0.16 | 27.08 ± 0.24 | 71.21 ± 0.32 | 19.94 ± 0.23 | 36.62 ± 0.18 | 94.50 ± 0.04 | 537 / 1,461 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 78.41 ± 0.14 | 53.33 ± 0.10 | 90.06 ± 0.17 | 29.24 ± 0.17 | 66.88 ± 0.15 | 91.57 ± 0.14 | 427 / 374 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 80.83 ± 0.05 | 35.17 ± 0.16 | 74.85 ± 0.34 | 16.33 ± 0.08 | 68.52 ± 0.01 | 87.51 ± 0.14 | 286 / 531 | — |

</details>


#### Income — Race LFR w10 · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 76.03 ± 0.03 | 50.74 ± 0.31 | 78.39 ± 0.32 | 26.08 ± 0.31 | 72.83 ± 0.16 | 79.32 ± 0.17 | 10,401 / 10,069 | — |
| sex | Female | 18,506 (6,349/12,157) | 78.24 ± 0.03 | 29.15 ± 0.46 | 60.77 ± 0.71 | 12.64 ± 0.32 | 71.52 ± 0.29 | 81.00 ± 0.22 | 5,282 / 13,009 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 78.61 ± 0.07 | 40.66 ± 0.33 | 71.80 ± 0.45 | 16.01 ± 0.24 | 78.02 ± 0.15 | 79.01 ± 0.22 | 9,769 / 14,298 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 76.13 ± 0.10 | 41.04 ± 0.54 | 73.68 ± 0.60 | 22.49 ± 0.50 | 65.06 ± 0.32 | 83.83 ± 0.22 | 676 / 980 | — |
| race | [3] American Indian alone | 260 (67/193) | 81.46 ± 0.32 | 34.46 ± 0.44 | 80.90 ± 0.67 | 18.34 ± 0.46 | 60.50 ± 0.57 | 92.49 ± 0.23 | 88 / 169 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 80.00 ± 0.00 | 40.00 ± 0.00 | 66.67 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 79.38 ± 0.00 | 30.93 ± 0.00 | 72.73 ± 0.00 | 18.67 ± 0.00 | 53.33 ± 0.00 | 91.04 ± 0.00 | 30 / 67 | Y+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 74.66 ± 0.07 | 40.69 ± 0.48 | 66.20 ± 0.57 | 17.72 ± 0.40 | 77.09 ± 0.24 | 73.00 ± 0.24 | 2,650 / 3,870 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 76.31 ± 0.39 | 40.71 ± 0.39 | 74.00 ± 0.00 | 22.42 ± 0.60 | 64.46 ± 0.61 | 84.45 ± 0.10 | 57 / 83 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 71.45 ± 0.25 | 39.14 ± 0.44 | 76.44 ± 0.50 | 29.80 ± 0.43 | 39.14 ± 0.20 | 92.24 ± 0.11 | 1,722 / 2,688 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 79.54 ± 0.31 | 42.93 ± 0.35 | 81.34 ± 0.20 | 21.46 ± 0.51 | 67.94 ± 0.50 | 88.27 ± 0.11 | 689 / 920 | — |

<details>
<summary>Race-by-sex intersections — Race LFR w10 · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 77.94 ± 0.06 | 50.42 ± 0.27 | 77.82 ± 0.31 | 21.95 ± 0.23 | 78.66 ± 0.11 | 77.20 ± 0.20 | 6,526 / 6,405 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 79.38 ± 0.10 | 29.35 ± 0.42 | 62.02 ± 0.69 | 10.72 ± 0.26 | 76.75 ± 0.25 | 80.48 ± 0.24 | 3,243 / 7,893 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 74.52 ± 0.11 | 47.23 ± 0.47 | 78.89 ± 0.60 | 28.12 ± 0.42 | 62.89 ± 0.20 | 84.93 ± 0.30 | 378 / 423 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 77.63 ± 0.15 | 35.25 ± 0.60 | 68.45 ± 0.68 | 17.45 ± 0.57 | 67.78 ± 0.50 | 82.99 ± 0.21 | 298 / 557 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 82.82 ± 0.37 | 37.99 ± 0.37 | 86.05 ± 0.00 | 18.49 ± 0.52 | 65.38 ± 0.63 | 93.51 ± 0.04 | 56 / 92 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 79.64 ± 0.49 | 29.73 ± 0.64 | 71.67 ± 1.86 | 18.16 ± 0.51 | 52.12 ± 0.83 | 91.28 ± 0.52 | 32 / 77 | Y+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 75.00 ± 0.00 | 25.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 1 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 68.89 ± 0.00 | 46.67 ± 0.00 | 81.82 ± 0.00 | 35.29 ± 0.00 | 42.86 ± 0.00 | 91.67 ± 0.00 | 21 / 24 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 88.46 ± 0.00 | 17.31 ± 0.00 | 63.64 ± 0.00 | 4.88 ± 0.00 | 77.78 ± 0.00 | 90.70 ± 0.00 | 9 / 43 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 76.44 ± 0.08 | 53.99 ± 0.41 | 78.19 ± 0.33 | 25.61 ± 0.51 | 78.16 ± 0.27 | 74.43 ± 0.17 | 1,759 / 1,488 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 72.90 ± 0.18 | 27.55 ± 0.56 | 50.55 ± 0.90 | 11.64 ± 0.33 | 75.02 ± 0.20 | 72.10 ± 0.29 | 891 / 2,382 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 68.80 ± 0.73 | 49.87 ± 0.73 | 73.33 ± 0.00 | 34.22 ± 1.22 | 58.83 ± 0.86 | 78.72 ± 0.31 | 37 / 37 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 84.85 ± 0.00 | 30.30 ± 0.00 | 75.00 ± 0.00 | 10.87 ± 0.00 | 75.00 ± 0.00 | 89.13 ± 0.00 | 20 / 46 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 64.88 ± 0.22 | 49.96 ± 0.44 | 79.61 ± 0.51 | 40.04 ± 0.43 | 39.94 ± 0.14 | 89.79 ± 0.17 | 1,213 / 1,210 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 79.46 ± 0.34 | 25.97 ± 0.49 | 69.50 ± 0.60 | 18.93 ± 0.48 | 37.27 ± 0.42 | 94.26 ± 0.08 | 507 / 1,478 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 78.66 ± 0.30 | 51.18 ± 0.25 | 87.67 ± 0.14 | 27.26 ± 0.45 | 67.84 ± 0.38 | 90.00 ± 0.14 | 408 / 390 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 80.41 ± 0.33 | 34.85 ± 0.45 | 73.71 ± 0.34 | 16.40 ± 0.56 | 68.10 ± 0.69 | 87.01 ± 0.12 | 281 / 530 | — |

</details>


#### Income — Original features · DP ε≈1 · C=1 · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 78.18 ± 0.29 | 42.52 ± 1.23 | 71.95 ± 1.60 | 16.26 ± 0.90 | 79.80 ± 0.54 | 77.01 ± 0.83 | 8,453.60 / 11,558.14 | — |
| sex | Female | 18,506 (6,349/12,157) | 79.82 ± 0.19 | 35.30 ± 1.20 | 72.03 ± 1.51 | 16.12 ± 1.04 | 70.03 ± 0.93 | 85.18 ± 0.53 | 6,237.75 / 11,737.55 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 78.81 ± 0.13 | 43.28 ± 1.26 | 75.01 ± 1.54 | 18.17 ± 1.04 | 76.57 ± 0.67 | 80.55 ± 0.77 | 10,106.57 / 13,427.99 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 76.35 ± 0.13 | 31.98 ± 1.72 | 61.50 ± 2.44 | 15.20 ± 1.32 | 69.72 ± 1.01 | 79.51 ± 0.79 | 507.24 / 1,098.61 | — |
| race | [3] American Indian alone | 260 (67/193) | 81.70 ± 0.34 | 22.52 ± 1.06 | 58.19 ± 1.50 | 10.14 ± 0.92 | 66.63 ± 1.58 | 86.10 ± 0.31 | 53.82 / 199.45 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 79.66 ± 0.07 | 39.89 ± 0.02 | 66.29 ± 0.07 | 0.29 ± 0.06 | 99.71 ± 0.06 | 66.35 ± 0.06 | 1.99 / 3.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 82.34 ± 0.83 | 23.47 ± 1.35 | 62.80 ± 1.62 | 11.93 ± 1.37 | 60.80 ± 2.43 | 88.98 ± 0.33 | 20.70 / 73.02 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 77.06 ± 0.10 | 50.18 ± 1.50 | 78.74 ± 1.53 | 24.46 ± 1.47 | 74.37 ± 0.78 | 79.80 ± 0.86 | 3,188.39 / 3,180.88 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 81.43 ± 0.93 | 23.00 ± 2.02 | 56.24 ± 4.02 | 4.73 ± 1.02 | 86.83 ± 1.88 | 79.87 ± 1.31 | 27.77 / 106.30 | pred+<30 |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.44 ± 0.09 | 7.11 ± 0.56 | 23.93 ± 1.57 | 2.89 ± 0.32 | 67.51 ± 1.06 | 83.59 ± 0.24 | 286.98 / 4,112.77 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 81.07 ± 0.34 | 31.89 ± 1.17 | 68.07 ± 2.02 | 11.66 ± 0.72 | 76.57 ± 0.62 | 83.20 ± 0.79 | 497.89 / 1,079.57 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=1 · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.11 ± 0.36 | 47.47 ± 1.26 | 75.10 ± 1.58 | 18.75 ± 0.92 | 80.64 ± 0.45 | 75.86 ± 0.96 | 5,975.15 / 6,646.73 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 79.62 ± 0.22 | 38.43 ± 1.27 | 74.85 ± 1.48 | 17.66 ± 1.15 | 70.77 ± 0.96 | 85.17 ± 0.57 | 4,131.42 / 6,781.26 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 76.49 ± 0.18 | 31.75 ± 1.88 | 60.94 ± 2.43 | 14.12 ± 1.56 | 72.34 ± 1.44 | 78.47 ± 0.76 | 240.57 / 533.06 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 76.23 ± 0.15 | 32.20 ± 1.63 | 62.06 ± 2.51 | 16.18 ± 1.16 | 67.32 ± 0.68 | 80.49 ± 0.84 | 266.67 / 565.55 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 82.02 ± 0.74 | 21.36 ± 0.75 | 55.84 ± 0.04 | 7.37 ± 1.04 | 75.54 ± 2.69 | 83.79 ± 0.15 | 30 / 115.94 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 81.27 ± 0.49 | 24.09 ± 1.61 | 62.40 ± 4.20 | 13.53 ± 0.98 | 56.00 ± 0.95 | 89.31 ± 0.96 | 23.82 / 82.45 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 74.58 ± 0.08 | 24.86 ± 0.03 | 49.44 ± 0.10 | 0.29 ± 0.06 | 99.43 ± 0.12 | 66.35 ± 0.06 | 0.99 / 3.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 80.78 ± 1.73 | 30.33 ± 1.73 | 72.73 ± 0.00 | 16.62 ± 2.28 | 58.77 ± 3.62 | 90.43 ± 0.23 | 12.26 / 30.98 | Y+<30; pred+<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 83.69 ± 0.79 | 17.53 ± 1.40 | 52.87 ± 3.24 | 8.04 ± 1.15 | 63.93 ± 2.66 | 87.92 ± 0.67 | 8.41 / 42.01 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 78.22 ± 0.21 | 55.31 ± 1.51 | 81.07 ± 1.58 | 25.12 ± 1.44 | 79.11 ± 0.63 | 77.17 ± 1.14 | 1,751.05 / 1,413.20 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 75.90 ± 0.31 | 45.11 ± 1.50 | 75.70 ± 1.48 | 23.95 ± 1.52 | 68.64 ± 0.95 | 81.91 ± 0.62 | 1,437.34 / 1,760.94 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 80.27 ± 1.12 | 23.49 ± 1.54 | 54.70 ± 3.01 | 2.68 ± 1.01 | 93.22 ± 2.16 | 76.33 ± 1.13 | 16 / 55.97 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 82.74 ± 0.89 | 22.44 ± 2.71 | 58.56 ± 5.71 | 6.74 ± 1.49 | 79.29 ± 2.56 | 83.85 ± 1.63 | 11.77 / 49.78 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 77.92 ± 0.18 | 7.11 ± 0.64 | 20.13 ± 1.59 | 2.75 ± 0.34 | 71.04 ± 1.12 | 78.45 ± 0.28 | 156.57 / 2,256.08 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 87.95 ± 0.03 | 7.11 ± 0.48 | 32.26 ± 1.60 | 3.04 ± 0.30 | 63.22 ± 1.12 | 89.85 ± 0.19 | 130.40 / 1,856.70 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 80.57 ± 0.52 | 35.13 ± 1.49 | 69.82 ± 2.52 | 12.38 ± 0.83 | 78.74 ± 0.53 | 81.60 ± 1.13 | 271 / 504.07 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 81.56 ± 0.27 | 28.72 ± 0.86 | 65.96 ± 1.45 | 11.03 ± 0.64 | 73.97 ± 0.80 | 84.63 ± 0.48 | 226.89 / 575.49 | — |

</details>


#### Income — Original features · DP ε≈1 · C=1 · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 72.68 ± 0.15 | 43.91 ± 1.40 | 67.59 ± 1.50 | 22.79 ± 1.33 | 72.59 ± 0.73 | 72.77 ± 0.59 | 8,700.44 / 11,194.24 | — |
| sex | Female | 18,506 (6,349/12,157) | 76.03 ± 0.13 | 29.73 ± 1.50 | 58.39 ± 2.23 | 14.76 ± 1.14 | 67.41 ± 0.86 | 79.69 ± 0.66 | 5,151.81 / 12,608.33 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 73.57 ± 0.19 | 38.67 ± 1.48 | 63.85 ± 1.82 | 18.74 ± 1.23 | 72.97 ± 0.74 | 73.98 ± 0.69 | 8,945.85 / 14,385.94 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.44 ± 0.37 | 33.63 ± 1.81 | 62.52 ± 2.14 | 17.22 ± 1.64 | 67.41 ± 1.38 | 79.55 ± 0.63 | 528.08 / 1,071.40 | — |
| race | [3] American Indian alone | 260 (67/193) | 80.46 ± 0.17 | 27.92 ± 0.93 | 66.27 ± 1.70 | 14.61 ± 0.68 | 61.17 ± 0.56 | 87.94 ± 0.46 | 70 / 184 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 80.00 ± 0.00 | 40.00 ± 0.00 | 66.67 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 79.79 ± 0.92 | 27.22 ± 0.92 | 65.45 ± 4.07 | 16.00 ± 0.00 | 54.50 ± 1.58 | 89.25 ± 1.12 | 25 / 70 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 72.97 ± 0.30 | 40.51 ± 1.48 | 64.22 ± 1.85 | 19.15 ± 1.15 | 75.15 ± 0.60 | 71.52 ± 0.77 | 2,548.37 / 3,795.98 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 80.28 ± 0.59 | 28.51 ± 1.69 | 62.40 ± 2.61 | 9.89 ± 1.35 | 77.68 ± 1.79 | 81.36 ± 0.89 | 38 / 97 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 78.01 ± 0.79 | 27.16 ± 1.15 | 62.92 ± 0.93 | 18.20 ± 1.21 | 46.46 ± 1.33 | 89.80 ± 0.10 | 1,134.55 / 3,188.75 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 76.41 ± 0.44 | 36.11 ± 1.71 | 67.46 ± 2.03 | 18.59 ± 1.59 | 67.03 ± 1.25 | 81.75 ± 0.67 | 551.41 / 995.49 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=1 · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 72.14 ± 0.22 | 44.97 ± 1.43 | 66.79 ± 1.58 | 22.30 ± 1.29 | 75.70 ± 0.64 | 69.25 ± 0.67 | 5,629.19 / 6,913.26 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 75.23 ± 0.18 | 31.37 ± 1.56 | 59.08 ± 2.23 | 15.56 ± 1.19 | 68.44 ± 0.85 | 78.36 ± 0.69 | 3,316.66 / 7,472.68 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 75.27 ± 0.63 | 38.67 ± 1.58 | 68.51 ± 1.67 | 20.65 ± 1.64 | 66.75 ± 1.36 | 80.68 ± 0.59 | 298.52 / 479.02 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 75.60 ± 0.13 | 28.93 ± 2.03 | 56.48 ± 2.73 | 14.15 ± 1.65 | 68.24 ± 1.48 | 78.64 ± 0.74 | 229.56 / 592.39 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 80.40 ± 0.56 | 33.69 ± 1.29 | 74.42 ± 1.64 | 17.17 ± 1.23 | 63.78 ± 1.26 | 88.87 ± 0.52 | 48 / 96 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 80.54 ± 0.81 | 20.18 ± 0.81 | 51.67 ± 3.73 | 11.49 ± 0.00 | 55.30 ± 1.84 | 86.91 ± 0.87 | 21 / 88 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 75.00 ± 0.00 | 25.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 1 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 74.67 ± 1.22 | 39.11 ± 1.22 | 78.18 ± 4.98 | 26.47 ± 0.00 | 48.82 ± 1.61 | 91.27 ± 1.81 | 17 / 27 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 84.23 ± 0.86 | 16.92 ± 0.86 | 52.73 ± 4.07 | 7.32 ± 0.00 | 65.83 ± 1.86 | 87.97 ± 0.90 | 8 / 43 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 73.16 ± 0.30 | 49.10 ± 1.35 | 70.63 ± 1.50 | 23.86 ± 1.20 | 77.63 ± 0.52 | 68.88 ± 0.77 | 1,561.28 / 1,613.50 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 72.78 ± 0.33 | 32.01 ± 1.69 | 55.86 ± 2.44 | 15.51 ± 1.18 | 71.38 ± 0.70 | 73.47 ± 0.81 | 987.08 / 2,182.48 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 79.47 ± 0.73 | 37.07 ± 1.74 | 70.67 ± 1.49 | 14.67 ± 1.99 | 76.33 ± 2.06 | 81.36 ± 0.51 | 27 / 45 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 81.21 ± 0.83 | 18.79 ± 2.30 | 50.00 ± 5.00 | 5.22 ± 1.19 | 80.82 ± 2.15 | 81.37 ± 1.35 | 11 / 52 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 72.46 ± 1.02 | 34.48 ± 1.43 | 63.85 ± 0.88 | 24.66 ± 1.63 | 46.46 ± 1.36 | 86.17 ± 0.09 | 789.81 / 1,568.50 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 84.77 ± 0.53 | 18.25 ± 0.83 | 60.87 ± 1.22 | 11.36 ± 0.79 | 46.48 ± 1.31 | 93.34 ± 0.15 | 344.73 / 1,620.25 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 75.23 ± 0.63 | 42.35 ± 1.73 | 72.19 ± 1.80 | 22.78 ± 1.81 | 67.55 ± 1.29 | 80.91 ± 0.71 | 321.63 / 443.97 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 77.56 ± 0.28 | 30.01 ± 1.73 | 61.75 ± 2.46 | 14.93 ± 1.41 | 66.31 ± 1.21 | 82.42 ± 0.71 | 229.78 / 551.52 | — |

</details>


#### Income — Original features · DP ε≈1 · C=1 · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 78.55 ± 0.06 | 46.67 ± 1.08 | 76.74 ± 1.11 | 19.84 ± 1.05 | 77.54 ± 0.68 | 79.45 ± 0.57 | 9,319 / 10,741 | — |
| sex | Female | 18,506 (6,349/12,157) | 80.22 ± 0.15 | 31.07 ± 1.29 | 66.46 ± 2.10 | 12.59 ± 0.88 | 73.41 ± 0.76 | 83.32 ± 0.73 | 5,423 / 12,492 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 79.36 ± 0.10 | 43.42 ± 1.20 | 75.79 ± 1.45 | 17.81 ± 1.00 | 77.12 ± 0.66 | 81.11 ± 0.72 | 10,128 / 13,410 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.86 ± 0.34 | 31.64 ± 1.27 | 60.36 ± 1.34 | 15.33 ± 1.25 | 69.15 ± 1.25 | 78.99 ± 0.33 | 510 / 1,113 | — |
| race | [3] American Indian alone | 260 (67/193) | 80.15 ± 1.04 | 23.92 ± 1.62 | 57.91 ± 2.87 | 12.12 ± 1.54 | 62.48 ± 2.77 | 85.75 ± 0.77 | 58 / 191 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 76.00 ± 8.94 | 36.00 ± 8.94 | 60.00 ± 14.91 | 0.00 ± 0.00 | 100.00 ± 0.00 | 63.33 ± 7.45 | 1 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 79.79 ± 0.92 | 23.09 ± 1.73 | 56.36 ± 2.49 | 13.33 ± 1.63 | 55.47 ± 2.21 | 87.14 ± 0.50 | 21 / 72 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 77.33 ± 0.13 | 50.30 ± 1.66 | 79.16 ± 1.70 | 24.31 ± 1.64 | 74.60 ± 0.88 | 80.15 ± 0.95 | 3,170 / 3,139 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 80.85 ± 0.00 | 23.97 ± 1.90 | 56.80 ± 2.68 | 5.93 ± 1.47 | 84.22 ± 3.04 | 79.87 ± 0.72 | 29 / 106 | pred+<30 |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.69 ± 0.10 | 7.68 ± 0.46 | 25.97 ± 1.36 | 3.09 ± 0.24 | 67.84 ± 0.65 | 83.93 ± 0.22 | 326 / 4,096 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 81.32 ± 0.35 | 32.34 ± 1.31 | 69.04 ± 2.25 | 11.82 ± 0.80 | 76.58 ± 0.68 | 83.60 ± 0.88 | 497 / 1,075 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=1 · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.74 ± 0.08 | 51.61 ± 1.08 | 79.77 ± 1.09 | 22.34 ± 1.06 | 78.79 ± 0.57 | 78.71 ± 0.68 | 6,518 / 6,140 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 80.08 ± 0.15 | 33.95 ± 1.35 | 69.32 ± 2.05 | 13.78 ± 0.96 | 74.18 ± 0.77 | 83.14 ± 0.78 | 3,610 / 7,270 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 75.75 ± 0.66 | 36.77 ± 1.49 | 66.62 ± 1.15 | 18.73 ± 1.71 | 68.28 ± 1.59 | 80.13 ± 0.24 | 285 / 493 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 75.97 ± 0.31 | 26.87 ± 1.10 | 54.06 ± 1.57 | 12.28 ± 0.91 | 70.27 ± 1.06 | 78.08 ± 0.45 | 225 / 620 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 80.13 ± 1.39 | 27.25 ± 2.71 | 62.79 ± 4.35 | 12.83 ± 2.46 | 66.71 ± 3.68 | 85.27 ± 1.32 | 37 / 102 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 80.18 ± 0.90 | 19.46 ± 0.81 | 49.17 ± 3.49 | 11.26 ± 0.51 | 54.59 ± 2.24 | 86.36 ± 0.82 | 21 / 88 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 70.00 ± 11.18 | 20.00 ± 11.18 | 40.00 ± 22.36 | 0.00 ± 0.00 | 100.00 ± 0.00 [4/5] | 63.33 ± 7.45 | 0 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 76.89 ± 1.99 | 34.22 ± 1.99 | 72.73 ± 0.00 | 21.76 ± 2.63 | 52.08 ± 2.81 | 89.86 ± 0.32 | 15 / 28 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 82.31 ± 0.86 | 13.46 ± 1.92 | 40.00 ± 4.98 | 6.34 ± 1.34 | 63.10 ± 3.93 | 85.35 ± 0.94 | 6 / 44 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 77.99 ± 0.32 | 60.20 ± 1.49 | 85.39 ± 1.14 | 30.68 ± 1.92 | 76.55 ± 0.89 | 80.21 ± 0.81 | 1,907 / 1,241 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 76.69 ± 0.15 | 40.51 ± 1.85 | 71.02 ± 2.44 | 19.40 ± 1.45 | 71.72 ± 0.82 | 80.11 ± 1.05 | 1,263 / 1,898 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 80.00 ± 0.94 | 31.20 ± 3.35 | 64.00 ± 4.35 | 9.33 ± 2.90 | 82.39 ± 4.27 | 79.12 ± 1.51 | 19 / 50 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 81.82 ± 1.07 | 15.76 ± 0.83 | 46.00 ± 2.24 | 2.61 ± 0.97 | 88.55 ± 3.78 | 80.58 ± 0.71 | 10 / 55 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 78.24 ± 0.18 | 9.60 ± 0.59 | 25.73 ± 1.50 | 4.20 ± 0.30 | 67.19 ± 0.54 | 79.41 ± 0.28 | 222 / 2,198 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 88.13 ± 0.02 | 5.33 ± 0.32 | 26.50 ± 1.11 | 1.91 ± 0.19 | 69.27 ± 1.19 | 89.19 ± 0.13 | 101 / 1,896 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 81.20 ± 0.39 | 39.98 ± 1.25 | 76.73 ± 1.56 | 15.88 ± 1.14 | 76.03 ± 1.03 | 84.66 ± 0.73 | 310 / 471 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 81.44 ± 0.66 | 24.85 ± 1.41 | 59.77 ± 3.21 | 8.27 ± 0.57 | 77.44 ± 0.36 | 82.78 ± 1.05 | 187 / 604 | — |

</details>


#### Income — Original features · DP ε≈1 · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 78.47 ± 0.04 | 48.87 ± 0.28 | 78.99 ± 0.32 | 22.00 ± 0.24 | 76.20 ± 0.12 | 80.63 ± 0.19 | 10,030 / 10,473 | — |
| sex | Female | 18,506 (6,349/12,157) | 80.40 ± 0.05 | 33.30 ± 0.07 | 69.96 ± 0.11 | 14.16 ± 0.08 | 72.08 ± 0.11 | 84.55 ± 0.05 | 6,155 / 12,320 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 79.44 ± 0.05 | 45.71 ± 0.13 | 78.46 ± 0.15 | 19.79 ± 0.13 | 75.83 ± 0.09 | 82.48 ± 0.08 | 11,060 / 13,132 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.67 ± 0.21 | 34.34 ± 1.24 | 63.82 ± 1.99 | 17.59 ± 0.81 | 67.35 ± 0.34 | 80.04 ± 0.72 | 548 / 1,085 | — |
| race | [3] American Indian alone | 260 (67/193) | 80.46 ± 0.17 | 27.92 ± 0.93 | 66.27 ± 1.70 | 14.61 ± 0.68 | 61.17 ± 0.56 | 87.94 ± 0.46 | 70 / 184 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 80.00 ± 0.00 | 40.00 ± 0.00 | 66.67 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 79.79 ± 0.92 | 27.22 ± 0.92 | 65.45 ± 4.07 | 16.00 ± 0.00 | 54.50 ± 1.58 | 89.25 ± 1.12 | 25 / 70 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 77.17 ± 0.12 | 52.77 ± 0.19 | 81.59 ± 0.15 | 26.81 ± 0.27 | 73.27 ± 0.18 | 81.53 ± 0.11 | 3,468 / 3,099 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 80.28 ± 0.59 | 28.51 ± 1.69 | 62.40 ± 2.61 | 9.89 ± 1.35 | 77.68 ± 1.79 | 81.36 ± 0.89 | 38 / 97 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.82 ± 0.03 | 8.75 ± 0.41 | 28.97 ± 1.06 | 3.68 ± 0.25 | 66.37 ± 0.70 | 84.40 ± 0.16 | 364 / 4,050 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 81.54 ± 0.18 | 34.55 ± 0.21 | 72.44 ± 0.26 | 13.37 ± 0.27 | 75.18 ± 0.37 | 84.90 ± 0.12 | 557 / 1,057 | — |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.74 ± 0.04 | 53.80 ± 0.26 | 81.93 ± 0.26 | 24.57 ± 0.27 | 77.61 ± 0.14 | 80.06 ± 0.18 | 6,973 / 5,962 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 80.25 ± 0.08 | 36.35 ± 0.08 | 72.84 ± 0.06 | 15.53 ± 0.12 | 72.79 ± 0.15 | 84.50 ± 0.03 | 4,082 / 7,154 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 75.09 ± 0.06 | 39.56 ± 1.43 | 69.44 ± 1.93 | 21.50 ± 1.13 | 66.12 ± 0.56 | 80.98 ± 0.75 | 307 / 479 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 76.22 ± 0.38 | 29.47 ± 1.11 | 58.15 ± 2.11 | 14.09 ± 0.59 | 68.89 ± 0.28 | 79.30 ± 0.71 | 241 / 605 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 80.40 ± 0.56 | 33.69 ± 1.29 | 74.42 ± 1.64 | 17.17 ± 1.23 | 63.78 ± 1.26 | 88.87 ± 0.52 | 48 / 96 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 80.54 ± 0.81 | 20.18 ± 0.81 | 51.67 ± 3.73 | 11.49 ± 0.00 | 55.30 ± 1.84 | 86.91 ± 0.87 | 21 / 88 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 75.00 ± 0.00 | 25.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 1 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 74.67 ± 1.22 | 39.11 ± 1.22 | 78.18 ± 4.98 | 26.47 ± 0.00 | 48.82 ± 1.61 | 91.27 ± 1.81 | 17 / 27 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 84.23 ± 0.86 | 16.92 ± 0.86 | 52.73 ± 4.07 | 7.32 ± 0.00 | 65.83 ± 1.86 | 87.97 ± 0.90 | 8 / 43 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 77.57 ± 0.20 | 62.71 ± 0.07 | 87.32 ± 0.23 | 33.86 ± 0.19 | 75.14 ± 0.15 | 81.65 ± 0.31 | 2,056 / 1,220 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 76.78 ± 0.11 | 42.95 ± 0.37 | 74.12 ± 0.35 | 21.39 ± 0.39 | 70.56 ± 0.29 | 81.45 ± 0.14 | 1,412 / 1,875 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 79.47 ± 0.73 | 37.07 ± 1.74 | 70.67 ± 1.49 | 14.67 ± 1.99 | 76.33 ± 2.06 | 81.36 ± 0.51 | 27 / 45 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 81.21 ± 0.83 | 18.79 ± 2.30 | 50.00 ± 5.00 | 5.22 ± 1.19 | 80.82 ± 2.15 | 81.37 ± 1.35 | 11 / 52 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 78.42 ± 0.07 | 10.83 ± 0.53 | 28.57 ± 1.07 | 4.90 ± 0.36 | 66.12 ± 0.88 | 79.92 ± 0.18 | 245 / 2,171 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 88.18 ± 0.06 | 6.22 ± 0.28 | 29.86 ± 1.15 | 2.39 ± 0.15 | 66.90 ± 0.64 | 89.59 ± 0.14 | 119 / 1,879 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 80.92 ± 0.22 | 42.29 ± 0.24 | 79.31 ± 0.14 | 18.02 ± 0.37 | 74.27 ± 0.39 | 85.80 ± 0.09 | 337 / 461 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 82.15 ± 0.32 | 26.98 ± 0.22 | 64.17 ± 0.63 | 9.32 ± 0.27 | 76.58 ± 0.60 | 84.20 ± 0.25 | 220 / 596 | — |

</details>


#### Income — Original features · Poisson, clipped/no noise · C=1 · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 78.13 ± 0.12 | 42.06 ± 0.73 | 71.42 ± 0.88 | 15.88 ± 0.59 | 80.05 ± 0.40 | 76.74 ± 0.43 | 8,457.80 / 11,828.76 | — |
| sex | Female | 18,506 (6,349/12,157) | 79.89 ± 0.17 | 34.82 ± 0.71 | 71.44 ± 0.80 | 15.69 ± 0.66 | 70.40 ± 0.65 | 84.97 ± 0.26 | 6,264.18 / 11,960.87 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 78.81 ± 0.07 | 42.79 ± 0.74 | 74.44 ± 0.84 | 17.74 ± 0.67 | 76.86 ± 0.48 | 80.27 ± 0.39 | 10,124.53 / 13,754.22 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 76.30 ± 0.11 | 31.42 ± 1.28 | 60.65 ± 1.76 | 14.81 ± 1.01 | 69.98 ± 0.84 | 79.22 ± 0.55 | 499.55 / 1,118.42 | — |
| race | [3] American Indian alone | 260 (67/193) | 81.71 ± 0.26 | 22.29 ± 0.99 | 57.77 ± 2.18 | 9.98 ± 0.62 | 66.80 ± 0.73 | 86.00 ± 0.55 | 54.56 / 199.06 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 79.66 ± 0.11 | 39.88 ± 0.03 | 66.29 ± 0.12 | 0.28 ± 0.10 | 99.72 ± 0.10 | 66.35 ± 0.10 | 1.99 / 3.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 82.39 ± 0.97 | 23.65 ± 0.94 | 63.31 ± 0.10 | 12.01 ± 1.23 | 60.80 ± 2.47 | 89.10 ± 0.16 | 21.99 / 72.88 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 77.14 ± 0.15 | 49.57 ± 0.79 | 78.19 ± 0.73 | 23.80 ± 0.85 | 74.74 ± 0.52 | 79.51 ± 0.37 | 3,195.22 / 3,288.17 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 81.67 ± 0.57 | 23.53 ± 1.29 | 57.33 ± 2.08 | 4.96 ± 1.04 | 86.48 ± 2.21 | 80.22 ± 0.67 | 30.44 / 106.10 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.43 ± 0.08 | 6.92 ± 0.39 | 23.43 ± 1.07 | 2.78 ± 0.23 | 67.92 ± 1.03 | 83.52 ± 0.16 | 290.07 / 4,129.65 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 81.08 ± 0.21 | 31.58 ± 0.76 | 67.65 ± 1.25 | 11.42 ± 0.52 | 76.82 ± 0.53 | 83.05 ± 0.47 | 497.97 / 1,093.49 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=1 · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.05 ± 0.16 | 46.99 ± 0.74 | 74.57 ± 0.88 | 18.33 ± 0.61 | 80.88 ± 0.34 | 75.56 ± 0.50 | 5,969.44 / 6,829.81 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 79.68 ± 0.18 | 37.92 ± 0.75 | 74.23 ± 0.81 | 17.21 ± 0.72 | 71.11 ± 0.65 | 84.92 ± 0.29 | 4,155.09 / 6,924.41 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 76.55 ± 0.24 | 31.02 ± 1.51 | 60.05 ± 1.86 | 13.49 ± 1.32 | 72.95 ± 1.35 | 78.20 ± 0.55 | 235.73 / 540.18 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 76.07 ± 0.18 | 31.79 ± 1.06 | 61.26 ± 1.69 | 15.99 ± 0.75 | 67.28 ± 0.48 | 80.18 ± 0.56 | 263.82 / 578.24 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 82.28 ± 0.37 | 21.35 ± 0.56 | 56.28 ± 1.02 | 7.18 ± 0.53 | 76.10 ± 1.25 | 83.96 ± 0.29 | 31 / 116.01 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 80.95 ± 1.00 | 23.56 ± 1.62 | 60.42 ± 5.24 | 13.38 ± 0.92 | 55.43 ± 1.95 | 88.83 ± 1.26 | 23.56 / 83.04 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 74.57 ± 0.14 | 24.86 ± 0.04 | 49.43 ± 0.18 | 0.28 ± 0.10 | 99.43 ± 0.20 | 66.35 ± 0.10 | 0.99 / 3.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 80.45 ± 1.85 | 30.66 ± 1.85 | 72.73 ± 0.00 | 17.05 ± 2.45 | 58.15 ± 3.45 | 90.38 ± 0.26 | 13 / 30.01 | Y+<30; pred+<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 84.07 ± 0.41 | 17.58 ± 0.37 | 53.90 ± 0.20 | 7.84 ± 0.49 | 64.87 ± 1.44 | 88.17 ± 0.09 | 8.99 / 42.53 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 78.18 ± 0.19 | 54.77 ± 0.79 | 80.54 ± 0.85 | 24.58 ± 0.75 | 79.35 ± 0.35 | 76.79 ± 0.62 | 1,760.63 / 1,464.76 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 76.11 ± 0.35 | 44.43 ± 0.78 | 75.12 ± 0.59 | 23.21 ± 0.94 | 69.13 ± 0.73 | 81.69 ± 0.20 | 1,434.59 / 1,823.41 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 80.53 ± 0.71 | 24.28 ± 1.11 | 56.01 ± 1.49 | 3.13 ± 1.19 | 92.35 ± 2.60 | 76.76 ± 0.54 | 17 / 55.98 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 82.97 ± 0.91 | 22.68 ± 1.64 | 59.32 ± 3.62 | 6.75 ± 1.06 | 79.34 ± 2.31 | 84.07 ± 1.11 | 13.44 / 50.10 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 77.87 ± 0.11 | 6.89 ± 0.45 | 19.61 ± 1.03 | 2.64 ± 0.27 | 71.34 ± 1.26 | 78.36 ± 0.18 | 157.91 / 2,266.27 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 87.99 ± 0.09 | 6.95 ± 0.32 | 31.81 ± 1.21 | 2.92 ± 0.20 | 63.79 ± 0.91 | 89.80 ± 0.15 | 132.07 / 1,863.38 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 80.41 ± 0.34 | 34.72 ± 0.84 | 69.10 ± 1.35 | 12.18 ± 0.60 | 78.83 ± 0.60 | 81.26 ± 0.59 | 271.09 / 515.54 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 81.73 ± 0.11 | 28.51 ± 0.72 | 65.90 ± 1.16 | 10.75 ± 0.51 | 74.43 ± 0.60 | 84.65 ± 0.37 | 226.88 / 577.95 | — |

</details>


#### Income — Original features · Poisson, clipped/no noise · C=1 · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 72.63 ± 0.12 | 44.35 ± 2.33 | 68.01 ± 2.58 | 23.24 ± 2.10 | 72.35 ± 1.11 | 72.93 ± 1.01 | 8,337.20 / 11,102.27 | — |
| sex | Female | 18,506 (6,349/12,157) | 75.95 ± 0.12 | 30.16 ± 2.43 | 58.90 ± 3.67 | 15.15 ± 1.78 | 67.09 ± 1.32 | 79.84 ± 1.07 | 4,833.45 / 12,524.69 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 73.54 ± 0.27 | 39.10 ± 2.41 | 64.30 ± 3.03 | 19.16 ± 1.92 | 72.70 ± 1.12 | 74.14 ± 1.13 | 8,510.94 / 14,295.93 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.17 ± 0.25 | 34.16 ± 2.74 | 62.87 ± 3.50 | 17.84 ± 2.31 | 66.81 ± 1.81 | 79.60 ± 1.03 | 493.58 / 1,068.57 | — |
| race | [3] American Indian alone | 260 (67/193) | 80.69 ± 0.63 | 27.85 ± 1.04 | 66.57 ± 2.91 | 14.40 ± 0.57 | 61.60 ± 0.97 | 88.07 ± 0.88 | 69 / 185 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 80.00 ± 0.00 | 40.00 ± 0.00 | 66.67 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 80.41 ± 0.00 | 27.01 ± 1.84 | 66.36 ± 4.07 | 15.47 ± 1.19 | 55.75 ± 0.43 | 89.57 ± 0.97 | 23 / 70 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 72.99 ± 0.51 | 40.83 ± 2.52 | 64.59 ± 3.19 | 19.43 ± 1.93 | 75.01 ± 1.00 | 71.68 ± 1.29 | 2,416.43 / 3,771.22 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 79.43 ± 0.71 | 29.36 ± 1.38 | 62.40 ± 1.67 | 11.21 ± 1.43 | 75.43 ± 2.06 | 81.13 ± 0.55 | 39 / 97 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 77.77 ± 1.09 | 27.70 ± 2.10 | 63.64 ± 2.55 | 18.69 ± 1.99 | 46.15 ± 1.81 | 89.93 ± 0.41 | 1,078.34 / 3,136.57 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 76.39 ± 0.52 | 36.70 ± 2.36 | 68.25 ± 2.74 | 19.06 ± 2.18 | 66.78 ± 1.79 | 82.04 ± 0.86 | 531.36 / 994.66 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=1 · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 72.11 ± 0.38 | 45.41 ± 2.37 | 67.19 ± 2.69 | 22.78 ± 2.03 | 75.45 ± 0.96 | 69.41 ± 1.14 | 5,394.86 / 6,859.60 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 75.18 ± 0.15 | 31.79 ± 2.47 | 59.60 ± 3.59 | 15.93 ± 1.83 | 68.17 ± 1.28 | 78.52 ± 1.10 | 3,116.08 / 7,436.33 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 74.90 ± 0.49 | 39.04 ± 2.54 | 68.51 ± 2.85 | 21.25 ± 2.38 | 66.16 ± 1.73 | 80.58 ± 0.92 | 280.21 / 480.00 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 75.42 ± 0.13 | 29.60 ± 2.93 | 57.20 ± 4.20 | 14.80 ± 2.26 | 67.61 ± 1.97 | 78.81 ± 1.15 | 213.37 / 588.57 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 80.67 ± 0.56 | 33.42 ± 1.60 | 74.42 ± 3.29 | 16.79 ± 1.03 | 64.27 ± 0.86 | 88.93 ± 1.16 | 46 / 97 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 80.72 ± 0.81 | 20.36 ± 0.81 | 52.50 ± 3.73 | 11.49 ± 0.00 | 55.69 ± 1.85 | 87.11 ± 0.87 | 21 / 88 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 75.00 ± 0.00 | 25.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 1 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 76.00 ± 0.99 | 38.67 ± 2.98 | 80.00 ± 4.07 | 25.29 ± 2.63 | 50.67 ± 1.49 | 92.07 ± 1.16 | 15 / 27 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 84.23 ± 0.86 | 16.92 ± 0.86 | 52.73 ± 4.07 | 7.32 ± 0.00 | 65.83 ± 1.86 | 87.97 ± 0.90 | 8 / 43 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 73.26 ± 0.49 | 49.45 ± 2.34 | 71.05 ± 2.60 | 24.14 ± 2.05 | 77.56 ± 0.89 | 69.14 ± 1.29 | 1,492.98 / 1,599.08 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 72.73 ± 0.53 | 32.30 ± 2.71 | 56.15 ± 3.96 | 15.81 ± 1.85 | 71.14 ± 1.04 | 73.56 ± 1.28 | 923.44 / 2,172.14 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 77.87 ± 1.19 | 37.60 ± 1.98 | 69.33 ± 1.49 | 16.44 ± 2.53 | 73.87 ± 2.69 | 80.35 ± 0.55 | 26 / 45 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 81.21 ± 0.83 | 20.00 ± 1.27 | 52.00 ± 2.74 | 6.09 ± 0.97 | 78.86 ± 2.63 | 81.83 ± 0.80 | 12 / 52 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 72.25 ± 1.38 | 35.04 ± 2.30 | 64.55 ± 1.90 | 25.17 ± 2.45 | 46.26 ± 1.85 | 86.33 ± 0.26 | 761.53 / 1,547.92 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 84.49 ± 0.79 | 18.75 ± 1.90 | 61.63 ± 4.02 | 11.81 ± 1.56 | 45.91 ± 1.79 | 93.43 ± 0.53 | 316.81 / 1,588.65 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 75.24 ± 0.87 | 42.88 ± 2.27 | 72.87 ± 1.97 | 23.21 ± 2.53 | 67.38 ± 1.95 | 81.21 ± 0.66 | 313.62 / 443.66 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 77.52 ± 0.23 | 30.65 ± 2.46 | 62.68 ± 3.71 | 15.44 ± 1.89 | 65.95 ± 1.55 | 82.71 ± 1.07 | 217.74 / 551.00 | — |

</details>


#### Income — Original features · Poisson, clipped/no noise · C=1 · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 78.59 ± 0.09 | 45.79 ± 0.72 | 75.85 ± 0.75 | 18.98 ± 0.71 | 78.10 ± 0.48 | 79.00 ± 0.37 | 9,241 / 11,035 | — |
| sex | Female | 18,506 (6,349/12,157) | 80.13 ± 0.10 | 30.14 ± 0.69 | 64.97 ± 1.14 | 11.95 ± 0.47 | 73.97 ± 0.42 | 82.80 ± 0.39 | 5,432 / 12,753 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 79.30 ± 0.08 | 42.52 ± 0.75 | 74.70 ± 0.92 | 17.05 ± 0.63 | 77.62 ± 0.43 | 80.56 ± 0.45 | 10,092 / 13,724 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.97 ± 0.14 | 30.54 ± 0.73 | 58.98 ± 1.04 | 14.37 ± 0.57 | 69.99 ± 0.50 | 78.61 ± 0.33 | 494 / 1,156 | — |
| race | [3] American Indian alone | 260 (67/193) | 80.77 ± 0.90 | 22.08 ± 2.05 | 55.52 ± 2.87 | 10.47 ± 1.88 | 65.02 ± 3.15 | 85.30 ± 0.62 | 52 / 195 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 76.00 ± 8.94 | 36.00 ± 8.94 | 60.00 ± 14.91 | 0.00 ± 0.00 | 100.00 ± 0.00 | 63.33 ± 7.45 | 1 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 80.41 ± 0.73 | 22.47 ± 0.86 | 56.36 ± 2.49 | 12.53 ± 0.73 | 56.89 ± 1.63 | 87.24 ± 0.63 | 21 / 74 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 77.42 ± 0.08 | 49.15 ± 0.95 | 78.04 ± 0.97 | 23.13 ± 0.93 | 75.25 ± 0.52 | 79.55 ± 0.52 | 3,159 / 3,278 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 81.28 ± 0.95 | 22.98 ± 1.55 | 56.00 ± 2.83 | 4.84 ± 1.25 | 86.53 ± 2.81 | 79.75 ± 0.95 | 29 / 106 | pred+<30 |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.65 ± 0.08 | 7.21 ± 0.27 | 24.70 ± 0.52 | 2.83 ± 0.21 | 68.69 ± 1.18 | 83.74 ± 0.07 | 306 / 4,126 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 81.07 ± 0.28 | 31.60 ± 0.73 | 67.66 ± 1.34 | 11.43 ± 0.43 | 76.80 ± 0.40 | 83.05 ± 0.52 | 493 / 1,098 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=1 · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.71 ± 0.10 | 50.75 ± 0.75 | 78.90 ± 0.77 | 21.48 ± 0.75 | 79.25 ± 0.42 | 78.18 ± 0.46 | 6,473 / 6,307 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 79.98 ± 0.11 | 33.00 ± 0.77 | 67.87 ± 1.19 | 13.11 ± 0.54 | 74.71 ± 0.44 | 82.59 ± 0.45 | 3,619 / 7,417 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 76.22 ± 0.27 | 35.56 ± 0.91 | 65.64 ± 1.02 | 17.39 ± 0.88 | 69.53 ± 0.80 | 79.93 ± 0.33 | 279 / 516 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 75.74 ± 0.19 | 25.85 ± 0.64 | 52.28 ± 1.11 | 11.68 ± 0.42 | 70.59 ± 0.41 | 77.53 ± 0.33 | 215 / 639 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 80.81 ± 1.02 | 24.97 ± 2.57 | 60.00 ± 3.45 | 10.75 ± 2.37 | 69.62 ± 3.61 | 84.64 ± 0.87 | 34 / 106 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 80.72 ± 1.03 | 18.20 ± 1.48 | 47.50 ± 2.28 | 10.11 ± 1.50 | 56.62 ± 3.33 | 86.13 ± 0.46 | 18 / 89 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 70.00 ± 11.18 | 20.00 ± 11.18 | 40.00 ± 22.36 | 0.00 ± 0.00 | 100.00 ± 0.00 [4/5] | 63.33 ± 7.45 | 0 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 77.78 ± 0.00 | 33.33 ± 0.00 | 72.73 ± 0.00 | 20.59 ± 0.00 | 53.33 ± 0.00 | 90.00 ± 0.00 | 15 / 30 | Y+<30; pred+<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 82.69 ± 1.36 | 13.08 ± 1.61 | 40.00 ± 4.98 | 5.85 ± 1.34 | 64.88 ± 5.36 | 85.41 ± 1.03 | 6 / 44 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 78.23 ± 0.15 | 59.21 ± 0.98 | 84.70 ± 0.80 | 29.34 ± 1.21 | 77.19 ± 0.56 | 79.77 ± 0.56 | 1,895 / 1,304 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 76.63 ± 0.16 | 39.20 ± 0.94 | 69.36 ± 1.23 | 18.35 ± 0.75 | 72.34 ± 0.49 | 79.40 ± 0.52 | 1,264 / 1,974 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 80.53 ± 1.52 | 29.60 ± 2.89 | 62.67 ± 4.35 | 7.56 ± 2.53 | 84.92 ± 3.90 | 78.83 ± 1.71 | 19 / 50 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 82.12 ± 0.68 | 15.45 ± 0.68 | 46.00 ± 2.24 | 2.17 ± 0.00 | 90.18 ± 0.41 | 80.65 ± 0.65 | 10 / 55 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 78.14 ± 0.09 | 8.96 ± 0.39 | 24.27 ± 0.74 | 3.85 ± 0.29 | 67.88 ± 1.06 | 79.15 ± 0.12 | 207 / 2,221 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 88.15 ± 0.13 | 5.07 ± 0.13 | 25.64 ± 0.16 | 1.74 ± 0.15 | 70.43 ± 1.77 | 89.09 ± 0.03 | 99 / 1,905 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 81.12 ± 0.39 | 39.25 ± 0.64 | 75.72 ± 0.98 | 15.34 ± 0.59 | 76.40 ± 0.63 | 84.18 ± 0.50 | 307 / 483 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 81.02 ± 0.47 | 24.10 ± 0.92 | 57.95 ± 2.13 | 8.02 ± 0.37 | 77.43 ± 0.37 | 82.17 ± 0.69 | 186 / 614 | — |

</details>


#### Income — Original features · Poisson, clipped/no noise · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 78.48 ± 0.05 | 48.70 ± 0.30 | 78.83 ± 0.33 | 21.83 ± 0.28 | 76.31 ± 0.16 | 80.54 ± 0.19 | 9,982 / 10,535 | — |
| sex | Female | 18,506 (6,349/12,157) | 80.36 ± 0.04 | 33.04 ± 0.12 | 69.53 ± 0.18 | 13.99 ± 0.09 | 72.19 ± 0.09 | 84.39 ± 0.07 | 6,089 / 12,365 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 79.42 ± 0.03 | 45.48 ± 0.21 | 78.17 ± 0.22 | 19.60 ± 0.21 | 75.94 ± 0.14 | 82.32 ± 0.11 | 10,972 / 13,186 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 75.65 ± 0.18 | 34.27 ± 0.68 | 63.68 ± 1.00 | 17.55 ± 0.54 | 67.34 ± 0.41 | 79.98 ± 0.35 | 560 / 1,092 | — |
| race | [3] American Indian alone | 260 (67/193) | 80.69 ± 0.63 | 27.85 ± 1.04 | 66.57 ± 2.91 | 14.40 ± 0.57 | 61.60 ± 0.97 | 88.07 ± 0.88 | 69 / 185 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 80.00 ± 0.00 | 40.00 ± 0.00 | 66.67 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 2 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 80.41 ± 0.00 | 27.01 ± 1.84 | 66.36 ± 4.07 | 15.47 ± 1.19 | 55.75 ± 0.43 | 89.57 ± 0.97 | 23 / 70 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 77.21 ± 0.14 | 52.47 ± 0.31 | 81.32 ± 0.35 | 26.49 ± 0.33 | 73.44 ± 0.20 | 81.38 ± 0.24 | 3,439 / 3,114 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 79.43 ± 0.71 | 29.36 ± 1.38 | 62.40 ± 1.67 | 11.21 ± 1.43 | 75.43 ± 2.06 | 81.13 ± 0.55 | 39 / 97 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.80 ± 0.09 | 8.62 ± 0.26 | 28.59 ± 0.81 | 3.62 ± 0.13 | 66.46 ± 0.42 | 84.34 ± 0.13 | 366 / 4,064 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 81.58 ± 0.16 | 34.49 ± 0.20 | 72.41 ± 0.20 | 13.29 ± 0.26 | 75.28 ± 0.35 | 84.89 ± 0.09 | 556 / 1,059 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 78.75 ± 0.05 | 53.62 ± 0.32 | 81.76 ± 0.29 | 24.38 ± 0.35 | 77.71 ± 0.19 | 79.96 ± 0.18 | 6,928 / 6,004 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 80.18 ± 0.03 | 36.05 ± 0.11 | 72.35 ± 0.15 | 15.35 ± 0.10 | 72.89 ± 0.09 | 84.30 ± 0.06 | 4,044 / 7,182 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 75.23 ± 0.28 | 39.51 ± 0.85 | 69.57 ± 1.02 | 21.35 ± 0.81 | 66.32 ± 0.60 | 81.06 ± 0.39 | 310 / 483 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 76.04 ± 0.27 | 29.38 ± 0.58 | 57.76 ± 1.09 | 14.16 ± 0.38 | 68.63 ± 0.40 | 79.12 ± 0.38 | 250 / 607 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 80.67 ± 0.56 | 33.42 ± 1.60 | 74.42 ± 3.29 | 16.79 ± 1.03 | 64.27 ± 0.86 | 88.93 ± 1.16 | 46 / 97 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 80.72 ± 0.81 | 20.36 ± 0.81 | 52.50 ± 3.73 | 11.49 ± 0.00 | 55.69 ± 1.85 | 87.11 ± 0.87 | 21 / 88 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 75.00 ± 0.00 | 25.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 66.67 ± 0.00 | 1 / 3 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 76.00 ± 0.99 | 38.67 ± 2.98 | 80.00 ± 4.07 | 25.29 ± 2.63 | 50.67 ± 1.49 | 92.07 ± 1.16 | 15 / 27 | Y+<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 84.23 ± 0.86 | 16.92 ± 0.86 | 52.73 ± 4.07 | 7.32 ± 0.00 | 65.83 ± 1.86 | 87.97 ± 0.90 | 8 / 43 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 77.62 ± 0.26 | 62.49 ± 0.41 | 87.17 ± 0.39 | 33.57 ± 0.59 | 75.27 ± 0.30 | 81.55 ± 0.41 | 2,033 / 1,217 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 76.81 ± 0.12 | 42.57 ± 0.23 | 73.69 ± 0.31 | 21.04 ± 0.22 | 70.78 ± 0.18 | 81.27 ± 0.16 | 1,404 / 1,897 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 77.87 ± 1.19 | 37.60 ± 1.98 | 69.33 ± 1.49 | 16.44 ± 2.53 | 73.87 ± 2.69 | 80.35 ± 0.55 | 26 / 45 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 81.21 ± 0.83 | 20.00 ± 1.27 | 52.00 ± 2.74 | 6.09 ± 0.97 | 78.86 ± 2.63 | 81.83 ± 0.80 | 12 / 52 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 78.38 ± 0.17 | 10.70 ± 0.32 | 28.21 ± 0.84 | 4.85 ± 0.20 | 66.06 ± 0.72 | 79.85 ± 0.17 | 249 / 2,180 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 88.18 ± 0.10 | 6.09 ± 0.21 | 29.43 ± 1.09 | 2.31 ± 0.07 | 67.32 ± 0.40 | 89.54 ± 0.14 | 117 / 1,884 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 81.00 ± 0.21 | 42.17 ± 0.21 | 79.25 ± 0.22 | 17.86 ± 0.31 | 74.43 ± 0.34 | 85.79 ± 0.14 | 337 / 462 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 82.15 ± 0.18 | 26.98 ± 0.20 | 64.17 ± 0.34 | 9.32 ± 0.23 | 76.58 ± 0.45 | 84.20 ± 0.13 | 219 / 597 | — |

</details>


#### Income — Original features · Poisson, unclipped · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 81.20 ± 0.21 | 42.76 ± 1.40 | 75.41 ± 1.70 | 13.64 ± 1.15 | 83.17 ± 0.86 | 79.77 ± 0.90 | 8,443.15 / 11,397.74 | — |
| sex | Female | 18,506 (6,349/12,157) | 82.64 ± 0.15 | 35.36 ± 1.28 | 76.23 ± 1.66 | 14.02 ± 1.08 | 73.99 ± 1.06 | 87.40 ± 0.63 | 6,228.67 / 11,622.94 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 81.45 ± 0.05 | 43.55 ± 1.66 | 78.29 ± 1.89 | 16.05 ± 1.48 | 79.45 ± 1.11 | 83.04 ± 0.98 | 10,013.87 / 13,134.28 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 79.53 ± 0.16 | 29.99 ± 0.90 | 63.13 ± 1.36 | 11.16 ± 0.66 | 76.29 ± 0.71 | 80.92 ± 0.46 | 483.82 / 1,155.58 | — |
| race | [3] American Indian alone | 260 (67/193) | 84.18 ± 0.69 | 18.61 ± 1.62 | 55.41 ± 2.94 | 5.83 ± 1.33 | 76.96 ± 3.65 | 85.89 ± 0.69 | 42.57 / 206.12 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 99.11 ± 0.31 | 59.34 ± 0.30 | 98.71 ± 0.51 | 0.28 ± 0.02 | 99.81 ± 0.02 | 98.10 ± 0.73 | 2.94 / 2.02 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 82.92 ± 1.11 | 16.04 ± 1.04 | 47.72 ± 3.67 | 6.75 ± 0.88 | 67.49 ± 3.38 | 85.88 ± 0.87 | 14.23 / 80.23 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 81.51 ± 0.13 | 47.72 ± 1.25 | 80.84 ± 1.33 | 17.89 ± 1.19 | 80.29 ± 0.80 | 82.65 ± 0.80 | 3,061.03 / 3,337.36 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 83.44 ± 0.14 | 22.97 ± 1.16 | 59.04 ± 1.61 | 3.16 ± 0.93 | 91.22 ± 2.07 | 81.15 ± 0.47 | 30.83 / 105.96 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 84.67 ± 0.12 | 11.26 ± 0.58 | 39.85 ± 1.72 | 4.09 ± 0.30 | 70.97 ± 0.70 | 86.42 ± 0.30 | 469.25 / 3,934.70 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 83.97 ± 0.40 | 33.40 ± 1.12 | 74.21 ± 1.72 | 10.58 ± 0.89 | 79.71 ± 1.12 | 86.12 ± 0.70 | 512.32 / 1,062.09 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, unclipped · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 81.06 ± 0.25 | 47.88 ± 1.70 | 78.39 ± 1.89 | 16.17 ± 1.51 | 83.47 ± 0.96 | 78.90 ± 1.16 | 5,936.34 / 6,467.83 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 81.90 ± 0.24 | 38.54 ± 1.62 | 78.15 ± 1.90 | 15.95 ± 1.46 | 73.69 ± 1.32 | 87.10 ± 0.79 | 4,077.52 / 6,666.44 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 79.90 ± 0.39 | 29.51 ± 0.99 | 62.49 ± 1.72 | 9.59 ± 0.62 | 79.75 ± 0.72 | 79.97 ± 0.64 | 230.15 / 559.99 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 79.18 ± 0.13 | 30.43 ± 0.83 | 63.77 ± 1.03 | 12.56 ± 0.73 | 73.17 ± 0.84 | 81.82 ± 0.30 | 253.67 / 595.60 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 83.36 ± 0.56 | 19.20 ± 1.21 | 54.43 ± 2.63 | 4.91 ± 0.78 | 81.89 ± 2.01 | 83.73 ± 0.72 | 26.05 / 118.00 | pred+<30 |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 85.29 ± 1.28 | 17.81 ± 2.32 | 57.16 ± 4.29 | 6.96 ± 2.08 | 69.91 ± 6.00 | 88.74 ± 0.90 | 16.53 / 88.13 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 98.89 ± 0.39 | 49.17 ± 0.38 | 98.06 ± 0.77 | 0.28 ± 0.02 | 99.71 ± 0.03 | 98.10 ± 0.73 | 1.94 / 2.02 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 81.77 ± 0.98 | 13.34 ± 2.17 | 40.00 ± 4.83 | 4.72 ± 1.59 | 73.84 ± 5.83 | 83.09 ± 1.01 | 5.01 / 38.00 | Y+<30; pred+<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 83.92 ± 1.46 | 18.38 ± 0.80 | 55.44 ± 3.14 | 8.44 ± 1.23 | 63.89 ± 4.19 | 88.45 ± 0.81 | 9.04 / 42.05 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 81.64 ± 0.12 | 52.57 ± 1.31 | 81.69 ± 1.25 | 18.43 ± 1.40 | 83.88 ± 0.82 | 79.19 ± 0.86 | 1,680.10 / 1,500.96 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 81.38 ± 0.18 | 42.93 ± 1.20 | 79.73 ± 1.43 | 17.48 ± 1.06 | 75.95 ± 0.79 | 85.49 ± 0.73 | 1,380.93 / 1,836.40 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 80.00 ± 0.93 | 22.67 ± 0.92 | 53.34 ± 2.31 | 2.23 ± 0.01 | 94.10 ± 0.27 | 75.87 ± 0.91 | 16.04 / 57.01 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 87.35 ± 1.13 | 23.32 ± 1.77 | 67.60 ± 2.45 | 4.07 ± 1.84 | 88.10 ± 4.42 | 87.20 ± 0.75 | 13.83 / 48.95 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 80.76 ± 0.26 | 11.73 ± 0.70 | 35.02 ± 1.90 | 3.94 ± 0.30 | 74.82 ± 0.48 | 81.55 ± 0.39 | 262.18 / 2,147.34 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 89.45 ± 0.15 | 10.68 ± 0.48 | 50.44 ± 1.51 | 4.24 ± 0.34 | 65.82 ± 1.24 | 92.28 ± 0.20 | 202.50 / 1,786.73 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 84.11 ± 0.53 | 35.62 ± 1.27 | 74.90 ± 1.76 | 9.86 ± 1.13 | 83.31 ± 1.43 | 84.57 ± 0.80 | 269.15 / 506.99 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 83.83 ± 0.32 | 31.22 ± 1.00 | 73.38 ± 1.73 | 11.20 ± 0.72 | 75.69 ± 0.87 | 87.54 ± 0.63 | 243.17 / 555.10 | — |

</details>


#### Income — Original features · Poisson, unclipped · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 76.11 ± 0.26 | 41.53 ± 2.90 | 68.71 ± 3.24 | 17.30 ± 2.60 | 78.09 ± 1.83 | 74.82 ± 1.35 | 7,805.82 / 11,454.08 | — |
| sex | Female | 18,506 (6,349/12,157) | 79.23 ± 0.14 | 28.44 ± 2.61 | 61.18 ± 3.98 | 11.35 ± 1.90 | 73.94 ± 2.06 | 81.42 ± 1.22 | 4,722.93 / 12,769.95 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 76.67 ± 0.29 | 37.33 ± 2.83 | 65.85 ± 3.49 | 14.77 ± 2.32 | 78.03 ± 1.87 | 75.98 ± 1.36 | 8,216.00 / 14,596.98 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 79.61 ± 0.56 | 29.17 ± 2.08 | 62.11 ± 3.60 | 10.45 ± 1.24 | 77.22 ± 1.13 | 80.65 ± 1.27 | 448.85 / 1,148.53 | — |
| race | [3] American Indian alone | 260 (67/193) | 85.00 ± 0.67 | 20.15 ± 1.80 | 60.00 ± 3.24 | 6.32 ± 1.44 | 76.93 ± 3.37 | 87.10 ± 0.77 | 46 / 203 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 100.00 ± 0.00 | 60.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 84.54 ± 1.63 | 20.00 ± 1.18 | 60.00 ± 5.93 | 8.27 ± 0.60 | 67.93 ± 3.21 | 88.68 ± 1.53 | 18 / 76 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 76.44 ± 0.71 | 38.63 ± 2.79 | 65.90 ± 3.68 | 14.07 ± 2.01 | 80.92 ± 1.41 | 73.73 ± 1.62 | 2,319.66 / 3,907.27 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 85.53 ± 1.19 | 27.23 ± 1.85 | 68.00 ± 4.00 | 4.84 ± 0.98 | 88.60 ± 1.88 | 84.43 ± 1.55 | 34 / 101 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 81.95 ± 1.24 | 24.32 ± 2.58 | 65.66 ± 3.37 | 13.97 ± 2.38 | 54.36 ± 3.10 | 90.92 ± 0.58 | 942.04 / 3,263.33 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 79.36 ± 0.40 | 32.91 ± 2.57 | 67.11 ± 3.41 | 13.80 ± 2.15 | 73.25 ± 2.21 | 82.45 ± 1.16 | 482.20 / 1,045.28 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, unclipped · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 75.24 ± 0.37 | 43.66 ± 2.96 | 68.54 ± 3.22 | 17.80 ± 2.71 | 80.10 ± 1.74 | 71.60 ± 1.40 | 5,190.92 / 6,943.73 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 78.33 ± 0.21 | 30.01 ± 2.76 | 61.48 ± 4.02 | 12.06 ± 2.04 | 74.56 ± 2.07 | 80.05 ± 1.29 | 3,025.08 / 7,582.93 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 80.22 ± 0.43 | 33.43 ± 2.48 | 68.13 ± 3.64 | 12.47 ± 1.82 | 76.83 ± 1.70 | 82.01 ± 1.40 | 246.91 / 513.30 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 79.03 ± 0.72 | 25.19 ± 1.92 | 56.04 ± 3.75 | 8.64 ± 0.96 | 77.72 ± 0.86 | 79.51 ± 1.22 | 199.89 / 633.36 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 84.56 ± 0.67 | 23.36 ± 1.92 | 63.72 ± 4.22 | 6.98 ± 1.08 | 78.83 ± 1.67 | 86.36 ± 1.25 | 31 / 111 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 85.59 ± 1.42 | 15.86 ± 1.87 | 53.33 ± 1.86 | 5.52 ± 2.06 | 73.38 ± 7.10 | 88.01 ± 0.34 | 15 / 91 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 86.67 ± 2.22 | 24.44 ± 2.22 | 72.73 ± 9.09 | 8.82 ± 0.00 | 72.55 ± 2.50 | 91.24 ± 2.68 | 10 / 33 | Y+<30; pred+<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 82.69 ± 1.36 | 16.15 ± 1.05 | 47.27 ± 4.07 | 7.80 ± 1.09 | 61.94 ± 4.00 | 86.70 ± 0.94 | 8 / 43 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 75.91 ± 0.70 | 46.02 ± 2.80 | 70.32 ± 3.19 | 17.53 ± 2.38 | 82.52 ± 1.37 | 70.40 ± 1.63 | 1,386.63 / 1,689.31 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 76.96 ± 0.74 | 31.32 ± 2.88 | 60.13 ± 4.42 | 11.40 ± 1.82 | 78.60 ± 1.51 | 76.32 ± 1.62 | 933.03 / 2,181.96 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 84.27 ± 1.46 | 32.27 ± 3.04 | 70.67 ± 4.94 | 6.67 ± 2.22 | 87.79 ± 3.19 | 82.75 ± 2.18 | 21 / 48 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 86.97 ± 1.36 | 21.52 ± 2.71 | 64.00 ± 5.48 | 3.04 ± 1.94 | 90.52 ± 4.59 | 86.14 ± 1.70 | 13 / 49 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 77.84 ± 1.19 | 29.76 ± 3.14 | 65.15 ± 3.94 | 17.92 ± 2.88 | 55.09 ± 2.58 | 87.60 ± 0.84 | 631.75 / 1,642.88 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 86.96 ± 1.40 | 17.71 ± 2.08 | 66.77 ± 2.53 | 9.77 ± 2.02 | 52.91 ± 4.36 | 94.38 ± 0.29 | 310.29 / 1,608.61 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 78.52 ± 0.67 | 37.96 ± 2.89 | 70.81 ± 3.05 | 16.42 ± 2.83 | 74.03 ± 2.67 | 81.41 ± 1.11 | 273.60 / 471.86 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 80.18 ± 0.35 | 27.97 ± 2.35 | 62.65 ± 4.00 | 11.50 ± 1.60 | 72.22 ± 1.64 | 83.34 ± 1.24 | 208.60 / 573.42 | — |

</details>


#### Income — Original features · Poisson, unclipped · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 81.49 ± 0.10 | 47.57 ± 1.49 | 80.81 ± 1.57 | 17.91 ± 1.42 | 80.12 ± 0.95 | 82.77 ± 0.92 | 9,396 / 10,423 | — |
| sex | Female | 18,506 (6,349/12,157) | 83.28 ± 0.09 | 32.77 ± 1.55 | 73.38 ± 2.37 | 11.56 ± 1.13 | 76.88 ± 1.22 | 86.43 ± 0.88 | 5,579 / 12,204 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 81.98 ± 0.06 | 45.02 ± 1.26 | 80.55 ± 1.47 | 16.90 ± 1.10 | 79.07 ± 0.80 | 84.39 ± 0.80 | 10,403 / 13,089 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 79.96 ± 0.55 | 30.79 ± 2.37 | 64.84 ± 3.84 | 11.44 ± 1.59 | 76.39 ± 1.47 | 81.63 ± 1.38 | 463 / 1,107 | — |
| race | [3] American Indian alone | 260 (67/193) | 84.92 ± 0.74 | 19.77 ± 1.86 | 59.10 ± 3.44 | 6.11 ± 1.48 | 77.29 ± 3.68 | 86.88 ± 0.82 | 44 / 203 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 100.00 ± 0.00 | 60.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 83.92 ± 1.73 | 18.97 ± 2.01 | 56.36 ± 7.61 | 8.00 ± 0.94 | 67.29 ± 3.33 | 87.82 ± 1.88 | 16 / 76 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 81.81 ± 0.13 | 48.63 ± 2.31 | 82.11 ± 2.38 | 18.47 ± 2.25 | 80.08 ± 1.52 | 83.55 ± 1.42 | 2,974 / 3,221 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 84.26 ± 2.15 | 25.67 ± 3.03 | 64.00 ± 6.93 | 4.62 ± 1.43 | 88.51 ± 2.64 | 82.90 ± 2.59 | 30 / 100 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 85.13 ± 0.09 | 12.33 ± 0.93 | 43.67 ± 2.26 | 4.48 ± 0.61 | 71.05 ± 1.66 | 87.13 ± 0.38 | 510 / 3,847 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 83.82 ± 0.53 | 34.86 ± 1.44 | 76.05 ± 2.36 | 11.83 ± 1.06 | 78.26 ± 1.15 | 86.83 ± 1.01 | 532 / 1,032 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, unclipped · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 81.34 ± 0.12 | 52.88 ± 1.32 | 83.56 ± 1.34 | 20.98 ± 1.32 | 80.56 ± 0.74 | 82.25 ± 0.94 | 6,632 / 5,936 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 82.72 ± 0.10 | 35.93 ± 1.41 | 75.67 ± 1.93 | 13.26 ± 1.13 | 76.53 ± 1.12 | 86.22 ± 0.77 | 3,771 / 7,066 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 80.64 ± 0.53 | 34.99 ± 2.69 | 70.75 ± 3.69 | 13.39 ± 2.16 | 76.26 ± 1.95 | 83.11 ± 1.47 | 260 / 492 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 79.33 ± 0.72 | 26.87 ± 2.34 | 58.88 ± 4.23 | 9.70 ± 1.39 | 76.59 ± 1.47 | 80.41 ± 1.37 | 203 / 615 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 84.30 ± 0.90 | 23.09 ± 1.62 | 62.79 ± 3.68 | 6.98 ± 1.08 | 78.56 ± 2.19 | 86.05 ± 1.11 | 31 / 112 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 85.77 ± 1.34 | 15.32 ± 2.38 | 52.50 ± 3.73 | 5.06 ± 2.24 | 75.06 ± 7.86 | 87.88 ± 0.67 | 13 / 91 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 84.89 ± 2.90 | 22.67 ± 2.90 | 65.45 ± 11.85 | 8.82 ± 0.00 | 70.21 ± 3.69 | 89.18 ± 3.39 | 9 / 33 | Y+<30; pred+<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 83.08 ± 1.61 | 15.77 ± 1.61 | 47.27 ± 4.07 | 7.32 ± 1.72 | 63.73 ± 5.87 | 86.76 ± 0.93 | 7 / 43 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 81.74 ± 0.27 | 57.28 ± 2.26 | 86.15 ± 1.88 | 23.43 ± 2.72 | 81.21 ± 1.45 | 82.57 ± 1.46 | 1,780 / 1,310 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 81.87 ± 0.32 | 40.07 ± 2.50 | 76.83 ± 3.18 | 14.65 ± 2.06 | 78.48 ± 1.78 | 84.24 ± 1.46 | 1,194 / 1,911 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 82.40 ± 2.39 | 30.93 ± 4.66 | 66.67 ± 8.16 | 7.11 ± 2.90 | 86.53 ± 3.80 | 80.87 ± 3.49 | 19 / 47 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 86.36 ± 2.14 | 19.70 ± 2.14 | 60.00 ± 7.07 | 2.17 ± 0.00 | 92.23 ± 0.86 | 84.95 ± 2.27 | 11 / 51 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 81.25 ± 0.15 | 15.09 ± 1.06 | 42.70 ± 2.17 | 5.86 ± 0.71 | 70.98 ± 1.41 | 83.09 ± 0.44 | 347 / 2,037 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 89.86 ± 0.13 | 8.97 ± 0.95 | 45.79 ± 3.32 | 3.02 ± 0.58 | 71.27 ± 2.48 | 91.71 ± 0.42 | 158 / 1,810 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 83.61 ± 0.66 | 41.00 ± 1.73 | 81.07 ± 2.08 | 14.72 ± 1.69 | 78.36 ± 1.62 | 87.32 ± 1.04 | 312 / 456 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 84.02 ± 0.61 | 28.85 ± 1.33 | 70.00 ± 2.96 | 9.32 ± 0.59 | 78.12 ± 0.51 | 86.44 ± 1.08 | 220 / 572 | — |

</details>


#### Income — Original features · Poisson, unclipped · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 81.53 ± 0.11 | 48.38 ± 0.76 | 81.73 ± 0.76 | 18.64 ± 0.77 | 79.64 ± 0.52 | 83.32 ± 0.45 | 9,812 / 10,457 | — |
| sex | Female | 18,506 (6,349/12,157) | 83.30 ± 0.07 | 33.55 ± 1.06 | 74.56 ± 1.55 | 12.14 ± 0.80 | 76.26 ± 0.83 | 86.87 ± 0.59 | 5,927 / 12,108 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 81.97 ± 0.07 | 45.80 ± 0.71 | 81.43 ± 0.85 | 17.60 ± 0.59 | 78.55 ± 0.39 | 84.87 ± 0.50 | 10,881 / 12,918 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 80.24 ± 0.33 | 31.85 ± 1.21 | 66.68 ± 1.76 | 12.06 ± 0.96 | 75.89 ± 1.03 | 82.29 ± 0.64 | 514 / 1,110 | — |
| race | [3] American Indian alone | 260 (67/193) | 85.00 ± 0.67 | 20.15 ± 1.80 | 60.00 ± 3.24 | 6.32 ± 1.44 | 76.93 ± 3.37 | 87.10 ± 0.77 | 46 / 203 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 100.00 ± 0.00 | 60.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 84.54 ± 1.63 | 20.00 ± 1.18 | 60.00 ± 5.93 | 8.27 ± 0.60 | 67.93 ± 3.21 | 88.68 ± 1.53 | 18 / 76 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 81.86 ± 0.21 | 49.62 ± 1.47 | 83.22 ± 1.35 | 19.36 ± 1.58 | 79.50 ± 1.10 | 84.24 ± 0.79 | 3,115 / 3,230 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 85.53 ± 1.19 | 27.23 ± 1.85 | 68.00 ± 4.00 | 4.84 ± 0.98 | 88.60 ± 1.88 | 84.43 ± 1.55 | 34 / 101 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 85.17 ± 0.11 | 12.92 ± 0.54 | 45.23 ± 1.17 | 4.82 ± 0.39 | 70.20 ± 1.19 | 87.40 ± 0.19 | 543 / 3,851 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 83.96 ± 0.37 | 35.54 ± 0.71 | 77.18 ± 1.12 | 12.26 ± 0.63 | 77.89 ± 0.76 | 87.31 ± 0.50 | 559 / 1,034 | — |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, unclipped · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 81.34 ± 0.09 | 53.66 ± 0.69 | 84.35 ± 0.70 | 21.78 ± 0.68 | 80.11 ± 0.37 | 82.79 ± 0.52 | 6,896 / 5,935 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 82.70 ± 0.13 | 36.69 ± 1.06 | 76.70 ± 1.46 | 13.88 ± 0.85 | 75.94 ± 0.78 | 86.64 ± 0.61 | 3,985 / 6,983 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 80.86 ± 0.29 | 36.10 ± 1.71 | 72.52 ± 2.01 | 14.10 ± 1.55 | 75.70 ± 1.45 | 83.83 ± 0.78 | 284 / 493 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 79.65 ± 0.46 | 27.88 ± 1.13 | 60.79 ± 2.03 | 10.23 ± 0.76 | 76.14 ± 0.96 | 81.03 ± 0.69 | 228 / 617 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 84.56 ± 0.67 | 23.36 ± 1.92 | 63.72 ± 4.22 | 6.98 ± 1.08 | 78.83 ± 1.67 | 86.36 ± 1.25 | 31 / 111 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 85.59 ± 1.42 | 15.86 ± 1.87 | 53.33 ± 1.86 | 5.52 ± 2.06 | 73.38 ± 7.10 | 88.01 ± 0.34 | 15 / 91 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 86.67 ± 2.22 | 24.44 ± 2.22 | 72.73 ± 9.09 | 8.82 ± 0.00 | 72.55 ± 2.50 | 91.24 ± 2.68 | 10 / 33 | Y+<30; pred+<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 82.69 ± 1.36 | 16.15 ± 1.05 | 47.27 ± 4.07 | 7.80 ± 1.09 | 61.94 ± 4.00 | 86.70 ± 0.94 | 8 / 43 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 81.74 ± 0.25 | 58.27 ± 1.44 | 87.07 ± 1.13 | 24.51 ± 1.82 | 80.65 ± 0.97 | 83.30 ± 0.88 | 1,847 / 1,311 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 81.99 ± 0.22 | 41.07 ± 1.68 | 78.20 ± 1.82 | 15.39 ± 1.59 | 77.89 ± 1.45 | 84.89 ± 0.81 | 1,268 / 1,919 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 84.27 ± 1.46 | 32.27 ± 3.04 | 70.67 ± 4.94 | 6.67 ± 2.22 | 87.79 ± 3.19 | 82.75 ± 2.18 | 21 / 48 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 86.97 ± 1.36 | 21.52 ± 2.71 | 64.00 ± 5.48 | 3.04 ± 1.94 | 90.52 ± 4.59 | 86.14 ± 1.70 | 13 / 49 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 81.38 ± 0.16 | 15.76 ± 0.59 | 44.30 ± 1.16 | 6.22 ± 0.42 | 70.45 ± 0.96 | 83.43 ± 0.24 | 373 / 2,041 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 89.79 ± 0.10 | 9.46 ± 0.77 | 47.29 ± 2.51 | 3.34 ± 0.49 | 69.75 ± 2.11 | 91.90 ± 0.32 | 170 / 1,805 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 83.79 ± 0.49 | 41.72 ± 0.88 | 82.20 ± 0.57 | 15.18 ± 1.12 | 78.05 ± 1.14 | 87.91 ± 0.23 | 329 / 457 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 84.12 ± 0.38 | 29.49 ± 1.04 | 71.14 ± 2.17 | 9.71 ± 0.52 | 77.68 ± 0.47 | 86.83 ± 0.80 | 230 / 567 | — |

</details>


#### Income — Original features · SGD · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 81.08 ± 0.17 | 42.17 ± 1.16 | 74.66 ± 1.38 | 13.19 ± 0.98 | 83.48 ± 0.76 | 79.35 ± 0.72 | 8,421.29 / 11,584.22 | — |
| sex | Female | 18,506 (6,349/12,157) | 82.71 ± 0.20 | 34.85 ± 0.91 | 75.59 ± 1.05 | 13.57 ± 0.84 | 74.44 ± 0.91 | 87.15 ± 0.38 | 6,248.29 / 11,803.12 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 81.47 ± 0.09 | 43.03 ± 1.18 | 77.73 ± 1.29 | 15.58 ± 1.11 | 79.81 ± 0.87 | 82.74 ± 0.65 | 10,131.56 / 13,382.77 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 79.38 ± 0.27 | 29.68 ± 1.81 | 62.50 ± 2.85 | 11.03 ± 1.22 | 76.36 ± 1.19 | 80.70 ± 0.97 | 465.25 / 1,148.50 | — |
| race | [3] American Indian alone | 260 (67/193) | 84.30 ± 0.80 | 18.57 ± 1.25 | 55.57 ± 2.07 | 5.73 ± 1.22 | 77.27 ± 3.58 | 85.94 ± 0.51 | 44.08 / 208.62 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 98.88 ± 0.61 | 59.10 ± 0.65 | 98.31 ± 1.05 | 0.28 ± 0.08 | 99.81 ± 0.06 | 97.54 ± 1.47 | 2.90 / 2.02 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 82.39 ± 0.87 | 16.55 ± 1.13 | 47.66 ± 4.06 | 7.42 ± 0.53 | 65.29 ± 2.05 | 85.79 ± 0.93 | 15.15 / 79.07 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 81.32 ± 0.06 | 46.87 ± 0.98 | 79.75 ± 1.00 | 17.25 ± 0.97 | 80.64 ± 0.68 | 81.94 ± 0.56 | 3,013.22 / 3,431.32 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 83.47 ± 0.43 | 22.94 ± 1.16 | 59.03 ± 1.77 | 3.11 ± 0.95 | 91.34 ± 2.24 | 81.15 ± 0.56 | 30.61 / 106.67 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 84.71 ± 0.14 | 10.97 ± 0.82 | 39.22 ± 2.36 | 3.89 ± 0.44 | 71.70 ± 1.09 | 86.32 ± 0.41 | 452.49 / 3,921.32 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 83.81 ± 0.31 | 32.29 ± 1.24 | 72.44 ± 1.56 | 9.83 ± 1.11 | 80.51 ± 1.47 | 85.41 ± 0.57 | 500.07 / 1,076.04 | — |

<details>
<summary>Race-by-sex intersections — Original features · SGD · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 80.97 ± 0.16 | 47.32 ± 1.32 | 77.75 ± 1.44 | 15.69 ± 1.20 | 83.76 ± 0.78 | 78.49 ± 0.86 | 5,975.00 / 6,603.85 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 82.04 ± 0.28 | 38.08 ± 1.05 | 77.69 ± 1.08 | 15.48 ± 1.03 | 74.14 ± 1.00 | 86.92 ± 0.42 | 4,156.56 / 6,778.92 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 79.74 ± 0.67 | 29.49 ± 2.00 | 62.25 ± 3.46 | 9.70 ± 1.18 | 79.54 ± 1.16 | 79.87 ± 1.28 | 221.67 / 552.53 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 79.05 ± 0.24 | 29.86 ± 1.63 | 62.76 ± 2.29 | 12.21 ± 1.31 | 73.43 ± 1.45 | 81.48 ± 0.71 | 243.58 / 595.98 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 83.35 ± 1.02 | 19.22 ± 0.59 | 54.46 ± 2.11 | 4.93 ± 0.80 | 81.79 ± 2.80 | 83.73 ± 0.69 | 28 / 119.04 | pred+<30 |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 85.57 ± 1.08 | 17.70 ± 2.39 | 57.56 ± 3.95 | 6.70 ± 2.10 | 70.91 ± 5.85 | 88.86 ± 0.75 | 16.08 / 88.76 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 98.60 ± 0.76 | 48.87 ± 0.81 | 97.47 ± 1.57 | 0.28 ± 0.08 | 99.72 ± 0.08 | 97.54 ± 1.47 | 1.90 / 2.02 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 80.47 ± 1.03 | 14.69 ± 1.98 | 40.09 ± 5.11 | 6.47 ± 1.28 | 66.82 ± 3.14 | 82.85 ± 1.11 | 6 / 37.03 | Y+<30; pred+<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 84.06 ± 1.33 | 18.15 ± 0.83 | 55.24 ± 4.23 | 8.21 ± 0.84 | 64.34 ± 3.38 | 88.44 ± 1.02 | 8.88 / 42.04 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 81.39 ± 0.18 | 51.61 ± 1.08 | 80.57 ± 1.13 | 17.65 ± 1.04 | 84.26 ± 0.60 | 78.35 ± 0.78 | 1,649.09 / 1,544.21 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 81.26 ± 0.21 | 42.18 ± 0.89 | 78.66 ± 0.87 | 16.95 ± 0.91 | 76.26 ± 0.78 | 84.92 ± 0.39 | 1,364.13 / 1,887.11 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 79.21 ± 0.73 | 22.41 ± 1.10 | 52.03 ± 1.81 | 2.66 ± 0.98 | 92.94 ± 2.25 | 75.27 ± 0.65 | 16 / 57.02 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 88.30 ± 1.39 | 23.55 ± 1.37 | 69.55 ± 2.50 | 3.55 ± 1.66 | 89.66 ± 4.25 | 87.93 ± 0.91 | 14.58 / 49.36 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 80.69 ± 0.34 | 11.44 ± 1.05 | 34.30 ± 2.73 | 3.80 ± 0.51 | 75.21 ± 1.11 | 81.41 ± 0.56 | 255.67 / 2,131.56 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 89.60 ± 0.16 | 10.40 ± 0.57 | 50.00 ± 1.58 | 3.99 ± 0.41 | 67.01 ± 1.64 | 92.23 ± 0.20 | 196.82 / 1,789.76 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 83.89 ± 0.50 | 34.27 ± 1.41 | 72.93 ± 1.54 | 8.93 ± 1.44 | 84.33 ± 1.89 | 83.70 ± 0.61 | 261.40 / 513.25 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 83.74 ± 0.25 | 30.34 ± 1.11 | 71.86 ± 1.66 | 10.62 ± 0.88 | 76.29 ± 1.14 | 87.00 ± 0.57 | 238.67 / 560.82 | — |

</details>


#### Income — Original features · SGD · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 76.28 ± 0.39 | 41.67 ± 2.82 | 69.04 ± 3.00 | 17.26 ± 2.72 | 78.22 ± 1.97 | 75.03 ± 1.27 | 8,071.41 / 11,265.42 | — |
| sex | Female | 18,506 (6,349/12,157) | 79.38 ± 0.37 | 28.63 ± 2.70 | 61.67 ± 3.90 | 11.38 ± 2.11 | 74.07 ± 2.41 | 81.61 ± 1.20 | 4,719.47 / 12,603.07 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 76.86 ± 0.38 | 37.52 ± 2.81 | 66.27 ± 3.27 | 14.76 ± 2.50 | 78.16 ± 2.07 | 76.20 ± 1.28 | 8,468.86 / 14,269.23 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 79.68 ± 0.39 | 29.27 ± 2.34 | 62.35 ± 3.70 | 10.47 ± 1.57 | 77.30 ± 1.60 | 80.75 ± 1.28 | 460.18 / 1,141.59 | — |
| race | [3] American Indian alone | 260 (67/193) | 85.77 ± 0.82 | 21.23 ± 0.63 | 63.58 ± 1.70 | 6.53 ± 0.79 | 77.21 ± 2.31 | 88.09 ± 0.52 | 54 / 202 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 100.00 ± 0.00 | 60.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 85.15 ± 0.56 | 21.03 ± 0.56 | 63.64 ± 0.00 | 8.53 ± 0.73 | 68.67 ± 1.83 | 89.56 ± 0.07 | 20 / 76 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 76.58 ± 0.66 | 38.71 ± 2.78 | 66.13 ± 3.46 | 14.02 ± 2.23 | 81.04 ± 1.70 | 73.87 ± 1.55 | 2,393.06 / 3,804.97 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 86.24 ± 1.08 | 29.08 ± 1.66 | 71.60 ± 3.58 | 5.71 ± 0.92 | 87.36 ± 1.58 | 85.83 ± 1.46 | 37 / 98 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 82.12 ± 1.40 | 24.39 ± 2.63 | 66.26 ± 3.21 | 13.90 ± 2.51 | 54.71 ± 3.30 | 91.07 ± 0.56 | 964.12 / 3,230.47 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 79.20 ± 0.57 | 33.08 ± 2.63 | 67.13 ± 3.34 | 14.05 ± 2.30 | 72.90 ± 2.37 | 82.42 ± 1.14 | 494.74 / 1,034.29 | — |

<details>
<summary>Race-by-sex intersections — Original features · SGD · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 75.44 ± 0.40 | 43.83 ± 2.90 | 68.90 ± 3.01 | 17.77 ± 2.84 | 80.22 ± 1.86 | 71.84 ± 1.34 | 5,379.18 / 6,807.93 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 78.50 ± 0.41 | 30.21 ± 2.81 | 61.99 ± 3.87 | 12.08 ± 2.25 | 74.71 ± 2.42 | 80.26 ± 1.24 | 3,030.92 / 7,461.30 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 80.29 ± 0.53 | 33.32 ± 2.54 | 68.07 ± 3.68 | 12.33 ± 1.93 | 77.04 ± 1.95 | 82.01 ± 1.42 | 245.66 / 517.73 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 79.12 ± 0.52 | 25.49 ± 2.34 | 56.60 ± 4.08 | 8.80 ± 1.41 | 77.63 ± 1.53 | 79.70 ± 1.28 | 200.31 / 623.86 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 85.64 ± 1.12 | 24.70 ± 1.20 | 67.91 ± 3.45 | 7.17 ± 0.84 | 79.36 ± 1.99 | 87.71 ± 1.15 | 34 / 111 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 85.95 ± 1.64 | 16.58 ± 1.87 | 55.83 ± 2.28 | 5.75 ± 2.15 | 73.43 ± 7.18 | 88.55 ± 0.52 | 16 / 90 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 87.11 ± 0.99 | 24.89 ± 0.99 | 74.55 ± 4.07 | 8.82 ± 0.00 | 73.18 ± 1.02 | 91.73 ± 1.24 | 11 / 33 | Y+<30; pred+<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 83.46 ± 1.05 | 17.69 ± 1.61 | 52.73 ± 4.07 | 8.29 ± 1.34 | 63.17 ± 3.35 | 87.86 ± 0.85 | 8 / 42 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 76.07 ± 0.64 | 46.04 ± 2.65 | 70.49 ± 2.86 | 17.40 ± 2.51 | 82.67 ± 1.54 | 70.54 ± 1.49 | 1,432.73 / 1,651.16 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 77.08 ± 0.74 | 31.46 ± 2.97 | 60.44 ± 4.38 | 11.41 ± 2.06 | 78.69 ± 1.88 | 76.46 ± 1.62 | 939.99 / 2,153.81 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 83.47 ± 2.02 | 34.67 ± 3.13 | 72.67 ± 5.96 | 9.33 ± 1.86 | 83.93 ± 2.32 | 83.36 ± 2.83 | 22 / 47 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 89.39 ± 0.00 | 22.73 ± 0.00 | 70.00 ± 0.00 | 2.17 ± 0.00 | 93.33 ± 0.00 | 88.24 ± 0.00 | 15 / 51 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 78.02 ± 1.38 | 29.83 ± 3.08 | 65.67 ± 3.51 | 17.85 ± 2.96 | 55.40 ± 2.79 | 87.76 ± 0.75 | 661.36 / 1,623.73 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 87.12 ± 1.47 | 17.77 ± 2.19 | 67.53 ± 2.89 | 9.72 ± 2.12 | 53.37 ± 4.56 | 94.51 ± 0.35 | 299.15 / 1,606.74 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 78.49 ± 0.92 | 38.03 ± 2.84 | 70.86 ± 2.92 | 16.51 ± 2.93 | 73.93 ± 2.75 | 81.41 ± 1.10 | 284.49 / 469.81 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 79.90 ± 0.35 | 28.24 ± 2.49 | 62.63 ± 4.00 | 11.90 ± 1.80 | 71.54 ± 1.92 | 83.27 ± 1.23 | 207.10 / 564.48 | — |

</details>


#### Income — Original features · SGD · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 81.49 ± 0.14 | 46.71 ± 1.50 | 79.91 ± 1.74 | 17.11 ± 1.29 | 80.67 ± 0.84 | 82.25 ± 1.04 | 9,248 / 10,578 | — |
| sex | Female | 18,506 (6,349/12,157) | 83.29 ± 0.13 | 32.12 ± 0.77 | 72.46 ± 1.26 | 11.06 ± 0.53 | 77.40 ± 0.57 | 86.08 ± 0.47 | 5,696 / 12,443 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 81.95 ± 0.11 | 44.26 ± 1.08 | 79.66 ± 1.30 | 16.24 ± 0.92 | 79.52 ± 0.66 | 83.89 ± 0.72 | 10,426 / 13,222 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 79.82 ± 0.37 | 30.12 ± 1.42 | 63.72 ± 2.26 | 11.03 ± 1.00 | 76.69 ± 1.07 | 81.20 ± 0.80 | 479 / 1,140 | — |
| race | [3] American Indian alone | 260 (67/193) | 85.38 ± 0.82 | 18.54 ± 1.42 | 57.61 ± 4.17 | 4.97 ± 0.59 | 80.11 ± 1.39 | 86.61 ± 1.10 | 44 / 207 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 100.00 ± 0.00 | 60.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 84.12 ± 1.56 | 18.76 ± 1.69 | 56.36 ± 6.89 | 7.73 ± 0.60 | 68.00 ± 3.02 | 87.84 ± 1.69 | 17 / 77 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 81.90 ± 0.12 | 47.72 ± 1.13 | 81.25 ± 1.29 | 17.51 ± 1.00 | 80.70 ± 0.66 | 83.02 ± 0.78 | 3,017 / 3,411 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 84.82 ± 2.10 | 24.54 ± 3.16 | 63.20 ± 7.16 | 3.30 ± 1.35 | 91.47 ± 2.59 | 82.80 ± 2.72 | 30 / 99 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 85.21 ± 0.09 | 12.02 ± 0.85 | 43.09 ± 2.14 | 4.24 ± 0.54 | 71.90 ± 1.57 | 87.04 ± 0.36 | 498 / 3,870 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 83.80 ± 0.30 | 33.58 ± 1.62 | 74.23 ± 2.49 | 10.85 ± 1.16 | 79.31 ± 1.23 | 86.10 ± 1.02 | 518 / 1,041 | — |

<details>
<summary>Race-by-sex intersections — Original features · SGD · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 81.27 ± 0.16 | 52.03 ± 1.70 | 82.67 ± 1.79 | 20.18 ± 1.61 | 81.00 ± 0.91 | 81.62 ± 1.25 | 6,465 / 5,969 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 82.73 ± 0.12 | 35.27 ± 0.61 | 74.77 ± 0.91 | 12.73 ± 0.46 | 77.02 ± 0.45 | 85.85 ± 0.38 | 3,856 / 7,218 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 80.37 ± 0.31 | 34.22 ± 1.65 | 69.38 ± 2.38 | 12.99 ± 1.24 | 76.38 ± 1.14 | 82.49 ± 0.96 | 268 / 511 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 79.31 ± 0.56 | 26.29 ± 1.57 | 58.02 ± 2.87 | 9.27 ± 0.94 | 77.08 ± 1.14 | 80.13 ± 0.94 | 211 / 629 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 84.03 ± 1.60 | 22.01 ± 1.86 | 60.47 ± 5.70 | 6.42 ± 0.79 | 79.23 ± 2.25 | 85.40 ± 1.79 | 30 / 112 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 87.21 ± 0.75 | 13.87 ± 1.37 | 52.50 ± 3.73 | 3.22 ± 0.96 | 82.05 ± 3.88 | 88.08 ± 0.76 | 13 / 94 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 84.89 ± 2.90 | 22.67 ± 2.90 | 65.45 ± 11.85 | 8.82 ± 0.00 | 70.21 ± 3.69 | 89.18 ± 3.39 | 9 / 33 | Y+<30; pred+<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 83.46 ± 1.05 | 15.38 ± 1.36 | 47.27 ± 4.07 | 6.83 ± 1.09 | 65.12 ± 3.96 | 86.83 ± 0.87 | 7 / 43 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 81.93 ± 0.16 | 56.22 ± 1.05 | 85.34 ± 1.09 | 22.08 ± 1.02 | 81.93 ± 0.50 | 81.95 ± 0.91 | 1,794 / 1,399 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 81.88 ± 0.17 | 39.31 ± 1.59 | 75.92 ± 2.12 | 14.00 ± 1.22 | 78.99 ± 1.02 | 83.80 ± 0.99 | 1,223 / 1,957 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 82.93 ± 2.19 | 28.27 ± 4.36 | 64.00 ± 7.60 | 4.44 ± 2.72 | 90.93 ± 4.16 | 80.08 ± 3.28 | 19 / 48 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 86.97 ± 2.30 | 20.30 ± 2.30 | 62.00 ± 7.58 | 2.17 ± 0.00 | 92.45 ± 0.94 | 85.61 ± 2.42 | 11 / 51 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 81.35 ± 0.14 | 14.70 ± 1.28 | 42.12 ± 2.73 | 5.53 ± 0.81 | 71.90 ± 1.62 | 83.00 ± 0.55 | 324 / 2,043 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 89.91 ± 0.15 | 8.76 ± 0.56 | 45.21 ± 1.83 | 2.87 ± 0.37 | 71.94 ± 1.91 | 91.64 ± 0.23 | 159 / 1,823 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 83.94 ± 0.23 | 39.58 ± 2.02 | 79.69 ± 2.70 | 13.28 ± 1.59 | 79.79 ± 1.39 | 86.72 ± 1.35 | 303 / 463 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 83.66 ± 0.45 | 27.71 ± 1.33 | 67.65 ± 2.52 | 8.74 ± 0.85 | 78.64 ± 1.14 | 85.61 ± 0.86 | 214 / 578 | — |

</details>


#### Income — Original features · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Male | 20,638 (9,730/10,908) | 81.51 ± 0.09 | 49.21 ± 0.94 | 82.58 ± 1.01 | 19.44 ± 0.88 | 79.13 ± 0.56 | 83.84 ± 0.63 | 9,826 / 10,333 | — |
| sex | Female | 18,506 (6,349/12,157) | 83.20 ± 0.07 | 34.59 ± 0.80 | 75.92 ± 1.07 | 13.00 ± 0.66 | 75.31 ± 0.69 | 87.38 ± 0.40 | 6,166 / 11,988 | — |
| race | [1] White alone | 24,278 (10,725/13,553) | 81.85 ± 0.09 | 46.82 ± 0.73 | 82.45 ± 0.79 | 18.63 ± 0.69 | 77.80 ± 0.48 | 85.43 ± 0.45 | 11,136 / 12,696 | — |
| race | [2] Black/African American alone | 1,678 (608/1,070) | 80.02 ± 0.19 | 33.04 ± 0.32 | 68.03 ± 0.19 | 13.16 ± 0.40 | 74.61 ± 0.53 | 82.70 ± 0.04 | 547 / 1,116 | — |
| race | [3] American Indian alone | 260 (67/193) | 85.77 ± 0.82 | 21.23 ± 0.63 | 63.58 ± 1.70 | 6.53 ± 0.79 | 77.21 ± 2.31 | 88.09 ± 0.52 | 54 / 202 | — |
| race | [4] Alaska Native alone | 5 (3/2) | 100.00 ± 0.00 | 60.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 3 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | [5] American Indian/Alaska Native specified or unspecified | 97 (22/75) | 85.15 ± 0.56 | 21.03 ± 0.56 | 63.64 ± 0.00 | 8.53 ± 0.73 | 68.67 ± 1.83 | 89.56 ± 0.07 | 20 / 76 | Y+<30; pred+<30 |
| race | [6] Asian alone | 6,601 (3,128/3,473) | 81.85 ± 0.15 | 50.30 ± 0.96 | 83.93 ± 0.88 | 20.01 ± 1.03 | 79.08 ± 0.69 | 84.68 ± 0.54 | 3,233 / 3,224 | — |
| race | [7] Native Hawaiian/Other Pacific Islander alone | 141 (50/91) | 86.24 ± 1.08 | 29.08 ± 1.66 | 71.60 ± 3.58 | 5.71 ± 0.92 | 87.36 ± 1.58 | 85.83 ± 1.46 | 37 / 98 | — |
| race | [8] Some Other Race alone | 4,461 (894/3,567) | 85.34 ± 0.16 | 13.71 ± 0.48 | 47.65 ± 1.28 | 5.21 ± 0.32 | 69.65 ± 0.88 | 87.84 ± 0.23 | 578 / 3,826 | — |
| race | [9] Two or More Races | 1,623 (582/1,041) | 83.93 ± 0.21 | 35.96 ± 0.50 | 77.73 ± 0.66 | 12.60 ± 0.47 | 77.52 ± 0.55 | 87.53 ± 0.29 | 574 / 1,031 | — |

<details>
<summary>Race-by-sex intersections — Original features · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | [1] White alone × Male | 13,023 (6,637/6,386) | 81.27 ± 0.09 | 54.55 ± 1.14 | 85.14 ± 1.13 | 22.76 ± 1.17 | 79.56 ± 0.64 | 83.36 ± 0.83 | 6,849 / 5,798 | — |
| race_sex | [1] White alone × Female | 11,255 (4,088/7,167) | 82.52 ± 0.09 | 37.88 ± 0.82 | 78.08 ± 1.03 | 14.95 ± 0.71 | 74.88 ± 0.66 | 87.19 ± 0.43 | 4,112 / 6,898 | — |
| race_sex | [2] Black/African American alone × Male | 810 (305/505) | 80.69 ± 0.43 | 37.06 ± 1.03 | 73.57 ± 1.28 | 15.01 ± 1.00 | 74.77 ± 1.07 | 84.20 ± 0.54 | 287 / 500 | — |
| race_sex | [2] Black/African American alone × Female | 868 (303/565) | 79.40 ± 0.38 | 29.29 ± 0.87 | 62.44 ± 1.27 | 11.50 ± 0.77 | 74.45 ± 1.03 | 81.46 ± 0.43 | 247 / 601 | — |
| race_sex | [3] American Indian alone × Male | 149 (43/106) | 85.64 ± 1.12 | 24.70 ± 1.20 | 67.91 ± 3.45 | 7.17 ± 0.84 | 79.36 ± 1.99 | 87.71 ± 1.15 | 34 / 111 | — |
| race_sex | [3] American Indian alone × Female | 111 (24/87) | 85.95 ± 1.64 | 16.58 ± 1.87 | 55.83 ± 2.28 | 5.75 ± 2.15 | 73.43 ± 7.18 | 88.55 ± 0.52 | 16 / 90 | Y+<30; pred+<30 |
| race_sex | [4] Alaska Native alone × Male | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [4] Alaska Native alone × Female | 4 (2/2) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Male | 45 (11/34) | 87.11 ± 0.99 | 24.89 ± 0.99 | 74.55 ± 4.07 | 8.82 ± 0.00 | 73.18 ± 1.02 | 91.73 ± 1.24 | 11 / 33 | Y+<30; pred+<30 |
| race_sex | [5] American Indian/Alaska Native specified or unspecified × Female | 52 (11/41) | 83.46 ± 1.05 | 17.69 ± 1.61 | 52.73 ± 4.07 | 8.29 ± 1.34 | 63.17 ± 3.35 | 87.86 ± 0.85 | 8 / 42 | Y+<30; pred+<30 |
| race_sex | [6] Asian alone × Male | 3,282 (1,771/1,511) | 81.75 ± 0.08 | 58.79 ± 0.67 | 87.57 ± 0.62 | 25.07 ± 0.73 | 80.37 ± 0.35 | 83.72 ± 0.56 | 1,908 / 1,322 | — |
| race_sex | [6] Asian alone × Female | 3,319 (1,357/1,962) | 81.96 ± 0.27 | 41.90 ± 1.47 | 79.17 ± 1.56 | 16.12 ± 1.42 | 77.30 ± 1.22 | 85.36 ± 0.72 | 1,320 / 1,873 | — |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Male | 75 (30/45) | 83.47 ± 2.02 | 34.67 ± 3.13 | 72.67 ± 5.96 | 9.33 ± 1.86 | 83.93 ± 2.32 | 83.36 ± 2.83 | 22 / 47 | pred+<30 |
| race_sex | [7] Native Hawaiian/Other Pacific Islander alone × Female | 66 (20/46) | 89.39 ± 0.00 | 22.73 ± 0.00 | 70.00 ± 0.00 | 2.17 ± 0.00 | 93.33 ± 0.00 | 88.24 ± 0.00 | 15 / 51 | Y+<30; pred+<30 |
| race_sex | [8] Some Other Race alone × Male | 2,450 (614/1,836) | 81.60 ± 0.21 | 16.72 ± 0.86 | 46.64 ± 1.93 | 6.71 ± 0.54 | 69.96 ± 0.97 | 83.95 ± 0.41 | 374 / 2,023 | — |
| race_sex | [8] Some Other Race alone × Female | 2,011 (280/1,731) | 89.91 ± 0.14 | 10.05 ± 0.39 | 49.86 ± 1.03 | 3.62 ± 0.30 | 69.08 ± 1.34 | 92.24 ± 0.13 | 196 / 1,796 | — |
| race_sex | [9] Two or More Races × Male | 803 (318/485) | 83.74 ± 0.54 | 41.97 ± 1.01 | 82.45 ± 1.43 | 15.42 ± 0.96 | 77.82 ± 0.95 | 88.03 ± 0.80 | 325 / 456 | — |
| race_sex | [9] Two or More Races × Female | 820 (264/556) | 84.12 ± 0.16 | 30.07 ± 0.55 | 72.05 ± 1.05 | 10.14 ± 0.33 | 77.13 ± 0.35 | 87.13 ± 0.38 | 240 / 569 | — |

</details>


</details>

### COMPAS — all evaluated test settings

<details>
<summary>COMPAS — expand 44 test settings, all original groups and intersections</summary>

#### COMPAS — Original features · DP ε≈1 · C=0.5 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 70.80 ± 1.04 | 2.83 ± 1.89 | 7.43 ± 4.67 | 0.77 ± 0.70 | 82.44 ± 5.09 [4/5] | 70.51 ± 0.91 | 0 / 214 | pred+<30 |
| sex | Male | 1,009 (492/517) | 57.17 ± 2.72 | 9.10 ± 4.79 | 15.41 ± 7.68 | 3.09 ± 2.07 | 84.86 ± 5.61 | 54.69 ± 1.69 | 17 / 859 | pred+<30 |
| race | African-American | 638 (332/306) | 55.67 ± 3.56 | 11.66 ± 5.77 | 18.61 ± 8.96 | 4.12 ± 2.33 | 84.82 ± 5.04 | 52.17 ± 2.10 | 16 / 521 | pred+<30 |
| race | Asian | 3 (1/2) | 60.00 ± 14.91 | 6.67 ± 14.91 | 0.00 ± 0.00 | 10.00 ± 22.36 | 0.00 ± — [1/5] | 63.33 ± 7.45 | 0 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 63.85 ± 1.01 | 3.67 ± 2.69 | 7.35 ± 4.54 | 1.41 ± 1.73 | 84.24 ± 14.91 | 63.40 ± 0.81 | 1 / 403 | pred+<30 |
| race | Hispanic | 91 (32/59) | 68.79 ± 2.28 | 3.96 ± 2.28 | 11.25 ± 6.48 | 0.00 ± 0.00 | 100.00 ± 0.00 [4/5] | 67.54 ± 1.56 | 0 / 86 | pred+<30 |
| race | Native American | 3 (2/1) | 60.00 ± 14.91 | 26.67 ± 14.91 | 40.00 ± 22.36 | 0.00 ± 0.00 | 100.00 ± 0.00 [4/5] | 46.67 ± 7.45 | 0 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 57.81 ± 2.21 | 5.00 ± 3.20 | 8.97 ± 5.77 | 1.71 ± 1.56 | 81.67 ± 13.74 [4/5] | 56.61 ± 1.33 | 0 / 59 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=0.5 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 70.75 ± 1.63 | 4.72 ± 2.83 | 11.76 ± 6.90 | 1.39 ± 0.98 | 80.42 ± 3.94 [4/5] | 70.33 ± 1.40 | 0 / 98 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 52.67 ± 3.98 | 13.05 ± 6.37 | 19.40 ± 9.23 | 4.96 ± 2.76 | 84.94 ± 4.99 | 48.20 ± 2.11 | 16 / 423 | pred+<30 |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 60.00 ± 14.91 | 6.67 ± 14.91 | 0.00 ± 0.00 | 10.00 ± 22.36 | 0.00 ± — [1/5] | 63.33 ± 7.45 | 0 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 68.04 ± 0.73 | 1.44 ± 1.56 | 3.75 ± 3.42 | 0.31 ± 0.69 | 93.75 ± 12.50 [4/5] | 67.79 ± 0.65 | 0 / 93 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 62.65 ± 1.13 | 4.31 ± 3.05 | 8.21 ± 4.87 | 1.76 ± 2.09 | 83.43 ± 15.46 | 62.10 ± 0.86 | 1 / 310 | pred+<30 |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 64.80 ± 2.76 | 4.80 ± 2.76 | 12.00 ± 6.91 | 0.00 ± 0.00 | 100.00 ± 0.00 [4/5] | 63.07 ± 1.77 | 0 / 70 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | — [0/5] | 0.00 ± 0.00 | 0 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 90.00 ± 22.36 | 40.00 ± 22.36 | 80.00 ± 44.72 | 0.00 ± 0.00 | 100.00 ± 0.00 [4/5] | 90.00 ± 22.36 | 0 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 55.17 ± 2.44 | 5.52 ± 3.53 | 9.29 ± 5.98 | 2.00 ± 1.83 | 81.67 ± 13.74 [4/5] | 53.69 ± 1.38 | 0 / 53 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · DP ε≈1 · C=1 · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 67.64 ± 2.53 | 31.20 ± 7.39 | 48.12 ± 7.93 | 23.61 ± 7.17 | 48.76 ± 5.20 | 76.73 ± 0.97 | 41.20 / 142.61 | — |
| sex | Male | 1,009 (492/517) | 63.06 ± 0.61 | 44.23 ± 8.57 | 57.48 ± 9.19 | 31.62 ± 8.00 | 63.83 ± 3.00 | 63.06 ± 1.99 | 292.85 / 511.33 | — |
| race | African-American | 638 (332/306) | 63.23 ± 0.76 | 45.40 ± 9.53 | 58.28 ± 9.74 | 31.41 ± 9.33 | 67.50 ± 4.11 | 60.51 ± 1.97 | 181.90 / 306.87 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 64.54 ± 1.35 | 46.01 ± 9.39 | 63.85 ± 10.78 | 35.04 ± 8.56 | 53.27 ± 2.68 | 74.87 ± 2.65 | 128.15 / 211.85 | — |
| race | Hispanic | 91 (32/59) | 71.65 ± 0.92 | 15.60 ± 2.38 | 31.88 ± 2.61 | 6.78 ± 2.40 | 72.58 ± 6.49 | 71.62 ± 0.44 | 11 / 75 | pred+<30 |
| race | Native American | 3 (2/1) | 80.00 ± 18.26 | 46.67 ± 18.26 | 70.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 70.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.94 ± 1.71 | 15.62 ± 1.56 | 18.62 ± 1.89 | 13.14 ± 2.56 | 54.22 ± 5.34 | 56.29 ± 0.98 | 9 / 53 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=1 · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 67.04 ± 3.65 | 26.71 ± 8.70 | 40.26 ± 8.05 | 20.31 ± 9.06 | 51.45 ± 11.95 | 73.88 ± 0.59 | 12.16 / 70.60 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 62.47 ± 1.47 | 49.12 ± 9.71 | 60.34 ± 9.94 | 34.83 ± 9.43 | 69.31 ± 3.17 | 56.66 ± 2.15 | 169.74 / 236.27 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 64.33 ± 2.13 | 43.09 ± 7.67 | 61.25 ± 8.41 | 34.15 ± 7.31 | 47.24 ± 2.53 | 77.71 ± 1.68 | 29.04 / 49.02 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 64.60 ± 1.27 | 46.84 ± 9.97 | 64.47 ± 11.44 | 35.32 ± 9.07 | 54.88 ± 2.84 | 74.01 ± 2.95 | 99.11 / 157.89 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 1.12 | 18.93 ± 2.89 | 34.00 ± 2.79 | 8.89 ± 3.14 | 72.58 ± 6.49 | 67.44 ± 0.50 | 11 / 59 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 40.00 ± 54.77 | 40.00 ± 54.77 | 40.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [2/5] | 0.00 ± 0.00 [3/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.10 ± 1.89 | 17.24 ± 1.72 | 19.29 ± 1.96 | 15.33 ± 2.98 | 54.22 ± 5.34 | 52.91 ± 1.13 | 9 / 47 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · DP ε≈1 · C=1 · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 66.31 ± 1.21 | 31.03 ± 3.09 | 45.71 ± 3.58 | 24.45 ± 3.00 | 45.71 ± 1.59 | 75.63 ± 0.69 | 63.29 / 146.02 | — |
| sex | Male | 1,009 (492/517) | 63.59 ± 0.74 | 32.28 ± 2.83 | 45.77 ± 3.27 | 19.45 ± 2.58 | 69.22 ± 1.72 | 60.97 ± 0.86 | 287.70 / 641.12 | — |
| race | African-American | 638 (332/306) | 62.72 ± 0.82 | 42.61 ± 3.10 | 55.12 ± 2.85 | 29.03 ± 3.58 | 67.42 ± 1.91 | 59.32 ± 0.75 | 241.08 / 341.70 | — |
| race | Asian | 3 (1/2) | 34.55 ± 1.68 | 32.83 ± 0.74 | 1.07 ± 1.42 | 48.71 ± 1.81 | 1.11 ± 1.50 | 50.90 ± 1.23 | 0.95 / 2.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 65.71 ± 0.66 | 21.88 ± 3.04 | 33.70 ± 4.58 | 14.61 ± 2.17 | 58.68 ± 1.25 | 67.72 ± 1.03 | 83.41 / 320.47 | — |
| race | Hispanic | 91 (32/59) | 70.96 ± 0.68 | 16.86 ± 3.60 | 32.68 ± 4.79 | 8.28 ± 3.04 | 69.01 ± 5.78 | 71.55 ± 0.88 | 11.46 / 70.65 | pred+<30 |
| race | Native American | 3 (2/1) | 98.42 ± 2.15 | 65.81 ± 1.21 | 98.17 ± 2.52 | 1.07 ± 1.42 | 99.45 ± 0.74 | 96.57 ± 4.62 | 1.91 / 1.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 56.65 ± 1.08 | 16.16 ± 2.56 | 20.00 ± 3.14 | 12.98 ± 2.48 | 56.18 ± 3.60 | 56.77 ± 0.70 | 8.95 / 51.28 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=1 · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 61.03 ± 2.41 | 39.90 ± 3.73 | 51.45 ± 2.99 | 34.45 ± 4.40 | 41.52 ± 2.63 | 74.08 ± 0.95 | 35.57 / 60.01 | — |
| race_sex | African-American × Male | 532 (298/234) | 63.06 ± 0.93 | 43.15 ± 3.01 | 55.54 ± 2.92 | 27.36 ± 3.44 | 72.18 ± 1.81 | 56.21 ± 0.93 | 205.51 / 281.69 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 34.55 ± 1.68 | 32.83 ± 0.74 | 1.07 ± 1.42 | 48.71 ± 1.81 | 1.11 ± 1.50 | 50.90 ± 1.23 | 0.95 / 2.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 67.75 ± 2.29 | 26.61 ± 4.58 | 41.44 ± 5.13 | 19.30 ± 4.78 | 51.84 ± 4.58 | 73.70 ± 1.14 | 19.97 / 66.01 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.13 ± 1.04 | 20.53 ± 2.86 | 31.85 ± 4.59 | 13.12 ± 1.92 | 61.35 ± 2.10 | 66.14 ± 1.16 | 58.78 / 254.46 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 84.95 ± 4.10 | 5.41 ± 6.06 | 11.45 ± 21.76 | 4.55 ± 5.04 | 19.36 ± 26.84 [3/5] | 88.37 ± 2.52 | 0 / 14.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 67.97 ± 0.82 | 19.30 ± 3.63 | 34.09 ± 3.89 | 9.44 ± 3.54 | 71.48 ± 5.80 | 67.35 ± 0.57 | 11.46 / 56.65 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 97.64 ± 3.23 | 48.71 ± 1.81 | 96.35 ± 5.04 | 1.07 ± 1.42 | 98.85 ± 1.56 | 96.57 ± 4.62 | 0.91 / 1.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 81.09 ± 3.82 | 2.73 ± 4.00 | 1.45 ± 3.25 | 2.99 ± 4.65 | 12.50 ± 17.68 [2/5] | 83.10 ± 0.79 | 0 / 5.47 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 54.12 ± 0.97 | 17.55 ± 2.79 | 20.66 ± 3.30 | 14.65 ± 2.61 | 56.88 ± 2.95 | 53.55 ± 0.63 | 8.95 / 45.28 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · DP ε≈1 · C=1 · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 70.35 ± 0.70 | 20.27 ± 1.38 | 34.86 ± 3.29 | 13.72 ± 0.57 | 53.20 ± 1.53 | 74.71 ± 0.85 | 42 / 177 | — |
| sex | Male | 1,009 (492/517) | 64.36 ± 0.39 | 36.27 ± 2.65 | 50.65 ± 2.60 | 22.59 ± 2.74 | 68.18 ± 1.61 | 62.25 ± 0.48 | 326 / 616 | — |
| race | African-American | 638 (332/306) | 64.80 ± 0.26 | 45.05 ± 2.56 | 59.46 ± 2.52 | 29.41 ± 2.62 | 68.73 ± 1.02 | 61.63 ± 0.64 | 273 / 330 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.61 ± 0.80 | 21.65 ± 3.02 | 34.58 ± 4.56 | 13.70 ± 2.21 | 60.89 ± 1.75 | 68.24 ± 1.02 | 72 / 331 | — |
| race | Hispanic | 91 (32/59) | 71.65 ± 0.49 | 17.36 ± 2.51 | 34.38 ± 3.12 | 8.14 ± 2.21 | 70.09 ± 4.29 | 72.09 ± 0.51 | 13 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 86.67 ± 18.26 | 53.33 ± 18.26 | 80.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 80.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.94 ± 2.04 | 18.12 ± 3.24 | 21.38 ± 2.89 | 15.43 ± 4.33 | 54.17 ± 6.49 | 56.47 ± 1.12 | 8 / 51 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=1 · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 68.68 ± 0.79 | 25.28 ± 1.55 | 40.59 ± 3.22 | 18.06 ± 0.98 | 51.46 ± 1.50 | 74.51 ± 0.89 | 24 / 78 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.02 ± 0.34 | 48.98 ± 2.98 | 61.61 ± 2.62 | 32.91 ± 3.48 | 70.52 ± 1.33 | 57.87 ± 0.53 | 245 / 252 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 68.66 ± 0.56 | 18.97 ± 2.59 | 31.25 ± 3.83 | 12.92 ± 2.06 | 54.48 ± 1.90 | 72.03 ± 0.70 | 14 / 77 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 66.02 ± 0.96 | 22.42 ± 3.16 | 35.37 ± 4.74 | 13.95 ± 2.30 | 62.45 ± 1.89 | 67.10 ± 1.12 | 58 / 254 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 0.60 | 21.07 ± 3.04 | 36.67 ± 3.33 | 10.67 ± 2.90 | 70.09 ± 4.29 | 67.92 ± 0.51 | 13 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 60.00 ± 54.77 | 60.00 ± 54.77 | 60.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [3/5] | 0.00 ± 0.00 [2/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.10 ± 2.25 | 20.00 ± 3.58 | 22.14 ± 2.99 | 18.00 ± 5.06 | 54.17 ± 6.49 | 52.99 ± 1.34 | 8 / 45 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · DP ε≈1 · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 70.09 ± 1.20 | 17.70 ± 2.05 | 30.29 ± 4.09 | 12.05 ± 1.60 | 52.97 ± 3.09 | 73.78 ± 1.01 | 35 / 180 | — |
| sex | Male | 1,009 (492/517) | 63.98 ± 0.35 | 33.12 ± 1.59 | 47.03 ± 1.75 | 19.88 ± 1.51 | 69.27 ± 0.96 | 61.39 ± 0.43 | 319 / 650 | — |
| race | African-American | 638 (332/306) | 64.42 ± 0.80 | 41.29 ± 3.25 | 55.48 ± 3.46 | 25.88 ± 3.20 | 70.01 ± 1.49 | 60.58 ± 1.05 | 247 / 350 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.19 ± 0.26 | 19.31 ± 1.41 | 30.96 ± 1.93 | 12.15 ± 1.12 | 61.09 ± 1.02 | 67.43 ± 0.37 | 75 / 345 | — |
| race | Hispanic | 91 (32/59) | 71.65 ± 0.92 | 15.60 ± 2.38 | 31.88 ± 2.61 | 6.78 ± 2.40 | 72.58 ± 6.49 | 71.62 ± 0.44 | 11 / 75 | pred+<30 |
| race | Native American | 3 (2/1) | 80.00 ± 18.26 | 46.67 ± 18.26 | 70.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 70.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.94 ± 1.71 | 15.62 ± 1.56 | 18.62 ± 1.89 | 13.14 ± 2.56 | 54.22 ± 5.34 | 56.29 ± 0.98 | 9 / 53 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 68.11 ± 1.69 | 22.08 ± 4.97 | 34.71 ± 7.32 | 16.11 ± 4.24 | 50.58 ± 3.32 | 73.18 ± 1.53 | 20 / 74 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 63.68 ± 0.74 | 45.11 ± 3.02 | 57.85 ± 3.06 | 28.89 ± 3.12 | 71.89 ± 1.28 | 57.02 ± 0.93 | 227 / 273 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 68.87 ± 0.86 | 16.70 ± 1.98 | 28.12 ± 3.12 | 11.08 ± 1.69 | 55.64 ± 2.60 | 71.54 ± 0.68 | 14 / 78 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.43 ± 0.32 | 20.06 ± 1.29 | 31.64 ± 1.72 | 12.49 ± 1.07 | 62.39 ± 1.11 | 66.20 ± 0.35 | 61 / 267 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 1.12 | 18.93 ± 2.89 | 34.00 ± 2.79 | 8.89 ± 3.14 | 72.58 ± 6.49 | 67.44 ± 0.50 | 11 / 59 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 40.00 ± 54.77 | 40.00 ± 54.77 | 40.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [2/5] | 0.00 ± 0.00 [3/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.10 ± 1.89 | 17.24 ± 1.72 | 19.29 ± 1.96 | 15.33 ± 2.98 | 54.22 ± 5.34 | 52.91 ± 1.13 | 9 / 47 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · DP ε≈1 · C=2 · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 67.52 ± 1.04 | 30.67 ± 2.66 | 47.08 ± 3.33 | 23.31 ± 2.51 | 47.61 ± 1.51 | 76.37 ± 0.72 | 62.49 / 149.20 | — |
| sex | Male | 1,009 (492/517) | 63.31 ± 0.74 | 46.30 ± 3.96 | 59.86 ± 3.44 | 33.40 ± 4.51 | 63.16 ± 1.79 | 63.57 ± 0.56 | 433.33 / 492.23 | — |
| race | African-American | 638 (332/306) | 63.74 ± 0.43 | 45.87 ± 4.19 | 59.23 ± 3.76 | 31.38 ± 4.67 | 67.33 ± 1.86 | 60.84 ± 0.65 | 266.80 / 314.02 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 64.21 ± 1.50 | 48.73 ± 3.65 | 67.00 ± 2.99 | 37.50 ± 4.12 | 52.44 ± 1.63 | 75.52 ± 0.64 | 198.01 / 200.97 | — |
| race | Hispanic | 91 (32/59) | 71.65 ± 0.49 | 17.36 ± 2.51 | 34.38 ± 3.12 | 8.14 ± 2.21 | 70.09 ± 4.29 | 72.09 ± 0.51 | 13 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 93.33 ± 14.91 | 60.00 ± 14.91 | 90.00 ± 22.36 | 0.00 ± 0.00 | 100.00 ± 0.00 | 90.00 ± 22.36 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.94 ± 2.04 | 20.00 ± 4.04 | 23.45 ± 5.67 | 17.14 ± 3.50 | 53.01 ± 5.60 | 56.67 ± 1.43 | 10 / 48 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=2 · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 67.17 ± 1.87 | 25.94 ± 4.05 | 39.26 ± 3.89 | 19.65 ± 4.27 | 48.91 ± 3.17 | 73.70 ± 0.57 | 22.49 / 72.21 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 63.05 ± 0.39 | 49.85 ± 4.28 | 61.51 ± 3.76 | 34.99 ± 4.99 | 69.24 ± 1.73 | 57.05 ± 0.63 | 244.32 / 241.81 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 63.50 ± 0.57 | 42.29 ± 2.43 | 58.77 ± 4.08 | 34.17 ± 1.70 | 45.82 ± 0.81 | 76.47 ± 1.36 | 38.00 / 53.99 | — |
| race_sex | Caucasian × Male | 339 (134/205) | 64.42 ± 2.02 | 50.57 ± 4.13 | 68.96 ± 2.82 | 38.55 ± 5.05 | 54.04 ± 2.18 | 75.19 ± 0.53 | 160.01 / 146.98 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 0.60 | 21.07 ± 3.04 | 36.67 ± 3.33 | 10.67 ± 2.90 | 70.09 ± 4.29 | 67.92 ± 0.51 | 13 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 80.00 ± 44.72 | 80.00 ± 44.72 | 80.00 ± 44.72 | — [0/5] | 100.00 ± 0.00 [4/5] | 0.00 ± — [1/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.10 ± 2.25 | 22.07 ± 4.46 | 24.29 ± 5.87 | 20.00 ± 4.08 | 53.01 ± 5.60 | 53.13 ± 1.50 | 10 / 42 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · DP ε≈1 · C=2 · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 67.82 ± 1.16 | 28.36 ± 3.28 | 43.85 ± 3.88 | 21.42 ± 3.11 | 48.01 ± 1.71 | 75.74 ± 0.66 | 54.22 / 152.42 | — |
| sex | Male | 1,009 (492/517) | 63.74 ± 0.57 | 29.14 ± 3.60 | 42.70 ± 4.17 | 16.24 ± 3.08 | 71.64 ± 2.07 | 60.60 ± 0.89 | 241.85 / 668.37 | — |
| race | African-American | 638 (332/306) | 62.89 ± 0.46 | 38.83 ± 3.29 | 51.66 ± 3.59 | 24.92 ± 2.96 | 69.30 ± 1.10 | 58.91 ± 0.84 | 217.83 / 365.92 | — |
| race | Asian | 3 (1/2) | 33.34 ± 0.01 | 33.33 ± 0.00 | 0.00 ± 0.00 | 49.99 ± 0.01 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1.00 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.24 ± 0.50 | 19.94 ± 3.98 | 31.85 ± 5.33 | 12.61 ± 3.19 | 61.16 ± 2.37 | 67.63 ± 0.94 | 62.01 / 328.18 | — |
| race | Hispanic | 91 (32/59) | 71.96 ± 0.92 | 13.02 ± 3.82 | 28.64 ± 4.76 | 4.54 ± 3.42 | 79.62 ± 10.70 | 71.17 ± 0.77 | 8.11 / 73.41 | pred+<30 |
| race | Native American | 3 (2/1) | 99.65 ± 0.61 | 66.32 ± 0.61 | 99.48 ± 0.92 | 0.00 ± 0.00 | 100.00 ± 0.00 | 98.99 ± 1.76 | 1.96 / 1.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 57.60 ± 2.03 | 13.44 ± 5.04 | 18.04 ± 4.11 | 9.63 ± 6.15 | 63.54 ± 10.36 | 57.07 ± 0.91 | 5.11 / 50.24 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=2 · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 63.36 ± 1.67 | 35.63 ± 1.98 | 48.43 ± 1.81 | 29.59 ± 2.55 | 43.67 ± 2.08 | 74.30 ± 0.82 | 35.24 / 66.56 | — |
| race_sex | African-American × Male | 532 (298/234) | 62.80 ± 0.80 | 39.47 ± 3.60 | 52.03 ± 3.89 | 23.48 ± 3.26 | 73.93 ± 1.38 | 55.65 ± 0.98 | 182.10 / 299.23 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.34 ± 0.01 | 33.33 ± 0.00 | 0.00 ± 0.00 | 49.99 ± 0.01 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1.00 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 68.56 ± 1.65 | 25.43 ± 5.23 | 40.90 ± 6.63 | 17.82 ± 4.78 | 53.47 ± 3.35 | 73.90 ± 1.23 | 17.49 / 66.07 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.58 ± 0.50 | 18.36 ± 3.62 | 29.69 ± 5.05 | 10.96 ± 2.71 | 64.21 ± 2.11 | 65.99 ± 0.94 | 44.53 / 262.11 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 86.71 ± 1.22 | 2.63 ± 4.33 | 7.34 ± 16.30 | 1.96 ± 2.79 | 17.58 ± 19.41 [4/5] | 88.16 ± 1.69 | 0 / 14.39 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.82 ± 0.88 | 15.23 ± 3.79 | 30.06 ± 4.07 | 5.35 ± 3.69 | 80.71 ± 9.67 | 67.01 ± 0.58 | 8.11 / 59.02 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 98.97 ± 1.84 | 98.97 ± 1.84 | 98.97 ± 1.84 | — [0/5] | 100.00 ± 0.00 | 0.00 ± 0.00 [3/5] | 0.96 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 99.99 ± 0.01 | 49.99 ± 0.01 | 99.99 ± 0.02 | 0.00 ± 0.00 | 100.00 ± 0.00 | 99.99 ± 0.02 | 1.00 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 79.26 ± 5.78 | 4.17 ± 5.92 | 0.30 ± 0.55 | 4.95 ± 7.02 | 8.74 ± 9.18 [4/5] | 82.61 ± 1.04 | 0 / 5.22 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 55.35 ± 1.68 | 14.40 ± 5.01 | 18.68 ± 4.24 | 10.41 ± 6.05 | 64.73 ± 8.81 | 54.11 ± 0.85 | 5.11 / 45.02 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · DP ε≈1 · C=2 · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 69.82 ± 1.31 | 20.97 ± 2.77 | 35.14 ± 3.86 | 14.62 ± 2.62 | 52.09 ± 3.43 | 74.59 ± 0.81 | 39 / 172 | — |
| sex | Male | 1,009 (492/517) | 64.30 ± 0.37 | 39.23 ± 1.80 | 53.62 ± 2.00 | 25.53 ± 1.68 | 66.67 ± 0.75 | 62.80 ± 0.56 | 377 / 586 | — |
| race | African-American | 638 (332/306) | 64.73 ± 0.38 | 47.99 ± 2.90 | 62.23 ± 2.99 | 32.55 ± 2.83 | 67.51 ± 0.90 | 62.24 ± 0.92 | 280 / 306 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.24 ± 0.59 | 24.31 ± 2.61 | 37.59 ± 3.80 | 16.15 ± 1.97 | 58.90 ± 1.17 | 68.63 ± 0.85 | 90 / 318 | — |
| race | Hispanic | 91 (32/59) | 71.87 ± 0.60 | 17.14 ± 1.25 | 34.38 ± 2.21 | 7.80 ± 0.93 | 70.57 ± 1.94 | 72.15 ± 0.57 | 14 / 74 | pred+<30 |
| race | Native American | 3 (2/1) | 93.33 ± 14.91 | 60.00 ± 14.91 | 90.00 ± 22.36 | 0.00 ± 0.00 | 100.00 ± 0.00 | 90.00 ± 22.36 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.62 ± 2.37 | 19.69 ± 3.92 | 22.76 ± 5.23 | 17.14 ± 4.04 | 52.49 ± 5.87 | 56.44 ± 1.57 | 9 / 48 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=2 · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 67.17 ± 2.05 | 26.42 ± 4.57 | 40.00 ± 6.10 | 20.00 ± 4.35 | 48.81 ± 4.04 | 73.88 ± 1.32 | 21 / 74 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.25 ± 0.41 | 52.29 ± 2.77 | 64.77 ± 2.75 | 36.41 ± 2.84 | 69.41 ± 0.79 | 58.67 ± 0.87 | 259 / 232 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 68.87 ± 0.86 | 19.18 ± 2.37 | 31.88 ± 2.61 | 12.92 ± 2.33 | 55.08 ± 2.75 | 72.20 ± 0.35 | 16 / 76 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.49 ± 0.81 | 25.78 ± 2.71 | 38.96 ± 4.13 | 17.17 ± 1.90 | 59.73 ± 1.20 | 67.52 ± 1.04 | 74 / 242 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.53 ± 0.73 | 20.80 ± 1.52 | 36.67 ± 2.36 | 10.22 ± 1.22 | 70.57 ± 1.94 | 68.02 ± 0.66 | 14 / 58 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 80.00 ± 44.72 | 80.00 ± 44.72 | 80.00 ± 44.72 | — [0/5] | 100.00 ± 0.00 [4/5] | 0.00 ± — [1/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 52.76 ± 2.61 | 21.72 ± 4.33 | 23.57 ± 5.42 | 20.00 ± 4.71 | 52.49 ± 5.87 | 52.88 ± 1.73 | 9 / 42 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · DP ε≈1 · C=2 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 69.73 ± 0.80 | 20.53 ± 2.55 | 34.29 ± 4.04 | 14.36 ± 2.06 | 51.78 ± 1.86 | 74.40 ± 0.82 | 39 / 173 | — |
| sex | Male | 1,009 (492/517) | 64.04 ± 0.37 | 39.48 ± 2.16 | 53.62 ± 2.13 | 26.03 ± 2.24 | 66.26 ± 1.12 | 62.64 ± 0.47 | 375 / 582 | — |
| race | African-American | 638 (332/306) | 64.55 ± 0.62 | 48.24 ± 4.34 | 62.29 ± 4.46 | 33.01 ± 4.27 | 67.28 ± 1.37 | 62.17 ± 1.36 | 278 / 303 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 65.87 ± 0.96 | 24.22 ± 1.15 | 36.99 ± 2.58 | 16.37 ± 0.66 | 58.10 ± 1.74 | 68.35 ± 0.86 | 100 / 324 | — |
| race | Hispanic | 91 (32/59) | 71.65 ± 0.49 | 17.36 ± 2.51 | 34.38 ± 3.12 | 8.14 ± 2.21 | 70.09 ± 4.29 | 72.09 ± 0.51 | 13 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 93.33 ± 14.91 | 60.00 ± 14.91 | 90.00 ± 22.36 | 0.00 ± 0.00 | 100.00 ± 0.00 | 90.00 ± 22.36 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.94 ± 2.04 | 20.00 ± 4.04 | 23.45 ± 5.67 | 17.14 ± 3.50 | 53.01 ± 5.60 | 56.67 ± 1.43 | 10 / 48 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=2 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 67.36 ± 1.71 | 25.09 ± 5.11 | 38.24 ± 8.05 | 18.89 ± 4.12 | 48.85 ± 3.09 | 73.63 ± 1.80 | 21 / 73 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 63.98 ± 0.49 | 52.86 ± 4.20 | 65.03 ± 4.09 | 37.35 ± 4.39 | 68.99 ± 1.21 | 58.53 ± 1.17 | 257 / 229 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 68.45 ± 0.56 | 19.59 ± 0.73 | 31.88 ± 1.40 | 13.54 ± 0.69 | 53.69 ± 1.46 | 72.05 ± 0.41 | 18 / 77 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.13 ± 1.09 | 25.55 ± 1.42 | 38.21 ± 3.00 | 17.27 ± 0.74 | 59.07 ± 1.77 | 67.21 ± 1.01 | 81 / 247 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 0.60 | 21.07 ± 3.04 | 36.67 ± 3.33 | 10.67 ± 2.90 | 70.09 ± 4.29 | 67.92 ± 0.51 | 13 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 80.00 ± 44.72 | 80.00 ± 44.72 | 80.00 ± 44.72 | — [0/5] | 100.00 ± 0.00 [4/5] | 0.00 ± — [1/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.10 ± 2.25 | 22.07 ± 4.46 | 24.29 ± 5.87 | 20.00 ± 4.08 | 53.01 ± 5.60 | 53.13 ± 1.50 | 10 / 42 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · DP ε≈1 · C=5 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 69.65 ± 3.45 | 22.04 ± 8.22 | 36.57 ± 7.86 | 15.51 ± 8.42 | 53.45 ± 6.86 | 74.84 ± 0.59 | 34 / 146 | — |
| sex | Male | 1,009 (492/517) | 64.84 ± 0.99 | 40.04 ± 3.01 | 55.00 ± 3.56 | 25.80 ± 2.76 | 67.03 ± 1.40 | 63.44 ± 1.23 | 360 / 569 | — |
| race | African-American | 638 (332/306) | 64.95 ± 1.69 | 48.40 ± 5.03 | 62.83 ± 5.12 | 32.75 ± 5.50 | 67.71 ± 2.52 | 62.60 ± 1.96 | 254 / 303 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.70 ± 1.15 | 24.40 ± 1.27 | 38.31 ± 2.03 | 15.85 ± 1.51 | 59.81 ± 2.42 | 68.93 ± 0.76 | 101 / 321 | — |
| race | Hispanic | 91 (32/59) | 70.99 ± 1.25 | 20.66 ± 4.21 | 38.12 ± 5.13 | 11.19 ± 3.90 | 65.71 ± 5.40 | 72.61 ± 0.95 | 14 / 68 | pred+<30 |
| race | Native American | 3 (2/1) | 100.00 ± 0.00 | 66.67 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 59.06 ± 2.80 | 26.25 ± 8.73 | 33.79 ± 12.53 | 20.00 ± 5.71 | 57.94 ± 2.24 | 59.64 ± 3.46 | 12 / 38 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · DP ε≈1 · C=5 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 66.60 ± 5.76 | 26.60 ± 12.40 | 39.41 ± 10.73 | 20.56 ± 13.30 | 50.29 ± 7.68 | 73.53 ± 0.82 | 19 / 56 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.62 ± 1.64 | 52.74 ± 5.22 | 65.50 ± 5.50 | 36.50 ± 5.33 | 69.67 ± 1.79 | 59.25 ± 2.26 | 235 / 223 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 69.07 ± 1.63 | 21.03 ± 5.58 | 35.00 ± 6.01 | 14.15 ± 5.37 | 56.06 ± 5.66 | 72.88 ± 0.63 | 14 / 69 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 66.02 ± 1.37 | 25.37 ± 2.08 | 39.10 ± 3.10 | 16.39 ± 2.09 | 61.00 ± 2.80 | 67.76 ± 1.03 | 74 / 247 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 86.25 ± 2.80 | 1.25 ± 2.80 | 0.00 ± 0.00 | 1.43 ± 3.19 | 0.00 ± — [1/5] | 87.33 ± 0.37 | 0 / 15 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 67.73 ± 1.46 | 24.80 ± 4.77 | 40.67 ± 5.48 | 14.22 ± 4.61 | 66.27 ± 4.90 | 68.48 ± 1.17 | 14 / 53 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 56.55 ± 3.08 | 28.97 ± 9.63 | 35.00 ± 12.98 | 23.33 ± 6.67 | 57.94 ± 2.24 | 56.19 ± 3.54 | 12 / 32 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, clipped/no noise · C=0.5 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 70.80 ± 0.99 | 2.83 ± 1.76 | 7.43 ± 4.33 | 0.77 ± 0.70 | 82.47 ± 6.49 [4/5] | 70.50 ± 0.84 | 0 / 215 | pred+<30 |
| sex | Male | 1,009 (492/517) | 57.13 ± 3.05 | 9.10 ± 5.38 | 15.37 ± 8.63 | 3.13 ± 2.34 | 86.03 ± 8.10 | 54.69 ± 1.90 | 9 / 848 | pred+<30 |
| race | African-American | 638 (332/306) | 55.71 ± 4.06 | 11.76 ± 6.57 | 18.73 ± 10.21 | 4.18 ± 2.63 | 86.05 ± 7.83 | 52.22 ± 2.39 | 9 / 513 | pred+<30 |
| race | Asian | 3 (1/2) | 60.00 ± 14.91 | 6.67 ± 14.91 | 0.00 ± 0.00 | 10.00 ± 22.36 | 0.00 ± — [1/5] | 63.33 ± 7.45 | 0 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 63.76 ± 1.05 | 3.58 ± 2.87 | 7.11 ± 4.71 | 1.41 ± 1.95 | 80.46 ± 12.77 [4/5] | 63.34 ± 0.83 | 0 / 401 | pred+<30 |
| race | Hispanic | 91 (32/59) | 68.57 ± 2.14 | 3.74 ± 2.14 | 10.62 ± 6.09 | 0.00 ± 0.00 | 100.00 ± 0.00 [4/5] | 67.38 ± 1.46 | 0 / 86 | pred+<30 |
| race | Native American | 3 (2/1) | 60.00 ± 14.91 | 26.67 ± 14.91 | 40.00 ± 22.36 | 0.00 ± 0.00 | 100.00 ± 0.00 [4/5] | 46.67 ± 7.45 | 0 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 57.81 ± 2.21 | 5.00 ± 3.20 | 8.97 ± 5.77 | 1.71 ± 1.56 | 81.67 ± 13.74 [4/5] | 56.61 ± 1.33 | 0 / 59 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=0.5 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 70.94 ± 1.69 | 4.91 ± 2.86 | 12.35 ± 7.02 | 1.39 ± 0.98 | 81.25 ± 4.17 [4/5] | 70.47 ± 1.44 | 0 / 98 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 52.67 ± 4.58 | 13.12 ± 7.33 | 19.46 ± 10.62 | 5.04 ± 3.15 | 86.11 ± 7.80 | 48.24 ± 2.43 | 9 / 415 | pred+<30 |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 60.00 ± 14.91 | 6.67 ± 14.91 | 0.00 ± 0.00 | 10.00 ± 22.36 | 0.00 ± — [1/5] | 63.33 ± 7.45 | 0 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 67.84 ± 0.46 | 1.24 ± 1.13 | 3.12 ± 2.21 | 0.31 ± 0.69 | 91.67 ± 16.67 [4/5] | 67.64 ± 0.39 | 0 / 94 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 62.60 ± 1.22 | 4.25 ± 3.37 | 8.06 ± 5.31 | 1.76 ± 2.35 | 79.61 ± 12.60 [4/5] | 62.07 ± 0.93 | 0 / 307 | pred+<30 |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 64.53 ± 2.60 | 4.53 ± 2.60 | 11.33 ± 6.50 | 0.00 ± 0.00 | 100.00 ± 0.00 [4/5] | 62.89 ± 1.66 | 0 / 70 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | — [0/5] | 0.00 ± 0.00 | 0 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 90.00 ± 22.36 | 40.00 ± 22.36 | 80.00 ± 44.72 | 0.00 ± 0.00 | 100.00 ± 0.00 [4/5] | 90.00 ± 22.36 | 0 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 55.17 ± 2.44 | 5.52 ± 3.53 | 9.29 ± 5.98 | 2.00 ± 1.83 | 81.67 ± 13.74 [4/5] | 53.69 ± 1.38 | 0 / 53 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, clipped/no noise · C=1 · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 67.76 ± 2.50 | 29.43 ± 6.31 | 45.46 ± 6.28 | 22.23 ± 6.36 | 48.72 ± 5.29 | 76.10 ± 0.68 | 42.94 / 146.59 | — |
| sex | Male | 1,009 (492/517) | 63.03 ± 0.71 | 43.10 ± 8.69 | 56.29 ± 9.01 | 30.54 ± 8.44 | 64.23 ± 3.37 | 62.75 ± 1.78 | 289.02 / 505.26 | — |
| race | African-American | 638 (332/306) | 63.00 ± 0.58 | 43.62 ± 9.13 | 56.36 ± 9.01 | 29.79 ± 9.29 | 67.95 ± 4.24 | 59.93 ± 1.60 | 182.80 / 311.88 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 64.77 ± 1.43 | 45.06 ± 9.16 | 62.90 ± 10.48 | 34.09 ± 8.41 | 53.57 ± 2.64 | 74.63 ± 2.56 | 128.15 / 207.97 | — |
| race | Hispanic | 91 (32/59) | 71.65 ± 0.92 | 15.60 ± 2.84 | 31.88 ± 4.07 | 6.78 ± 2.40 | 72.56 ± 6.02 | 71.63 ± 0.86 | 11 / 74 | pred+<30 |
| race | Native American | 3 (2/1) | 80.00 ± 18.26 | 46.67 ± 18.26 | 70.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 70.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 56.56 ± 2.04 | 15.62 ± 3.98 | 19.31 ± 3.08 | 12.57 ± 5.19 | 57.40 ± 8.89 | 56.64 ± 0.98 | 7 / 50 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=1 · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 67.12 ± 3.93 | 25.37 ± 7.92 | 38.28 ± 6.44 | 19.27 ± 8.68 | 51.12 ± 11.62 | 73.47 ± 0.52 | 13.89 / 70.60 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 62.18 ± 1.25 | 47.26 ± 9.39 | 58.43 ± 9.34 | 33.03 ± 9.50 | 69.79 ± 3.38 | 56.10 ± 1.81 | 168.91 / 240.88 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 64.53 ± 2.00 | 40.43 ± 6.01 | 57.52 ± 6.46 | 32.02 ± 5.88 | 47.21 ± 2.58 | 76.56 ± 1.29 | 29.05 / 53.99 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 64.84 ± 1.57 | 46.38 ± 10.08 | 64.19 ± 11.48 | 34.74 ± 9.27 | 55.19 ± 2.94 | 74.03 ± 2.98 | 99.10 / 153.98 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 1.12 | 18.93 ± 3.45 | 34.00 ± 4.35 | 8.89 ± 3.14 | 72.56 ± 6.02 | 67.46 ± 0.96 | 11 / 58 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 40.00 ± 54.77 | 40.00 ± 54.77 | 40.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [2/5] | 0.00 ± 0.00 [3/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.79 ± 2.25 | 17.24 ± 4.40 | 20.00 ± 3.19 | 14.67 ± 6.06 | 57.40 ± 8.89 | 53.30 ± 1.22 | 7 / 44 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, clipped/no noise · C=1 · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 66.28 ± 1.39 | 28.25 ± 4.80 | 41.17 ± 5.57 | 22.46 ± 4.46 | 45.36 ± 1.74 | 74.64 ± 0.71 | 50.59 / 151.11 | — |
| sex | Male | 1,009 (492/517) | 63.42 ± 0.65 | 28.91 ± 4.01 | 42.13 ± 4.76 | 16.32 ± 3.29 | 71.29 ± 2.03 | 60.35 ± 1.01 | 233.14 / 676.20 | — |
| race | African-American | 638 (332/306) | 62.39 ± 0.65 | 38.85 ± 3.97 | 51.19 ± 4.37 | 25.47 ± 3.56 | 68.66 ± 1.26 | 58.51 ± 1.03 | 211.85 / 361.74 | — |
| race | Asian | 3 (1/2) | 33.36 ± 0.02 | 33.32 ± 0.02 | 0.02 ± 0.01 | 49.97 ± 0.03 | 0.02 ± 0.01 | 50.02 ± 0.02 | 1.00 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 65.90 ± 0.23 | 19.17 ± 4.26 | 30.39 ± 5.75 | 12.27 ± 3.34 | 60.79 ± 2.38 | 67.25 ± 0.96 | 56.64 / 336.09 | — |
| race | Hispanic | 91 (32/59) | 71.06 ± 0.69 | 13.14 ± 5.29 | 27.53 ± 7.65 | 5.33 ± 4.07 | 77.72 ± 12.88 | 70.72 ± 1.32 | 6.55 / 74.74 | pred+<30 |
| race | Native American | 3 (2/1) | 91.64 ± 12.27 | 58.32 ± 12.26 | 87.47 ± 18.40 | 0.02 ± 0.01 | 99.99 ± 0.01 | 84.91 ± 21.23 | 1.18 / 1.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 56.08 ± 1.77 | 14.66 ± 3.85 | 17.71 ± 2.58 | 12.13 ± 5.05 | 56.43 ± 8.44 | 56.28 ± 0.77 | 6.18 / 51.74 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=1 · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 61.78 ± 1.50 | 36.54 ± 3.20 | 47.39 ± 2.73 | 31.42 ± 3.45 | 41.69 ± 1.34 | 73.41 ± 0.20 | 35.10 / 63.01 | — |
| race_sex | African-American × Male | 532 (298/234) | 62.51 ± 0.98 | 39.31 ± 4.17 | 51.62 ± 4.57 | 23.63 ± 3.67 | 73.67 ± 1.41 | 55.41 ± 1.15 | 176.75 / 298.73 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.36 ± 0.02 | 33.32 ± 0.02 | 0.02 ± 0.01 | 49.97 ± 0.03 | 0.02 ± 0.01 | 50.02 ± 0.02 | 1.00 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 67.18 ± 1.44 | 24.31 ± 6.71 | 37.10 ± 8.02 | 18.02 ± 6.07 | 51.14 ± 3.62 | 72.66 ± 1.05 | 15.30 / 67.21 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.54 ± 0.59 | 17.69 ± 3.61 | 28.79 ± 5.28 | 10.44 ± 2.52 | 64.57 ± 1.67 | 65.84 ± 1.02 | 41.33 / 268.62 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 85.81 ± 1.59 | 2.73 ± 3.20 | 4.15 ± 9.29 | 2.52 ± 2.57 | 11.11 ± 19.24 [3/5] | 87.70 ± 0.89 | 0 / 14.75 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 67.91 ± 0.89 | 15.36 ± 5.91 | 29.09 ± 7.91 | 6.21 ± 4.67 | 79.22 ± 11.60 | 66.56 ± 1.41 | 6.55 / 59.29 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 75.02 ± 36.73 | 75.02 ± 36.73 | 75.02 ± 36.73 | — [0/5] | 100.00 ± 0.00 | 0.00 ± 0.00 [3/5] | 0.19 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 99.95 ± 0.04 | 49.97 ± 0.03 | 99.92 ± 0.07 | 0.02 ± 0.01 | 99.98 ± 0.01 | 99.92 ± 0.07 | 1.00 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 77.54 ± 5.71 | 5.80 ± 5.71 | 0.00 ± 0.00 | 6.96 ± 6.85 | 0.00 ± 0.00 [3/5] | 82.26 ± 1.08 | 0 / 5.23 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.86 ± 1.38 | 15.57 ± 3.78 | 18.34 ± 2.67 | 12.99 ± 4.91 | 58.13 ± 6.89 | 53.29 ± 0.68 | 6.18 / 46.29 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, clipped/no noise · C=1 · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 69.82 ± 0.79 | 19.73 ± 2.76 | 33.14 ± 3.96 | 13.72 ± 2.34 | 52.16 ± 2.11 | 74.22 ± 0.73 | 37 / 172 | — |
| sex | Male | 1,009 (492/517) | 64.24 ± 0.24 | 35.68 ± 3.98 | 49.92 ± 3.96 | 22.13 ± 4.01 | 68.42 ± 2.19 | 62.07 ± 0.67 | 314 / 601 | — |
| race | African-American | 638 (332/306) | 64.73 ± 0.55 | 44.23 ± 3.68 | 58.61 ± 3.41 | 28.63 ± 4.05 | 69.07 ± 1.78 | 61.41 ± 0.76 | 263 / 323 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.10 ± 0.41 | 21.42 ± 3.86 | 33.61 ± 5.28 | 13.93 ± 3.02 | 59.95 ± 1.63 | 67.87 ± 0.98 | 73 / 325 | — |
| race | Hispanic | 91 (32/59) | 71.65 ± 0.49 | 16.48 ± 3.64 | 33.12 ± 4.74 | 7.46 ± 3.08 | 71.78 ± 6.57 | 71.87 ± 0.78 | 11 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 80.00 ± 18.26 | 46.67 ± 18.26 | 70.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 70.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 56.56 ± 0.70 | 18.12 ± 5.13 | 22.07 ± 5.23 | 14.86 ± 5.11 | 55.85 ± 3.83 | 56.88 ± 0.37 | 8 / 49 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=1 · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 67.74 ± 1.69 | 25.09 ± 4.09 | 38.82 ± 4.83 | 18.61 ± 4.00 | 49.91 ± 3.18 | 73.82 ± 0.90 | 22 / 74 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.14 ± 0.43 | 48.05 ± 4.01 | 60.87 ± 3.45 | 31.71 ± 4.77 | 71.10 ± 1.92 | 57.84 ± 0.57 | 233 / 249 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 68.66 ± 0.56 | 18.14 ± 3.47 | 30.00 ± 4.74 | 12.31 ± 2.88 | 54.86 ± 2.32 | 71.81 ± 0.74 | 14 / 76 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.37 ± 0.61 | 22.36 ± 3.99 | 34.48 ± 5.42 | 14.44 ± 3.12 | 61.15 ± 1.76 | 66.68 ± 1.06 | 59 / 249 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 0.60 | 20.00 ± 4.42 | 35.33 ± 5.06 | 9.78 ± 4.04 | 71.78 ± 6.57 | 67.70 ± 0.77 | 11 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 40.00 ± 54.77 | 40.00 ± 54.77 | 40.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [2/5] | 0.00 ± 0.00 [3/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.79 ± 0.77 | 20.00 ± 5.67 | 22.86 ± 5.42 | 17.33 ± 5.96 | 55.85 ± 3.83 | 53.45 ± 0.36 | 8 / 43 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, clipped/no noise · C=1 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 70.00 ± 1.01 | 17.26 ± 1.60 | 29.43 ± 2.96 | 11.79 ± 1.40 | 52.83 ± 2.95 | 73.59 ± 0.72 | 34 / 182 | — |
| sex | Male | 1,009 (492/517) | 64.10 ± 0.31 | 32.61 ± 1.85 | 46.63 ± 1.98 | 19.26 ± 1.77 | 69.77 ± 1.13 | 61.39 ± 0.44 | 310 / 650 | — |
| race | African-American | 638 (332/306) | 64.33 ± 0.28 | 40.50 ± 1.37 | 54.64 ± 1.48 | 25.16 ± 1.29 | 70.21 ± 0.56 | 60.33 ± 0.42 | 250 / 366 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.47 ± 0.38 | 19.04 ± 2.32 | 30.96 ± 3.42 | 11.70 ± 1.67 | 62.00 ± 0.99 | 67.55 ± 0.69 | 72 / 342 | — |
| race | Hispanic | 91 (32/59) | 71.65 ± 0.92 | 15.60 ± 2.84 | 31.88 ± 4.07 | 6.78 ± 2.40 | 72.56 ± 6.02 | 71.63 ± 0.86 | 11 / 74 | pred+<30 |
| race | Native American | 3 (2/1) | 80.00 ± 18.26 | 46.67 ± 18.26 | 70.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 70.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 56.56 ± 2.04 | 15.62 ± 3.98 | 19.31 ± 3.08 | 12.57 ± 5.19 | 57.40 ± 8.89 | 56.64 ± 0.98 | 7 / 50 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=1 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 67.36 ± 1.27 | 21.32 ± 3.98 | 32.35 ± 5.50 | 16.11 ± 3.49 | 48.81 ± 2.95 | 72.45 ± 1.03 | 20 / 76 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 63.72 ± 0.35 | 44.32 ± 1.58 | 57.18 ± 1.55 | 27.95 ± 1.70 | 72.28 ± 0.74 | 56.93 ± 0.43 | 230 / 282 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 69.48 ± 0.56 | 16.49 ± 1.93 | 28.75 ± 3.42 | 10.46 ± 1.29 | 57.50 ± 1.37 | 71.86 ± 0.73 | 14 / 79 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.60 ± 0.49 | 19.76 ± 2.45 | 31.49 ± 3.48 | 12.10 ± 1.84 | 63.08 ± 1.36 | 66.27 ± 0.71 | 58 / 263 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 1.12 | 18.93 ± 3.45 | 34.00 ± 4.35 | 8.89 ± 3.14 | 72.56 ± 6.02 | 67.46 ± 0.96 | 11 / 58 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 40.00 ± 54.77 | 40.00 ± 54.77 | 40.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [2/5] | 0.00 ± 0.00 [3/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.79 ± 2.25 | 17.24 ± 4.40 | 20.00 ± 3.19 | 14.67 ± 6.06 | 57.40 ± 8.89 | 53.30 ± 1.22 | 7 / 44 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, clipped/no noise · C=2 · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 67.37 ± 1.02 | 30.85 ± 3.16 | 47.12 ± 4.21 | 23.55 ± 2.83 | 47.38 ± 1.48 | 76.34 ± 0.90 | 60.84 / 146.03 | — |
| sex | Male | 1,009 (492/517) | 63.09 ± 0.43 | 46.13 ± 1.45 | 59.45 ± 1.34 | 33.46 ± 1.66 | 62.86 ± 0.74 | 63.30 ± 0.39 | 443.20 / 527.57 | — |
| race | African-American | 638 (332/306) | 63.10 ± 0.74 | 45.78 ± 2.27 | 58.53 ± 2.45 | 31.95 ± 2.31 | 66.56 ± 1.00 | 60.22 ± 0.86 | 267.03 / 335.63 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 64.55 ± 0.86 | 48.10 ± 1.60 | 66.61 ± 1.19 | 36.72 ± 1.94 | 52.75 ± 0.99 | 75.50 ± 0.36 | 201.01 / 219.21 | — |
| race | Hispanic | 91 (32/59) | 71.43 ± 0.00 | 18.90 ± 1.20 | 36.25 ± 1.71 | 9.49 ± 0.93 | 67.50 ± 1.14 | 72.36 ± 0.33 | 16 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 93.33 ± 14.91 | 60.00 ± 14.91 | 90.00 ± 22.36 | 0.00 ± 0.00 | 100.00 ± 0.00 | 90.00 ± 22.36 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 56.25 ± 1.10 | 20.94 ± 3.60 | 24.83 ± 5.11 | 17.71 ± 2.39 | 53.46 ± 2.24 | 56.95 ± 0.99 | 10 / 48 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=2 · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 67.03 ± 1.91 | 26.54 ± 3.70 | 39.98 ± 3.01 | 20.19 ± 4.09 | 48.69 ± 3.42 | 73.79 ± 0.35 | 22.84 / 73.02 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 62.32 ± 0.83 | 49.62 ± 2.10 | 60.65 ± 2.46 | 35.56 ± 1.84 | 68.48 ± 0.60 | 56.28 ± 0.99 | 244.19 / 261.39 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 63.30 ± 1.17 | 42.04 ± 3.21 | 58.10 ± 5.23 | 34.14 ± 2.53 | 45.56 ± 1.49 | 76.22 ± 1.81 | 38.00 / 51.01 | — |
| race_sex | Caucasian × Male | 339 (134/205) | 64.90 ± 1.32 | 49.83 ± 1.77 | 68.64 ± 0.76 | 37.54 ± 2.54 | 54.49 ± 1.48 | 75.28 ± 0.50 | 163.01 / 163.17 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.00 ± 0.00 | 22.93 ± 1.46 | 38.67 ± 1.83 | 12.44 ± 1.22 | 67.50 ± 1.14 | 68.17 ± 0.34 | 16 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 80.00 ± 44.72 | 80.00 ± 44.72 | 80.00 ± 44.72 | — [0/5] | 100.00 ± 0.00 [4/5] | 0.00 ± — [1/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.45 ± 1.22 | 23.10 ± 3.97 | 25.71 ± 5.30 | 20.67 ± 2.79 | 53.46 ± 2.24 | 53.40 ± 0.95 | 10 / 42 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, clipped/no noise · C=2 · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 66.31 ± 0.69 | 30.93 ± 1.89 | 45.54 ± 3.13 | 24.37 ± 1.50 | 45.60 ± 1.05 | 75.59 ± 0.83 | 65.92 / 151.44 | — |
| sex | Male | 1,009 (492/517) | 63.66 ± 0.37 | 31.94 ± 1.26 | 45.49 ± 1.63 | 19.05 ± 0.92 | 69.44 ± 0.38 | 60.95 ± 0.47 | 306.15 / 667.62 | — |
| race | African-American | 638 (332/306) | 62.79 ± 0.33 | 42.34 ± 1.63 | 54.93 ± 1.71 | 28.69 ± 1.59 | 67.52 ± 0.64 | 59.33 ± 0.46 | 255.13 / 356.17 | — |
| race | Asian | 3 (1/2) | 33.97 ± 0.92 | 33.05 ± 0.40 | 0.54 ± 0.77 | 49.31 ± 0.99 | 0.55 ± 0.79 | 50.47 ± 0.68 | 0.97 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 65.71 ± 0.62 | 21.79 ± 2.10 | 33.59 ± 3.34 | 14.54 ± 1.42 | 58.69 ± 1.06 | 67.69 ± 0.81 | 84.53 / 327.04 | — |
| race | Hispanic | 91 (32/59) | 71.37 ± 0.62 | 15.41 ± 2.30 | 31.20 ± 2.44 | 6.85 ± 2.23 | 71.83 ± 5.33 | 71.41 ± 0.25 | 11.18 / 74.39 | pred+<30 |
| race | Native American | 3 (2/1) | 99.18 ± 1.17 | 66.20 ± 0.66 | 99.04 ± 1.37 | 0.54 ± 0.77 | 99.73 ± 0.39 | 98.14 ± 2.64 | 1.96 / 1.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 56.42 ± 1.33 | 15.67 ± 2.30 | 19.20 ± 1.60 | 12.74 ± 3.17 | 56.02 ± 4.96 | 56.57 ± 0.66 | 8.21 / 52.14 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=2 · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 61.31 ± 1.47 | 39.35 ± 1.90 | 51.02 ± 1.62 | 33.83 ± 2.38 | 41.64 ± 1.55 | 74.09 ± 0.71 | 38.83 / 62.06 | — |
| race_sex | African-American × Male | 532 (298/234) | 63.08 ± 0.30 | 42.94 ± 1.70 | 55.38 ± 1.75 | 27.10 ± 1.67 | 72.26 ± 0.63 | 56.20 ± 0.43 | 216.30 / 294.11 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.97 ± 0.92 | 33.05 ± 0.40 | 0.54 ± 0.77 | 49.31 ± 0.99 | 0.55 ± 0.79 | 50.47 ± 0.68 | 0.97 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 67.30 ± 1.28 | 26.89 ± 4.54 | 41.19 ± 5.54 | 19.85 ± 4.16 | 50.82 ± 2.64 | 73.50 ± 0.99 | 20.99 / 65.89 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.26 ± 0.78 | 20.33 ± 1.69 | 31.78 ± 3.00 | 12.86 ± 0.95 | 61.74 ± 1.17 | 66.16 ± 0.81 | 63.54 / 261.15 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 86.98 ± 1.16 | 4.86 ± 4.99 | 17.36 ± 18.96 | 3.07 ± 3.13 | 44.43 ± 9.61 [3/5] | 89.22 ± 1.99 | 0 / 14.16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.04 ± 0.71 | 17.66 ± 1.80 | 32.13 ± 1.54 | 8.02 ± 2.04 | 73.10 ± 4.32 | 67.03 ± 0.21 | 11.18 / 60.23 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 99.99 ± 0.01 | 99.99 ± 0.01 | 99.99 ± 0.01 | — [0/5] | 100.00 ± 0.00 | 0.00 ± — [1/5] | 1.00 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 98.77 ± 1.76 | 49.31 ± 0.99 | 98.08 ± 2.75 | 0.54 ± 0.77 | 99.44 ± 0.80 | 98.15 ± 2.64 | 0.96 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 77.89 ± 7.46 | 5.45 ± 7.46 | 0.00 ± 0.00 | 6.54 ± 8.95 | 0.00 ± 0.01 [2/5] | 82.28 ± 1.44 | 0 / 5.17 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 54.20 ± 0.88 | 16.73 ± 1.87 | 19.88 ± 1.65 | 13.78 ± 2.37 | 57.59 ± 3.28 | 53.55 ± 0.49 | 8.21 / 46.97 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, clipped/no noise · C=2 · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 70.44 ± 0.79 | 20.88 ± 1.99 | 36.00 ± 3.56 | 14.10 ± 1.50 | 53.39 ± 1.97 | 74.96 ± 0.82 | 41 / 174 | — |
| sex | Male | 1,009 (492/517) | 64.60 ± 0.54 | 39.76 ± 3.61 | 54.47 ± 3.76 | 25.76 ± 3.55 | 66.92 ± 1.86 | 63.18 ± 0.93 | 342 / 567 | — |
| race | African-American | 638 (332/306) | 65.14 ± 0.53 | 48.34 ± 3.33 | 62.95 ± 3.40 | 32.48 ± 3.33 | 67.83 ± 1.19 | 62.74 ± 1.17 | 282 / 298 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.47 ± 0.34 | 24.54 ± 3.78 | 38.19 ± 5.01 | 16.15 ± 3.04 | 59.47 ± 1.93 | 68.85 ± 0.94 | 78 / 318 | — |
| race | Hispanic | 91 (32/59) | 71.87 ± 0.60 | 18.46 ± 2.38 | 36.25 ± 2.80 | 8.81 ± 2.21 | 69.50 ± 4.48 | 72.52 ± 0.43 | 13 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 86.67 ± 18.26 | 53.33 ± 18.26 | 80.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 80.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 57.19 ± 0.86 | 21.25 ± 5.01 | 26.21 ± 5.23 | 17.14 ± 4.95 | 56.51 ± 3.76 | 57.55 ± 0.57 | 8 / 48 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=2 · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 68.87 ± 1.76 | 25.85 ± 2.37 | 41.76 ± 2.46 | 18.33 ± 2.85 | 52.03 ± 3.70 | 74.81 ± 0.79 | 25 / 76 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.40 ± 0.74 | 52.82 ± 3.73 | 65.37 ± 3.56 | 36.84 ± 4.09 | 69.39 ± 1.43 | 58.95 ± 1.30 | 255 / 222 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 68.66 ± 0.56 | 19.79 ± 3.04 | 32.50 ± 4.19 | 13.54 ± 2.53 | 54.38 ± 2.02 | 72.26 ± 0.68 | 14 / 76 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.84 ± 0.38 | 25.90 ± 4.02 | 39.55 ± 5.25 | 16.98 ± 3.24 | 60.59 ± 1.98 | 67.80 ± 1.03 | 64 / 241 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.53 ± 0.73 | 22.40 ± 2.89 | 38.67 ± 2.98 | 11.56 ± 2.90 | 69.50 ± 4.48 | 68.39 ± 0.43 | 13 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 60.00 ± 54.77 | 60.00 ± 54.77 | 60.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [3/5] | 0.00 ± 0.00 [2/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 54.48 ± 0.94 | 23.45 ± 5.53 | 27.14 ± 5.42 | 20.00 ± 5.77 | 56.51 ± 3.76 | 54.06 ± 0.59 | 8 / 42 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, clipped/no noise · C=2 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 70.97 ± 1.11 | 20.88 ± 1.31 | 36.86 ± 1.20 | 13.72 ± 1.67 | 54.78 ± 2.70 | 75.28 ± 0.43 | 45 / 174 | — |
| sex | Male | 1,009 (492/517) | 64.30 ± 0.36 | 39.46 ± 1.32 | 53.86 ± 1.33 | 25.76 ± 1.39 | 66.57 ± 0.77 | 62.84 ± 0.36 | 383 / 595 | — |
| race | African-American | 638 (332/306) | 64.95 ± 0.61 | 48.03 ± 1.99 | 62.47 ± 1.57 | 32.35 ± 2.55 | 67.73 ± 1.27 | 62.43 ± 0.46 | 292 / 317 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.51 ± 0.40 | 24.22 ± 2.11 | 37.83 ± 2.93 | 15.85 ± 1.66 | 59.52 ± 1.09 | 68.78 ± 0.63 | 90 / 323 | — |
| race | Hispanic | 91 (32/59) | 71.43 ± 0.00 | 18.90 ± 1.20 | 36.25 ± 1.71 | 9.49 ± 0.93 | 67.50 ± 1.14 | 72.36 ± 0.33 | 16 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 93.33 ± 14.91 | 60.00 ± 14.91 | 90.00 ± 22.36 | 0.00 ± 0.00 | 100.00 ± 0.00 | 90.00 ± 22.36 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 56.25 ± 1.10 | 20.94 ± 3.60 | 24.83 ± 5.11 | 17.71 ± 2.39 | 53.46 ± 2.24 | 56.95 ± 0.99 | 10 / 48 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=2 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 69.25 ± 2.37 | 25.47 ± 3.34 | 41.76 ± 2.46 | 17.78 ± 4.10 | 53.00 ± 4.32 | 74.92 ± 0.77 | 24 / 73 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.10 ± 0.44 | 52.52 ± 2.05 | 64.83 ± 1.53 | 36.84 ± 2.76 | 69.18 ± 1.13 | 58.51 ± 0.27 | 268 / 238 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 69.28 ± 0.46 | 20.00 ± 0.92 | 33.75 ± 1.40 | 13.23 ± 0.84 | 55.69 ± 1.26 | 72.68 ± 0.33 | 18 / 77 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.72 ± 0.57 | 25.43 ± 2.46 | 38.81 ± 3.34 | 16.68 ± 1.99 | 60.40 ± 1.44 | 67.58 ± 0.75 | 72 / 246 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.00 ± 0.00 | 22.93 ± 1.46 | 38.67 ± 1.83 | 12.44 ± 1.22 | 67.50 ± 1.14 | 68.17 ± 0.34 | 16 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 80.00 ± 44.72 | 80.00 ± 44.72 | 80.00 ± 44.72 | — [0/5] | 100.00 ± 0.00 [4/5] | 0.00 ± — [1/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.45 ± 1.22 | 23.10 ± 3.97 | 25.71 ± 5.30 | 20.67 ± 2.79 | 53.46 ± 2.24 | 53.40 ± 0.95 | 10 / 42 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, clipped/no noise · C=5 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 70.53 ± 0.67 | 18.50 ± 0.85 | 32.29 ± 1.63 | 12.31 ± 0.84 | 54.08 ± 1.82 | 74.27 ± 0.45 | 39 / 182 | — |
| sex | Male | 1,009 (492/517) | 64.44 ± 0.35 | 38.81 ± 2.63 | 53.33 ± 2.62 | 24.99 ± 2.69 | 67.08 ± 1.34 | 62.83 ± 0.55 | 360 / 578 | — |
| race | African-American | 638 (332/306) | 65.08 ± 0.59 | 47.40 ± 1.91 | 61.99 ± 1.34 | 31.57 ± 2.57 | 68.10 ± 1.33 | 62.39 ± 0.24 | 287 / 321 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.51 ± 0.54 | 23.03 ± 3.65 | 36.27 ± 4.85 | 14.89 ± 2.98 | 60.21 ± 2.43 | 68.51 ± 0.95 | 76 / 319 | — |
| race | Hispanic | 91 (32/59) | 71.65 ± 0.92 | 16.92 ± 2.76 | 33.75 ± 3.42 | 7.80 ± 2.57 | 70.77 ± 5.62 | 71.97 ± 0.65 | 13 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 80.00 ± 18.26 | 46.67 ± 18.26 | 70.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 70.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.94 ± 2.32 | 20.00 ± 6.67 | 23.45 ± 6.63 | 17.14 ± 7.28 | 54.81 ± 9.75 | 56.64 ± 1.29 | 7 / 45 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, clipped/no noise · C=5 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 68.49 ± 1.43 | 23.21 ± 2.88 | 37.06 ± 2.63 | 16.67 ± 3.11 | 51.47 ± 2.82 | 73.71 ± 0.39 | 23 / 76 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.40 ± 0.59 | 52.22 ± 2.33 | 64.83 ± 1.62 | 36.15 ± 3.26 | 69.60 ± 1.39 | 58.77 ± 0.30 | 263 / 238 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 69.48 ± 1.18 | 17.32 ± 2.23 | 30.00 ± 2.80 | 11.08 ± 2.28 | 57.46 ± 4.27 | 72.07 ± 0.63 | 14 / 78 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.66 ± 0.61 | 24.66 ± 4.08 | 37.76 ± 5.50 | 16.10 ± 3.22 | 60.75 ± 2.16 | 67.39 ± 1.16 | 62 / 241 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 1.12 | 20.53 ± 3.35 | 36.00 ± 3.65 | 10.22 ± 3.37 | 70.77 ± 5.62 | 67.80 ± 0.72 | 13 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 40.00 ± 54.77 | 40.00 ± 54.77 | 40.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [2/5] | 0.00 ± 0.00 [3/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.10 ± 2.56 | 22.07 ± 7.36 | 24.29 ± 6.87 | 20.00 ± 8.50 | 54.81 ± 9.75 | 53.07 ± 1.47 | 7 / 39 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, unclipped · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 67.72 ± 0.64 | 29.13 ± 1.90 | 44.91 ± 2.85 | 22.05 ± 1.62 | 47.77 ± 1.08 | 75.94 ± 0.68 | 59.57 / 154.43 | — |
| sex | Male | 1,009 (492/517) | 62.92 ± 0.82 | 46.77 ± 3.66 | 59.94 ± 3.11 | 34.23 ± 4.24 | 62.60 ± 1.83 | 63.32 ± 0.56 | 428.20 / 505.84 | — |
| race | African-American | 638 (332/306) | 63.44 ± 0.93 | 45.82 ± 3.50 | 58.90 ± 3.54 | 31.63 ± 3.71 | 66.97 ± 1.61 | 60.56 ± 1.17 | 264.93 / 324.88 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 63.90 ± 1.42 | 49.31 ± 3.43 | 67.35 ± 2.69 | 38.23 ± 3.90 | 52.08 ± 1.60 | 75.49 ± 0.43 | 197.15 / 205.18 | — |
| race | Hispanic | 91 (32/59) | 71.87 ± 1.25 | 16.70 ± 2.84 | 33.75 ± 2.61 | 7.46 ± 3.08 | 72.08 ± 7.82 | 72.03 ± 0.38 | 12 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 80.00 ± 18.26 | 46.67 ± 18.26 | 70.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 70.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.94 ± 2.32 | 20.00 ± 6.67 | 23.45 ± 6.63 | 17.14 ± 7.28 | 54.81 ± 9.75 | 56.64 ± 1.29 | 7 / 45 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, unclipped · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 67.78 ± 1.19 | 23.62 ± 2.87 | 36.60 ± 3.82 | 17.49 ± 2.69 | 49.82 ± 2.57 | 73.39 ± 0.80 | 21.53 / 76.44 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 62.58 ± 0.91 | 50.24 ± 4.02 | 61.44 ± 3.83 | 35.98 ± 4.50 | 68.59 ± 1.63 | 56.64 ± 1.21 | 243.39 / 242.70 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 63.70 ± 0.46 | 41.65 ± 2.23 | 58.11 ± 3.55 | 33.55 ± 1.65 | 46.02 ± 0.61 | 76.35 ± 1.13 | 37.04 / 54.04 | — |
| race_sex | Caucasian × Male | 339 (134/205) | 63.95 ± 1.91 | 51.50 ± 3.85 | 69.55 ± 2.54 | 39.71 ± 4.74 | 53.50 ± 2.14 | 75.18 ± 0.39 | 160.11 / 151.14 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.53 ± 1.52 | 20.27 ± 3.45 | 36.00 ± 2.79 | 9.78 ± 4.04 | 72.08 ± 7.82 | 67.89 ± 0.47 | 12 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 40.00 ± 54.77 | 40.00 ± 54.77 | 40.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [2/5] | 0.00 ± 0.00 [3/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.10 ± 2.56 | 22.07 ± 7.36 | 24.29 ± 6.87 | 20.00 ± 8.50 | 54.81 ± 9.75 | 53.07 ± 1.47 | 7 / 39 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, unclipped · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 67.19 ± 1.11 | 28.43 ± 2.70 | 42.93 ± 3.43 | 21.93 ± 2.56 | 46.83 ± 1.63 | 75.31 ± 0.71 | 58.05 / 153.34 | — |
| sex | Male | 1,009 (492/517) | 63.66 ± 0.24 | 29.16 ± 2.18 | 42.63 ± 2.34 | 16.33 ± 2.05 | 71.38 ± 1.42 | 60.52 ± 0.43 | 276.67 / 678.01 | — |
| race | African-American | 638 (332/306) | 62.95 ± 0.55 | 39.55 ± 2.14 | 52.40 ± 2.44 | 25.60 ± 1.90 | 68.98 ± 0.75 | 59.05 ± 0.73 | 244.88 / 361.56 | — |
| race | Asian | 3 (1/2) | 33.60 ± 0.58 | 33.18 ± 0.34 | 0.17 ± 0.36 | 49.68 ± 0.69 | 0.17 ± 0.37 | 50.20 ± 0.43 | 0.98 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 65.64 ± 0.61 | 18.93 ± 2.44 | 29.75 ± 2.81 | 12.29 ± 2.30 | 60.04 ± 2.50 | 67.01 ± 0.41 | 70.68 / 341.32 | — |
| race | Hispanic | 91 (32/59) | 72.29 ± 1.51 | 12.85 ± 3.47 | 28.88 ± 5.14 | 4.16 ± 3.05 | 80.61 ± 8.78 | 71.33 ± 1.13 | 8.10 / 74.41 | pred+<30 |
| race | Native American | 3 (2/1) | 95.58 ± 7.86 | 62.36 ± 7.92 | 93.46 ± 11.83 | 0.17 ± 0.36 | 99.92 ± 0.18 | 90.92 ± 14.91 | 1.45 / 1.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 57.23 ± 2.19 | 14.11 ± 4.18 | 18.38 ± 2.54 | 10.57 ± 5.72 | 61.10 ± 9.80 | 56.91 ± 0.98 | 7.04 / 50.51 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, unclipped · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 62.70 ± 0.57 | 35.73 ± 1.48 | 47.56 ± 1.58 | 30.15 ± 1.47 | 42.71 ± 0.55 | 73.83 ± 0.27 | 36.54 / 65.50 | — |
| race_sex | African-American × Male | 532 (298/234) | 63.01 ± 0.68 | 40.31 ± 2.30 | 52.96 ± 2.55 | 24.20 ± 2.10 | 73.63 ± 0.88 | 55.88 ± 0.79 | 206.84 / 296.06 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.60 ± 0.58 | 33.18 ± 0.34 | 0.17 ± 0.36 | 49.68 ± 0.69 | 0.17 ± 0.37 | 50.20 ± 0.43 | 0.98 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 68.05 ± 1.64 | 25.31 ± 4.86 | 39.93 ± 6.74 | 18.11 ± 4.28 | 52.31 ± 3.11 | 73.52 ± 1.45 | 19.01 / 67.52 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 64.96 ± 0.33 | 17.11 ± 1.76 | 27.31 ± 1.94 | 10.44 ± 1.67 | 63.27 ± 2.15 | 65.34 ± 0.22 | 51.67 / 273.80 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 85.50 ± 2.58 | 4.73 ± 4.23 | 10.94 ± 15.16 | 3.84 ± 3.37 | 23.00 ± 20.68 [4/5] | 88.35 ± 1.64 | 0 / 14.62 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 69.47 ± 1.63 | 14.59 ± 3.54 | 30.08 ± 4.65 | 4.26 ± 3.38 | 83.82 ± 8.18 | 67.27 ± 1.10 | 8.03 / 59.75 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 87.71 ± 24.12 | 87.71 ± 24.12 | 87.71 ± 24.12 | — [0/5] | 100.00 ± 0.00 | 0.00 ± 0.00 [3/5] | 0.45 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 99.52 ± 1.05 | 49.68 ± 0.69 | 99.20 ± 1.74 | 0.17 ± 0.36 | 99.83 ± 0.37 | 99.22 ± 1.69 | 0.97 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 80.18 ± 6.57 | 3.24 ± 6.53 | 0.27 ± 0.39 | 3.84 ± 7.86 | 11.12 ± 9.61 [3/5] | 82.75 ± 1.30 | 0 / 5.11 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 54.86 ± 1.98 | 15.24 ± 3.99 | 19.03 ± 2.64 | 11.70 ± 5.57 | 61.90 ± 8.88 | 53.85 ± 1.02 | 7.01 / 45.40 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, unclipped · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 70.53 ± 0.50 | 17.43 ± 2.18 | 30.57 ± 4.24 | 11.54 ± 1.28 | 54.24 ± 1.02 | 73.97 ± 0.90 | 32 / 182 | — |
| sex | Male | 1,009 (492/517) | 64.38 ± 0.61 | 38.12 ± 3.85 | 52.56 ± 4.13 | 24.37 ± 3.66 | 67.37 ± 1.84 | 62.66 ± 1.02 | 341 / 587 | — |
| race | African-American | 638 (332/306) | 65.30 ± 0.36 | 46.61 ± 3.82 | 61.45 ± 3.98 | 30.52 ± 3.65 | 68.68 ± 1.25 | 62.49 ± 1.18 | 262 / 313 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.01 ± 0.83 | 22.06 ± 4.44 | 34.34 ± 6.17 | 14.52 ± 3.49 | 59.54 ± 2.72 | 67.98 ± 1.31 | 72 / 315 | — |
| race | Hispanic | 91 (32/59) | 71.65 ± 1.43 | 16.92 ± 2.97 | 33.75 ± 2.61 | 7.80 ± 3.30 | 71.27 ± 8.44 | 71.96 ± 0.42 | 12 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 80.00 ± 18.26 | 46.67 ± 18.26 | 70.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 70.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 56.25 ± 1.91 | 19.69 ± 5.25 | 23.45 ± 4.50 | 16.57 ± 6.19 | 55.62 ± 8.99 | 56.79 ± 0.89 | 7 / 49 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, unclipped · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 69.25 ± 1.08 | 21.70 ± 2.75 | 35.88 ± 5.66 | 15.00 ± 1.52 | 52.87 ± 2.29 | 73.77 ± 1.38 | 18 / 81 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.51 ± 0.41 | 51.58 ± 4.22 | 64.36 ± 4.00 | 35.30 ± 4.53 | 69.99 ± 1.47 | 58.84 ± 1.08 | 244 / 231 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 68.66 ± 0.56 | 16.49 ± 3.18 | 27.50 ± 4.64 | 11.08 ± 2.53 | 55.27 ± 2.44 | 71.38 ± 0.80 | 12 / 77 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.25 ± 0.96 | 23.66 ± 4.80 | 35.97 ± 6.56 | 15.61 ± 3.79 | 60.39 ± 2.82 | 66.91 ± 1.45 | 60 / 238 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 1.74 | 20.53 ± 3.60 | 36.00 ± 2.79 | 10.22 ± 4.33 | 71.27 ± 8.44 | 67.78 ± 0.55 | 12 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 40.00 ± 54.77 | 40.00 ± 54.77 | 40.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [2/5] | 0.00 ± 0.00 [3/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.45 ± 2.11 | 21.72 ± 5.80 | 24.29 ± 4.66 | 19.33 ± 7.23 | 55.62 ± 8.99 | 53.27 ± 1.11 | 7 / 43 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · Poisson, unclipped · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 70.44 ± 0.79 | 17.88 ± 0.86 | 31.14 ± 1.86 | 11.92 ± 0.86 | 53.97 ± 2.19 | 74.03 ± 0.54 | 37 / 184 | — |
| sex | Male | 1,009 (492/517) | 64.34 ± 0.25 | 38.83 ± 2.55 | 53.25 ± 2.53 | 25.11 ± 2.59 | 66.94 ± 1.28 | 62.75 ± 0.50 | 360 / 581 | — |
| race | African-American | 638 (332/306) | 64.89 ± 0.31 | 47.59 ± 1.76 | 61.99 ± 1.40 | 31.96 ± 2.16 | 67.82 ± 1.00 | 62.26 ± 0.14 | 287 / 322 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.47 ± 0.41 | 22.52 ± 3.42 | 35.54 ± 4.53 | 14.52 ± 2.78 | 60.30 ± 2.13 | 68.35 ± 0.85 | 75 / 322 | — |
| race | Hispanic | 91 (32/59) | 71.87 ± 1.25 | 16.70 ± 2.84 | 33.75 ± 2.61 | 7.46 ± 3.08 | 72.08 ± 7.82 | 72.03 ± 0.38 | 12 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 80.00 ± 18.26 | 46.67 ± 18.26 | 70.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 70.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.94 ± 2.32 | 20.00 ± 6.67 | 23.45 ± 6.63 | 17.14 ± 7.28 | 54.81 ± 9.75 | 56.64 ± 1.29 | 7 / 45 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · Poisson, unclipped · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 68.49 ± 1.27 | 22.45 ± 2.86 | 35.88 ± 3.83 | 16.11 ± 2.71 | 51.40 ± 2.79 | 73.49 ± 0.82 | 22 / 77 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.17 ± 0.21 | 52.59 ± 2.28 | 64.97 ± 1.86 | 36.84 ± 2.83 | 69.23 ± 1.04 | 58.61 ± 0.22 | 263 / 238 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 69.28 ± 0.86 | 16.70 ± 2.46 | 28.75 ± 2.61 | 10.77 ± 2.43 | 57.20 ± 3.58 | 71.79 ± 0.28 | 13 / 78 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.66 ± 0.61 | 24.19 ± 3.71 | 37.16 ± 4.99 | 15.71 ± 2.96 | 60.93 ± 2.12 | 67.27 ± 1.04 | 62 / 244 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.53 ± 1.52 | 20.27 ± 3.45 | 36.00 ± 2.79 | 9.78 ± 4.04 | 72.08 ± 7.82 | 67.89 ± 0.47 | 12 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 40.00 ± 54.77 | 40.00 ± 54.77 | 40.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [2/5] | 0.00 ± 0.00 [3/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.10 ± 2.56 | 22.07 ± 7.36 | 24.29 ± 6.87 | 20.00 ± 8.50 | 54.81 ± 9.75 | 53.07 ± 1.47 | 7 / 39 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · SGD · race EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 67.32 ± 0.59 | 28.98 ± 1.77 | 44.03 ± 3.70 | 22.23 ± 0.95 | 47.00 ± 1.21 | 75.61 ± 1.00 | 59.97 / 155.83 | — |
| sex | Male | 1,009 (492/517) | 62.92 ± 0.58 | 45.66 ± 2.63 | 58.80 ± 2.28 | 33.15 ± 3.01 | 62.85 ± 1.26 | 63.04 ± 0.43 | 432.90 / 516.00 | — |
| race | African-American | 638 (332/306) | 62.71 ± 0.69 | 44.53 ± 3.02 | 56.96 ± 3.12 | 31.05 ± 3.07 | 66.61 ± 1.18 | 59.65 ± 0.93 | 266.41 / 331.11 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 64.62 ± 0.93 | 48.13 ± 2.65 | 66.75 ± 2.29 | 36.68 ± 2.89 | 52.85 ± 1.11 | 75.61 ± 0.47 | 200.16 / 213.16 | — |
| race | Hispanic | 91 (32/59) | 72.31 ± 1.43 | 18.02 ± 3.35 | 36.25 ± 2.80 | 8.14 ± 3.67 | 72.30 ± 10.54 | 72.66 ± 0.18 | 11 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 86.67 ± 18.26 | 53.33 ± 18.26 | 80.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 80.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.94 ± 0.70 | 20.62 ± 6.09 | 24.14 ± 6.45 | 17.71 ± 5.86 | 53.48 ± 2.29 | 56.71 ± 0.54 | 9 / 47 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · SGD · race EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 66.92 ± 0.82 | 23.67 ± 2.66 | 35.33 ± 3.90 | 18.16 ± 2.24 | 47.91 ± 1.74 | 72.84 ± 0.78 | 21.94 / 76.85 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 61.87 ± 0.70 | 48.69 ± 3.29 | 59.42 ± 3.18 | 35.02 ± 3.58 | 68.42 ± 1.22 | 55.74 ± 0.92 | 243.90 / 250.53 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 63.50 ± 1.39 | 41.05 ± 1.50 | 56.89 ± 4.04 | 33.24 ± 0.84 | 45.69 ± 1.79 | 75.91 ± 1.72 | 38.03 / 55.04 | — |
| race_sex | Caucasian × Male | 339 (134/205) | 64.95 ± 1.55 | 50.16 ± 3.10 | 69.11 ± 2.01 | 37.78 ± 3.83 | 54.55 ± 1.78 | 75.50 ± 0.23 | 161.01 / 156.90 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 69.07 ± 1.74 | 21.87 ± 4.07 | 38.67 ± 2.98 | 10.67 ± 4.82 | 72.30 ± 10.54 | 68.60 ± 0.25 | 11 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 60.00 ± 54.77 | 60.00 ± 54.77 | 60.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [3/5] | 0.00 ± 0.00 [2/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.10 ± 0.77 | 22.76 ± 6.72 | 25.00 ± 6.68 | 20.67 ± 6.83 | 53.48 ± 2.29 | 53.13 ± 0.49 | 9 / 41 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · SGD · sex EO

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 67.17 ± 1.17 | 28.74 ± 2.75 | 43.41 ± 3.38 | 22.17 ± 2.66 | 46.85 ± 1.71 | 75.41 ± 0.69 | 55.68 / 152.83 | — |
| sex | Male | 1,009 (492/517) | 64.07 ± 0.36 | 30.12 ± 1.92 | 44.04 ± 2.07 | 16.88 ± 1.83 | 71.35 ± 1.35 | 60.96 ± 0.44 | 286.76 / 675.90 | — |
| race | African-American | 638 (332/306) | 63.32 ± 0.43 | 41.17 ± 2.47 | 54.31 ± 2.62 | 26.91 ± 2.36 | 68.69 ± 0.93 | 59.61 ± 0.68 | 247.00 / 357.56 | — |
| race | Asian | 3 (1/2) | 33.57 ± 0.51 | 33.22 ± 0.24 | 0.18 ± 0.40 | 49.74 ± 0.57 | 0.18 ± 0.41 | 50.17 ± 0.38 | 0.98 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.00 ± 0.52 | 19.10 ± 2.15 | 30.43 ± 2.29 | 12.13 ± 2.10 | 60.87 ± 2.48 | 67.26 ± 0.26 | 70.01 / 341.36 | — |
| race | Hispanic | 91 (32/59) | 72.45 ± 1.03 | 12.25 ± 3.09 | 28.25 ± 4.03 | 3.58 ± 2.81 | 83.12 ± 10.68 | 71.26 ± 0.73 | 7.25 / 75.85 | pred+<30 |
| race | Native American | 3 (2/1) | 94.06 ± 7.83 | 60.85 ± 7.92 | 91.18 ± 11.81 | 0.18 ± 0.40 | 99.91 ± 0.20 | 87.48 ± 15.50 | 1.45 / 1.00 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 57.46 ± 1.82 | 14.09 ± 4.15 | 18.61 ± 2.89 | 10.34 ± 5.35 | 61.61 ± 8.47 | 57.05 ± 0.78 | 7.22 / 50.41 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · SGD · sex EO</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 62.71 ± 0.92 | 36.56 ± 2.96 | 48.87 ± 3.37 | 30.75 ± 2.81 | 42.91 ± 0.75 | 74.16 ± 0.56 | 36.01 / 63.03 | — |
| race_sex | African-American × Male | 532 (298/234) | 63.44 ± 0.61 | 42.09 ± 2.40 | 54.93 ± 2.57 | 25.73 ± 2.26 | 73.15 ± 0.92 | 56.43 ± 0.75 | 210.98 / 292.82 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.57 ± 0.51 | 33.22 ± 0.24 | 0.18 ± 0.40 | 49.74 ± 0.57 | 0.18 ± 0.41 | 50.17 ± 0.38 | 0.98 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 68.15 ± 1.82 | 25.35 ± 4.83 | 40.14 ± 6.68 | 18.07 ± 4.33 | 52.54 ± 3.47 | 73.60 ± 1.51 | 18.31 / 67.82 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.38 ± 0.31 | 17.31 ± 1.50 | 28.11 ± 1.66 | 10.25 ± 1.42 | 64.31 ± 1.99 | 65.64 ± 0.22 | 51.69 / 273.54 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 84.91 ± 2.66 | 3.75 ± 3.78 | 4.62 ± 10.13 | 3.63 ± 3.44 | 11.49 ± 18.90 [3/5] | 87.63 ± 1.07 | 0 / 14.63 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 69.79 ± 1.43 | 14.07 ± 3.16 | 29.82 ± 3.91 | 3.56 ± 3.15 | 86.49 ± 10.06 | 67.35 ± 0.90 | 7.25 / 61.21 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 83.07 ± 24.17 | 83.07 ± 24.17 | 83.07 ± 24.17 | — [0/5] | 100.00 ± 0.00 | 0.00 ± 0.00 [4/5] | 0.45 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 99.56 ± 0.97 | 49.74 ± 0.57 | 99.30 ± 1.53 | 0.18 ± 0.40 | 99.81 ± 0.41 | 99.32 ± 1.50 | 0.97 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 80.25 ± 6.75 | 3.11 ± 6.74 | 0.08 ± 0.17 | 3.71 ± 8.09 | 8.34 ± 11.77 [2/5] | 82.74 ± 1.33 | 0 / 5.09 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 55.11 ± 1.55 | 15.22 ± 3.92 | 19.27 ± 2.99 | 11.44 ± 5.04 | 62.37 ± 7.39 | 54.01 ± 0.78 | 7.22 / 45.32 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · SGD · global threshold

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 70.53 ± 0.50 | 18.14 ± 1.36 | 31.71 ± 2.35 | 12.05 ± 1.05 | 54.16 ± 1.38 | 74.17 ± 0.50 | 37 / 182 | — |
| sex | Male | 1,009 (492/517) | 64.02 ± 0.78 | 38.63 ± 3.57 | 52.72 ± 3.20 | 25.22 ± 4.03 | 66.73 ± 2.63 | 62.45 ± 0.59 | 328 / 593 | — |
| race | African-American | 638 (332/306) | 64.73 ± 0.63 | 47.43 ± 3.23 | 61.69 ± 2.63 | 31.96 ± 3.93 | 67.78 ± 1.81 | 62.09 ± 0.42 | 274 / 306 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.06 ± 0.71 | 22.57 ± 3.96 | 35.06 ± 5.15 | 14.89 ± 3.33 | 59.49 ± 3.06 | 68.10 ± 0.99 | 71 / 317 | — |
| race | Hispanic | 91 (32/59) | 71.65 ± 1.43 | 16.48 ± 3.56 | 33.12 ± 3.56 | 7.46 ± 3.71 | 72.25 ± 9.48 | 71.85 ± 0.53 | 11 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 86.67 ± 18.26 | 53.33 ± 18.26 | 80.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 80.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.62 ± 2.37 | 19.06 ± 4.87 | 22.07 ± 3.93 | 16.57 ± 6.19 | 54.18 ± 9.97 | 56.34 ± 1.18 | 7 / 49 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · SGD · global threshold</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 68.49 ± 1.08 | 22.83 ± 1.81 | 36.47 ± 2.63 | 16.39 ± 1.81 | 51.30 ± 2.30 | 73.60 ± 0.68 | 22 / 79 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 63.98 ± 0.67 | 52.33 ± 3.75 | 64.56 ± 2.94 | 36.75 ± 4.85 | 69.22 ± 1.96 | 58.37 ± 0.51 | 249 / 227 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 69.28 ± 0.46 | 16.70 ± 2.95 | 28.75 ± 4.64 | 10.77 ± 2.18 | 56.93 ± 1.60 | 71.81 ± 0.85 | 12 / 77 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.13 ± 0.92 | 24.25 ± 4.26 | 36.57 ± 5.30 | 16.20 ± 3.74 | 60.00 ± 3.53 | 66.94 ± 1.07 | 59 / 240 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 1.74 | 20.00 ± 4.32 | 35.33 ± 3.80 | 9.78 ± 4.87 | 72.25 ± 9.48 | 67.67 ± 0.61 | 11 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 60.00 ± 54.77 | 60.00 ± 54.77 | 60.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [3/5] | 0.00 ± 0.00 [2/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 52.76 ± 2.61 | 21.03 ± 5.37 | 22.86 ± 4.07 | 19.33 ± 7.23 | 54.18 ± 9.97 | 52.79 ± 1.45 | 7 / 43 | Y+<30; pred+<30 |

</details>


#### COMPAS — Original features · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 70.18 ± 1.15 | 20.62 ± 2.79 | 35.14 ± 3.86 | 14.10 ± 2.56 | 52.98 ± 2.71 | 74.71 ± 0.77 | 37 / 172 | — |
| sex | Male | 1,009 (492/517) | 64.34 ± 0.69 | 41.41 ± 2.80 | 55.89 ± 3.36 | 27.62 ± 2.37 | 65.85 ± 0.88 | 63.33 ± 1.10 | 374 / 567 | — |
| race | African-American | 638 (332/306) | 65.02 ± 0.58 | 50.85 ± 2.08 | 65.24 ± 1.98 | 35.23 ± 2.35 | 66.80 ± 0.97 | 63.22 ± 0.72 | 302 / 301 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.01 ± 1.40 | 24.72 ± 4.08 | 37.83 ± 7.09 | 16.67 ± 2.30 | 58.09 ± 1.67 | 68.64 ± 1.91 | 87 / 305 | — |
| race | Hispanic | 91 (32/59) | 72.31 ± 1.43 | 18.02 ± 3.35 | 36.25 ± 2.80 | 8.14 ± 3.67 | 72.30 ± 10.54 | 72.66 ± 0.18 | 11 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 86.67 ± 18.26 | 53.33 ± 18.26 | 80.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 80.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.94 ± 0.70 | 20.62 ± 6.09 | 24.14 ± 6.45 | 17.71 ± 5.86 | 53.48 ± 2.29 | 56.71 ± 0.54 | 9 / 47 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Original features · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 67.74 ± 2.53 | 26.23 ± 4.13 | 40.59 ± 3.22 | 19.44 ± 4.81 | 50.12 ± 4.06 | 74.16 ± 0.73 | 23 / 71 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.47 ± 0.58 | 55.75 ± 1.88 | 68.05 ± 1.86 | 40.09 ± 2.10 | 68.39 ± 0.73 | 59.58 ± 0.82 | 279 / 229 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 69.28 ± 0.46 | 18.76 ± 2.95 | 31.88 ± 4.64 | 12.31 ± 2.18 | 56.14 ± 1.35 | 72.36 ± 0.89 | 14 / 75 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.07 ± 1.74 | 26.43 ± 4.51 | 39.25 ± 7.82 | 18.05 ± 2.41 | 58.48 ± 1.96 | 67.47 ± 2.24 | 73 / 230 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 69.07 ± 1.74 | 21.87 ± 4.07 | 38.67 ± 2.98 | 10.67 ± 4.82 | 72.30 ± 10.54 | 68.60 ± 0.25 | 11 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 60.00 ± 54.77 | 60.00 ± 54.77 | 60.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [3/5] | 0.00 ± 0.00 [2/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.10 ± 0.77 | 22.76 ± 6.72 | 25.00 ± 6.68 | 20.67 ± 6.83 | 53.48 ± 2.29 | 53.13 ± 0.49 | 9 / 41 | Y+<30; pred+<30 |

</details>


#### COMPAS — Race LFR w0 · DP ε≈1 · C=2 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 72.30 ± 1.11 | 17.79 ± 1.45 | 34.00 ± 1.86 | 10.51 ± 1.67 | 59.38 ± 3.56 | 75.13 ± 0.54 | 37 / 182 | — |
| sex | Male | 1,009 (492/517) | 64.72 ± 0.23 | 42.10 ± 0.99 | 56.99 ± 1.05 | 27.93 ± 0.99 | 66.01 ± 0.47 | 63.78 ± 0.32 | 413 / 571 | — |
| race | African-American | 638 (332/306) | 65.52 ± 0.29 | 51.16 ± 2.17 | 66.02 ± 1.85 | 35.03 ± 2.53 | 67.19 ± 0.96 | 63.81 ± 0.41 | 314 / 290 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 67.34 ± 0.31 | 22.02 ± 1.34 | 36.02 ± 2.06 | 13.41 ± 0.92 | 62.30 ± 0.57 | 68.77 ± 0.49 | 89 / 331 | — |
| race | Hispanic | 91 (32/59) | 70.77 ± 0.60 | 22.64 ± 0.60 | 40.62 ± 0.00 | 12.88 ± 0.93 | 63.14 ± 1.70 | 73.01 ± 0.21 | 20 / 70 | pred+<30 |
| race | Native American | 3 (2/1) | 73.33 ± 14.91 | 40.00 ± 14.91 | 60.00 ± 22.36 | 0.00 ± 0.00 | 100.00 ± 0.00 | 60.00 ± 22.36 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 58.12 ± 0.70 | 30.94 ± 1.71 | 37.93 ± 2.44 | 25.14 ± 1.28 | 55.54 ± 0.93 | 59.29 ± 0.68 | 18 / 43 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Race LFR w0 · DP ε≈1 · C=2 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 72.45 ± 2.35 | 21.89 ± 2.35 | 41.18 ± 0.00 | 12.78 ± 3.46 | 60.88 ± 6.22 | 75.83 ± 0.74 | 21 / 79 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.14 ± 0.34 | 56.99 ± 2.27 | 68.86 ± 2.06 | 41.88 ± 2.60 | 67.70 ± 0.76 | 59.46 ± 0.68 | 291 / 211 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 69.48 ± 0.56 | 17.32 ± 1.34 | 30.00 ± 2.80 | 11.08 ± 0.69 | 57.09 ± 1.20 | 72.08 ± 0.68 | 16 / 78 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 66.73 ± 0.25 | 23.36 ± 1.37 | 37.46 ± 1.93 | 14.15 ± 1.03 | 63.41 ± 0.67 | 67.75 ± 0.43 | 73 / 253 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 67.20 ± 0.73 | 27.47 ± 0.73 | 43.33 ± 0.00 | 16.89 ± 1.22 | 63.14 ± 1.70 | 68.75 ± 0.31 | 20 / 54 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 20.00 ± 44.72 | 20.00 ± 44.72 | 20.00 ± 44.72 | — [0/5] | 100.00 ± — [1/5] | 0.00 ± 0.00 [4/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 55.52 ± 0.77 | 34.14 ± 1.89 | 39.29 ± 2.53 | 29.33 ± 1.49 | 55.54 ± 0.93 | 55.51 ± 0.71 | 18 / 37 | Y+<30; pred+<30 |

</details>


#### COMPAS — Race LFR w0 · Poisson, clipped/no noise · C=2 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 72.39 ± 0.92 | 18.23 ± 1.06 | 34.86 ± 1.63 | 10.77 ± 1.23 | 59.31 ± 2.88 | 75.33 ± 0.50 | 38 / 182 | — |
| sex | Male | 1,009 (492/517) | 64.76 ± 0.30 | 43.01 ± 1.48 | 57.97 ± 1.56 | 28.78 ± 1.46 | 65.73 ± 0.63 | 64.04 ± 0.46 | 420 / 556 | — |
| race | African-American | 638 (332/306) | 65.42 ± 0.52 | 51.94 ± 1.98 | 66.69 ± 1.74 | 35.95 ± 2.36 | 66.83 ± 0.97 | 63.94 ± 0.59 | 318 / 290 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 67.57 ± 0.53 | 22.71 ± 1.60 | 37.23 ± 2.35 | 13.78 ± 1.27 | 62.46 ± 1.23 | 69.09 ± 0.57 | 89 / 330 | — |
| race | Hispanic | 91 (32/59) | 70.55 ± 0.49 | 22.86 ± 0.49 | 40.62 ± 0.00 | 13.22 ± 0.76 | 62.52 ± 1.38 | 72.93 ± 0.17 | 20 / 70 | pred+<30 |
| race | Native American | 3 (2/1) | 80.00 ± 18.26 | 46.67 ± 18.26 | 70.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 70.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 58.44 ± 2.10 | 33.75 ± 3.05 | 41.38 ± 5.45 | 27.43 ± 1.56 | 55.40 ± 2.72 | 59.97 ± 1.99 | 19 / 40 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Race LFR w0 · Poisson, clipped/no noise · C=2 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 72.08 ± 1.71 | 22.26 ± 1.71 | 41.18 ± 0.00 | 13.33 ± 2.52 | 59.61 ± 4.69 | 75.72 ± 0.53 | 21 / 80 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.10 ± 0.38 | 57.86 ± 2.19 | 69.60 ± 1.94 | 42.91 ± 2.57 | 67.40 ± 0.77 | 59.61 ± 0.63 | 294 / 210 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 69.90 ± 0.46 | 17.73 ± 1.13 | 31.25 ± 2.21 | 11.08 ± 0.69 | 58.12 ± 1.12 | 72.44 ± 0.53 | 16 / 78 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 66.90 ± 0.64 | 24.13 ± 1.84 | 38.66 ± 2.44 | 14.63 ± 1.62 | 63.39 ± 1.60 | 68.05 ± 0.59 | 73 / 250 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 66.93 ± 0.60 | 27.73 ± 0.60 | 43.33 ± 0.00 | 17.33 ± 0.99 | 62.52 ± 1.38 | 68.63 ± 0.26 | 20 / 54 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 40.00 ± 54.77 | 40.00 ± 54.77 | 40.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [2/5] | 0.00 ± 0.00 [3/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 55.86 ± 2.31 | 37.24 ± 3.36 | 42.86 ± 5.65 | 32.00 ± 1.83 | 55.40 ± 2.72 | 56.12 ± 2.13 | 19 / 34 | Y+<30; pred+<30 |

</details>


#### COMPAS — Race LFR w0 · Poisson, unclipped · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 72.74 ± 0.86 | 17.35 ± 0.66 | 34.00 ± 1.20 | 9.87 ± 0.97 | 60.77 ± 2.80 | 75.27 ± 0.44 | 37 / 185 | — |
| sex | Male | 1,009 (492/517) | 64.60 ± 0.08 | 41.31 ± 1.97 | 56.06 ± 2.04 | 27.27 ± 1.90 | 66.20 ± 0.75 | 63.50 ± 0.47 | 390 / 568 | — |
| race | African-American | 638 (332/306) | 65.49 ± 0.20 | 50.19 ± 1.68 | 65.06 ± 1.44 | 34.05 ± 1.94 | 67.48 ± 0.76 | 63.51 ± 0.29 | 309 / 306 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 67.34 ± 0.45 | 21.74 ± 1.59 | 35.66 ± 2.35 | 13.19 ± 1.22 | 62.48 ± 1.06 | 68.71 ± 0.54 | 86 / 331 | — |
| race | Hispanic | 91 (32/59) | 71.21 ± 1.20 | 22.20 ± 1.20 | 40.62 ± 0.00 | 12.20 ± 1.86 | 64.51 ± 3.57 | 73.16 ± 0.41 | 19 / 70 | pred+<30 |
| race | Native American | 3 (2/1) | 80.00 ± 18.26 | 46.67 ± 18.26 | 70.00 ± 27.39 | 0.00 ± 0.00 | 100.00 ± 0.00 | 70.00 ± 27.39 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 57.19 ± 2.84 | 28.75 ± 5.48 | 34.48 ± 9.12 | 24.00 ± 2.56 | 53.64 ± 4.74 | 58.49 ± 2.57 | 13 / 42 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Race LFR w0 · Poisson, unclipped · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 72.64 ± 1.33 | 21.70 ± 1.33 | 41.18 ± 0.00 | 12.50 ± 1.96 | 61.06 ± 3.78 | 75.90 ± 0.41 | 21 / 81 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.06 ± 0.16 | 55.86 ± 1.90 | 67.79 ± 1.61 | 40.68 ± 2.27 | 67.99 ± 0.71 | 59.12 ± 0.32 | 286 / 224 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 70.10 ± 0.73 | 16.29 ± 0.86 | 29.38 ± 1.71 | 9.85 ± 0.84 | 59.51 ± 2.26 | 72.17 ± 0.49 | 15 / 80 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 66.55 ± 0.40 | 23.30 ± 1.91 | 37.16 ± 2.55 | 14.24 ± 1.56 | 63.10 ± 1.20 | 67.62 ± 0.54 | 70 / 251 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 67.73 ± 1.46 | 26.93 ± 1.46 | 43.33 ± 0.00 | 16.00 ± 2.43 | 64.51 ± 3.57 | 68.97 ± 0.62 | 19 / 54 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 40.00 ± 54.77 | 40.00 ± 54.77 | 40.00 ± 54.77 | — [0/5] | 100.00 ± 0.00 [2/5] | 0.00 ± 0.00 [3/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 54.48 ± 3.13 | 31.72 ± 6.05 | 35.71 ± 9.45 | 28.00 ± 2.98 | 53.64 ± 4.74 | 54.73 ± 2.64 | 13 / 36 | Y+<30; pred+<30 |

</details>


#### COMPAS — Race LFR w0 · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 72.39 ± 0.92 | 18.76 ± 0.67 | 35.71 ± 2.02 | 11.15 ± 0.73 | 58.95 ± 2.40 | 75.49 ± 0.64 | 40 / 182 | — |
| sex | Male | 1,009 (492/517) | 64.62 ± 0.38 | 42.87 ± 1.10 | 57.68 ± 1.46 | 28.78 ± 0.80 | 65.60 ± 0.26 | 63.89 ± 0.57 | 420 / 567 | — |
| race | African-American | 638 (332/306) | 65.24 ± 0.26 | 52.07 ± 0.51 | 66.63 ± 0.72 | 36.27 ± 0.33 | 66.59 ± 0.13 | 63.77 ± 0.40 | 328 / 302 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 67.48 ± 0.57 | 22.52 ± 1.66 | 36.87 ± 2.64 | 13.70 ± 1.17 | 62.34 ± 1.11 | 68.99 ± 0.67 | 90 / 330 | — |
| race | Hispanic | 91 (32/59) | 70.33 ± 0.00 | 23.08 ± 0.00 | 40.62 ± 0.00 | 13.56 ± 0.00 | 61.90 ± 0.00 | 72.86 ± 0.00 | 21 / 70 | pred+<30 |
| race | Native American | 3 (2/1) | 93.33 ± 14.91 | 60.00 ± 14.91 | 90.00 ± 22.36 | 0.00 ± 0.00 | 100.00 ± 0.00 | 90.00 ± 22.36 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 58.44 ± 3.05 | 32.50 ± 3.56 | 40.00 ± 7.15 | 26.29 ± 1.28 | 55.43 ± 4.21 | 59.83 ± 2.73 | 18 / 41 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Race LFR w0 · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 71.51 ± 1.23 | 22.83 ± 1.23 | 41.18 ± 0.00 | 14.17 ± 1.81 | 57.98 ± 3.08 | 75.55 ± 0.39 | 23 / 80 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 63.98 ± 0.21 | 57.89 ± 0.76 | 69.53 ± 0.80 | 43.08 ± 0.76 | 67.27 ± 0.20 | 59.47 ± 0.38 | 303 / 220 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 70.10 ± 0.73 | 17.94 ± 1.87 | 31.88 ± 3.42 | 11.08 ± 1.29 | 58.63 ± 1.92 | 72.63 ± 0.80 | 15 / 78 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 66.73 ± 0.76 | 23.83 ± 1.69 | 38.06 ± 2.48 | 14.54 ± 1.44 | 63.16 ± 1.71 | 67.86 ± 0.68 | 74 / 251 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 66.67 ± 0.00 | 28.00 ± 0.00 | 43.33 ± 0.00 | 17.78 ± 0.00 | 61.90 ± 0.00 | 68.52 ± 0.00 | 21 / 54 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 80.00 ± 44.72 | 80.00 ± 44.72 | 80.00 ± 44.72 | — [0/5] | 100.00 ± 0.00 [4/5] | 0.00 ± — [1/5] | 0 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 55.86 ± 3.36 | 35.86 ± 3.93 | 41.43 ± 7.41 | 30.67 ± 1.49 | 55.43 ± 4.21 | 56.05 ± 2.95 | 18 / 35 | Y+<30; pred+<30 |

</details>


#### COMPAS — Race LFR w1 · DP ε≈1 · C=2 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 71.68 ± 0.54 | 25.31 ± 0.96 | 45.14 ± 0.78 | 16.41 ± 1.07 | 55.28 ± 1.24 | 77.25 ± 0.12 | 55 / 166 | — |
| sex | Male | 1,009 (492/517) | 64.30 ± 0.23 | 40.85 ± 1.05 | 55.28 ± 1.04 | 27.12 ± 1.11 | 66.00 ± 0.57 | 63.14 ± 0.26 | 401 / 586 | — |
| race | African-American | 638 (332/306) | 65.55 ± 0.30 | 39.91 ± 0.61 | 55.24 ± 0.73 | 23.27 ± 0.63 | 72.04 ± 0.43 | 61.24 ± 0.30 | 250 / 379 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 65.60 ± 0.58 | 37.61 ± 1.60 | 54.22 ± 1.54 | 27.41 ± 1.70 | 54.91 ± 0.97 | 72.06 ± 0.32 | 155 / 266 | — |
| race | Hispanic | 91 (32/59) | 69.67 ± 0.60 | 26.81 ± 2.53 | 45.00 ± 4.19 | 16.95 ± 1.69 | 59.03 ± 0.84 | 73.60 ± 1.12 | 22 / 64 | pred+<30 |
| race | Native American | 3 (2/1) | 100.00 ± 0.00 | 66.67 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 61.25 ± 1.31 | 36.56 ± 1.78 | 47.59 ± 2.89 | 27.43 ± 1.56 | 58.96 ± 1.66 | 62.58 ± 1.23 | 22 / 39 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Race LFR w1 · DP ε≈1 · C=2 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 74.34 ± 0.79 | 19.25 ± 1.08 | 40.00 ± 1.61 | 9.44 ± 1.16 | 66.74 ± 2.56 | 76.17 ± 0.46 | 19 / 84 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 63.80 ± 0.31 | 44.02 ± 0.57 | 56.98 ± 0.65 | 27.52 ± 0.65 | 72.50 ± 0.40 | 56.95 ± 0.31 | 231 / 295 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 66.80 ± 0.86 | 35.26 ± 0.86 | 53.12 ± 0.00 | 26.46 ± 1.29 | 49.73 ± 1.23 | 76.11 ± 0.32 | 33 / 62 | — |
| race_sex | Caucasian × Male | 339 (134/205) | 65.25 ± 0.53 | 38.29 ± 1.89 | 54.48 ± 1.90 | 27.71 ± 1.93 | 56.28 ± 0.97 | 70.85 ± 0.38 | 121 / 204 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 81.25 ± 0.00 | 6.25 ± 0.00 | 0.00 ± 0.00 | 7.14 ± 0.00 | 0.00 ± 0.00 | 86.67 ± 0.00 | 1 / 15 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 67.20 ± 0.73 | 31.20 ± 3.07 | 48.00 ± 4.47 | 20.00 ± 2.22 | 61.57 ± 0.94 | 69.81 ± 1.28 | 21 / 49 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 73.33 ± 9.13 | 10.00 ± 9.13 | 0.00 ± 0.00 | 12.00 ± 10.95 | 0.00 ± 0.00 [3/5] | 81.33 ± 1.83 | 0 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 60.00 ± 1.44 | 39.31 ± 1.44 | 49.29 ± 2.99 | 30.00 ± 0.00 | 60.48 ± 1.44 | 59.69 ± 1.43 | 22 / 34 | Y+<30; pred+<30 |

</details>


#### COMPAS — Race LFR w1 · Poisson, clipped/no noise · C=2 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 71.77 ± 0.66 | 24.87 ± 0.48 | 44.57 ± 0.64 | 16.03 ± 0.79 | 55.53 ± 1.39 | 77.15 ± 0.32 | 55 / 168 | — |
| sex | Male | 1,009 (492/517) | 64.14 ± 0.41 | 39.86 ± 1.70 | 54.11 ± 1.97 | 26.31 ± 1.52 | 66.20 ± 0.64 | 62.80 ± 0.59 | 376 / 586 | — |
| race | African-American | 638 (332/306) | 65.49 ± 0.20 | 39.22 ± 0.70 | 54.52 ± 0.67 | 22.61 ± 0.78 | 72.35 ± 0.49 | 61.06 ± 0.20 | 245 / 381 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 65.69 ± 0.53 | 36.79 ± 2.29 | 53.25 ± 2.68 | 26.67 ± 2.11 | 55.15 ± 0.95 | 71.86 ± 0.64 | 144 / 266 | — |
| race | Hispanic | 91 (32/59) | 69.67 ± 0.60 | 25.49 ± 1.81 | 43.12 ± 3.42 | 15.93 ± 0.93 | 59.45 ± 0.50 | 73.18 ± 0.97 | 22 / 66 | pred+<30 |
| race | Native American | 3 (2/1) | 100.00 ± 0.00 | 66.67 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 59.06 ± 3.56 | 33.75 ± 3.42 | 42.07 ± 7.48 | 26.86 ± 1.56 | 56.14 ± 4.79 | 60.49 ± 3.16 | 18 / 40 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Race LFR w1 · Poisson, clipped/no noise · C=2 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 74.15 ± 0.52 | 18.68 ± 0.79 | 38.82 ± 1.32 | 9.17 ± 0.76 | 66.70 ± 1.71 | 75.87 ± 0.36 | 19 / 85 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 63.76 ± 0.25 | 43.31 ± 0.91 | 56.31 ± 0.87 | 26.75 ± 1.03 | 72.84 ± 0.52 | 56.83 ± 0.25 | 224 / 295 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 67.01 ± 0.73 | 35.05 ± 0.73 | 53.12 ± 0.00 | 26.15 ± 1.09 | 50.02 ± 1.04 | 76.19 ± 0.27 | 33 / 62 | — |
| race_sex | Caucasian × Male | 339 (134/205) | 65.31 ± 0.65 | 37.29 ± 2.80 | 53.28 ± 3.32 | 26.83 ± 2.56 | 56.54 ± 1.15 | 70.58 ± 0.84 | 111 / 203 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 81.25 ± 0.00 | 6.25 ± 0.00 | 0.00 ± 0.00 | 7.14 ± 0.00 | 0.00 ± 0.00 | 86.67 ± 0.00 | 1 / 15 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 67.20 ± 0.73 | 29.60 ± 2.19 | 46.00 ± 3.65 | 18.67 ± 1.22 | 62.14 ± 0.33 | 69.35 ± 1.13 | 21 / 51 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 76.67 ± 9.13 | 6.67 ± 9.13 | 0.00 ± 0.00 | 8.00 ± 10.95 | 0.00 ± 0.00 [2/5] | 82.00 ± 1.83 | 0 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 57.24 ± 3.74 | 36.55 ± 3.74 | 43.57 ± 7.74 | 30.00 ± 0.00 | 57.18 ± 4.57 | 57.22 ± 3.34 | 18 / 34 | Y+<30; pred+<30 |

</details>


#### COMPAS — Race LFR w1 · Poisson, unclipped · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 71.59 ± 0.58 | 25.22 ± 0.54 | 44.86 ± 0.78 | 16.41 ± 0.73 | 55.10 ± 1.23 | 77.16 ± 0.30 | 56 / 167 | — |
| sex | Male | 1,009 (492/517) | 63.90 ± 0.49 | 39.46 ± 1.84 | 53.46 ± 2.21 | 26.15 ± 1.58 | 66.06 ± 0.65 | 62.52 ± 0.69 | 372 / 587 | — |
| race | African-American | 638 (332/306) | 65.24 ± 0.30 | 38.78 ± 1.08 | 53.86 ± 1.17 | 22.42 ± 1.05 | 72.28 ± 0.60 | 60.78 ± 0.36 | 241 / 381 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 65.55 ± 0.52 | 36.74 ± 2.17 | 53.01 ± 2.52 | 26.74 ± 2.02 | 54.97 ± 0.91 | 71.73 ± 0.60 | 145 / 267 | — |
| race | Hispanic | 91 (32/59) | 69.67 ± 0.60 | 25.49 ± 1.81 | 43.12 ± 3.42 | 15.93 ± 0.93 | 59.45 ± 0.50 | 73.18 ± 0.97 | 22 / 66 | pred+<30 |
| race | Native American | 3 (2/1) | 100.00 ± 0.00 | 66.67 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 58.12 ± 3.73 | 33.44 ± 4.50 | 40.69 ± 8.93 | 27.43 ± 1.56 | 54.62 ± 5.27 | 59.80 ± 3.39 | 17 / 39 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Race LFR w1 · Poisson, unclipped · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 74.15 ± 0.52 | 19.06 ± 0.79 | 39.41 ± 1.61 | 9.44 ± 0.62 | 66.35 ± 1.43 | 75.99 ± 0.45 | 19 / 85 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 63.46 ± 0.43 | 42.71 ± 1.36 | 55.50 ± 1.44 | 26.41 ± 1.40 | 72.81 ± 0.68 | 56.50 ± 0.47 | 220 / 295 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 66.80 ± 0.86 | 35.26 ± 0.86 | 53.12 ± 0.00 | 26.46 ± 1.29 | 49.73 ± 1.23 | 76.11 ± 0.32 | 33 / 62 | — |
| race_sex | Caucasian × Male | 339 (134/205) | 65.19 ± 0.55 | 37.17 ± 2.61 | 52.99 ± 3.12 | 26.83 ± 2.36 | 56.39 ± 0.99 | 70.44 ± 0.77 | 112 / 204 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 81.25 ± 0.00 | 6.25 ± 0.00 | 0.00 ± 0.00 | 7.14 ± 0.00 | 0.00 ± 0.00 | 86.67 ± 0.00 | 1 / 15 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 67.20 ± 0.73 | 29.60 ± 2.19 | 46.00 ± 3.65 | 18.67 ± 1.22 | 62.14 ± 0.33 | 69.35 ± 1.13 | 21 / 51 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 73.33 ± 9.13 | 10.00 ± 9.13 | 0.00 ± 0.00 | 12.00 ± 10.95 | 0.00 ± 0.00 [3/5] | 81.33 ± 1.83 | 0 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 56.55 ± 4.46 | 35.86 ± 4.46 | 42.14 ± 9.24 | 30.00 ± 0.00 | 56.16 ± 5.79 | 56.67 ± 3.89 | 17 / 34 | Y+<30; pred+<30 |

</details>


#### COMPAS — Race LFR w1 · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 70.80 ± 0.63 | 26.37 ± 0.86 | 45.43 ± 0.64 | 17.82 ± 1.05 | 53.39 ± 1.27 | 77.04 ± 0.19 | 57 / 164 | — |
| sex | Male | 1,009 (492/517) | 64.16 ± 0.61 | 41.23 ± 1.22 | 55.53 ± 1.84 | 27.62 ± 0.68 | 65.67 ± 0.36 | 63.12 ± 0.76 | 398 / 581 | — |
| race | African-American | 638 (332/306) | 65.36 ± 0.37 | 40.28 ± 1.39 | 55.42 ± 1.66 | 23.86 ± 1.11 | 71.60 ± 0.38 | 61.16 ± 0.54 | 243 / 371 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 65.18 ± 0.44 | 38.21 ± 1.13 | 54.46 ± 1.89 | 28.22 ± 0.76 | 54.26 ± 0.52 | 71.95 ± 0.67 | 160 / 265 | — |
| race | Hispanic | 91 (32/59) | 70.11 ± 0.49 | 28.13 ± 0.98 | 47.50 ± 1.40 | 17.63 ± 0.93 | 59.39 ± 1.00 | 74.31 ± 0.42 | 25 / 64 | pred+<30 |
| race | Native American | 3 (2/1) | 100.00 ± 0.00 | 66.67 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 60.00 ± 2.84 | 36.56 ± 2.84 | 46.21 ± 6.26 | 28.57 ± 0.00 | 57.05 ± 3.43 | 61.67 ± 2.72 | 21 / 39 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Race LFR w1 · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 73.58 ± 1.33 | 20.38 ± 1.84 | 40.59 ± 1.32 | 10.83 ± 2.28 | 64.19 ± 4.34 | 76.06 ± 0.39 | 19 / 82 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 63.72 ± 0.58 | 44.25 ± 1.36 | 57.11 ± 1.72 | 27.86 ± 0.93 | 72.30 ± 0.18 | 56.92 ± 0.67 | 224 / 288 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 65.98 ± 0.00 | 36.08 ± 0.00 | 53.12 ± 0.00 | 27.69 ± 0.00 | 48.57 ± 0.00 | 75.81 ± 0.00 | 35 / 62 | — |
| race_sex | Caucasian × Male | 339 (134/205) | 64.96 ± 0.57 | 38.82 ± 1.45 | 54.78 ± 2.34 | 28.39 ± 1.00 | 55.77 ± 0.64 | 70.80 ± 0.85 | 125 / 203 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 81.25 ± 0.00 | 6.25 ± 0.00 | 0.00 ± 0.00 | 7.14 ± 0.00 | 0.00 ± 0.00 | 86.67 ± 0.00 | 1 / 15 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 67.73 ± 0.60 | 32.80 ± 1.19 | 50.67 ± 1.49 | 20.89 ± 1.22 | 61.81 ± 1.09 | 70.64 ± 0.51 | 24 / 49 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 66.67 ± 0.00 | 16.67 ± 0.00 | 0.00 ± 0.00 | 20.00 ± 0.00 | 0.00 ± 0.00 | 80.00 ± 0.00 | 1 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 59.31 ± 3.13 | 38.62 ± 3.13 | 47.86 ± 6.49 | 30.00 ± 0.00 | 59.60 ± 3.38 | 59.11 ± 2.97 | 20 / 34 | Y+<30; pred+<30 |

</details>


#### COMPAS — Sex LFR w0 · DP ε≈1 · C=2 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 72.65 ± 0.48 | 13.19 ± 1.10 | 27.14 ± 2.47 | 6.92 ± 0.54 | 63.74 ± 1.06 | 74.01 ± 0.57 | 28 / 192 | pred+<30 |
| sex | Male | 1,009 (492/517) | 64.78 ± 0.34 | 48.38 ± 1.78 | 63.50 ± 1.99 | 34.00 ± 1.64 | 64.00 ± 0.49 | 65.53 ± 0.75 | 474 / 490 | — |
| race | African-American | 638 (332/306) | 65.74 ± 0.24 | 58.90 ± 1.26 | 73.67 ± 1.23 | 42.88 ± 1.34 | 65.09 ± 0.38 | 66.68 ± 0.58 | 363 / 255 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 67.29 ± 0.58 | 22.98 ± 2.85 | 37.23 ± 3.39 | 14.22 ± 2.59 | 61.88 ± 2.35 | 68.98 ± 0.60 | 87 / 316 | — |
| race | Hispanic | 91 (32/59) | 71.21 ± 0.49 | 20.44 ± 2.14 | 38.12 ± 3.42 | 10.85 ± 1.52 | 65.67 ± 1.42 | 72.67 ± 0.82 | 17 / 69 | pred+<30 |
| race | Native American | 3 (2/1) | 66.67 ± 0.00 | 33.33 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 58.12 ± 3.89 | 33.44 ± 5.37 | 40.69 ± 10.17 | 27.43 ± 1.56 | 54.52 ± 4.85 | 59.87 ± 3.83 | 18 / 38 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Sex LFR w0 · DP ε≈1 · C=2 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 73.21 ± 0.84 | 16.60 ± 0.84 | 34.12 ± 2.63 | 8.33 ± 0.00 | 65.84 ± 1.67 | 74.67 ± 0.76 | 17 / 87 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.25 ± 0.28 | 67.33 ± 1.41 | 78.19 ± 1.19 | 53.50 ± 1.75 | 65.05 ± 0.44 | 62.61 ± 0.53 | 346 / 168 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 69.69 ± 0.56 | 12.58 ± 1.98 | 23.12 ± 3.56 | 7.38 ± 1.29 | 60.70 ± 1.99 | 71.00 ± 0.72 | 10 / 82 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 66.61 ± 0.76 | 25.96 ± 3.11 | 40.60 ± 3.40 | 16.39 ± 3.02 | 62.03 ± 2.58 | 68.30 ± 0.61 | 77 / 234 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 67.73 ± 0.60 | 24.80 ± 2.60 | 40.67 ± 3.65 | 14.22 ± 1.99 | 65.67 ± 1.42 | 68.46 ± 0.91 | 17 / 53 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | — [0/5] | 0.00 ± 0.00 | 0 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 55.52 ± 4.29 | 36.90 ± 5.92 | 42.14 ± 10.53 | 32.00 ± 1.83 | 54.52 ± 4.85 | 56.04 ± 4.13 | 18 / 32 | Y+<30; pred+<30 |

</details>


#### COMPAS — Sex LFR w0 · Poisson, clipped/no noise · C=2 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 72.83 ± 0.24 | 12.65 ± 0.67 | 26.57 ± 1.28 | 6.41 ± 0.45 | 65.05 ± 0.96 | 73.96 ± 0.27 | 26 / 196 | pred+<30 |
| sex | Male | 1,009 (492/517) | 64.88 ± 0.52 | 48.48 ± 1.40 | 63.70 ± 1.84 | 34.00 ± 1.09 | 64.06 ± 0.40 | 65.66 ± 0.84 | 469 / 501 | — |
| race | African-American | 638 (332/306) | 65.71 ± 0.26 | 59.25 ± 0.53 | 73.98 ± 0.40 | 43.27 ± 0.75 | 64.98 ± 0.32 | 66.77 ± 0.24 | 374 / 256 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 67.57 ± 0.74 | 22.43 ± 2.27 | 36.87 ± 3.55 | 13.56 ± 1.63 | 62.61 ± 1.42 | 69.03 ± 0.86 | 82 / 327 | — |
| race | Hispanic | 91 (32/59) | 71.65 ± 0.92 | 20.00 ± 1.81 | 38.12 ± 3.42 | 10.17 ± 1.20 | 67.06 ± 2.15 | 72.82 ± 0.96 | 17 / 70 | pred+<30 |
| race | Native American | 3 (2/1) | 66.67 ± 0.00 | 33.33 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 58.12 ± 3.01 | 34.06 ± 4.04 | 41.38 ± 7.71 | 28.00 ± 1.28 | 54.69 ± 3.84 | 59.85 ± 2.89 | 18 / 39 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Sex LFR w0 · Poisson, clipped/no noise · C=2 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 73.21 ± 0.52 | 16.60 ± 0.52 | 34.12 ± 1.61 | 8.33 ± 0.00 | 65.88 ± 1.07 | 74.66 ± 0.46 | 17 / 88 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.21 ± 0.29 | 67.74 ± 0.66 | 78.52 ± 0.47 | 54.02 ± 0.98 | 64.93 ± 0.32 | 62.70 ± 0.35 | 356 / 168 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 70.10 ± 0.00 | 11.34 ± 1.46 | 21.88 ± 2.21 | 6.15 ± 1.09 | 63.82 ± 1.83 | 70.93 ± 0.34 | 9 / 84 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 66.84 ± 0.95 | 25.60 ± 2.52 | 40.45 ± 3.93 | 15.90 ± 1.81 | 62.46 ± 1.55 | 68.38 ± 1.05 | 73 / 243 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 1.12 | 24.27 ± 2.19 | 40.67 ± 3.65 | 13.33 ± 1.57 | 67.06 ± 2.15 | 68.68 ± 1.13 | 17 / 54 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | — [0/5] | 0.00 ± 0.00 | 0 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 55.52 ± 3.32 | 37.59 ± 4.46 | 42.86 ± 7.99 | 32.67 ± 1.49 | 54.69 ± 3.84 | 55.97 ± 3.11 | 18 / 33 | Y+<30; pred+<30 |

</details>


#### COMPAS — Sex LFR w0 · Poisson, unclipped · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 72.48 ± 0.37 | 11.06 ± 1.04 | 23.43 ± 2.17 | 5.51 ± 0.57 | 65.62 ± 1.11 | 73.34 ± 0.45 | 21 / 199 | pred+<30 |
| sex | Male | 1,009 (492/517) | 64.80 ± 0.31 | 44.28 ± 1.94 | 59.31 ± 2.10 | 29.98 ± 1.83 | 65.33 ± 0.68 | 64.41 ± 0.63 | 418 / 542 | — |
| race | African-American | 638 (332/306) | 65.80 ± 0.30 | 55.96 ± 1.56 | 70.90 ± 1.67 | 39.74 ± 1.47 | 65.95 ± 0.38 | 65.64 ± 0.81 | 344 / 268 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 67.20 ± 0.63 | 18.49 ± 1.72 | 31.20 ± 3.02 | 10.67 ± 0.96 | 64.25 ± 0.77 | 67.88 ± 0.74 | 69 / 346 | — |
| race | Hispanic | 91 (32/59) | 72.31 ± 0.92 | 17.14 ± 2.97 | 35.00 ± 4.07 | 7.46 ± 2.57 | 72.56 ± 6.02 | 72.43 ± 0.82 | 11 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 66.67 ± 0.00 | 33.33 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 56.25 ± 1.91 | 25.94 ± 4.76 | 30.34 ± 4.50 | 22.29 ± 5.50 | 53.45 ± 4.75 | 57.38 ± 1.09 | 13 / 43 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Sex LFR w0 · Poisson, unclipped · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 71.51 ± 1.23 | 14.91 ± 1.23 | 28.82 ± 3.83 | 8.33 ± 0.00 | 61.81 ± 3.25 | 73.18 ± 1.05 | 14 / 89 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.66 ± 0.35 | 64.14 ± 1.64 | 75.70 ± 1.47 | 49.40 ± 1.93 | 66.13 ± 0.52 | 62.07 ± 0.73 | 330 / 179 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 71.13 ± 0.73 | 9.48 ± 1.34 | 20.62 ± 1.71 | 4.00 ± 1.38 | 72.48 ± 7.54 | 71.07 ± 0.35 | 7 / 87 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 66.08 ± 0.91 | 21.06 ± 1.90 | 33.73 ± 3.48 | 12.78 ± 0.94 | 63.24 ± 1.28 | 66.83 ± 0.95 | 62 / 259 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 69.07 ± 1.12 | 20.80 ± 3.60 | 37.33 ± 4.35 | 9.78 ± 3.37 | 72.56 ± 6.02 | 68.37 ± 0.91 | 11 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | — [0/5] | 0.00 ± 0.00 | 0 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.45 ± 2.11 | 28.62 ± 5.26 | 31.43 ± 4.66 | 26.00 ± 6.41 | 53.45 ± 4.75 | 53.60 ± 1.30 | 13 / 37 | Y+<30; pred+<30 |

</details>


#### COMPAS — Sex LFR w0 · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 72.83 ± 0.40 | 11.59 ± 0.79 | 24.86 ± 1.63 | 5.64 ± 0.54 | 66.44 ± 1.60 | 73.68 ± 0.36 | 24 / 198 | pred+<30 |
| sex | Male | 1,009 (492/517) | 64.62 ± 0.28 | 45.65 ± 0.51 | 60.53 ± 0.65 | 31.49 ± 0.52 | 64.66 ± 0.32 | 64.59 ± 0.32 | 455 / 542 | — |
| race | African-American | 638 (332/306) | 65.86 ± 0.20 | 57.21 ± 0.71 | 72.17 ± 0.84 | 40.98 ± 0.59 | 65.64 ± 0.13 | 66.16 ± 0.47 | 358 / 269 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 67.16 ± 0.70 | 19.45 ± 1.32 | 32.41 ± 2.46 | 11.48 ± 0.79 | 63.42 ± 1.27 | 68.06 ± 0.67 | 78 / 347 | — |
| race | Hispanic | 91 (32/59) | 71.87 ± 0.60 | 18.46 ± 0.92 | 36.25 ± 1.71 | 8.81 ± 0.76 | 69.07 ± 1.63 | 72.51 ± 0.49 | 16 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 66.67 ± 0.00 | 33.33 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.00 ± 0.70 | 28.44 ± 2.80 | 31.72 ± 3.78 | 25.71 ± 2.02 | 50.48 ± 1.06 | 56.79 ± 0.76 | 16 / 43 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Sex LFR w0 · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 72.45 ± 0.79 | 15.85 ± 0.79 | 31.76 ± 2.46 | 8.33 ± 0.00 | 64.22 ± 1.76 | 74.00 ± 0.70 | 16 / 88 | pred+<30 |
| race_sex | African-American × Male | 532 (298/234) | 64.55 ± 0.17 | 65.45 ± 0.78 | 76.78 ± 0.80 | 51.03 ± 0.78 | 65.71 ± 0.14 | 62.36 ± 0.47 | 342 / 180 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 70.93 ± 0.46 | 9.69 ± 1.38 | 20.62 ± 1.71 | 4.31 ± 1.29 | 70.73 ± 4.69 | 71.01 ± 0.24 | 8 / 86 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 66.08 ± 0.96 | 22.24 ± 1.33 | 35.22 ± 2.66 | 13.76 ± 0.80 | 62.56 ± 1.68 | 67.08 ± 0.84 | 70 / 260 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 87.50 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 87.50 ± 0.00 | 0 / 16 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.53 ± 0.73 | 22.40 ± 1.12 | 38.67 ± 1.83 | 11.56 ± 0.99 | 69.07 ± 1.63 | 68.39 ± 0.58 | 16 / 57 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | — [0/5] | 0.00 ± 0.00 | 0 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 83.33 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | — [0/5] | 83.33 ± 0.00 | 0 / 6 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 52.07 ± 0.77 | 31.38 ± 3.08 | 32.86 ± 3.91 | 30.00 ± 2.36 | 50.48 ± 1.06 | 52.79 ± 0.71 | 16 / 37 | Y+<30; pred+<30 |

</details>


#### COMPAS — Sex LFR w1 · DP ε≈1 · C=2 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 62.74 ± 1.23 | 36.19 ± 1.81 | 48.29 ± 3.96 | 30.77 ± 1.36 | 41.28 ± 1.84 | 74.92 ± 1.35 | 76 / 141 | — |
| sex | Male | 1,009 (492/517) | 64.20 ± 0.08 | 43.13 ± 1.77 | 57.52 ± 1.82 | 29.44 ± 1.73 | 65.05 ± 0.63 | 63.59 ± 0.42 | 408 / 559 | — |
| race | African-American | 638 (332/306) | 62.01 ± 0.14 | 59.94 ± 2.01 | 71.08 ± 2.03 | 47.84 ± 2.00 | 61.72 ± 0.33 | 62.47 ± 0.75 | 363 / 244 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.93 ± 0.50 | 22.34 ± 1.92 | 35.90 ± 2.58 | 14.00 ± 1.62 | 61.26 ± 1.41 | 68.59 ± 0.54 | 87 / 326 | — |
| race | Hispanic | 91 (32/59) | 70.11 ± 0.49 | 18.02 ± 1.47 | 33.12 ± 1.71 | 9.83 ± 1.42 | 64.77 ± 2.27 | 71.32 ± 0.29 | 15 / 73 | pred+<30 |
| race | Native American | 3 (2/1) | 100.00 ± 0.00 | 66.67 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 53.75 ± 0.86 | 27.81 ± 2.57 | 29.66 ± 1.89 | 26.29 ± 3.13 | 48.42 ± 1.44 | 55.83 ± 0.38 | 16 / 45 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Sex LFR w1 · DP ε≈1 · C=2 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 52.83 ± 1.49 | 52.45 ± 1.71 | 58.24 ± 4.83 | 49.72 ± 0.62 | 35.57 ± 1.83 | 71.89 ± 2.32 | 54 / 48 | — |
| race_sex | African-American × Male | 532 (298/234) | 63.83 ± 0.21 | 61.43 ± 2.12 | 72.55 ± 1.89 | 47.26 ± 2.45 | 66.17 ± 0.61 | 60.16 ± 0.57 | 309 / 196 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 69.90 ± 1.34 | 23.92 ± 3.04 | 40.62 ± 4.42 | 15.69 ± 2.75 | 56.19 ± 2.90 | 74.28 ± 1.07 | 19 / 70 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 66.08 ± 0.36 | 21.89 ± 1.63 | 34.78 ± 2.28 | 13.46 ± 1.27 | 62.84 ± 0.95 | 67.00 ± 0.49 | 68 / 256 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 81.25 ± 0.00 | 6.25 ± 0.00 | 0.00 ± 0.00 | 7.14 ± 0.00 | 0.00 ± 0.00 | 86.67 ± 0.00 | 1 / 15 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 67.73 ± 0.60 | 20.53 ± 1.79 | 35.33 ± 1.83 | 10.67 ± 1.86 | 69.01 ± 2.75 | 67.45 ± 0.31 | 14 / 58 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 66.67 ± 0.00 | 16.67 ± 0.00 | 0.00 ± 0.00 | 20.00 ± 0.00 | 0.00 ± 0.00 | 80.00 ± 0.00 | 1 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 52.41 ± 0.94 | 28.97 ± 2.83 | 30.71 ± 1.96 | 27.33 ± 3.65 | 51.33 ± 1.83 | 52.90 ± 0.54 | 15 / 40 | Y+<30; pred+<30 |

</details>


#### COMPAS — Sex LFR w1 · Poisson, clipped/no noise · C=2 · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 62.39 ± 0.54 | 35.31 ± 1.15 | 46.29 ± 2.39 | 30.38 ± 0.73 | 40.58 ± 0.97 | 74.29 ± 0.72 | 77 / 143 | — |
| sex | Male | 1,009 (492/517) | 64.30 ± 0.34 | 42.00 ± 1.31 | 56.46 ± 1.28 | 28.24 ± 1.41 | 65.56 ± 0.72 | 63.40 ± 0.35 | 407 / 568 | — |
| race | African-American | 638 (332/306) | 62.01 ± 0.56 | 58.68 ± 1.31 | 69.88 ± 1.46 | 46.54 ± 1.38 | 61.97 ± 0.50 | 62.08 ± 0.85 | 365 / 254 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.70 ± 0.50 | 21.74 ± 1.39 | 34.82 ± 2.35 | 13.70 ± 0.87 | 60.96 ± 0.82 | 68.30 ± 0.60 | 87 / 332 | — |
| race | Hispanic | 91 (32/59) | 70.55 ± 0.49 | 16.70 ± 1.63 | 31.88 ± 2.61 | 8.47 ± 1.20 | 67.20 ± 1.82 | 71.25 ± 0.57 | 13 / 74 | pred+<30 |
| race | Native American | 3 (2/1) | 100.00 ± 0.00 | 66.67 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 55.00 ± 1.71 | 25.31 ± 2.80 | 28.28 ± 1.54 | 22.86 ± 4.04 | 50.90 ± 3.67 | 56.46 ± 0.91 | 14 / 45 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Sex LFR w1 · Poisson, clipped/no noise · C=2 · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 52.08 ± 1.03 | 52.08 ± 1.03 | 56.47 ± 3.22 | 50.00 ± 0.00 | 34.76 ± 1.28 | 70.89 ± 1.56 | 54 / 49 | — |
| race_sex | African-American × Male | 532 (298/234) | 63.98 ± 0.63 | 60.00 ± 1.43 | 71.41 ± 1.37 | 45.47 ± 1.80 | 66.67 ± 0.68 | 59.97 ± 0.85 | 310 / 205 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 69.90 ± 0.86 | 22.27 ± 2.14 | 38.12 ± 3.42 | 14.46 ± 1.75 | 56.54 ± 2.18 | 73.75 ± 0.85 | 20 / 72 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.78 ± 0.55 | 21.59 ± 1.28 | 34.03 ± 2.15 | 13.46 ± 0.82 | 62.29 ± 0.98 | 66.75 ± 0.57 | 67 / 260 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 81.25 ± 0.00 | 6.25 ± 0.00 | 0.00 ± 0.00 | 7.14 ± 0.00 | 0.00 ± 0.00 | 86.67 ± 0.00 | 1 / 15 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 0.60 | 18.93 ± 1.98 | 34.00 ± 2.79 | 8.89 ± 1.57 | 71.99 ± 2.34 | 67.44 ± 0.64 | 12 / 59 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 66.67 ± 0.00 | 16.67 ± 0.00 | 0.00 ± 0.00 | 20.00 ± 0.00 | 0.00 ± 0.00 | 80.00 ± 0.00 | 1 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 53.79 ± 1.89 | 26.21 ± 3.08 | 29.29 ± 1.60 | 23.33 ± 4.71 | 54.31 ± 4.29 | 53.70 ± 1.12 | 13 / 40 | Y+<30; pred+<30 |

</details>


#### COMPAS — Sex LFR w1 · Poisson, unclipped · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 64.51 ± 0.96 | 30.53 ± 1.50 | 42.00 ± 1.63 | 25.38 ± 1.67 | 42.64 ± 1.34 | 74.14 ± 0.46 | 65 / 152 | — |
| sex | Male | 1,009 (492/517) | 64.56 ± 0.23 | 37.74 ± 1.80 | 52.36 ± 1.69 | 23.83 ± 1.92 | 67.69 ± 1.11 | 62.69 ± 0.27 | 354 / 606 | — |
| race | African-American | 638 (332/306) | 63.04 ± 0.30 | 53.76 ± 1.94 | 66.14 ± 1.57 | 40.33 ± 2.33 | 64.05 ± 0.80 | 61.90 ± 0.18 | 325 / 282 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.33 ± 0.30 | 18.44 ± 1.67 | 30.00 ± 2.27 | 11.33 ± 1.35 | 62.01 ± 1.34 | 67.33 ± 0.42 | 72 / 344 | — |
| race | Hispanic | 91 (32/59) | 71.43 ± 0.78 | 13.19 ± 2.06 | 28.12 ± 2.21 | 5.08 ± 2.08 | 75.70 ± 5.88 | 70.89 ± 0.33 | 10 / 76 | pred+<30 |
| race | Native American | 3 (2/1) | 100.00 ± 0.00 | 66.67 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 57.50 ± 2.04 | 17.81 ± 2.84 | 22.76 ± 1.89 | 13.71 ± 4.24 | 58.64 ± 6.72 | 57.39 ± 1.06 | 9 / 50 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Sex LFR w1 · Poisson, unclipped · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 54.91 ± 1.81 | 46.98 ± 1.81 | 52.94 ± 2.08 | 44.17 ± 2.48 | 36.17 ± 1.58 | 71.52 ± 1.27 | 47 / 54 | — |
| race_sex | African-American × Male | 532 (298/234) | 64.66 ± 0.30 | 55.11 ± 2.01 | 67.65 ± 1.67 | 39.15 ± 2.48 | 68.78 ± 0.88 | 59.64 ± 0.38 | 278 / 228 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 70.10 ± 0.00 | 18.35 ± 1.84 | 32.50 ± 2.80 | 11.38 ± 1.38 | 58.49 ± 0.75 | 72.74 ± 0.53 | 17 / 76 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.25 ± 0.38 | 18.47 ± 1.70 | 29.40 ± 2.21 | 11.32 ± 1.44 | 63.03 ± 1.67 | 65.78 ± 0.41 | 55 / 268 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 86.25 ± 2.80 | 1.25 ± 2.80 | 0.00 ± 0.00 | 1.43 ± 3.19 | 0.00 ± — [1/5] | 87.33 ± 0.37 | 0 / 15 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.27 ± 0.60 | 15.73 ± 1.98 | 30.00 ± 2.36 | 6.22 ± 1.86 | 76.65 ± 4.20 | 66.78 ± 0.44 | 10 / 61 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 80.00 ± 7.45 | 3.33 ± 7.45 | 0.00 ± 0.00 | 4.00 ± 8.94 | 0.00 ± — [1/5] | 82.67 ± 1.49 | 0 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 55.17 ± 1.72 | 19.31 ± 2.56 | 23.57 ± 1.96 | 15.33 ± 3.80 | 59.41 ± 5.62 | 54.26 ± 0.98 | 9 / 45 | Y+<30; pred+<30 |

</details>


#### COMPAS — Sex LFR w1 · SGD · original threshold 0.5

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sex | Female | 226 (70/156) | 63.27 ± 0.00 | 32.30 ± 0.63 | 42.86 ± 1.01 | 27.56 ± 0.45 | 41.09 ± 0.17 | 73.86 ± 0.22 | 71 / 151 | — |
| sex | Male | 1,009 (492/517) | 64.52 ± 0.36 | 39.68 ± 0.61 | 54.31 ± 0.44 | 25.76 ± 0.89 | 66.74 ± 0.67 | 63.06 ± 0.23 | 392 / 602 | — |
| race | African-American | 638 (332/306) | 62.54 ± 0.29 | 56.27 ± 0.67 | 68.07 ± 0.67 | 43.46 ± 0.80 | 62.95 ± 0.32 | 62.01 ± 0.37 | 355 / 272 | — |
| race | Asian | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Caucasian | 436 (166/270) | 66.38 ± 0.48 | 19.68 ± 1.29 | 31.69 ± 2.11 | 12.30 ± 0.88 | 61.31 ± 0.98 | 67.62 ± 0.51 | 78 / 343 | — |
| race | Hispanic | 91 (32/59) | 71.43 ± 1.10 | 14.07 ± 1.97 | 29.38 ± 1.71 | 5.76 ± 2.27 | 74.19 ± 7.16 | 71.10 ± 0.35 | 11 / 76 | pred+<30 |
| race | Native American | 3 (2/1) | 100.00 ± 0.00 | 66.67 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 2 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race | Other | 64 (29/35) | 57.19 ± 2.10 | 20.00 ± 2.80 | 24.83 ± 1.54 | 16.00 ± 4.33 | 56.89 ± 6.33 | 57.40 ± 1.08 | 11 / 49 | Y+<30; pred+<30 |

<details>
<summary>Race-by-sex intersections — Sex LFR w1 · SGD · original threshold 0.5</summary>

| Attribute | Original group | Test n (Y+/Y−) | Accuracy (%) | Positive predictions (%) | TPR (%) | FPR (%) | PPV (%) | NPV (%) | Min pred+ / pred− | Support warning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| race_sex | African-American × Female | 106 (34/72) | 53.02 ± 1.03 | 49.25 ± 1.03 | 53.53 ± 1.32 | 47.22 ± 1.39 | 34.87 ± 0.86 | 70.63 ± 0.81 | 51 / 53 | — |
| race_sex | African-American × Male | 532 (298/234) | 64.44 ± 0.45 | 57.67 ± 0.70 | 69.73 ± 0.80 | 42.31 ± 0.85 | 67.73 ± 0.41 | 59.95 ± 0.59 | 304 / 219 | — |
| race_sex | Asian × Female | 0 (0/0) | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | — [0/5] | 0 / 0 | no people; Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Asian × Male | 3 (1/2) | 33.33 ± 0.00 | 33.33 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 0.00 ± 0.00 | 50.00 ± 0.00 | 1 / 2 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Caucasian × Female | 97 (32/65) | 69.48 ± 0.92 | 19.79 ± 1.53 | 33.75 ± 2.61 | 12.92 ± 1.38 | 56.30 ± 2.49 | 72.76 ± 0.70 | 17 / 76 | pred+<30 |
| race_sex | Caucasian × Male | 339 (134/205) | 65.49 ± 0.59 | 19.65 ± 1.24 | 31.19 ± 2.14 | 12.10 ± 0.80 | 62.75 ± 1.13 | 66.16 ± 0.56 | 61 / 267 | — |
| race_sex | Hispanic × Female | 16 (2/14) | 85.00 ± 3.42 | 2.50 ± 3.42 | 0.00 ± 0.00 | 2.86 ± 3.91 | 0.00 ± 0.00 [2/5] | 87.17 ± 0.46 | 0 / 15 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Hispanic × Male | 75 (30/45) | 68.53 ± 0.73 | 16.53 ± 2.02 | 31.33 ± 1.83 | 6.67 ± 2.22 | 76.30 ± 5.25 | 67.09 ± 0.24 | 11 / 61 | pred+<30 |
| race_sex | Native American × Female | 1 (1/0) | 100.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | — [0/5] | 100.00 ± 0.00 | — [0/5] | 1 / 0 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Native American × Male | 2 (1/1) | 100.00 ± 0.00 | 50.00 ± 0.00 | 100.00 ± 0.00 | 0.00 ± 0.00 | 100.00 ± 0.00 | 100.00 ± 0.00 | 1 / 1 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Female | 6 (1/5) | 80.00 ± 7.45 | 3.33 ± 7.45 | 0.00 ± 0.00 | 4.00 ± 8.94 | 0.00 ± — [1/5] | 82.67 ± 1.49 | 0 / 5 | Y+<30; Y−<30; pred+<30; pred−<30 |
| race_sex | Other × Male | 58 (28/30) | 54.83 ± 1.89 | 21.72 ± 2.89 | 25.71 ± 1.60 | 18.00 ± 4.47 | 57.66 ± 5.46 | 54.16 ± 1.06 | 11 / 43 | Y+<30; pred+<30 |

</details>


</details>

Sources: [Employment original test groups](results/final_test/aggregate/group_seed_metrics.csv), [Income original test groups](results/income_final_test/aggregate/group_seed_metrics.csv), [Census race-LFR extension groups](results/race_lfr_final_test/aggregate/group_seed_metrics.csv), [COMPAS complete test groups](results/compas_final_test/aggregate/group_seed_metrics.csv). These are the existing independently audited outputs; this update performs no fitting, tuning, model scoring or new private release.

## Historical study records

Group-support columns have been added to seven older group tables where counts were previously missing. Their original metric values and conclusions are preserved; reference-holdout tables use their actual smaller subset counts.

The November 30 synthesis below concerns the original two Census test studies. It predates race LFR and COMPAS; current conclusions and coverage are consolidated above. Numbered records 1–26 preserve the evidence and stage boundaries.

<!-- BEGIN CROSS-TASK RESEARCH SYNTHESIS -->
<a id="research-question-synthesis-both-completed-tasks"></a>
## Historical Census synthesis (November 30)

Updated November 30, 2026. This section brings the completed evidence together for the final-report discussion. The detailed studies and figures remain below; it does not replace their records. **Main conclusions use the frozen held-out tests. The later clipping sweeps and C=5 EO comparison use development only.** No new experiments or test-based model selection were performed for this synthesis.

Our original questions were: **(1)** Does DP-SGD worsen fairness or disproportionately reduce group accuracy? **(2)** Can LFR preprocessing and EO postprocessing mitigate these effects? **(3)** How do fairness-accuracy trade-offs change with the privacy budget?

### How to read the numbers

Accuracy and group rates are percentages. Gaps and changes are percentage points (pp). **Smaller gaps mean closer parity; higher accuracy means more correct predictions.** Values with +/- show sample SD over five matched MLP seeds, not confidence intervals. Paired changes are computed within a seed before averaging. Where only means are shown, the linked CSVs retain all seed SDs. Race headline gaps compare the same five prespecified supported groups: White, Black, Asian, Some Other Race, and Two or More Races; these are original Census categories, not merged groups. All nine races and sex-race intersections remain audited.

| Measure | What we want equal across groups | Implemented gap |
| --- | --- | --- |
| Accuracy parity | Correct-prediction rate | max accuracy - min accuracy |
| Independence | Positive-prediction rate, regardless of the true label | max selection rate - min selection rate |
| Separation / equalized odds | TPR among actual positives AND FPR among actual negatives | larger of the TPR range and FPR range |
| Binary sufficiency | PPV among predicted positives AND NPV among predicted negatives | larger of the PPV range and NPV range |

TPR measures how many actual positives we find; FPR measures how many actual negatives we incorrectly label positive. PPV asks how often a positive prediction is correct; NPV asks how often a negative prediction is correct. Binary sufficiency here does not establish calibration of continuous scores. A lower parity gap can coexist with higher error rates for one or more groups.

### Completed coverage and common settings

| Item | Employment | Income |
| --- | --- | --- |
| Source / cohort | CA 2018 ACS; ages 17-89, PWGTP>=1; n=302,640 | Same source/age/weight rules, plus PINCP>100 and WKHP>0; n=195,599 |
| Target Y=1 | ESR=1: civilian employed and at work | Personal income >$50,000 |
| Primary predictors | 16 raw / 87 encoded; ESP dropped | 10 raw / 771 encoded |
| Reference / train / development / calibration / test | 30,264 / 151,320 / 30,264 / 30,264 / 60,528 | 19,622 / 97,789 / 19,594 / 19,450 / 39,144 |
| Initial baseline/control models | 60: include/exclude sensitive features, 5 seeds, SGD/Poisson/clipping/DP1/4/8 | 20: include sensitive features, 5 seeds, SGD/Poisson/clipping/DP1 |
| EO at C=1 | 60 sex/race fits + 30 global-threshold controls | 40 sex/race fits + 20 global-threshold controls |
| LFR downstream models | 30: weights 0/10 x SGD/clipping/DP1 x 5 seeds | Same 30-model grid |
| Frozen test coverage | 60 checkpoints; 150 pipeline-seed outcomes | 50 checkpoints; 110 pipeline-seed outcomes |
| Later development clipping sweep | C={0.5,1,2,5}; 30 new models / 15 DP models | C={1,2,5}; 20 new models / 10 DP models |
| Later development EO at C=5 | 20 new sex/race fits + 10 global controls; no retraining | Not run |

Shared MLP settings: input -> 64 -> 32 -> 1, ReLU, binary cross-entropy, SGD learning rate 0.05, 20 epochs, batch size 512, fixed final epoch and original decision threshold 0.5. Seeds: 42, 123, 285, 2026, 2027. Primary predictors include sex and race; both are audited separately. Encoding and LFR fit only on the assumed-public reference partition; EO fits only on the assumed-public calibration partition. Metrics/training are unweighted. Income preserves each overlapping person's Employment partition role. See [project_log.md](project_log.md) for the full codebook, missingness and processing decisions.

### RQ1. Does DP-SGD worsen fairness and disproportionately harm groups?

| Held-out task | SGD accuracy (%) | DP epsilon=1 accuracy (%) | Paired accuracy loss (pp) |
| --- | --- | --- | --- |
| Employment | 77.08 +/- 0.47 | 75.50 +/- 0.36 | 1.58 +/- 0.67 |
| Income | 82.31 +/- 0.08 | 79.38 +/- 0.05 | 2.93 +/- 0.06 |

**Overall accuracy falls on both tasks, but fairness changes depend on the attribute and definition.** The following table compares raw SGD with raw DP at C=1 on the held-out tests. Each cell is mean +/- seed SD; arrows in the interpretation refer to the means.

| Task | Attribute | Gap (pp) | SGD | DP1 | Mean direction |
| --- | --- | --- | --- | --- | --- |
| Employment | Sex | Accuracy parity | 7.74 +/- 0.30 | 6.70 +/- 0.43 | Narrows |
| Employment | Sex | Independence | 9.12 +/- 2.26 | 7.61 +/- 1.19 | Narrows |
| Employment | Sex | Separation | 9.30 +/- 2.95 | 6.05 +/- 0.79 | Narrows |
| Employment | Sex | Binary sufficiency | 9.93 +/- 0.45 | 9.15 +/- 0.67 | Narrows |
| Employment | Five races | Accuracy parity | 1.54 +/- 0.62 | 1.87 +/- 0.21 | Widens |
| Employment | Five races | Independence | 18.01 +/- 0.59 | 24.89 +/- 1.03 | Widens |
| Employment | Five races | Separation | 13.82 +/- 1.90 | 26.21 +/- 1.57 | Widens |
| Employment | Five races | Binary sufficiency | 8.70 +/- 1.34 | 8.16 +/- 0.79 | Narrows |
| Income | Sex | Accuracy parity | 1.69 +/- 0.04 | 1.93 +/- 0.02 | Widens |
| Income | Sex | Independence | 14.62 +/- 1.35 | 15.57 +/- 0.29 | Widens |
| Income | Sex | Separation | 6.76 +/- 1.56 | 9.03 +/- 0.29 | Widens |
| Income | Sex | Binary sufficiency | 3.81 +/- 0.94 | 4.13 +/- 0.19 | Widens |
| Income | Five races | Accuracy parity | 5.32 +/- 0.22 | 7.15 +/- 0.18 | Widens |
| Income | Five races | Independence | 36.58 +/- 1.26 | 44.02 +/- 0.53 | Widens |
| Income | Five races | Separation | 36.27 +/- 1.84 | 52.62 +/- 1.08 | Widens |
| Income | Five races | Binary sufficiency | 9.43 +/- 1.25 | 9.46 +/- 0.73 | Nearly unchanged |

Employment sex separation narrows **9.30 -> 6.05 pp**, while race separation widens **13.82 -> 26.21 pp**. Income sex separation widens **6.76 -> 9.03 pp**, and race separation widens **36.27 -> 52.62 pp**. Thus the supported cross-task pattern is worse race separation, not a universal deterioration of every fairness measure. Income race binary sufficiency narrowed on development (14.55 -> 12.11 pp), but is almost unchanged on test (9.43 -> 9.46 pp); its development improvement should not be presented as replicated test evidence.

**Group accuracy losses are unequal.** Base rate is the fraction with true Y=1, not a model prediction. The table uses held-out people and compares the same raw SGD/DP1 models. Accuracy columns are means; loss columns include paired seed SD.

| Task | Group | Test n | True positive base rate (%) | SGD accuracy (%) | DP1 accuracy (%) | Loss (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Male | 29,533 | 62.12 | 81.04 | 78.93 | 2.11 +/- 0.80 |
| Employment | Female | 30,995 | 52.60 | 73.30 | 72.23 | 1.07 +/- 0.68 |
| Employment | White alone | 37,937 | 56.56 | 77.35 | 75.93 | 1.42 +/- 0.63 |
| Employment | Black alone | 2,975 | 46.79 | 77.33 | 75.24 | 2.09 +/- 0.63 |
| Employment | Asian alone | 9,893 | 60.25 | 76.71 | 75.19 | 1.51 +/- 0.65 |
| Employment | Some Other Race alone | 6,600 | 60.53 | 76.95 | 74.06 | 2.89 +/- 0.83 |
| Employment | Two or More Races | 2,305 | 60.87 | 75.90 | 74.47 | 1.43 +/- 1.36 |
| Income | Male | 20,638 | 47.15 | 81.51 | 78.47 | 3.05 +/- 0.08 |
| Income | Female | 18,506 | 34.31 | 83.20 | 80.40 | 2.80 +/- 0.05 |
| Income | White alone | 24,278 | 44.18 | 81.85 | 79.44 | 2.41 +/- 0.09 |
| Income | Black alone | 1,678 | 36.23 | 80.02 | 75.67 | 4.35 +/- 0.29 |
| Income | Asian alone | 6,601 | 47.39 | 81.85 | 77.17 | 4.68 +/- 0.17 |
| Income | Some Other Race alone | 4,461 | 20.04 | 85.34 | 82.82 | 2.52 +/- 0.17 |
| Income | Two or More Races | 1,623 | 35.86 | 83.93 | 81.54 | 2.39 +/- 0.29 |

The largest mean test loss among supported races is Some Other Race-alone for Employment and Asian-alone for Income. Income's Asian group is larger than its Black group, so group size alone does not explain the ordering. Exact group effects also vary across development and test: Income Black-alone loss is 1.05 pp on development versus 4.35 pp on test. Five training seeds do not capture this split uncertainty. Original development feature-exclusion checks also reversed which sex lost more accuracy; removing protected columns did not consistently remove disparities. Those checks remain development-only, and were not repeated for Income or in the frozen test grid.

Prediction changes also differ by task. On Employment development, DP1 increases both overall TPR (+5.97 pp) and FPR (+12.34 pp); the extra false positives dominate accuracy. On Income development, TPR falls (-4.36 pp) while FPR rises (+2.01 pp). The same intervention therefore does not produce one shared direction of prediction shifts across tasks.

### RQ2. Can EO and LFR mitigate the disparities?

The next table uses **held-out DP epsilon=1, C=1**. Accuracy includes seed SD; fairness columns show means in pp. Sex EO targets sex separation, race EO targets five-race separation, and sex LFR primarily targets dependence on sex. The weight-0 representation control uses the same LFR architecture without its fairness penalty.

| Task | DP pipeline | Accuracy (%) | Sex independence | Sex separation | Race separation |
| --- | --- | --- | --- | --- | --- |
| Employment | Raw DP | 75.50 +/- 0.36 | 7.61 | 6.05 | 26.21 |
| Employment | Global threshold | 75.71 +/- 0.31 | 7.72 | 7.09 | 25.43 |
| Employment | Sex EO | 73.60 +/- 0.26 | 4.23 | 0.25 | 26.04 |
| Employment | Race EO | 72.97 +/- 0.25 | 7.28 | 6.01 | 2.76 |
| Employment | Representation only (weight 0) | 75.22 +/- 0.02 | 13.36 | 11.43 | 17.12 |
| Employment | Sex LFR (weight 10) | 75.22 +/- 0.01 | 1.22 | 8.91 | 20.70 |
| Income | Raw DP | 79.38 +/- 0.05 | 15.57 | 9.03 | 52.62 |
| Income | Global threshold | 79.34 +/- 0.06 | 15.60 | 10.28 | 53.18 |
| Income | Sex EO | 78.96 +/- 0.10 | 7.22 | 0.23 | 54.81 |
| Income | Race EO | 74.26 +/- 0.14 | 14.18 | 9.24 | 5.30 |
| Income | Representation only (weight 0) | 78.53 +/- 0.01 | 18.06 | 12.44 | 49.05 |
| Income | Sex LFR (weight 10) | 77.24 +/- 0.02 | 0.64 | 8.64 | 52.48 |

| Task | EO target | Original target gap (pp) | EO target gap (pp) | Paired accuracy cost (pp) |
| --- | --- | --- | --- | --- |
| Employment | Sex EO | 6.05 +/- 0.79 | 0.25 +/- 0.14 | 1.90 +/- 0.15 |
| Employment | Race EO | 26.21 +/- 1.57 | 2.76 +/- 0.32 | 2.53 +/- 0.17 |
| Income | Sex EO | 9.03 +/- 0.29 | 0.23 +/- 0.10 | 0.42 +/- 0.09 |
| Income | Race EO | 52.62 +/- 1.08 | 5.30 +/- 0.89 | 5.12 +/- 0.12 |

**EO substantially reduces its targeted separation on both tests, with different costs.** Sex EO costs about 1.90 pp accuracy on Employment but 0.42 pp on Income; race EO costs 2.53 and 5.12 pp respectively. The global-threshold controls do not reproduce the targeted parity gains. Fitted calibration equalities were verified, while test residual gaps are measured rather than assumed zero. Rules targeting one attribute do not guarantee fairness for the other: Income sex EO increases race separation from 52.62 to 54.81 pp.

| Task | Group | n (Y+/Y−) | Accuracy, raw -> race EO (%) | TPR, raw -> race EO (%) | FPR, raw -> race EO (%) |
| --- | --- | --- | --- | --- | --- |
| Employment | Black alone | 2,975 (1,392/1,583) | 75.24 -> 69.49 | 81.65 -> 83.57 | 30.40 -> 42.88 |
| Employment | Some Other Race alone | 6,600 (3,995/2,605) | 74.06 -> 74.25 | 94.05 -> 85.10 | 56.61 -> 42.40 |
| Income | Asian alone | 6,601 (3,128/3,473) | 77.17 -> 72.97 | 81.59 -> 64.22 | 26.81 -> 19.15 |
| Income | Some Other Race alone | 4,461 (894/3,567) | 82.82 -> 78.01 | 28.97 -> 62.92 | 3.68 -> 18.20 |

For Employment, race EO raises Black-alone FPR while lowering Some Other Race-alone FPR; their parity improves but Black-alone accuracy falls. For Income, race EO greatly raises Some Other Race-alone TPR, but also raises its FPR. With only about 20% actual positives in that test group, the extra false positives outweigh the recovered positives in accuracy. Closer parity is not a benefit to every group.

**LFR reliably improves sex independence in the selected downstream comparison, with mixed effects on other metrics and lower absolute private accuracy.** Employment sex independence falls 7.61 -> 1.22 pp, but sex separation rises 6.05 -> 8.91 pp and sex sufficiency rises 9.15 -> 11.79 pp. Income independence falls 15.57 -> 0.64 pp, while sufficiency rises 4.13 -> 13.25 pp and race separation is nearly unchanged (52.62 -> 52.48 pp). Employment race separation is lower than raw DP, but the weight-0 control already has a smaller race gap than weight 10 (17.12 versus 20.70 pp). Income race sufficiency also worsens with LFR (9.46 -> 18.14 pp), and with race EO (9.46 -> 28.68 pp). These interventions do not improve all fairness criteria together.

| Task | Representation | SGD accuracy (%) | DP1 accuracy (%) | Extra SGD-to-DP loss (pp) |
| --- | --- | --- | --- | --- |
| Employment | Raw features | 77.08 +/- 0.47 | 75.50 +/- 0.36 | 1.58 +/- 0.67 |
| Employment | Representation only, weight 0 | 75.21 +/- 0.03 | 75.22 +/- 0.02 | -0.01 +/- 0.03 |
| Employment | Sex LFR, weight 10 | 75.23 +/- 0.03 | 75.22 +/- 0.01 | 0.00 +/- 0.03 |
| Income | Raw features | 82.31 +/- 0.08 | 79.38 +/- 0.05 | 2.93 +/- 0.06 |
| Income | Representation only, weight 0 | 78.54 +/- 0.02 | 78.53 +/- 0.01 | 0.00 +/- 0.03 |
| Income | Sex LFR, weight 10 | 77.28 +/- 0.04 | 77.24 +/- 0.02 | 0.05 +/- 0.05 |

LFR nearly removes the additional SGD-to-DP loss, but lowers the non-private baseline too. Absolute DP accuracy is about 0.28 pp lower than raw on Employment and 2.14 pp lower on Income. The weight-0 control also nearly removes the additional loss, so this effect cannot be credited solely to the fairness penalty. Public fitting records are optimization checks, not extra downstream accuracy evidence: Employment's weight-50 pilot collapsed at both prototype counts, random weight-10 initialization collapsed in 3/6 stability fits, and all six weight-10 warm starts avoided collapse. The selected full-reference fits passed quality gates on both tasks; they use K=10, source seed 42 and weights 0/10. MLP seed SDs do not include uncertainty from refitting the public representation.

### RQ3. How do trade-offs change with epsilon, and what does clipping explain?

**Smaller epsilon is stronger privacy at fixed delta.** The held-out Employment comparison varies epsilon at fixed C=1, model/training/sampling settings and cohort. Income and LFR currently have only the selected epsilon=1 comparison.

| Employment epsilon | Pipeline | Test accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| 1 (stronger privacy) | Raw DP | 75.50 +/- 0.36 | 6.05 +/- 0.79 | 26.21 +/- 1.57 |
| 1 (stronger privacy) | Sex EO | 73.60 +/- 0.26 | 0.25 +/- 0.14 | 26.04 +/- 1.00 |
| 1 (stronger privacy) | Race EO | 72.97 +/- 0.25 | 6.01 +/- 1.17 | 2.76 +/- 0.32 |
| 4 | Raw DP | 75.54 +/- 0.36 | 6.08 +/- 0.61 | 25.72 +/- 1.46 |
| 4 | Sex EO | 73.61 +/- 0.26 | 0.26 +/- 0.15 | 25.72 +/- 1.11 |
| 4 | Race EO | 73.00 +/- 0.21 | 6.23 +/- 1.46 | 2.80 +/- 0.39 |
| 8 (weaker privacy) | Raw DP | 75.47 +/- 0.41 | 6.05 +/- 0.55 | 26.35 +/- 1.83 |
| 8 (weaker privacy) | Sex EO | 73.62 +/- 0.27 | 0.28 +/- 0.16 | 25.96 +/- 0.83 |
| 8 (weaker privacy) | Race EO | 72.98 +/- 0.27 | 6.25 +/- 1.38 | 2.76 +/- 0.37 |

Raw mean test accuracy differs by only 0.08 pp across these three budgets, and its separation gaps remain similar. Sex EO retains a roughly 0.25-0.28 pp target gap and race EO a 2.76-2.80 pp target gap, with similar accuracy costs across these budgets. We observed no useful monotonic accuracy improvement as epsilon increased in this fixed setting. This does not show that privacy budgets never matter; it limits what our current budget experiment supports. Income epsilon4/8 and LFR epsilon4/8 remain unrun.

| Held-out task | Training control | Accuracy (%) | Race separation (pp) |
| --- | --- | --- | --- |
| Employment | Ordinary SGD | 77.08 +/- 0.47 | 13.82 +/- 1.90 |
| Employment | Poisson-SGD, no clipping/no noise | 77.21 +/- 0.43 | 14.33 +/- 2.19 |
| Employment | Poisson-SGD + clipping, no noise | 75.49 +/- 0.38 | 25.86 +/- 1.64 |
| Employment | DP-SGD epsilon1 | 75.50 +/- 0.36 | 26.21 +/- 1.57 |
| Income | Ordinary SGD | 82.31 +/- 0.08 | 36.27 +/- 1.84 |
| Income | Poisson-SGD, no clipping/no noise | 82.37 +/- 0.04 | 37.99 +/- 1.49 |
| Income | Poisson-SGD + clipping, no noise | 79.37 +/- 0.03 | 52.73 +/- 0.63 |
| Income | DP-SGD epsilon1 | 79.38 +/- 0.05 | 52.62 +/- 1.08 |

Poisson sampling alone changes accuracy little. Most of the C=1 accuracy reduction and race-separation increase are already present in clipped/no-noise training, before adding calibrated noise. This control pattern repeats across both tasks. It supports clipping/optimization as a major contributor under these settings, without proving a gradient mechanism or showing that noise has no effect.

**Later development-only clipping sweep, target epsilon=1:** these rows are not new test results.

| Task | Clipping C | DP accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| Employment | 0.5 | 73.01 +/- 0.15 | 5.28 +/- 0.42 | 25.85 +/- 2.43 |
| Employment | 1 | 75.52 +/- 0.34 | 5.03 +/- 0.71 | 31.24 +/- 1.44 |
| Employment | 2 | 76.37 +/- 0.08 | 4.79 +/- 0.33 | 26.59 +/- 0.18 |
| Employment | 5 | 77.33 +/- 0.13 | 4.87 +/- 0.17 | 21.13 +/- 2.25 |
| Income | 1 | 79.32 +/- 0.04 | 8.82 +/- 0.25 | 49.04 +/- 1.15 |
| Income | 2 | 80.55 +/- 0.08 | 8.13 +/- 0.55 | 45.64 +/- 0.91 |
| Income | 5 | 81.59 +/- 0.09 | 7.55 +/- 0.50 | 39.75 +/- 2.17 |

C=1 -> 5 increases development DP accuracy by **1.81 +/- 0.36 pp** for Employment and **2.27 +/- 0.10 pp** for Income; race separation falls by **10.11 +/- 2.56 pp** and **9.29 +/- 2.19 pp**. Absolute Gaussian noise SD is scaled with C, and per-model epsilon/delta accounting remains unchanged within each task; this is not a sweep that silently weakens privacy. Clipping sensitivity is substantial compared with the small tested epsilon effects. However, not every gap changes monotonically: Employment race separation peaks at C=1, and Income race sufficiency is smaller at C=2 than C=5. Income C=5 still has about 0.71 pp lower accuracy and 6.94 pp higher race separation than its development SGD baseline.

The public-reference gradient diagnostic agrees with substantial clipping: using fixed final Employment SGD models, hypothetical clipping fractions average 89.49% at C=1 versus 45.87% at C=5. This is a public, fixed-model diagnostic, not a measurement of private per-step gradients or causal proof.

**Employment EO after changing C, development only:**

| Target | C | DP + EO accuracy (%) | Target separation (pp) | EO accuracy cost versus its own baseline (pp) |
| --- | --- | --- | --- | --- |
| Sex EO | 1 | 73.63 +/- 0.21 | 0.78 +/- 0.22 | 1.89 +/- 0.16 |
| Sex EO | 5 | 74.73 +/- 0.10 | 0.78 +/- 0.15 | 2.60 +/- 0.10 |
| Race EO | 1 | 73.02 +/- 0.33 | 3.49 +/- 0.77 | 2.49 +/- 0.14 |
| Race EO | 5 | 75.44 +/- 0.15 | 4.33 +/- 1.02 | 1.89 +/- 0.13 |

At C=5, race EO's relative accuracy cost is 0.60 +/- 0.19 pp smaller, but sex EO's cost is 0.71 +/- 0.15 pp larger. Both have higher absolute accuracy than at C=1. A better starting classifier therefore does not guarantee that every parity intervention becomes cheaper. This comparison adds no private training model and does not reopen test data.

### What we can claim in the final report

| Original question | Supported answer | Scope still missing |
| --- | --- | --- |
| Does DP-SGD deteriorate fairness? | It reduces accuracy unevenly and worsens race separation on both tasks; other fairness effects depend on the attribute, task and criterion. | One state/year, fixed split, five seeds; no universal claim about all groups or definitions. |
| Can EO/LFR mitigate disparities? | Frozen tests show EO reducing targeted separation and sex LFR reducing sex independence, with unequal costs. Later development-only race LFR reduces race independence/separation on both tasks (Section17). | No combined LFR+EO or race-LFR held-out extension; broad intervention hyperparameter/epsilon/C grids remain unrun. |
| How does epsilon affect the trade-off? | At Employment C=1, epsilon1/4/8 have similar outcomes; clipping sweeps show much larger changes at fixed epsilon1. | Income/LFR epsilon4/8 unrun; C-sweep and C5 EO findings are development-only. |

This extends the proposal in two useful ways: ACSIncome responds to the instructor's request for another Folktables task, and sampling/clipping/noise controls help interpret the weak trend from varying epsilon alone. The contribution is a controlled comparison of privacy-associated accuracy losses and different fairness interventions, with replicated and task-dependent outcomes. It is not evidence that all fairness definitions can be optimized together or that DP noise is always negligible.

### Limits, privacy scope and complete supporting tables

Five seeds quantify training variation on one fixed person-level split; they do not give population confidence intervals or account for LFR-source uncertainty. Mean gap directions are descriptive, not significance tests. The data are one state/year, unweighted and not household-disjoint. The Employment target is specifically ESR=1, and Income requires positive reported work hours and personal income >$100 through its task filters; task differences are not a clean experiment that isolates target alone. Public-reference/development/calibration/test assumptions are part of the privacy interpretation. EO needs group membership at inference and uses expected randomized confusion counts. Neither closer parity nor smaller additional SGD-to-DP loss guarantees better absolute outcomes.

Per-model epsilon1 is approximately 0.99916 at delta=6.6085e-7 for Employment and 1.00002 at delta=1.0226e-6 for Income. These are not identical delta settings across tasks. The November 30 synthesis checkpoint retained 83 private models, with conservative basic composition epsilon=192.95995192476363/delta=6.389461585126394e-5. The December 2 race-LFR extension retains these costs and adds 20 models, giving 103 total and epsilon=212.95175791722/delta=8.0729226664e-5 in the [latest composition record](results/race_lfr_mlp/aggregate/privacy_composition.json). Reusing checkpoints, public LFR fitting, EO and test inference do not add private training releases under the fixed-public-auxiliary assumptions. Non-private controls and descriptive audits mean the repository is not an end-to-end DP release; guarantees are person-level, not household-level.

Complete tables retain all declared outcomes, four fairness notions, group support/base rates, selection/TPR/FPR/PPV/NPV and paired seed SDs:

| Evidence | Summary / full records |
| --- | --- |
| Employment frozen test | [Setting summary](results/final_test/aggregate/report_summary.csv), [group rates](results/final_test/aggregate/group_report_summary.csv), [paired comparisons](results/final_test/aggregate/paired_changes_mean_std.csv), [figures and details](#9-held-out-test-results-completed-november-30) |
| Income frozen test | [Setting summary](results/income_final_test/aggregate/report_summary.csv), [group rates and base rates](results/income_final_test/aggregate/group_report_summary.csv), [paired comparisons](results/income_final_test/aggregate/paired_changes_mean_std.csv), [figures and details](#12-income-fairness-interventions-and-held-out-evaluation) |
| Cross-task test interventions | [Twelve DP pipeline/task rows](results/income_final_test/report_assets/cross_task_test_comparison.csv) |
| Original Employment development controls | [All seed/aggregate records](results/controlled_v2/aggregate/), including sensitive-feature exclusion |
| EO development grids | [Employment C1](results/fairness_interventions/aggregate/), [Income C1](results/income_eo/aggregate/) |
| LFR public fitting and downstream | [Pilot](results/lfr_reference_pilot/aggregate/), [stability](results/lfr_reference_stability/aggregate/), [warm starts](results/lfr_reference_warm_start/aggregate/), [Employment downstream](results/lfr_mlp/aggregate/), [Income downstream](results/income_lfr/aggregate/) |
| Clipping sensitivity, development | [Seven cross-task DP rows](results/income_clipping/report_assets/cross_task_clipping_summary.csv), [Employment full tables](results/clipping_sensitivity/aggregate/), [Income full tables](results/income_clipping/aggregate/), [Income group/base rates](results/income_clipping/report_assets/absolute_group_rates.csv) |
| Employment C1/C5 EO, development | [Setting comparisons](results/employment_c5_eo/aggregate/clipping_comparison_mean_std.csv), [paired EO costs](results/employment_c5_eo/aggregate/EO_accuracy_cost_mean_std.csv), [group comparisons](results/employment_c5_eo/aggregate/group_clipping_comparison_mean_std.csv) |

Final-report drafting/submission, selected ten-seed runs, dedicated ROC diagnosis and broader optional grids remain unfinished in [plan.md](plan.md). The team's progress-report/Overleaf artifacts are unchanged.

<!-- END CROSS-TASK RESEARCH SYNTHESIS -->

**November 30 follow-up:** [Employment C=5 EO](#13-employment-eo-at-c5-development-follow-up) and [Income clipping sensitivity](#14-income-clipping-sensitivity-development-follow-up) are complete. Employment race EO becomes cheaper at C=5, while sex EO becomes more expensive relative to its improved baseline. Income DP accuracy rises 79.32 -> 81.59% and race separation falls 49.04 -> 39.75 pp when C changes from 1 to 5 at fixed target epsilon=1. **These are development-only follow-ups. Sections 9 and 12 remain the original frozen Employment and Income test comparisons.** Both test studies are preserved; Sections 1-8 retain earlier development/reference findings.

**Earlier baseline/EO evidence (Sections 1-4):** California ACS Employment 2018; primary setting includes sex/race predictors; five initialization-matched seeds; development evaluation only. All +/- values are sample SD across seeds. Sections 5-7 use reference-only evaluation: one initialization in the pilot, three in the stability/warm-start checks. Section 8 uses development data; Section 9 uses the final test. Rates are percent; differences/gaps are percentage points (pp). See [project_log.md](project_log.md) for definitions and [plan.md](plan.md) for remaining work.

## 1. Unequal accuracy losses and positive-prediction shifts

DP-SGD at epsilon1 reduces overall accuracy by **1.91 +/- 0.71 pp**, with different costs across groups. It predicts the positive class more often for both sexes and all five supported race groups in their seed means. TPR and FPR both increase; selection/FPR increases hold in all 25 supported-race group-seed pairs, while TPR increases in 24/25.

On this fixed cohort, `change in accuracy = positive fraction * change in TPR - negative fraction * change in FPR`. The accuracy cost from additional false positives outweighs the benefit from recovered positives overall and in each supported group's mean. This describes prediction outcomes, not a proven gradient mechanism.

| Group | n (Y+/Y−) | Paired accuracy loss (pp) | FPR increase (pp) |
| --- | --- | --- | --- |
| Male | 14,826 (9,124/5,702) | 2.26 +/- 0.85 | 13.35 +/- 4.72 |
| Female | 15,438 (8,128/7,310) | 1.57 +/- 0.73 | 11.56 +/- 5.74 |
| White alone | 18,889 (10,710/8,179) | 1.63 +/- 0.72 | 10.90 +/- 4.98 |
| Black alone | 1,500 (735/765) | 1.11 +/- 1.19 | 6.77 +/- 3.69 |
| Asian alone | 5,017 (2,950/2,067) | 1.87 +/- 0.86 | 13.94 +/- 5.72 |
| Some Other Race alone | 3,299 (1,974/1,325) | 4.01 +/- 0.74 | 21.52 +/- 6.73 |
| Two or More Races | 1,179 (688/491) | 1.68 +/- 1.17 | 12.83 +/- 5.98 |

Some Other Race-alone has the largest supported-group loss (**4.01 pp**) and FPR increase (**21.52 pp**), compared with **6.77 pp** higher FPR for Black-alone. These are original Census categories, not merged groups. Supported race means development n>=500: White 18,889; Black 1,500; Asian 5,017; Some Other Race 3,299; Two or More Races 1,179. Smaller races and all intersections remain in the CSVs.

![Racial impact at epsilon1](results/controlled_v2/report_assets/figures/figure1_racial_impact.png)

Points/whiskers: paired mean +/- sample SD, five seeds. Accuracy loss is SGD minus DP; FPR/selection increases are DP minus SGD. Each panel has its own labeled pp scale. These are training-variation bars, not confidence intervals.

## 2. Different effects on fairness

Sex separation falls **7.75 -> 5.03 pp**, whereas supported-race separation rises **16.72 -> 31.24 pp**, both in 5/5 seeds. Other criteria differ:

| Gap (pp) | Sex SGD | Sex DP1 | Race SGD | Race DP1 |
| --- | --- | --- | --- | --- |
| Accuracy parity | 6.86 +/- 0.31 | 6.17 +/- 0.48 | 2.85 +/- 0.54 | 4.91 +/- 0.48 |
| Independence | 7.82 +/- 2.34 | 6.45 +/- 1.26 | 17.83 +/- 0.99 | 25.26 +/- 1.07 |
| Separation | 7.75 +/- 3.00 | 5.03 +/- 0.71 | 16.72 +/- 2.77 | 31.24 +/- 1.44 |
| Binary sufficiency | 9.29 +/- 0.46 | 8.72 +/- 0.76 | 4.64 +/- 0.95 | 4.28 +/- 0.43 |

All gaps aim for zero. Accuracy parity compares correctness; independence compares positive-prediction rates; separation compares both TPR/FPR; binary sufficiency compares both PPV/NPV and does not establish score calibration. Calculate gaps within a seed before averaging; the range of averaged rates can differ.

Under DP1, Black-alone FPR is 26.61% versus 57.86% for Some Other Race-alone; their FPR range drives race separation in all five seeds. Sex parity improves alongside worse absolute outcomes: male FPR rises 28.31% -> 41.66%, female FPR 31.37% -> 42.93%, and both lose accuracy. Female TPR rises more, narrowing the mean TPR difference. Race sufficiency improves while the other three race gaps worsen; closer sufficiency also coexists with lower PPV.

Feature selection matters. Excluding sex/race reverses which sex loses more accuracy: female 1.45 vs male 1.04 pp, compared with primary male 2.26 vs female 1.57 pp. Primary sex gap means all shrink; under exclusion sex accuracy/independence gaps instead increase. Thus DP does not have one universal fairness effect.

## 3. Clipping and privacy-budget effects

| Method | Accuracy (%) +/- SD | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- |
| SGD | 77.42 +/- 0.55 | 7.75 | 16.72 |
| Poisson-SGD | 77.57 +/- 0.41 | 8.00 | 18.04 |
| Poisson-SGD + clip | 75.51 +/- 0.35 | 4.88 | 30.80 |
| DP-SGD epsilon1 | 75.52 +/- 0.34 | 5.03 | 31.24 |
| DP-SGD epsilon4 | 75.55 +/- 0.33 | 5.04 | 30.79 |
| DP-SGD epsilon8 | 75.45 +/- 0.35 | 5.01 | 30.96 |

Poisson sampling has little mean effect on accuracy here. Adding clipping to the matched non-private Poisson control changes accuracy by **-2.055 +/- 0.477 pp** and race separation 18.04 -> 30.80 pp. DP1 minus clipped/no-noise accuracy is **+0.005 +/- 0.051 pp**. The large reduction is already present without added noise. However, DP minibatches/noise are independently randomized: this is evidence under the tested settings, not proof that clipping is the sole cause or noise is irrelevant.

At fixed C=1, mean accuracy spans only **0.098 pp** across epsilon1/4/8; the largest mean span among the eight sex/race fairness gaps is 0.451 pp. Effects are small, not absent: epsilon8 minus epsilon1 accuracy is **-0.066 +/- 0.042 pp**, negative in 5/5 primary pairs. Larger epsilon gives weaker privacy at fixed delta; it does not guarantee more accuracy in a finite training run.

These baseline findings motivated clipping-norm sensitivity. At that checkpoint the team prioritized EO first and deferred Income. Later held-out, clipping and Income updates appear below; the earlier results remain unchanged.

## 4. Equalized-odds intervention: completed November 30

**Approved scope completed:** 30 existing primary C=1 models (SGD, two Poisson controls, DP epsilon1/4/8; five seeds), each with separate sex-targeted and supported-race-targeted EO: **60 EO fits**. Another 30 group-blind thresholds were fitted as controls. All rules use calibration only; results below are development-only. No neural network was retrained, and the final test set was not read. The later public LFR pilot is reported separately below.

EO is randomized. Results use its **expected confusion counts**, not a single lucky draw or a 0.5 cutoff on the decision probabilities. Accuracy/TPR/FPR are expected rates; PPV/NPV are ratios of expected counts, not the expected value of realized ratios. All +/- values are sample SD across five base-model seeds; paired changes are formed within the same model before averaging.

### Targeted separation improves, with an accuracy cost

| Base model | Decision rule | Accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| SGD | Original threshold 0.5 | 77.42 +/- 0.55 | 7.75 +/- 3.00 | 16.72 +/- 2.77 |
| SGD | Group-blind calibrated threshold | 77.79 +/- 0.07 | 5.85 +/- 0.87 | 19.79 +/- 0.64 |
| SGD | Sex-targeted EO | 75.00 +/- 0.16 | 0.99 +/- 0.21 | 18.64 +/- 1.39 |
| SGD | Supported-race-targeted EO | 75.92 +/- 0.12 | 5.89 +/- 0.88 | 3.96 +/- 0.98 |
| DP epsilon1 | Original threshold 0.5 | 75.52 +/- 0.34 | 5.03 +/- 0.71 | 31.24 +/- 1.44 |
| DP epsilon1 | Group-blind calibrated threshold | 75.73 +/- 0.27 | 5.87 +/- 0.87 | 30.45 +/- 0.54 |
| DP epsilon1 | Sex-targeted EO | 73.63 +/- 0.21 | 0.78 +/- 0.22 | 29.88 +/- 0.99 |
| DP epsilon1 | Supported-race-targeted EO | 73.02 +/- 0.33 | 5.26 +/- 1.12 | 3.49 +/- 0.77 |

For DP1, sex-targeted EO changes accuracy **75.52% -> 73.63%** and sex separation **5.03 -> 0.78 pp**. Supported-race EO changes accuracy **75.52% -> 73.02%** and race separation **31.24 -> 3.49 pp**. Both targeted gaps decrease and both accuracy costs occur in 5/5 seeds.

Relative to each original DP1 model, paired accuracy changes are **-1.89 +/- 0.16 pp** (sex EO) and **-2.49 +/- 0.14 pp** (race EO). Relative to the group-blind accuracy-optimized control, they are **-2.10 +/- 0.07 pp** and **-2.71 +/- 0.13 pp**. Thus the fairness effect is not reproduced just by optimizing one common threshold: that control reaches 75.73% accuracy but leaves race separation 30.45 pp and sex separation 5.87 pp.

Calibration TPR/FPR gaps are zero to numerical tolerance for every fitted target. Development gaps remain nonzero because the fitted equality need not generalize exactly. Race EO targets only the five prespecified groups; **380 development people in smaller race groups retain their original decisions** and remain in all overall/group audits.

### Which groups gain or lose accuracy under EO?

The table compares DP1 before versus the intervention targeting that attribute. Signed change is EO minus the same original model's accuracy; positive means improvement. The change SD is paired by seed.

| Group / targeted attribute | Original accuracy (%) | EO accuracy (%) | Paired accuracy change (pp) |
| --- | --- | --- | --- |
| Male | 78.67 | 74.89 | -3.78 +/- 0.32 |
| Female | 72.49 | 72.42 | -0.07 +/- 0.11 |
| White alone | 75.98 | 72.58 | -3.41 +/- 0.17 |
| Black alone | 78.04 | 71.73 | -6.31 +/- 0.68 |
| Asian alone | 74.93 | 74.14 | -0.79 +/- 0.52 |
| Some Other Race alone | 73.13 | 74.42 | 1.28 +/- 0.39 |
| Two or More Races | 74.93 | 73.27 | -1.66 +/- 0.57 |

Race EO narrows the mean Black-alone/Some Other Race-alone FPR difference by moving Black-alone **26.61% -> 41.00%** and Some Other Race-alone **57.86% -> 41.84%**. The latter group's accuracy improves, while the former's falls sharply. Sex EO also partly equalizes by lowering male TPR (**91.37% -> 86.64%**); female TPR increases **86.36% -> 87.39%**. Both sexes' FPRs rise. Smaller gaps therefore do not imply every group benefits.

### EO does not optimize every fairness definition

Means below compare original DP1 with the EO variant targeting the named attribute. All gaps are pp, computed per seed before averaging; the full mean/SD tables remain in the CSVs.

| Criterion | Sex: original -> sex EO | Race: original -> race EO |
| --- | --- | --- |
| Accuracy parity | 6.17 -> 2.47 | 4.91 -> 2.80 |
| Independence | 6.45 -> 3.25 | 25.26 -> 6.37 |
| Separation | 5.03 -> 0.78 | 31.24 -> 3.49 |
| Binary sufficiency | 8.72 -> 7.60 | 4.28 -> 8.72 |

Race binary sufficiency worsens **4.28 -> 8.72 pp** even as race separation improves. Race-targeted EO does not simultaneously enforce sex EO: sex separation is 5.26 pp versus 5.03 originally. Sex-targeted EO leaves race separation 29.88 pp. These are separate interventions, not a joint sex/race fairness guarantee.

### Does EO reduce the additional accuracy cost of privacy?

Compare DP1 with **same-seed SGD using the same intervention**, rather than switching the reference model:

| Matched decision rule | SGD-minus-DP1 accuracy loss (pp) |
| --- | --- |
| Original threshold 0.5 | 1.91 +/- 0.71 |
| Group-blind calibrated threshold | 2.06 +/- 0.31 |
| Sex-targeted EO | 1.37 +/- 0.25 |
| Supported-race-targeted EO | 2.90 +/- 0.34 |

The DP-versus-SGD accuracy gap decreases under sex EO (1.91 -> 1.37 pp) but increases under race EO (1.91 -> 2.90 pp). This does not mean sex EO improves absolute DP accuracy: both original models become less accurate after that intervention. EO mitigates targeted error-rate disparities but does not uniformly remove privacy-related accuracy costs.

### Privacy budgets and the clipping control

| Epsilon | Sex EO accuracy (%) | Sex EO separation (pp) | Race EO accuracy (%) | Race EO separation (pp) |
| --- | --- | --- | --- | --- |
| 1 | 73.63 +/- 0.21 | 0.78 +/- 0.22 | 73.02 +/- 0.33 | 3.49 +/- 0.77 |
| 4 | 73.66 +/- 0.22 | 0.82 +/- 0.19 | 73.05 +/- 0.30 | 3.43 +/- 0.99 |
| 8 | 73.67 +/- 0.22 | 0.80 +/- 0.18 | 73.04 +/- 0.30 | 3.68 +/- 0.54 |

The three DP budgets remain close in these intervention results at C=1; this is not proof of equivalence or general epsilon insensitivity. Clipped/no-noise controls are also close: sex EO accuracy 73.66% and separation 0.78 pp; race EO accuracy 73.06% and separation 3.35 pp. EO did not eliminate the earlier clipping-associated utility difference from non-private SGD.

**Validation:** 20 tests passed; all 30 original models' development predictions were reproduced; 60 calibration EO equalities, 6,960 independent group confusion checks, 1,920 aggregate statistics and same-seed comparisons passed. All 547 pre-existing result artifact hashes remained unchanged. Existing DP-model privacy bounds are inherited under the public-calibration assumption; no new private training releases were added.

Evidence: [EO completion](results/fairness_interventions/aggregate/completion.json), [verification](results/fairness_interventions/validation.json), and [numeric tables](results/fairness_interventions/aggregate/). Income, new clipping norms and final-test evaluation were pending at this EO checkpoint; later sections record their subsequent status.

## 5. Public-reference LFR pilot: completed November 30

**Six fits, one initialization, no private training.** The user approved K={5,10} prototypes and fairness weights Az={0,10,50}, with Ax=0.01 and Ay=1. We fit on 24,211 reference people and evaluated on the remaining 6,053 (SEX x Y stratification, split seed 285, initialization 42). These are LFR's **internal prototype-head predictions**, not downstream MLP predictions. The pilot holdout is different from the original development set; its accuracy must not be directly compared with the SGD/DP/EO tables above as an intervention effect. The original reference-fitted encoder is fixed, including its use of this public holdout when it was originally fitted.

### Prediction and sex fairness on the reference holdout

All gaps are pp; smaller means closer parity. Az=0 is the required representation-only control. A dash means an undefined conditional rate, not zero unfairness.

| Prototypes K | Fairness weight Az | Accuracy (%) | Sex independence | Sex separation | Sex binary sufficiency |
| --- | --- | --- | --- | --- | --- |
| 5 | 0 | 73.15 | 12.67 | 9.82 | 6.46 |
| 5 | 10 | 74.92 | 0.08 | 7.70 | 10.07 |
| 5 | 50 | 57.15 | 0.03 | 0.07 | — |
| 10 | 0 | 75.28 | 11.87 | 9.17 | 6.48 |
| 10 | 10 | 73.48 | 0.76 | 6.42 | 9.84 |
| 10 | 50 | 57.13 | 0.00 | 0.00 | — |

**Weight 50 collapses decisions.** With K=5 it predicts positive for 6,052/6,053 people; with K=10, for everyone. The always-positive baseline is 57.13% accurate. Tiny independence/separation gaps here reflect nearly identical all-positive decisions, not a useful fairness improvement. Negative-prediction rates are absent for at least one sex, making sufficiency undefined. The reconstructed representations retain only 0.40%/0.19% of original total feature variance for K=5/10 respectively. Scores are not literally constant: K=10/Az=50 has AUC 0.612 despite its all-positive decisions at threshold 0.5.

**Weight 10 improves independence but not every criterion.** For K=5, independence 12.67 -> 0.08 pp accompanies accuracy 73.15 -> 74.92%, but sufficiency 6.46 -> 10.07 pp and accuracy parity 5.16 -> 5.44 pp worsen. For K=10, independence 11.87 -> 0.76 pp accompanies an accuracy drop 75.28 -> 73.48%, and sufficiency also worsens. LFR penalizes sex differences in average prototype membership, not equalized odds; separation is not expected to be zero. One nonconvex fit per cell cannot establish that the K=5 accuracy gain will repeat.

The K=5/Az=0 -> K=5/Az=10 comparison shows the group mechanisms (rates in %):

| Sex (holdout n) | Accuracy | Predicted positive | TPR | FPR |
| --- | --- | --- | --- | --- |
| Male (2,984) | 75.77 -> 77.68 | 77.41 -> 69.94 | 93.24 -> 88.72 | 52.13 -> 39.95 |
| Female (3,069) | 70.61 -> 72.24 | 64.74 -> 70.02 | 83.43 -> 89.96 | 43.78 -> 47.65 |

Both groups gain accuracy in this particular fit, while female FPR rises and male TPR falls. Nearly equal selection rates therefore do not imply equal error rates. The sexes' true employment-label fractions differ (male 61.49%, female 52.88%), which helps explain these contrasting parity criteria.

Race effects remain mixed: fixed-five race separation changes 24.23 -> 20.98 pp for K=5 but 19.39 -> 24.84 pp for K=10 when Az goes 0 -> 10. The five groups are kept fixed from the original study; their **pilot holdout** counts are White 3,794, Black 324, Asian 942, Some Other Race 662, Two or More Races 228. They do not all have pilot n>=500. All nine races/intersections remain in the group CSVs; RAC1P=4 has no holdout observations, so unrestricted all-race gaps are undefined. Small conditional counts are retained for inspection rather than imputed.

### Optimization and the review decision

Only **K=5/Az=0** meets the prespecified projected-gradient tolerance 1e-5. K=10/Az=0 reaches its 500-iteration limit (gradient 4.39e-5). The four Az=10/50 fits stop on relative loss reduction with projected gradients 0.047–0.549. SciPy reports five successes, but this is not evidence of five well-resolved optima. LFR's absolute-value fairness penalty is nonsmooth, and these stopping diagnostics do not establish global optimality. All six records, including the cap/collapse cases, are preserved; budgets were not silently enlarged.

**Pilot recommendation, subsequently approved and completed below:** run a prespecified reference-only stability check over more LFR initializations and a revised optimization budget, retaining Az=0 and Az=10. K=5/Az=10 was a candidate to investigate, not a selected final model. Retain Az=50 as documented pilot failures. Compare K using prediction/reconstruction/assignment diagnostics rather than weighted loss alone, because the fairness loss averages over K.

At this pilot checkpoint, the planned five-seed downstream comparison was still pending. It is now completed in Section8. Reconstruction changes feature norms/variance, so the representation-only and clipping-only controls remain necessary.

**Verification:** 25 tests passed, independent NumPy equations verified each fitted objective, 12 split metric sets and 4,872 group statistics were reconstructed from saved prototype parameters, and all 744 pre-existing source artifacts were unchanged. The same initialization is reused across weights within K; true ESR==1 labels are preserved. No private training release, development evaluation or final-test access was added.

Evidence: [pilot metrics](results/lfr_reference_pilot/aggregate/metrics.csv), [group rates](results/lfr_reference_pilot/aggregate/group_metrics.csv), [optimizer diagnostics](results/lfr_reference_pilot/aggregate/optimization.csv), [completion](results/lfr_reference_pilot/aggregate/completion.json), and [verification](results/lfr_reference_pilot/validation.json). Protocol and implementation distinctions from AIF360 are recorded in the project log.

## 6. LFR initialization stability: completed November 30

**Approved scope completed:** 12 fresh fits, K={5,10}, Az={0,10}, LFR seeds={42,123,285}, uniform maxiter=2000/maxfun=10000. The fitting implementation, objective, bounds, tolerances, encoder and reference-only 24,211/6,053 split are unchanged. Protocol/code were committed before fitting (`e22f6b6`). Weight 50 was not rerun, and the first six-cell pilot was preserved.

These are **internal LFR-head results on the fixed public reference holdout**, not private MLP results. Mean +/- sample SD describes variation across three LFR initializations, not five MLP seeds or a confidence interval. All fits, including collapsed ones, remain in the summaries.

| K | Fairness weight | Accuracy (%) | Sex independence (pp) | Collapsed decisions |
| --- | --- | --- | --- | --- |
| 5 | 0 | 74.48 +/- 1.15 | 12.12 +/- 0.47 | 0/3 |
| 5 | 10 | 63.10 +/- 10.24 | 0.04 +/- 0.04 | 2/3 |
| 10 | 0 | 75.18 +/- 0.05 | 11.83 +/- 0.03 | 0/3 |
| 10 | 10 | 67.72 +/- 9.18 | 0.78 +/- 0.79 | 1/3 |

### The first pilot's favorable weight-10 result is not stable

| LFR initialization | K=5 accuracy / positive predictions (%) | K=10 accuracy / positive predictions (%) |
| --- | --- | --- |
| 42 | 74.92 / 69.98 | 73.48 / 70.69 |
| 123 | 57.13 / 100.00 | 57.13 / 100.00 |
| 285 | 57.24 / 99.88 | 72.54 / 72.99 |

The collapsed fits predict employment for all or nearly all 6,053 people; the always-positive baseline is 57.13% accurate. Their reconstructed features retain only 0.18-0.27% of original total variance. For K=10/seed123, male/female accuracy is 61.49%/52.88%, with TPR=FPR=100% for both sexes and NPV undefined. A zero independence/separation gap here does not represent useful prediction.

Even among non-collapsed fits, weight 10 is not uniformly beneficial. K=5/seed42 gains 1.77 accuracy points over its matched weight-0 control, but both non-collapsed K=10 fits lose accuracy: seed42 loses 1.75 pp, seed285 loses 2.61 pp. Across **all matched seeds**, weight10-minus-weight0 accuracy changes average **-11.38 +/- 11.39 pp** for K=5 and **-7.46 +/- 9.16 pp** for K=10. Selecting only seed42's favorable K=5 result would hide most observed failures.

### Fairness improvements must be read alongside failure rates

Paired gap changes below are weight10 minus matched weight0, in pp; negative means a smaller gap. Pair before averaging, preserving K, initialization and people.

| Sex criterion | K=5 paired change | K=10 paired change | Defined matched initializations |
| --- | --- | --- | --- |
| Accuracy parity | +2.27 +/- 1.72 | +0.99 +/- 2.06 | 3/3 |
| Independence | -12.08 +/- 0.43 | -11.05 +/- 0.83 | 3/3 |
| Separation | -6.80 +/- 4.06 | -5.83 +/- 3.24 | 3/3 |
| Binary sufficiency | +2.91 +/- 0.98 | +2.91 +/- 0.86 | 2/3 at each K |

Accuracy gaps widen on average; separation/independence narrow partly through trivial predictions. Sufficiency is undefined in one initialization at each K because nobody receives a negative prediction. The CSVs retain missing values and valid-initialization counts; the sufficiency row is **not** a complete three-seed estimate. K=5/seed285 has only seven negative predictions, so defined conditional rates can still be unstable. Fixed-five race sufficiency is defined in only 1/3 K=5 and 2/3 K=10 weight-10 fits.

Race separation illustrates why averaging gaps alone can mislead: for K=10 it averages **19.96 -> 15.23 pp** across all seeds, but **worsens in both non-collapsed fits** (seed42: 19.39 -> 24.84 pp; seed285: 20.31 -> 20.85 pp). The third fit's all-positive decisions give a zero gap and pull the mean downward. All nine race groups and 18 intersections remain in the group CSVs; the same fixed five headline races and original pilot holdout supports are used.

### More iterations resolve the cap, not the early-stopping problem

All six weight-0 controls meet the gradient tolerance. Seed 42/K=10 converges at iteration 546 instead of hitting its old 500 cap, with accuracy 75.28 -> 75.24%. The seed 42 histories match the original pilot through their shared prefixes. All six weight-10 fits stop at 27-290 iterations on relative loss reduction, without meeting the gradient tolerance; **none** reaches the new iteration/evaluation cap. SciPy still reports success for all 12 fits. Its success flag alone is therefore an inadequate quality check.

The absolute-value fairness penalty is nonsmooth, so the reported ordinary-gradient diagnostic alone cannot establish optimality. There is also direct evidence of different solution quality: at K=5/Az=10, final training objectives are 0.5472, 0.6861 and 0.6798 for seeds 42/123/285 on identical fitting data. The two collapsed solutions have higher loss than the non-collapsed solution under the same objective. This comparison is within K/Az; it does not compare differently normalized objectives across K.

**Stability-study recommendation, subsequently approved and completed below:** initialize each weight-10 fit from its converged same-K/same-seed weight-0 parameters. Reuse the six existing controls and run six new reference-only fits, keeping K, seeds, split, objective, bounds, tolerances and 2000/10000 limits fixed. This is an optimization variant rather than AIF360's default random initialization; the original failures remain recorded above.

At this stability checkpoint no full-reference refit or downstream MLP training had started. The later warm-start and five-seed MLP results are reported separately below; the cold-start failures alone did not establish an effect on DP-related harm.

**Validation:** 28 tests passed; 24 split metric sets, 9,744 group statistics, 696 independent group confusion matrices, 3,760 mean/SD statistics, 3,264 paired changes and four seed 42 trajectory prefixes were verified. All 805 pre-existing result/reference artifacts, including all 61 first-pilot files, remain unchanged. All true labels and disjoint reference split IDs were checked. Zero new private training releases or development/calibration/test evaluations were added.

Evidence: [seed-level metrics](results/lfr_reference_stability/aggregate/seed_metrics.csv), [mean/SD with valid counts](results/lfr_reference_stability/aggregate/metrics_mean_std.csv), [group rates](results/lfr_reference_stability/aggregate/group_seed_metrics.csv), [paired changes](results/lfr_reference_stability/aggregate/paired_weight_changes_mean_std.csv), [optimizer diagnostics](results/lfr_reference_stability/aggregate/optimization.csv), [completion](results/lfr_reference_stability/aggregate/completion.json), and [verification](results/lfr_reference_stability/validation.json).

## 7. LFR warm-start check: completed November 30

**Six approved new fits, zero collapses.** Each Az=10 fit starts from all prototype/head parameters of its converged same-K/same-seed Az=0 control. K={5,10}, source seeds={42,123,285}; all other settings remain unchanged, including the 24,211/6,053 reference split, true labels, encoder, objective, bounds and 2000/10000 limits. L-BFGS curvature history resets. The protocol was committed/pushed before fitting (`13f5606`); both earlier studies remain unchanged.

These are **LFR internal-head predictions on the fixed reference holdout**, not downstream neural-network or DP results. Three source initializations give mean +/- sample SD. All six new outcomes are included.

| K | Initialization / fairness weight | Accuracy (%) | Sex independence (pp) | Collapsed decisions |
| --- | --- | --- | --- | --- |
| 5 | Reused weight-0 control | 74.48 +/- 1.15 | 12.12 +/- 0.47 | 0/3 |
| 5 | Random start, weight 10 | 63.10 +/- 10.24 | 0.04 +/- 0.04 | 2/3 |
| 5 | Warm start, weight 10 | 74.93 +/- 1.28 | 0.38 +/- 0.42 | 0/3 |
| 10 | Reused weight-0 control | 75.18 +/- 0.05 | 11.83 +/- 0.03 | 0/3 |
| 10 | Random start, weight 10 | 67.72 +/- 9.18 | 0.78 +/- 0.79 | 1/3 |
| 10 | Warm start, weight 10 | **75.61 +/- 0.02** | **0.12 +/- 0.11** | **0/3** |

Warm K=10 accuracies are 75.60%, 75.60%, 75.63% for source seeds 42/123/285; predicted-positive fractions are 70.92%, 69.70%, 69.67%. All six warm starts remain well below the collapse cutoff of 99% positives. Reconstructed total variance ratios are 1.15-1.22 relative to original features, compared with below 0.003 for the collapsed weight-10 random-start fits. The ratio can exceed 1; this is not a bounded information-retention score.

Versus the same-seed weight-0 controls, accuracy gains average **+0.45 +/- 0.16 pp** for K=5 and **+0.43 +/- 0.06 pp** for K=10; all six changes are positive. Gains over the random-start weight-10 fits average +11.83 +/- 11.52 pp and +7.89 +/- 9.17 pp, largely reflecting avoided collapses. Warm starting is not uniformly better than every random-start solution: K=5/seed42 random-start accuracy 74.92% exceeds warm-start 73.45%.

### Useful predictions still have fairness trade-offs

For K=10, compare mean per-initialization gaps against the matched representation-only control. All displayed gaps are pp; smaller means closer parity. All warm/control headline metrics below are defined for 3/3 source initializations.

| Criterion | Sex: weight0 -> warm weight10 | Fixed-five race: weight0 -> warm weight10 |
| --- | --- | --- |
| Accuracy parity | 5.31 -> 6.75 | 5.80 -> 5.29 |
| Independence | 11.83 -> 0.12 | 14.74 -> 16.86 |
| Separation | 9.14 -> 9.42 | 19.96 -> 18.82 |
| Binary sufficiency | 6.36 -> 11.00 | 11.86 -> 10.41 |

The sex independence improvement now occurs with useful predictions, but sex accuracy parity and binary sufficiency worsen. Sex separation also rises slightly: paired change **+0.28 +/- 0.10 pp**. LFR targets sex prototype-membership differences; it does not directly enforce EO. For K=5, separation instead changes 9.41 -> 8.43 pp, but sex accuracy parity/sufficiency also worsen. K=10 is a stable utility candidate, not the best setting for every fairness criterion.

K=10 mean sex rates explain the changes (rates in %):

| Sex (holdout n) | Predicted positive | TPR | FPR |
| --- | --- | --- | --- |
| Male (2,984) | 75.54 -> 70.04 | 93.42 -> 89.90 | 46.97 -> 38.32 |
| Female (3,069) | 63.70 -> 70.15 | 84.29 -> 90.12 | 40.59 -> 47.74 |

Male FPR falls while female FPR rises; TPRs become closer. Thus similar positive-prediction rates coexist with an FPR gap near 9.42 pp. The resulting accuracy changes differ across sexes even though overall accuracy rises. Group accuracies and matched changes are:

| Group | n (Y+/Y−) | Weight0 accuracy (%) | Warm weight10 accuracy (%) | Paired change (pp) |
| --- | --- | --- | --- | --- |
| Male | 2,984 (1,835/1,149) | 77.87 | 79.03 | +1.16 +/- 0.02 |
| Female | 3,069 (1,623/1,446) | 72.56 | 72.28 | -0.28 +/- 0.12 |
| White alone | 3,794 (2,161/1,633) | 76.41 | 76.64 | +0.23 +/- 0.02 |
| Black alone | 324 (147/177) | 71.19 | 72.53 | +1.34 +/- 0.64 |
| Asian alone | 942 (564/378) | 74.98 | 75.16 | +0.18 +/- 0.12 |
| Some Other Race alone | 662 (398/264) | 72.16 | 73.82 | +1.66 +/- 0.52 |
| Two or More Races | 228 (132/96) | 70.61 | 71.35 | +0.73 +/- 0.25 |

The five headline races gain in mean accuracy, with unequal gains; this does not establish a benefit for every race-sex intersection. All nine races and 18 intersections remain in the CSVs, with missing/low-support rates preserved. The reference holdout counts remain those listed in the pilot section. Higher threshold accuracy also does not improve every predictive metric: K=10 mean AUC falls 0.811 -> 0.805 and BCE rises 0.532 -> 0.537.

### Optimization limits and the next decision

All six fits stop on relative loss reduction after 35-145 additional iterations; none reaches the new caps and none meets gtol. Projected-gradient norms range 0.0029-0.1423. Because the fairness penalty is nonsmooth, successful loss-reduction stopping and useful predictions do not establish global optimality. The experiment demonstrates avoidance of the observed collapse in these six fits, not universal convergence or stability on another split.

Additional warm fitting/diagnostics total 50.03 seconds. Each fit also benefits from its prior Az0 optimization; the comparison does not hold total optimization work equal to the earlier random-start fits. The only procedural change in the fairness stage is the starting parameter vector; no scaling/objective/budget change or private data is introduced.

**Warm-start follow-up, subsequently approved and completed below:** K=10, Az={0,10}, common public source seed42; full-reference Az0 then warm Az10, followed by SGD, clipped/no-noise and DP epsilon1 at C=1 across five MLP seeds. Final-test evaluation remains later.

**Verification:** 32 tests passed. Six exact source checkpoints, 12 reconstructed metric sets, 4,872 group statistics, 348 independent group confusion matrices, 5,640 mean/SD statistics and 6,528 paired changes were checked. All 931 pre-existing result/reference files, including 187 earlier LFR-study artifacts, remain unchanged. Original labels and disjoint reference IDs were checked; zero downstream MLP runs, new private releases or development/calibration/test evaluations occurred.

Evidence: [all three variants' seed metrics](results/lfr_reference_warm_start/aggregate/seed_metrics.csv), [mean/SD tables](results/lfr_reference_warm_start/aggregate/metrics_mean_std.csv), [group rates](results/lfr_reference_warm_start/aggregate/group_mean_std.csv), [paired comparisons](results/lfr_reference_warm_start/aggregate/paired_changes_mean_std.csv), [optimizer diagnostics](results/lfr_reference_warm_start/aggregate/optimization.csv), [completion](results/lfr_reference_warm_start/aggregate/completion.json), and [verification](results/lfr_reference_warm_start/validation.json).

## 8. Five-seed downstream LFR MLPs: completed November 30

**All 30 approved MLPs completed; zero collapses.** Two full-reference transforms (K10, source seed 42, Ax0.01/Ay1, Az0 or warm Az10) passed their prespecified quality gates before downstream data was loaded. Each reconstructed 87-column representation was used for SGD, Poisson clipped/no-noise and DP epsilon 1 at C=1, with model seeds 42/123/285/2026/2027. Architecture87 -> 64 -> 32 -> 1,20 epochs, lr0.05/momentum0, batch512, threshold0.5/final epoch and original assignments/true ESR==1 labels are unchanged. Results use the same30,264 development people as the raw-feature/EO comparisons, not the pilot reference holdout. The15 matching raw-feature models are reused, not retrained.

The public transforms are fixed across the five MLP seeds. Mean +/- sample SD therefore measures MLP initialization/sampling/noise variation conditional on one selected public transform, not total LFR-fitting uncertainty or a confidence interval. Raw means original include_sensitive features; Rep0 means LFR representation-only control (Az0); LFR10 means warm, sex-targeted LFR (Az10).

### Smaller privacy loss does not imply higher private accuracy

Accuracies are%; the final column is paired SGD-minus-DP accuracy in pp, positive meaning additional DP harm.

| Input pipeline | SGD accuracy | Clipped/no-noise accuracy | DP epsilon 1 accuracy | Additional DP accuracy loss |
| --- | --- | --- | --- | --- |
| Raw | 77.42 +/- 0.55 | 75.51 +/- 0.35 | 75.52 +/- 0.34 | 1.91 +/- 0.71 |
| Rep0 | 75.27 +/- 0.07 | 75.33 +/- 0.03 | 75.33 +/- 0.03 | -0.06 +/- 0.08 |
| LFR10 | 75.42 +/- 0.06 | 75.27 +/- 0.02 | 75.27 +/- 0.03 | 0.15 +/- 0.06 |

LFR10 reduces the additional SGD-to-DP accuracy loss from 1.91 to 0.15 pp, a paired change of **-1.76 +/- 0.77 pp**. However, its SGD accuracy is about 2 pp below the raw SGD baseline, and its **absolute DP accuracy is lower in mean**:75.52 -> 75.27%, paired change **-0.25 +/- 0.35 pp**. Do not interpret the reduced privacy gap as improved private utility. Rep0 already removes the mean accuracy penalty, so the fairness penalty is not necessary for that result. Rep0's small negative loss is a finite five-seed observation, not evidence that privacy generally improves accuracy.

Clipped/no-noise and DP remain nearly identical within each representation (DP-minus-clipped accuracy about 0.00 pp). The raw-feature race separation rise under privacy, **16.72 -> 31.24 pp**, becomes **19.95 -> 19.99 pp** for Rep0 and **22.39 -> 22.68 pp** for LFR10. Thus the representation changes the observed clipping/DP trade-off, but also changes the non-private reference point. This is not a proof of a per-example gradient mechanism.

![Accuracy and extra DP cost](results/lfr_mlp/report_assets/accuracy_and_privacy_cost.png)

### All four fairness gaps under DP epsilon 1

Smaller gaps mean closer parity; all values below are mean per-seed gaps in pp, defined for 5/5 seeds. Sex-targeted LFR is not a joint race/sex constraint.

| Sex criterion | Raw | Rep0 | LFR10 |
| --- | --- | --- | --- |
| Accuracy parity | 6.17 | 6.00 | 6.14 |
| Independence | 6.45 | 12.65 | **0.15** |
| Separation | **5.03** | 10.66 | 9.14 |
| Binary sufficiency | 8.72 | **6.60** | 11.19 |

| Fixed-five race criterion | Raw | Rep0 | LFR10 |
| --- | --- | --- | --- |
| Accuracy parity | 4.91 | 2.40 | **2.32** |
| Independence | 25.26 | **18.05** | 20.66 |
| Separation | 31.24 | **19.99** | 22.68 |
| Binary sufficiency | **4.28** | 4.50 | 4.37 |

Against the same-representation Rep0 control, LFR10 changes sex independence by **-12.49 +/- 0.33 pp** with a small accuracy cost **-0.06 +/- 0.05 pp**. But sex sufficiency worsens **+4.58 +/- 0.05 pp** and race separation worsens **+2.69 +/- 0.53 pp**. Against raw DP, LFR10 improves sex independence and race separation but worsens sex separation/sufficiency. Much of the race improvement is already present with representation-only preprocessing.

![DP fairness gaps across the three input pipelines](results/lfr_mlp/report_assets/dp_fairness_gaps.png)

### Which groups benefit or lose?

All rows use the same development people. Accuracy columns are%; changes are paired LFR10-minus-raw DP accuracy in pp.

| Group (n) | Raw DP | Rep0 DP | LFR10 DP | LFR10-minus-raw change |
| --- | --- | --- | --- | --- |
| Male (14,826) | 78.67 | 78.39 | 78.40 | -0.26 +/- 0.62 |
| Female (15,438) | 72.49 | 72.40 | 72.26 | -0.23 +/- 0.11 |
| White alone (18,889) | 75.98 | 75.71 | 75.47 | -0.52 +/- 0.30 |
| Black alone (1,500) | 78.04 | 75.88 | 76.43 | -1.61 +/- 0.48 |
| Asian alone (5,017) | 74.93 | 75.43 | 75.32 | +0.39 +/- 0.42 |
| Some Other Race alone (3,299) | 73.13 | 73.48 | 74.11 | +0.98 +/- 0.58 |
| Two or More Races (1,179) | 74.93 | 73.89 | 74.49 | -0.44 +/- 0.63 |

The Black-alone/Some Other Race-alone FPR difference narrows from **26.61% versus 57.86%** under raw DP to **28.05% versus 50.73%** under LFR10 DP. This raises Black-alone FPR while reducing Some Other Race-alone FPR; the two groups' accuracy changes have opposite signs. Relative to Rep0, the fairness penalty raises Black-alone accuracy by 0.55 pp, yet it remains1.61 pp below raw DP. The reference pipeline matters.

The sex mechanism is also mixed. Rep0 male/female selection rates are 72.96%/60.31%; LFR10 gives 66.98%/66.84%. Male TPR/FPR change91.72%/42.94% -> 86.87%/35.15%; female TPR/FPR change81.06%/37.24% -> 87.14%/44.28%. Similar positive-prediction rates coexist with different false-positive rates. All nine races and 18 intersections remain in the CSVs; tiny/undefined conditional rates are preserved rather than pooled or replaced with zero.

For context, the completed sex-EO comparison has accuracy 73.63%, sex independence 3.25 pp and sex separation 0.78 pp, versus 75.27%,0.15 pp and 9.14 pp for LFR10. LFR10 retains more mean accuracy and closer independence; EO gives closer separation. EO metrics use exact expected counts for randomized decisions; LFR uses the fixed0.5 threshold. Neither intervention is uniformly best across these criteria.

### Accounting, checks and limits

All 10 new private runs have epsilon **0.9991596011**, delta **6.608511763e-7**, sigma 1.4111328125, q 1/296,5,920 accounted steps and expected-batch normalizer 511 at C=1. Exactly10 attempts were reserved/completed, with no failed/repeated private attempts or exported private RNG state. New-model conservative basic composition is **epsilon 9.9915960109, delta 6.608511763e-6**; including the existing controlled/historical releases gives **epsilon 152.9720329545, delta 2.841660058e-5**. These are model-training bounds under fixed public-auxiliary assumptions; the entire repository is not a DP release.

Verification passed:40 tests; four reconstructed transform/split matrices; all 30 checkpoint predictions;870 independent group confusion matrices;5,220 rate checks;10 accountant checks;8,343 aggregate rows and 21,870 paired statistics. All 1001 pre-existing result/cache artifacts remain unchanged. The30 new run durations sum to 1,585.16 seconds; the two policy workers overlapped. No final-test or new calibration evaluation occurred. Figures were visually inspected.

These results cover only epsilon 1/C1 and one selected public transform per weight. Public-head tuning uncertainty is separate from the five MLP seeds. No new privacy-budget sweep, clipping-norm sweep, additional dataset or final-test result is claimed. Review these trade-offs before approving another training stage.

Evidence: [seed metrics](results/lfr_mlp/aggregate/seed_metrics.csv), [mean/SD tables](results/lfr_mlp/aggregate/metrics_mean_std.csv), [group rates/counts](results/lfr_mlp/aggregate/group_mean_std.csv), [paired pipeline effects](results/lfr_mlp/aggregate/policy_changes_mean_std.csv), [changes in privacy accuracy loss](results/lfr_mlp/aggregate/privacy_loss_difference_mean_std.csv), [privacy composition](results/lfr_mlp/aggregate/privacy_composition.json), and [verification](results/lfr_mlp/validation.json).

## Limits and supporting records

At this development checkpoint, one task/state/year and five MLP seeds limited generalization. The LFR downstream comparison fixes epsilon 1/C1 and public source seed 42; its earlier reference-only fitting checks are a different uncertainty source. Public tuning repeatedly used the reference holdout; it is not an independent final evaluation. Subsequent final-test and clipping results appear in Sections 9-10; additional datasets await preparation/training. Public auxiliary-data assumptions and household overlap restrict the privacy interpretation; the repository as a whole is not a private release.

Baseline detail remains in [controlled CSVs](results/controlled_v2/aggregate/); intervention detail is in [EO CSVs](results/fairness_interventions/aggregate/), [public LFR pilot records](results/lfr_reference_pilot/aggregate/), [stability checks](results/lfr_reference_stability/aggregate/), [warm-start checks](results/lfr_reference_warm_start/aggregate/) and [downstream MLP CSVs](results/lfr_mlp/aggregate/). The [progress report](reports/progress_report/ECE285_progress_report.pdf) and user-edited [Overleaf ZIP](reports/progress_report/ECE285_progress_report_overleaf.zip) remain separate submission artifacts. This is the one maintained findings note; scripts do not recreate extra narrative logs.

## 9. Held-out test results: completed November 30

**The selected downstream-and-test comparison is complete.** Protocol commit `344492c` was committed/pushed before opening test outcomes. The [frozen protocol](results/final_test/frozen_protocol.json) identifies 60 saved final-epoch networks: 30 primary raw-feature models and 30 LFR MLPs. Saved original/global/sex-EO/race-EO rules give 120 raw-feature outcomes, plus 30 LFR outcomes: **30 settings with five seeds each**. All use the same 60,528 original test people. No model was retrained, no EO rule was refitted, and no threshold was tuned on test outcomes. LFR remains K=10, public source seed 42, Az=0 or warm Az=10. The secondary exclude_sensitive test comparison remains deferred.

Values below are **mean +/- sample SD across five matched MLP seeds**. Accuracy/rates are percent; gaps/differences are percentage points (pp). Smaller gaps mean closer parity. The SD is training variation on one fixed split, not a confidence interval. Race gaps retain the five development-selected groups; all nine races and 18 intersections remain in the detailed tables. EO uses exact expected confusion counts, with PPV/NPV calculated as ratios of expected counts.

### What held up on the test set?

| Pipeline at epsilon=1, C=1 | Accuracy (%) | Sex independence (pp) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| Raw DP | 75.50 +/- 0.36 | 7.61 +/- 1.19 | 6.05 +/- 0.79 | 26.21 +/- 1.57 |
| Raw DP + global threshold | 75.71 +/- 0.31 | 7.72 +/- 1.07 | 7.09 +/- 0.84 | 25.43 +/- 1.25 |
| Raw DP + sex EO | 73.60 +/- 0.26 | 4.23 +/- 0.11 | 0.25 +/- 0.14 | 26.04 +/- 1.00 |
| Raw DP + race EO | 72.97 +/- 0.25 | 7.28 +/- 0.55 | 6.01 +/- 1.17 | 2.76 +/- 0.32 |
| Representation-only DP (Az=0) | 75.22 +/- 0.02 | 13.36 +/- 0.21 | 11.43 +/- 0.30 | 17.12 +/- 0.16 |
| Sex-targeted LFR DP (Az=10) | 75.22 +/- 0.01 | 1.22 +/- 0.11 | 8.91 +/- 0.08 | 20.70 +/- 0.14 |

**EO still substantially improves its targeted separation criterion.** Sex separation falls from 6.05 to 0.25 pp, with paired accuracy change -1.90 +/- 0.15 pp. Race separation falls from 26.21 to 2.76 pp, with accuracy change -2.53 +/- 0.17 pp. A group-blind calibrated threshold slightly improves accuracy (+0.21 +/- 0.11 pp) but leaves large race separation; ordinary threshold calibration does not explain EO's parity result.

**LFR still improves independence, while other fairness effects are mixed.** Against raw DP, the sex selection-rate gap falls from 7.61 to 1.22 pp. However, sex separation rises from 6.05 to 8.91 pp, and binary sufficiency rises from 9.15 to 11.79 pp. Against the Az=0 control, the fairness penalty improves sex independence by 12.13 +/- 0.30 pp and separation by 2.52 +/- 0.34 pp, but worsens sex sufficiency by 4.50 +/- 0.08 pp and race separation by 3.58 +/- 0.13 pp. Mean accuracy is effectively identical to Az=0 (paired change -0.00066 +/- 0.01212 pp). Much of the race-separation benefit over raw DP is already present in the representation-only control.

![Final-test accuracy and training controls](results/final_test/report_assets/test_accuracy.png)

![All four final-test fairness criteria](results/final_test/report_assets/test_fairness_gaps.png)

### Does LFR reduce the accuracy cost of DP?

| Representation | SGD accuracy (%) | Clipped/no-noise accuracy (%) | DP epsilon=1 accuracy (%) | Paired SGD-minus-DP loss (pp) |
| --- | --- | --- | --- | --- |
| Raw | 77.08 +/- 0.47 | 75.49 +/- 0.38 | 75.50 +/- 0.36 | 1.58 +/- 0.67 |
| Az=0 | 75.21 +/- 0.03 | 75.22 +/- 0.003 | 75.22 +/- 0.02 | -0.014 +/- 0.028 |
| Az=10 | 75.23 +/- 0.03 | 75.24 +/- 0.02 | 75.22 +/- 0.01 | 0.004 +/- 0.029 |

**The extra SGD-to-DP loss nearly disappears, but absolute DP accuracy does not improve.** Az=10 lowers mean DP accuracy by 0.28 +/- 0.37 pp versus raw, while also lowering its SGD baseline by about 1.85 pp. Its reduction in additional privacy-associated loss is 1.58 +/- 0.68 pp. Az=0 gives the same broad result, so this benefit cannot be attributed solely to the fairness penalty. Tiny positive/negative losses on five seeds do not show that privacy generally improves accuracy or has zero cost.

### What happens to particular groups?

These selected means show the directions hidden by a gap. Full support counts, mean/SD and all selection/TPR/FPR/PPV/NPV rates are in the [group table](results/final_test/aggregate/group_report_summary.csv).

| Group | Quantity | Raw DP | Race EO | Az=0 DP | Az=10 DP |
| --- | --- | --- | --- | --- | --- |
| Black-alone (n=2,975) | Accuracy (%) | 75.24 | 69.49 | 72.89 | 74.33 |
| Black-alone | FPR (%) | 30.40 | 42.88 | 31.91 | 30.01 |
| Some Other Race-alone (n=6,600) | Accuracy (%) | 74.06 | 74.25 | 74.28 | 74.19 |
| Some Other Race-alone | FPR (%) | 56.61 | 42.40 | 49.04 | 50.71 |

Race EO brings these FPRs close by raising Black-alone FPR and lowering Some Other Race-alone FPR. Black-alone accuracy falls 5.75 pp while Some Other Race-alone gains 0.19 pp. Closer parity is therefore not a uniform group benefit. LFR improves Black-alone accuracy by 1.43 pp versus Az=0, while remaining 0.91 pp below raw DP. Some Other Race-alone gains only 0.14 pp versus raw, and loses 0.08 pp versus Az=0. These magnitudes and some directions differ from development; the earlier tables are not test estimates.

For sex-targeted LFR, male/female selection rates become 67.58%/66.35%, compared with 72.93%/65.32% for raw DP. However, male/female FPRs become 35.27%/44.18%. More equal positive-prediction rates do not imply equal false-positive rates.

![Absolute race-group test accuracy and false-positive rates](results/final_test/report_assets/test_race_outcomes.png)

### Clipping and privacy budgets

| Raw training method | Test accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- |
| SGD | 77.08 +/- 0.47 | 9.30 | 13.82 |
| Poisson-SGD | 77.21 +/- 0.43 | 9.41 | 14.33 |
| Poisson-SGD + clipping | 75.49 +/- 0.38 | 5.90 | 25.86 |
| DP epsilon=1 | 75.50 +/- 0.36 | 6.05 | 26.21 |
| DP epsilon=4 | 75.54 +/- 0.36 | 6.08 | 25.72 |
| DP epsilon=8 | 75.47 +/- 0.41 | 6.05 | 26.35 |

The clipping pattern also holds: clipped/no-noise already accounts for most of the observed accuracy drop and race-separation increase. Adding noise produces little further mean change at C=1, and epsilon=1/4/8 remain similar here. This supports the planned clipping sensitivity study; it does not establish that privacy budgets never matter or prove a gradient-level mechanism.

### Development versus test, validation and limits

The main trade-offs persist, while exact values change: raw DP race separation is 31.24 pp on development versus 26.21 pp on test; race EO is 3.49 versus 2.76 pp; LFR sex independence is 0.15 versus 1.22 pp; LFR's additional SGD-to-DP loss is 0.15 versus 0.004 pp. [Test-minus-development tables](results/final_test/aggregate/test_minus_development_mean_std.csv) retain every declared setting; no pipeline was reselected from these outcomes.

**Verification:** 44 tests passed before test access. The [independent audit](results/final_test/validation.json) reproduced all 60 checkpoints/150 pipeline probabilities, 4,500 confusion matrices, 27,000 rate checks, 4,800 fairness gaps, 78,975 paired statistics and 30,825 aggregate rows. All 1,268 older result/cache files are unchanged. Three figures were visually inspected. No private training release was added, so the existing conservative training composition remains epsilon=152.9720329545425/delta=2.8416600581549035e-5. Descriptive test metrics and non-private baselines are not an end-to-end DP release.

This Employment frozen-test scope covers one task/state/year, one person split, five MLP seeds, a fixed public LFR source and epsilon=1/C=1 LFR coverage. Subsequent development studies are in Sections 10-11; the separate completed Income intervention/test comparison is in Section 12. Ten-seed extensions and broader LFR coverage remain pending. Both selected test sets are now evaluated; preserve their separate frozen histories. Final-report/Overleaf artifacts were not rewritten by this evaluation.

Start with the [compact 30-setting summary](results/final_test/aggregate/report_summary.csv), [absolute group-rate summary](results/final_test/aggregate/group_report_summary.csv), [paired comparisons](results/final_test/aggregate/paired_changes_mean_std.csv) and [frozen protocol](results/final_test/frozen_protocol.json). Earlier experiment folders remain the original development/reference records.

## 10. Clipping-norm sensitivity: completed November 30

**The full approved sweep is complete.** We added 30 models: C={0.5,2,5} x clipping-only/DP epsilon=1 x seeds 42/123/285/2026/2027. The ten C=1 models and ten SGD/Poisson-unclipped references were reused. Architecture, inputs, train/development assignments, 20 epochs, learning rate 0.05, batch 512 and threshold0.5 are unchanged. Clipping-only controls share the same nonprivate Poisson batches across C; private sampling/noise remain fresh for each DP model. This follow-up uses the **30,264 development people**, not the test set. Its C=1 values therefore match earlier development tables rather than Section 9's test table.

### Accuracy improves substantially when C is increased

All +/- values are sample SD across five seeds. Accuracy is percent; fairness gaps and paired differences are percentage points (pp).

| C | Clipping-only accuracy (%) | DP accuracy (%) | DP sex separation (pp) | DP race separation (pp) |
| --- | --- | --- | --- | --- |
| 0.5 | 73.01 +/- 0.14 | 73.01 +/- 0.15 | 5.28 +/- 0.41 | 25.85 +/- 2.43 |
| 1 | 75.51 +/- 0.35 | 75.52 +/- 0.34 | 5.03 +/- 0.71 | 31.24 +/- 1.44 |
| 2 | 76.39 +/- 0.06 | 76.37 +/- 0.08 | 4.79 +/- 0.34 | 26.59 +/- 0.18 |
| 5 | 77.41 +/- 0.09 | 77.33 +/- 0.13 | 4.87 +/- 0.17 | 21.13 +/- 2.26 |

Relative to C=1, C=5 changes DP accuracy by **+1.81 +/- 0.36 pp** and race separation by **-10.11 +/- 2.56 pp**. Mean DP accuracy is now close to raw SGD (77.42%); the paired SGD-minus-DP loss is 0.10 +/- 0.46 pp. Race separation still exceeds the raw SGD mean of 16.72 pp. These are five-seed observations, not evidence that privacy has no cost.

Clipping-only and DP remain close within each C. At C=5, adding noise changes accuracy by -0.08 +/- 0.07 pp and race separation by +1.12 +/- 2.23 pp. This strengthens the earlier finding that **the clipping choice accounts for much of the observed trade-off under this training setup**. It does not show that noise never matters.

![Clipping accuracy and matched SGD losses](results/clipping_sensitivity/report_assets/clipping_accuracy.png)

### Fairness is not monotonic in C

Race separation is largest at C=1, rather than at the smallest C. C=0.5 has a smaller race gap than C=1 despite much worse accuracy. The table below shows why checking absolute rates matters: both illustrated groups have higher FPRs at C=0.5.

| DP clipping norm | Black-alone accuracy (%) | Black-alone FPR (%) | Some Other Race-alone accuracy (%) | Some Other Race-alone FPR (%) |
| --- | --- | --- | --- | --- |
| 0.5 | 72.05 | 39.40 | 70.20 | 65.25 |
| 1 | 78.04 | 26.61 | 73.13 | 57.86 |
| 2 | 79.44 | 26.33 | 74.67 | 52.92 |
| 5 | 79.43 | 25.65 | 76.05 | 46.78 |

Development support stays Black-alone n=1,500 and Some Other Race-alone n=3,299. From C=1 to 5, FPR decreases for both illustrated groups, with a larger reduction for Some Other Race-alone. This differs from race EO's approach of equalizing rates partly by increasing Black-alone FPR. Full per-group means/SD, counts and all rates are in the [group statistics](results/clipping_sensitivity/aggregate/group_metrics_mean_std.csv).

Other criteria favor different settings. Sex independence is 8.15/6.45/4.43/5.29 pp at C=0.5/1/2/5, while sex binary sufficiency is 7.23/8.72/9.91/9.77 pp. Thus the highest-accuracy C does not minimize every fairness gap. All four criteria, both protected attributes and every race/intersection remain in the tables.

![All clipping fairness criteria](results/clipping_sensitivity/report_assets/clipping_fairness.png)

![Absolute clipping group outcomes](results/clipping_sensitivity/report_assets/clipping_group_outcomes.png)

### Privacy and public gradient diagnostics

**Larger C did not weaken the per-model epsilon guarantee in this sweep.** All DP models retain achieved epsilon=0.9991596011, delta=6.6085e-7, dimensionless noise multiplier 1.4111328125, q=1/296 and 5,920 steps. Gaussian SD on the clipped sum is sigma*C: 0.706/1.411/2.822/7.056 at C=0.5/1/2/5. The expected gradient normalizer remains 511. Both sensitivity and absolute noise increase with C; the accountant-calibrated relative privacy level stays fixed.

On the **public reference set**, five saved final SGD models have hypothetical clipping fractions of 89.49 +/- 0.64% at C=1 and 45.87 +/- 2.90% at C=5. This contextualizes the thresholds. These are fixed-model public gradients, **not private-training gradients or per-step clipping frequencies**, and they do not establish a causal mechanism. No row-level norms were published. [Reference-only records and audit](results/clipping_sensitivity/reference_diagnostics/).

### Verification, limitations and next stage

The audit passed: 50 saved checkpoints including references, 1,450 independent group confusion matrices, 8,700 rate checks, 20 accountants including reused C=1, 15 new attempt journals, 10,302 aggregate rows and 31,590 paired statistics. All 1,358 older artifacts, including the frozen final-test results, are unchanged. The full 55-test suite passes. A missing import initially blocked verification; its one-line fix is recorded in [verification_amendment.json](results/clipping_sensitivity/verification_amendment.json), and [protocol_pretraining.json](results/clipping_sensitivity/protocol_pretraining.json) preserves the original protocol. Training settings, models and computed tables were unchanged by that correction.

All 15 new private attempts completed with no retries. Their basic composition is epsilon=14.9873940164/delta=9.9127676447e-6; with all prior model-training releases, epsilon=167.9594269709/delta=3.8329368226e-5. Reused C=1 models are not charged again. These are conservative model-training bounds; the nonprivate baselines/audits and repository are not an end-to-end DP release.

The study fixes 20 epochs and one learning rate, so the results can reflect both clipping-related reweighting and slower optimization at smaller C. It is one dataset/state/year, five seeds and development-only follow-up after the initial test evaluation. We did not select a new C using test outcomes or reopen the test set. Ten-seed expansion and dedicated score/ROC diagnosis remain unfinished.

After this clipping checkpoint, the team approved Income-specific eligibility plus ages 17-89. Its 195,599-person cohort and 771-input encoder are prepared and independently audited. Initial baselines are in Section 11, followed by the completed intervention/frozen-test comparison in Section 12. [Processing record](project_log.md) and [data audit](results/income/data_audit/validation.json).

Read the [compact clipping table](results/clipping_sensitivity/aggregate/report_summary.csv), [paired comparisons](results/clipping_sensitivity/aggregate/paired_changes_mean_std.csv), [validation](results/clipping_sensitivity/validation.json) and [privacy ledger](results/clipping_sensitivity/aggregate/privacy_composition.json).

## 11. Five-seed Income baselines: completed November 30

**Income repeats the clipping-related accuracy loss, with different group effects.** The approved study trained all 20 models: SGD, Poisson-unclipped, Poisson clipped/no-noise and DP-SGD at target epsilon=1/C=1, each with seeds 42/123/285/2026/2027. The protocol was committed/pushed at `09354ef` before training. No Income fairness intervention has run yet.

The target is **personal income >$50,000**, using California 2018 people aged 17-89 with personal income >$100, positive usual weekly work hours and PWGTP>=1. This retains the official task filters with an explicitly added upper-age cap. There are 195,599 eligible people, including 97,789 training and **19,594 development people**. All ten official predictors, including sex/race, produce 771 reference-fitted inputs. The MLP is 771 -> 64 -> 32 -> 1, with the same 20 epochs, lr=0.05, batch 512 and threshold 0.5. Overlapping people keep their original Employment split roles. The 39,144-person test was reserved through this baseline stage and subsequently evaluated in Section 12.

All +/- values below are sample SD over five matched training seeds on one fixed split. Accuracy/rates are percent; gaps and differences are percentage points (pp). Race headline gaps cover the same five development-supported codes 1/2/6/8/9; all nine races and 18 intersections remain in the audit tables.

### Most of the accuracy reduction is already present with clipping alone

| Method | Accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- |
| SGD | 82.30 +/- 0.05 | 6.78 +/- 1.79 | 32.81 +/- 2.06 |
| Poisson-SGD, unclipped | 82.36 +/- 0.06 | 7.16 +/- 1.49 | 34.26 +/- 1.96 |
| Poisson-SGD, clipped/no-noise | 79.29 +/- 0.04 | 9.02 +/- 0.23 | 49.15 +/- 0.56 |
| DP-SGD, target epsilon=1 | 79.32 +/- 0.04 | 8.82 +/- 0.25 | 49.04 +/- 1.15 |

The paired SGD-minus-DP accuracy loss is **2.98 +/- 0.04 pp**. Adding noise to the clipped control changes accuracy by only **+0.03 +/- 0.05 pp** and race separation by -0.11 +/- 0.89 pp. Poisson sampling alone changes accuracy little. These matched controls support the clipping explanation at C=1 under the fixed training schedule. Income clipping-norm sensitivity and other privacy budgets remain untested.

![Income accuracy and paired losses across the four methods](results/income_baselines/report_assets/income_accuracy.png)

### Group accuracy and base rates reveal unequal effects

The positive fraction is the share whose true personal income exceeds $50,000. Losses are paired SGD-minus-DP within each seed before averaging.

| Group | Development n | True positive fraction (%) | SGD accuracy (%) | DP accuracy (%) | Accuracy loss (pp) |
| --- | ---: | ---: | ---: | ---: | --- |
| Male | 10,281 | 46.61 | 81.66 | 78.68 | 2.98 +/- 0.06 |
| Female | 9,313 | 35.12 | 83.00 | 80.02 | 2.97 +/- 0.06 |
| White-alone | 12,175 | 44.62 | 81.96 | 79.16 | 2.80 +/- 0.09 |
| Black-alone | 860 | 33.95 | 80.30 | 79.26 | 1.05 +/- 0.46 |
| Asian-alone | 3,281 | 48.64 | 81.17 | 76.32 | 4.85 +/- 0.12 |
| Some Other Race-alone | 2,235 | 18.48 | 85.76 | 84.03 | 1.74 +/- 0.29 |
| Two or More Races | 820 | 33.66 | 84.95 | 81.44 | 3.51 +/- 0.37 |

Asian-alone experiences the largest supported-race accuracy loss, despite having more development examples than Black-alone. The two sexes lose almost equal accuracy, even though their separation gap worsens. Group size and accuracy parity alone therefore give an incomplete account of the effects.

Some Other Race-alone illustrates why we also need TPR/FPR. Its 1.74 pp accuracy loss accompanies a much larger reduction in detecting people whose income exceeds $50,000:

| Group | n (Y+/Y−) | Selection rate, SGD -> DP (%) | TPR, SGD -> DP (%) | FPR, SGD -> DP (%) |
| --- | --- | --- | --- | --- |
| Asian-alone | 3,281 (1,596/1,685) | 50.69 -> 52.99 | 82.74 -> 80.13 | 20.32 -> 27.29 |
| Some Other Race-alone | 2,235 (413/1,822) | 14.23 -> 8.98 | 49.98 -> 31.09 | 6.13 -> 3.97 |

For Some Other Race-alone, TPR falls **18.89 pp**; its low positive fraction and falling FPR partly offset this harm in overall accuracy. Asian-alone instead has a 6.97 pp FPR increase. Positive-prediction shifts thus vary in direction across race groups. The mean DP TPR difference between these two groups is about **49.04 pp**, explaining the large race separation gap. Gaps are calculated per seed before averaging.

![Income group-level paired changes in accuracy and prediction rates](results/income_baselines/report_assets/income_group_changes.png)

### Fairness gaps: most widen, while race binary sufficiency narrows

Smaller gaps mean closer parity under each definition. Accuracy parity compares group accuracy; independence compares positive-prediction rates; separation takes the larger of the TPR and FPR ranges; binary sufficiency takes the larger of the PPV and NPV ranges.

| Attribute | Gap (pp) | SGD | DP | Interpretation |
| --- | --- | ---: | ---: | --- |
| Sex | Accuracy parity | 1.33 | 1.34 | Nearly unchanged |
| Sex | Independence | 13.53 | 14.16 | Wider selection-rate difference |
| Sex | Separation | 6.78 | 8.82 | Wider conditional-error difference |
| Sex | Binary sufficiency | 3.24 | 3.98 | Wider predictive-value difference |
| Race, five supported groups | Accuracy parity | 5.46 | 7.71 | Wider accuracy difference |
| Race, five supported groups | Independence | 36.46 | 44.01 | Wider selection-rate difference |
| Race, five supported groups | Separation | 32.81 | 49.04 | Much wider conditional-error difference |
| Race, five supported groups | Binary sufficiency | 14.55 | 12.11 | Narrower predictive-value difference |

The paired race separation increase is **16.23 +/- 1.02 pp**. The smaller binary-sufficiency gap does not imply improved prediction quality for every group: mean PPV decreases for all five supported races. Binary sufficiency here audits thresholded predictions; full score calibration is a separate question. [Absolute rates with SD/support for every group](results/income_baselines/report_assets/absolute_group_rates.csv) and [all gap means/SD](results/income_baselines/aggregate/report_summary.csv) retain the components behind these summaries.

![All four Income fairness criteria across methods](results/income_baselines/report_assets/income_fairness_gaps.png)

### What repeats across tasks, and what changes?

This comparison uses **development results for both tasks**, at C=1/target epsilon=1 with the same five seeds. Their cohorts, targets and predictor sets differ, so it measures cross-task robustness under the stated protocols.

| Task | Paired SGD-minus-DP accuracy loss (pp) | Sex separation, SGD -> DP (pp) | Race separation, SGD -> DP (pp) |
| --- | --- | --- | --- |
| Employment | 1.91 +/- 0.71 | 7.75 -> 5.03 | 16.72 -> 31.24 |
| Income | 2.98 +/- 0.04 | 6.78 -> 8.82 | 32.81 -> 49.04 |

Clipping-only tracks DP closely in both tasks, and race separation worsens in both. Sex separation improves for Employment and worsens for Income. Overall TPR/FPR rise by 5.97/12.34 pp for Employment; for Income, TPR falls 4.36 pp while FPR rises 2.01 pp. Income's overall selection-rate change is only -0.61 pp, hiding opposing racial shifts. Thus the earlier Employment prediction pattern does not transfer unchanged to another target. [Paired rate-shift tables](results/income_baselines/report_assets/cross_task_rate_changes_mean_std.csv).

![Development comparison of Employment and Income](results/income_baselines/report_assets/income_cross_task.png)

### Verification, privacy and remaining scope

The [independent audit](results/income_baselines/validation.json) passed: 20 reconstructed checkpoints, 580 group confusion matrices, 3,480 rate checks, five accountants, 4,860 paired statistics and 2,652 aggregate rows. All **1,651 older artifacts remain unchanged**. A [delivery check](results/income_baselines/delivery_validation.json) independently reproduced 160 headline race-gap values, 116 compact group rows and the cross-task statistics; all 20 models avoid decision collapse. Four figures were visually inspected. A resume check preserved all 140 run files and exactly five private attempts, with no retraining/retries.

Each private Income model achieved **epsilon=1.0000209982**, delta=1.0226099050e-6, noise multiplier=1.654052734375, q=1/191 and 3,820 steps. The epsilon target is 1 with numerical calibration tolerance 0.001. All five private attempts completed; their basic composition is epsilon=5.0001049908/delta=5.1130495250e-6. Including all prior overlapping-person training costs gives the conservative bound **epsilon=172.9595319617/delta=4.3442417751e-5**, covering 63 private models. These bounds concern model training under fixed-public-auxiliary-data assumptions; descriptive audits and nonprivate baselines keep the repository outside an end-to-end DP guarantee. [Release ledger and composition](results/income_baselines/aggregate/privacy_composition.json).

This baseline stage fixes one state/year, one split, five training seeds, C=1 and one privacy target. Uncertainty is training-seed variability, not a population confidence interval. Metrics are unweighted; household overlap remains under person-level splits, and small/absent groups retain denominator warnings or undefined rates. The subsequently approved Income intervention follow-up is in Section 12. Additional C/epsilon settings and ten-seed checks remain pending. The baseline stage evaluated no Income test outcome, preserved the earlier Employment test comparison and left final-report/Overleaf artifacts intact.

## 12. Income fairness interventions and held-out evaluation

The user approved a matched follow-up after the Income baselines: separate sex/race EO, sex-targeted LFR with its weight-0 control, and a frozen final-test comparison. Cohort, target, split roles, training settings and metric definitions are unchanged from Section 11. All means/SD use the same five seeds. **Completed and verified: 40 EO fits, both public LFR transforms, 30 downstream MLPs and all 110 held-out pipeline/seed outcomes.** The development and test results are separated below.

### EO reduces its target separation, with unequal costs

Forty EO fits and 20 group-blind controls reuse the 20 raw baseline models. Rules fit only calibration data; the following results use development. Unsupported race codes retain their original decisions, with all people/groups kept in the audit. Metrics use exact expected confusion counts.

| DP target epsilon=1 pipeline | Accuracy (%) | Sex separation (pp) | Five-race separation (pp) |
| --- | --- | --- | --- |
| Original threshold | 79.32 +/- 0.04 | 8.82 +/- 0.25 | 49.04 +/- 1.15 |
| Group-blind threshold | 79.32 +/- 0.06 | 9.91 +/- 0.86 | 49.31 +/- 1.59 |
| Sex EO | 78.99 +/- 0.13 | 0.64 +/- 0.15 | 52.17 +/- 0.80 |
| Supported-race EO | 74.01 +/- 0.17 | 8.91 +/- 0.74 | 4.36 +/- 0.24 |

Sex EO reduces sex separation with a mean accuracy cost of 0.33 pp, but race separation rises. Race EO reduces the five-race separation gap by about 44.68 pp, with a mean accuracy cost of 5.31 pp. Its race binary-sufficiency gap rises from 12.11 to 30.66 pp. Minimizing separation therefore carries costs under other criteria. The group-blind control changes accuracy very little and does not recover EO's targeted parity.

![Income development EO accuracy and target separation](results/income_eo/report_assets/eo_accuracy_separation.png)

Absolute group rates show how race EO achieves closer conditional-rate parity:

| Group | Accuracy, original -> race EO (%) | TPR, original -> race EO (%) | FPR, original -> race EO (%) |
| --- | --- | --- | --- |
| Asian-alone, n=3,281 | 76.32 -> 71.64 | 80.13 -> 62.74 | 27.29 -> 19.94 |
| Some Other Race-alone, n=2,235 | 84.03 -> 78.36 | 31.09 -> 65.26 | 3.97 -> 18.67 |

Some Other Race-alone recovers many true positives, but its much larger FPR produces lower accuracy given its 18.48% true positive fraction. Asian-alone has fewer false positives and also substantially fewer true positives, lowering accuracy. Closer parity thus combines distinct changes and harms; a small gap alone would hide these costs. These are changes relative to the same DP models, distinct from the original SGD-to-DP losses.

![Specific Income group outcomes under race EO](results/income_eo/report_assets/eo_group_outcomes.png)

The [EO verification](results/income_eo/validation.json) passed: 20 reproduced source models, 4,640 independent group confusion matrices, 40 exact calibration EO equalities, 6,960 paired group changes and independent mean/SD checks. All 223 unsupported-race development people per model keep original decisions. EO adds no private training release under the existing public-calibration assumption. [All rates and paired results](results/income_eo/aggregate/).

### Public LFR fitting checks precede downstream results

Both full-reference fits passed their prespecified gates, using 19,622 reference people, K=10/source seed 42, Ax=0.01/Ay=1 and weights Az=0/10. Weight 10 warm-starts from the fitted weight-0 parameters. No private training label enters LFR fitting. The following one-source-fit diagnostics use LFR's internal prototype head on reference data; they are separate from the five-seed downstream MLP study.

| Reference-only diagnostic | Weight 0 | Warm-started weight 10 |
| --- | ---: | ---: |
| Accuracy (%) | 78.32 | 77.23 |
| Sex independence (pp) | 17.47 | 0.10 |
| Sex separation (pp) | 15.26 | 8.61 |
| Reconstructed variance / original variance | 5.38 | 5.01 |
| Optimizer iterations | 317 | 14 |
| Gradient tolerance met | Yes | No; loss-reduction stopping |
| All prespecified quality gates | Pass | Pass |

Both avoid decision/feature collapse and optimizer caps. Variance retention is a ratio that can exceed one; the transformed feature geometry may affect clipping. Original labels and split roles are preserved in both transformed train/development caches. The 30 downstream MLPs below compare SGD, clipping-only and DP at C=1 for both representations.

### Downstream MLPs: lower additional DP loss, with lower absolute accuracy

All 30 approved MLPs completed with no retries. This table uses development; public prototype-head diagnostics above are separate.

| Inputs | SGD accuracy (%) | Clipping-only accuracy (%) | DP accuracy (%) | Paired SGD-minus-DP loss (pp) |
| --- | --- | --- | --- | --- |
| Raw features | 82.30 +/- 0.05 | 79.29 +/- 0.04 | 79.32 +/- 0.04 | 2.98 +/- 0.04 |
| Representation only, weight 0 | 78.35 +/- 0.03 | 78.15 +/- 0.02 | 78.15 +/- 0.03 | 0.20 +/- 0.03 |
| Sex LFR, weight 10 | 77.26 +/- 0.06 | 77.22 +/- 0.05 | 77.23 +/- 0.04 | 0.03 +/- 0.06 |

Both transformations reduce the extra SGD-to-DP loss, but their absolute DP accuracy is lower than raw DP. The weight-0 representation already accounts for most of that smaller extra loss. Adding the sex fairness penalty lowers DP accuracy a further 0.92 pp relative to weight 0. A smaller privacy-related accuracy loss therefore needs to be read alongside the underlying nonprivate baseline.

![Income downstream accuracy and paired privacy losses](results/income_lfr/report_assets/accuracy_and_privacy_cost.png)

| DP inputs | Sex independence (pp) | Sex separation (pp) | Sex binary sufficiency (pp) | Five-race separation (pp) |
| --- | ---: | ---: | ---: | ---: |
| Raw features | 14.16 | 8.82 | 3.98 | 49.04 |
| Weight 0 | 17.03 | 12.59 | 2.70 | 46.98 |
| Weight 10 | 0.36 | 8.35 | 12.75 | 48.78 |

Sex-targeted LFR substantially improves its intended independence criterion. It also improves sex separation relative to weight 0 and slightly relative to raw DP; sex sufficiency worsens. Race separation stays close to raw DP and is worse than the representation-only control. LFR's primary fairness effect therefore differs from EO's conditional-rate equalization. All criteria and absolute group outcomes are retained in the [development tables](results/income_lfr/aggregate/).

![Income downstream fairness criteria](results/income_lfr/report_assets/dp_fairness_gaps.png)

The [MLP audit](results/income_lfr/validation.json) reproduced 30 checkpoints, four transformed matrices, 870 group confusion matrices, 5,220 rate checks, ten accountants, 8,343 aggregate rows and 21,870 paired statistics. All 1,820 older artifacts are unchanged. Re-entering training skipped all 30 models, preserving all 210 run files and adding no private attempt. Both figures were visually inspected. Ten new private models each achieved epsilon=1.0000209982/delta=1.0226099050e-6; their basic composition is epsilon=10.0002099815/delta=1.0226099050e-5. With all prior training costs, the conservative bound is epsilon=182.9597419432/delta=5.3668516801e-5 across 73 private models. EO/public fitting add no training release; the repository retains the earlier public-auxiliary and nonprivate-audit limitations.

### Frozen Income test scope

Before any test outcome access, the existing 50 checkpoints and saved calibration rules were frozen for all 110 declared pipeline/seed outcomes on 39,144 people. The [frozen protocol](results/income_final_test/frozen_protocol.json) was committed/pushed at **`4c3f429`** before execution. No training, threshold tuning, LFR refitting or test-based model selection occurred. All 2,217 older artifacts remain unchanged.

### Held-out Income results

Accuracy is percent; gaps are pp, with smaller gaps indicating closer parity. Accuracy shows mean +/- sample SD; complete SDs for every criterion are in the [compact test table](results/income_final_test/aggregate/report_summary.csv).

| DP target epsilon=1 pipeline | Accuracy (%) | Sex independence | Sex separation | Five-race separation |
| --- | --- | ---: | ---: | ---: |
| Raw, original threshold | 79.38 +/- 0.05 | 15.57 | 9.03 | 52.62 |
| Raw, group-blind threshold | 79.34 +/- 0.06 | 15.60 | 10.28 | 53.18 |
| Raw, sex EO | 78.96 +/- 0.10 | 7.22 | 0.23 | 54.81 |
| Raw, supported-race EO | 74.26 +/- 0.14 | 14.18 | 9.24 | 5.30 |
| Representation only, weight 0 | 78.53 +/- 0.01 | 18.06 | 12.44 | 49.05 |
| Sex LFR, weight 10 | 77.24 +/- 0.02 | 0.64 | 8.64 | 52.48 |

Raw SGD accuracy is 82.31 +/- 0.08%; the paired SGD-minus-DP loss is **2.93 +/- 0.06 pp**. Clipping-only is 79.37 +/- 0.03%, again close to DP's 79.38%. The main ablation pattern therefore persists on the held-out Income population.

**EO:** sex EO reduces its target separation with a paired accuracy cost of **0.42 +/- 0.09 pp**; race EO costs **5.12 +/- 0.12 pp**. Sex EO increases race separation, and race EO leaves sex separation near its original level. Neither intervention guarantees improvement for the other protected attribute or fairness criterion.

**LFR:** sex independence improves substantially, while sex binary sufficiency worsens from 4.13 to 13.25 pp. Mean absolute DP accuracy is 2.14 pp below raw DP and 1.29 pp below the representation-only control. The extra SGD-to-DP loss is 0.005 +/- 0.025 pp for weight 0 and 0.046 +/- 0.050 pp for weight 10. Thus both representations make training less sensitive to this DP/clipping setup, but lower absolute accuracy and the control comparison limit a claim that the fairness penalty improves predictive utility.

![Income held-out accuracy across methods and interventions](results/income_final_test/report_assets/test_accuracy.png)

![All four held-out Income fairness criteria](results/income_final_test/report_assets/test_fairness_gaps.png)

Specific group outcomes preserve the development interpretation, with different numerical values:

| Test group | n | True income >$50k (%) | Accuracy, raw DP -> race EO (%) | TPR, raw DP -> race EO (%) | FPR, raw DP -> race EO (%) |
| --- | ---: | ---: | --- | --- | --- |
| Asian-alone | 6,601 | 47.39 | 77.17 -> 72.97 | 81.59 -> 64.22 | 26.81 -> 19.15 |
| Some Other Race-alone | 4,461 | 20.04 | 82.82 -> 78.01 | 28.97 -> 62.92 | 3.68 -> 18.20 |

Some Other Race-alone's higher TPR comes with a large FPR increase and lower accuracy. Asian-alone has lower TPR/FPR and lower accuracy. Both groups' conditional rates move closer under race EO, through distinct changes. The [absolute group table](results/income_final_test/aggregate/group_report_summary.csv) includes base rates, n, accuracy, selection, TPR/FPR and PPV/NPV with SD for all races/sexes/intersections and declared pipelines.

![Absolute Income test group accuracy, TPR and FPR](results/income_final_test/report_assets/test_race_outcomes.png)

The [independent test audit](results/income_final_test/validation.json) passed: 50 checkpoints, 110 pipeline probabilities, 3,300 confusion matrices, 19,800 rate checks, 3,520 fairness gaps, 58,480 paired statistics and 23,264 aggregate rows. All 2,217 earlier artifacts are unchanged; no new training release was added. Three test figures were visually inspected, bringing this stage to seven inspected EO/LFR/test figures. The conservative training composition remains epsilon=182.9597419432/delta=5.3668516801e-5. Descriptive test metrics retain the existing public-data assumptions and are outside an end-to-end repository DP claim.

Across both held-out tasks, EO reduces its target separation and LFR reduces sex independence, with accuracy and other fairness costs. The magnitudes and group effects differ: Employment raw DP race separation is 26.21 pp versus Income 52.62 pp; race EO brings them to 2.76/5.30 pp, and sex LFR independence to 1.22/0.64 pp. [Cross-task held-out table](results/income_final_test/report_assets/cross_task_test_comparison.csv). These tasks have different labels, cohorts, input widths and sample-size-dependent privacy schedules, so this is descriptive robustness evidence.

Both studies use five training seeds on one fixed person split, one fixed LFR source seed and assumed-public reference/calibration data. Subsequent development-only Employment C5 EO and Income clipping results are in Sections 13-14. LFR-fitting uncertainty, household-disjoint splits, ten seeds, Income epsilon4/8, further C/LFR coverage and combined LFR+EO remain unfinished. Both test sets are now evaluated; preserve these frozen comparisons and keep future choices independent of their test outcomes. Final-report/Overleaf files were preserved.

## 13. Employment EO at C=5: development follow-up

**Completed and verified.** After the frozen test studies, the user approved EO on the existing C=5 Employment models and an Income clipping follow-up. This section evaluates development only; both earlier held-out studies remain unchanged. Protocol `6619c81` was pushed before execution. Ten saved C=5 models (clipping-only/DP x five seeds) received 20 new sex/race EO fits and ten global threshold controls. Existing SGD/unclipped EO controls and C=1 outcomes were reused; no model was trained.

### Better absolute accuracy, with different EO costs by target

The table focuses on DP target epsilon=1. Accuracy is percent; gaps/costs are pp. All +/- values are sample SD over five matched seeds. EO accuracy cost is original accuracy minus EO accuracy within the same C/seed, then averaged; negative cost means an accuracy gain.

| C | Decision rule | Accuracy (%) | Sex separation | Five-race separation | Paired accuracy cost (pp) |
| --- | --- | --- | ---: | ---: | --- |
| 1 | Original | 75.52 +/- 0.34 | 5.03 | 31.24 | 0 |
| 5 | Original | 77.33 +/- 0.13 | 4.87 | 21.13 | 0 |
| 1 | Global threshold | 75.73 +/- 0.27 | 5.87 | 30.45 | -0.21 +/- 0.15 |
| 5 | Global threshold | 77.36 +/- 0.06 | 5.48 | 20.45 | -0.04 +/- 0.11 |
| 1 | Sex EO | 73.63 +/- 0.21 | 0.78 | 29.88 | 1.89 +/- 0.16 |
| 5 | Sex EO | 74.73 +/- 0.10 | 0.78 | 20.66 | 2.60 +/- 0.10 |
| 1 | Race EO | 73.02 +/- 0.33 | 5.26 | 3.49 | 2.49 +/- 0.14 |
| 5 | Race EO | 75.44 +/- 0.15 | 6.44 | 4.33 | 1.89 +/- 0.13 |

C=5 raises absolute accuracy after either EO intervention. However, race EO's paired cost decreases by **0.60 +/- 0.19 pp**, while sex EO's cost increases by **0.71 +/- 0.15 pp**. The original sex separation gap changes only slightly, and sex EO ends near 0.78 pp at both C values. Thus a stronger baseline or a smaller starting gap does not guarantee a cheaper parity adjustment. Race EO's development residual gap is slightly larger at C=5, while its accuracy is higher. Calibration equalities were verified; development equality is measured rather than assumed.

![Employment C1/C5 absolute accuracy and target separation under EO](results/employment_c5_eo/report_assets/C1_C5_accuracy_separation.png)

### Absolute group rates retain the costs hidden by a gap

These are the same development people at both C values: Black-alone n=1,500; Some Other Race-alone n=3,299. Race categories are unchanged.

| C | Group | n (Y+/Y−) | Accuracy, original -> race EO (%) | FPR, original -> race EO (%) |
| --- | --- | --- | --- | --- |
| 1 | Black-alone | 1,500 (735/765) | 78.04 -> 71.73 | 26.61 -> 41.00 |
| 5 | Black-alone | 1,500 (735/765) | 79.43 -> 74.61 | 25.65 -> 31.89 |
| 1 | Some Other Race-alone | 3,299 (1,974/1,325) | 73.13 -> 74.42 | 57.86 -> 41.84 |
| 5 | Some Other Race-alone | 3,299 (1,974/1,325) | 76.05 -> 76.70 | 46.78 -> 32.68 |

At C=5, race EO raises Black-alone FPR by 6.24 pp and lowers Some Other Race-alone FPR by 14.10 pp. Black-alone still loses 4.81 pp accuracy relative to its own C=5 baseline; Some Other Race-alone gains 0.66 pp. Their absolute EO outcomes improve compared with C=1, while the distribution of benefits/harms remains unequal. All TPR/FPR/selection/predictive-value rates, four fairness criteria, nine races and 18 intersections remain in the [comparison tables](results/employment_c5_eo/aggregate/).

![Employment EO accuracy costs and specific race FPR changes](results/employment_c5_eo/report_assets/C1_C5_EO_cost_group_FPR.png)

The [core audit](results/employment_c5_eo/validation.json) reproduced 20 source models including reused controls, 4,640 group confusion matrices, 40 calibration equalities including reused rules, paired group effects and sample SDs. The [C1 comparison audit](results/employment_c5_eo/C1_comparison_validation.json) checked 19,620 paired values and 11,700 mean/SD rows. All 380 unsupported-race development people per model keep original decisions. All 2,299 older artifacts remain unchanged; two figures were inspected. No private training release or test access was added. The reused C=5 DP models retain epsilon=0.9991596011/delta=6.6085e-7 under assumed-public calibration. A resume check skipped all ten completed source-model EO records. The separate completed Income clipping grid follows.

## 14. Income clipping sensitivity: development follow-up

**All 20 approved new models completed and passed verification.** We added C={2,5} x clipping-only/DP target epsilon=1 x the same five seeds, reusing ten C=1 models and ten SGD/unclipped references. The original Income cohort, 97,789 training/19,594 development people, 771 inputs, 64/32 MLP, 20 epochs, lr=0.05, batch 512 and threshold 0.5 are unchanged. Protocol `6619c81` was committed/pushed before training. Neither earlier test study was reopened.

### Higher C recovers accuracy and reduces separation at fixed privacy

Accuracy is percent; gaps are pp, smaller meaning closer parity. All +/- values are sample SD over five matched seeds. Pairing precedes averaging.

| C | Clipping-only accuracy (%) | DP accuracy (%) | DP sex separation (pp) | DP five-race separation (pp) |
| --- | --- | --- | --- | --- |
| 1 | 79.29 +/- 0.04 | 79.32 +/- 0.04 | 8.82 +/- 0.25 | 49.04 +/- 1.15 |
| 2 | 80.57 +/- 0.11 | 80.55 +/- 0.08 | 8.13 +/- 0.55 | 45.64 +/- 0.91 |
| 5 | 81.79 +/- 0.12 | 81.59 +/- 0.09 | 7.55 +/- 0.50 | 39.75 +/- 2.17 |

C=5 minus C=1 changes DP accuracy by **+2.27 +/- 0.10 pp**, sex separation by **-1.27 +/- 0.33 pp** and race separation by **-9.29 +/- 2.19 pp**. The paired SGD-minus-DP accuracy loss shrinks from 2.98 +/- 0.04 to **0.71 +/- 0.11 pp**. Raw SGD remains higher at 82.30%, with smaller mean race separation of 32.81 pp.

Clipping-only follows the same accuracy trajectory. At C=5, the private counterpart is **0.20 +/- 0.16 pp** below clipping-only, compared with a +0.03 +/- 0.05 pp difference at C=1. The additional noise/sampling effect is modest relative to the C=1-to-5 change, while remaining visible. This supports clipping sensitivity under the fixed optimization schedule; it does not establish that noise has no cost.

![Income clipping accuracy and paired SGD losses](results/income_clipping/report_assets/clipping_accuracy.png)

### Fairness criteria favor different settings

All values below are DP gap means in pp; complete SDs are in the [compact table](results/income_clipping/aggregate/report_summary.csv).

| Attribute / criterion | C=1 | C=2 | C=5 |
| --- | ---: | ---: | ---: |
| Sex accuracy parity | 1.34 | 1.45 | 1.40 |
| Sex independence | 14.16 | 13.85 | 13.57 |
| Sex separation | 8.82 | 8.13 | 7.55 |
| Sex binary sufficiency | 3.98 | 3.42 | 3.28 |
| Five-race accuracy parity | 7.71 | 6.47 | 5.10 |
| Five-race independence | 44.01 | 41.45 | 38.76 |
| Five-race separation | 49.04 | 45.64 | 39.75 |
| Five-race binary sufficiency | 12.11 | 10.78 | 11.96 |

C=5 has the best accuracy and separation means among these tested norms. Race binary sufficiency instead has its smallest mean gap at C=2, and sex accuracy parity is slightly wider at C=5 than C=1. No setting minimizes every criterion.

![Income clipping sensitivity across all four fairness criteria](results/income_clipping/report_assets/clipping_fairness.png)

### Group rates explain how the gains occur

The same development groups have fixed label base rates: Asian-alone n=3,281, 48.64% earning >$50,000; Some Other Race-alone n=2,235, 18.48% earning >$50,000.

| Group | n (Y+/Y−) | C | DP accuracy (%) | TPR (%) | FPR (%) |
| --- | --- | --- | --- | --- | --- |
| Asian-alone | 3,281 (1,596/1,685) | 1 | 76.32 | 80.13 | 27.29 |
| Asian-alone | 3,281 (1,596/1,685) | 2 | 78.26 | 80.03 | 23.41 |
| Asian-alone | 3,281 (1,596/1,685) | 5 | 80.33 | 81.44 | 20.72 |
| Some Other Race-alone | 2,235 (413/1,822) | 1 | 84.03 | 31.09 | 3.97 |
| Some Other Race-alone | 2,235 (413/1,822) | 2 | 84.73 | 34.38 | 3.85 |
| Some Other Race-alone | 2,235 (413/1,822) | 5 | 85.43 | 41.69 | 4.65 |

Asian-alone gains about 4.01 pp accuracy as FPR falls substantially and TPR rises slightly. Some Other Race-alone recovers 10.61 pp TPR, with a smaller 0.68 pp FPR increase and 1.40 pp accuracy gain. These changes differ from race EO's large FPR increase for Some Other Race-alone in Section 12. At C=5, the Asian/Some Other Race mean TPR difference remains about 39.75 pp, so the disparity is reduced rather than eliminated.

The [232-row absolute-rate table](results/income_clipping/report_assets/absolute_group_rates.csv) retains all nine races, both sexes and 18 intersections for every C/method plus references. It includes n, positive/negative label counts, base rates, accuracy, selection, TPR/FPR, PPV/NPV, mean/sample SD, valid counts and small-denominator flags.

![Income clipping effects on group accuracy, TPR and FPR](results/income_clipping/report_assets/clipping_group_outcomes.png)

### Cross-task interpretation, accounting and checks

| Development task | DP accuracy, C=1 -> 5 (%) | Five-race separation, C=1 -> 5 (pp) |
| --- | --- | --- |
| Employment | 75.52 -> 77.33 | 31.24 -> 21.13 |
| Income | 79.32 -> 81.59 | 49.04 -> 39.75 |

The sensitivity repeats across the two tasks: a less aggressive clipping norm recovers accuracy and reduces race separation at the same per-task privacy target. Magnitudes and other fairness effects differ. The [cross-task clipping table](results/income_clipping/report_assets/cross_task_clipping_summary.csv) retains all tested norms, means/SD and cohort sizes. Targets, populations, encodings and sample-size-dependent privacy schedules differ between tasks.

All Income DP models retain achieved **epsilon=1.0000209982**, delta=1.0226099050e-6, sigma=1.654052734375, q=1/191, 3,820 steps and expected normalizer 511. Absolute Gaussian SD on the clipped sum is 1.654/3.308/8.270 for C=1/2/5. Scaling both sensitivity and noise keeps the per-model privacy bound fixed. The epsilon calibration tolerance is 0.001.

All ten new private attempts completed without retries. Their basic composition is epsilon=10.0002099815/delta=1.0226099050e-5; including all prior costs gives **epsilon=192.9599519248/delta=6.3894615851e-5 across 83 private models**. Reused C=1 models are not charged again. The [ledger/composition](results/income_clipping/aggregate/privacy_composition.json) retains all prior costs and the existing public-auxiliary assumptions; nonprivate controls/audits keep the repository outside an end-to-end DP guarantee.

The [model audit](results/income_clipping/validation.json) passed: 40 checkpoints including references, 1,160 group confusion matrices, 6,960 rates, 15 accountants including C=1, ten new attempt journals, 7,611 aggregate rows and 23,085 paired statistics. All **2,299 earlier artifacts are unchanged**. Both original frozen source records also match without test evaluation. A [delivery audit](results/income_clipping/delivery_validation.json) reproduced 232 group rows, 1,856 rate mean/SD checks and seven cross-task rows, while preserving all completed Employment C=5 EO artifacts. Three Income figures were inspected, for five new figures across the two follow-ups. A plotting-only variable-name conflict was corrected without changing training or numeric outputs. Resume skipped all 20 models, preserved all 170 run/lookup files and added no private attempt.

This is a development-only extension after the original held-out studies, with one split and five seeds. Fixed epochs/learning rate mean the C effects may include optimization speed. Dedicated ROC diagnosis, ten seeds, broader epsilon/LFR/C coverage and other optional studies remain unfinished; the completed frozen test results and Overleaf files are preserved.

## 15. Race-targeted LFR public pilot: completed December 1

**All six approved public-reference fits are complete.** Protocol `5ee96a3` was committed/pushed before fitting: Employment and Income, five original race codes 1/2/6/8/9, K=10, public source seed42 and fairness weights0/1/10. Both positive weights start separately from the exact same newly fitted weight0 parameters. These are **internal LFR prototype-head results**, not downstream SGD/DP-SGD results. No MLP, private model, full-reference refit, development/calibration/test evaluation or additional public source seed was run.

The original reference partition was split 80/20, stratified by race and true label, split seed285. Supported fitting/holdout counts are 23,904/5,976 for Employment and 15,504/3,878 for Income. All-reference audit holdouts also include smaller groups: 6,053 and 3,925 people respectively. Reference encodings (87/771 columns) and original targets are unchanged. Main tables below use the five supported groups; all nine original race codes and sex-race intersections remain in the audit tables.

### Method: explicit multi-group extension and a new matched control

With G=5 groups and K=10 prototypes, `Lx=(2/G)*sum_g MSE_g`, `Ly=mean_person BCE` and `Lz=mean_{g<h,k}|mean(M_k|g)-mean(M_k|h)|`. The objective is `0.01*Lx + Ly + Az*Lz`. Reconstruction weights all groups equally; the fairness term weights all ten unordered pairs equally; prediction BCE weights each selected fitting person equally. For G=2 the equations and gradients exactly reproduce the existing binary objective on those selected groups. This is our documented extension, not unchanged five-group AIF360 support.

Only the chosen five groups in the reference-fitting subset contribute to the losses. A shared fixed map is applied to all reference audit people, including smaller groups. No group is merged or relabeled. Changing reconstruction from sex-balanced to race-balanced means weight0 must be refitted; it is not the prior sex-LFR control. Fairness in mean prototype memberships is a training penalty, not a guarantee of equal thresholded prediction rates or error rates on held-out people.

### Public holdout accuracy and fairness

Accuracy/rates are percent; gaps are pp and smaller means closer parity. These are one-source-seed pilot values, **without MLP seed SD or confidence intervals**.

| Task | Weight | Accuracy (%) | AUC | Race independence | Race separation | Race sufficiency | Sex independence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | 0 | 75.37 | 0.813 | 19.49 | 21.46 | 11.15 | 10.27 |
| Employment | 1 | 74.58 | 0.809 | 4.95 | 4.90 | 12.30 | 11.94 |
| Employment | 10 | 74.13 | 0.806 | 5.15 | 3.50 | 12.27 | 11.60 |
| Income | 0 | 77.98 | 0.858 | 44.43 | 51.97 | 20.21 | 17.76 |
| Income | 1 | 77.59 | 0.854 | 25.30 | 27.81 | 27.39 | 19.86 |
| Income | 10 | 75.66 | 0.834 | 8.61 | 21.95 | 38.10 | 21.98 |

Employment weight1 lowers the supported holdout race independence gap from 19.49 to 4.95 pp and separation from 21.46 to 4.90 pp, while accuracy falls 75.37% -> 74.58% and binary sufficiency worsens 11.15 -> 12.30 pp. Sex independence also worsens 10.27 -> 11.94 pp. Weight10 drives the fitting membership penalty much lower, but its holdout independence gap is slightly larger than weight1 and accuracy is lower. A stronger fitted penalty therefore does not automatically improve the held-out trade-off.

Income weight1 lowers race independence 44.43 -> 25.30 pp and separation 51.97 -> 27.81 pp, with accuracy 77.98% -> 77.59%. Other fairness criteria differ: race binary sufficiency worsens 20.21 -> 27.39 pp and sex independence worsens 17.76 -> 19.86 pp. A large target-gap reduction should therefore be read alongside the other criteria and absolute group rates, not described as a universal fairness gain.

Income weight10 further lowers independence to 8.61 pp and separation to 21.95 pp, but accuracy falls to 75.66% (2.32 pp below its weight0 control), race sufficiency worsens to 38.10 pp and sex independence to 21.98 pp. Some Other Race-alone accuracy falls 81.88% -> 73.36%, while its TPR rises 27.27% -> 77.27% and FPR rises 5.14% -> 27.57%. Its true-positive base rate is only 19.21%, so the extra false positives outweigh the recovered positives in accuracy. Weight1 preserves more utility; weight10 gives stronger independence in this single Income public fit. Neither has been chosen for downstream training.

![Public race-LFR accuracy and target fairness](results/race_lfr_reference_pilot/report_assets/public_pilot_accuracy_fairness.png)

### Absolute group rates expose costs hidden by smaller gaps

The following selected groups use the same supported holdout people at every weight. Full base rates, support, accuracy/selection/TPR/FPR/PPV/NPV and low-denominator flags are retained for all races/intersections. Differences here are within this public pilot, not comparisons with the earlier test pipelines.

| Task | Group | Weight | True Y=1 (%) | Accuracy (%) | Selection (%) | TPR (%) | FPR (%) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | Black alone (n=293) | 0 | 49.49 | 77.82 | 56.66 | 84.83 | 29.05 |
| Employment | Black alone (n=293) | 1 | 49.49 | 72.01 | 68.60 | 91.03 | 46.62 |
| Employment | Black alone (n=293) | 10 | 49.49 | 71.67 | 67.58 | 89.66 | 45.95 |
| Employment | Some Other Race alone (n=678) | 0 | 60.18 | 74.93 | 74.34 | 90.93 | 49.26 |
| Employment | Some Other Race alone (n=678) | 1 | 60.18 | 74.34 | 71.39 | 87.99 | 46.30 |
| Employment | Some Other Race alone (n=678) | 10 | 60.18 | 72.86 | 71.09 | 86.52 | 47.78 |
| Income | Asian alone (n=654) | 0 | 48.62 | 74.62 | 53.82 | 79.25 | 29.76 |
| Income | Asian alone (n=654) | 1 | 48.62 | 72.48 | 44.95 | 67.92 | 23.21 |
| Income | Asian alone (n=654) | 10 | 48.62 | 71.41 | 40.52 | 62.26 | 19.94 |
| Income | Some Other Race alone (n=458) | 0 | 19.21 | 81.88 | 9.39 | 27.27 | 5.14 |
| Income | Some Other Race alone (n=458) | 1 | 19.21 | 80.79 | 19.65 | 51.14 | 12.16 |
| Income | Some Other Race alone (n=458) | 10 | 19.21 | 73.36 | 37.12 | 77.27 | 27.57 |

For Employment Black-alone, weight1 raises FPR 29.05% -> 46.62% and reduces accuracy 77.82% -> 72.01%; race parity improvements are therefore not uniform benefits. These are 293 reference-holdout people, not the 2,975 people in the frozen Employment test. Other groups/rates and Income outcomes must be read using their own denominators and targets.

![Public race-LFR group selection rates](results/race_lfr_reference_pilot/report_assets/public_pilot_race_selection.png)

### Optimization, collapse checks and scope

| Task | Weight | Iterations | Optimizer stop | Projected-gradient max | Quality checks |
| --- | --- | --- | --- | --- | --- |
| Employment | 0 | 243 | Gradient tolerance | 9.01e-06 | Pass |
| Employment | 1 | 122 | Relative loss reduction | 0.00109 | Pass |
| Employment | 10 | 100 | Relative loss reduction | 0.00474 | Pass |
| Income | 0 | 380 | Gradient tolerance | 8.27e-06 | Pass |
| Income | 1 | 68 | Relative loss reduction | 0.000175 | Pass |
| Income | 10 | 110 | Relative loss reduction | 0.00828 | Pass |

6/6 fits pass the prespecified quality checks; 0/6 hit an iteration/function cap. Quality diagnostics cover optimizer status, fitting/holdout decision and score collapse, reconstruction variance, above-chance holdout AUC and BCE against the fitting-prevalence constant. Weight0 additionally requires projected-gradient tolerance; positive weights can pass after a relative-loss stop, which does not establish a stationary or global optimum. A reconstruction variance ratio above1 is not a bounded information-retention score.

All 70 tests passed before fitting. The independent audit reconstructs all six public fits, verifies exact warm starts, NumPy/Torch objective agreement, projected gradients, 696 group confusion matrices and 10,440 group values. A separate delivery audit checks 384 fairness gaps, 480 pair-membership values, 928 weight-control changes and 812 exported group-change values. All 2,587 earlier artifacts and the 83-model privacy composition remain unchanged. Two figures were inspected. Resume skips all six fits, preserves all 64 completed pilot files and adds no fit; see the [resume audit](results/race_lfr_reference_pilot/resume_validation.json). The plotting helper uses a workspace-local font cache; this affects no model or numerical result.

This public-pilot stage adds zero private training releases and makes no claim about downstream private accuracy. One public initialization, one reference split, two nonzero weights and fixed K limit inference; stronger/unstable fits remain in the records. At this pilot checkpoint, full-reference refits, further public sources, downstream MLPs and further test use required review. The later approved stability and development comparisons are documented in Sections16-17; both earlier frozen test studies remain intact.

Supporting records: [frozen protocol](results/race_lfr_reference_pilot/protocol.json), [six-row public summary](results/race_lfr_reference_pilot/report_assets/public_pilot_summary.csv), [all reference metrics](results/race_lfr_reference_pilot/aggregate/metrics.csv), [all group holdout rates](results/race_lfr_reference_pilot/aggregate/all_group_holdout_rates.csv), [group changes versus weight0](results/race_lfr_reference_pilot/report_assets/group_weight_changes.csv), [optimization records](results/race_lfr_reference_pilot/aggregate/optimization.csv), [core audit](results/race_lfr_reference_pilot/validation.json) and [delivery audit](results/race_lfr_reference_pilot/delivery_validation.json).

## 16. Race-LFR public initialization stability: completed December 2

**The approved 12 new public fits are complete; six seed42 pilot fits are reused, for 18 total.** Protocol `430c684` was committed/pushed before fitting. Source initializations are 42/123/285, with K=10, weights0/1/10 and the same five race groups on both tasks. The original multi-group objective, reference encoding, 80/20 race-label-stratified split (seed285), limits and quality gates are imported unchanged from the frozen pilot. Every positive weight starts from its own task/source's weight0 parameters. Seed42 was not refitted and its original files remain unchanged.

These are **internal prototype-head reference-holdout results**, not downstream MLP or DP-SGD results. Supported holdout n remains 5,976 (Employment) and 3,878 (Income). No full-reference refit, private training or development/calibration/test evaluation ran. Mean +/- values below are **sample SD across three public LFR initializations**, not five MLP seeds, a new data split, confidence intervals or population uncertainty. All fits are retained, including numerical fits with a quality flag; valid-source counts for undefined rates are recorded separately.

### Accuracy-fairness trade-offs across all three initializations

| Task | Weight | Accuracy (%) | Race independence (pp) | Race separation (pp) | Race sufficiency (pp) | Sex independence (pp) | Quality passes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | 0 | 75.36 +/- 0.03 | 19.08 +/- 0.62 | 21.01 +/- 0.78 | 11.14 +/- 0.04 | 10.31 +/- 0.05 | 2/3 |
| Employment | 1 | 74.57 +/- 0.02 | 5.09 +/- 0.24 | 4.79 +/- 0.52 | 12.50 +/- 0.36 | 11.89 +/- 0.14 | 3/3 |
| Employment | 10 | 74.19 +/- 0.17 | 5.61 +/- 0.74 | 4.09 +/- 0.95 | 12.54 +/- 0.36 | 11.56 +/- 0.33 | 3/3 |
| Income | 0 | 77.92 +/- 0.15 | 44.40 +/- 0.06 | 52.63 +/- 0.87 | 20.64 +/- 0.74 | 18.09 +/- 0.57 | 3/3 |
| Income | 1 | 77.47 +/- 0.25 | 24.95 +/- 0.75 | 28.19 +/- 0.66 | 27.86 +/- 0.77 | 19.61 +/- 0.24 | 3/3 |
| Income | 10 | 75.73 +/- 0.20 | 8.40 +/- 0.37 | 21.53 +/- 1.18 | 38.60 +/- 0.45 | 21.96 +/- 0.04 | 3/3 |

Changes are formed within the same public initialization before averaging. Positive accuracy cost means lower accuracy than weight0; negative gap change means closer parity.

| Task | Weight | Paired accuracy cost (pp) | Race independence change (pp) | Race separation change (pp) |
| --- | --- | --- | --- | --- |
| Employment | 1 | 0.79 +/- 0.02 | -13.99 +/- 0.86 | -16.22 +/- 1.22 |
| Employment | 10 | 1.17 +/- 0.20 | -13.47 +/- 1.36 | -16.92 +/- 1.73 |
| Income | 1 | 0.45 +/- 0.10 | -19.45 +/- 0.69 | -24.44 +/- 0.26 |
| Income | 10 | 2.18 +/- 0.13 | -36.00 +/- 0.41 | -31.10 +/- 2.02 |

Employment weight1 changes mean accuracy 75.36% -> 74.57% and race independence 19.08 -> 5.09 pp. Weight10 gives 74.19% accuracy and 5.61 pp independence. These comparisons quantify initialization variability on one fixed holdout, rather than showing a guarantee for later neural networks.

Income weight1 changes mean accuracy 77.92% -> 77.47% and race independence 44.40 -> 24.95 pp. Weight10 gives 75.73% accuracy and 8.40 pp independence. These comparisons quantify initialization variability on one fixed holdout, rather than showing a guarantee for later neural networks.

Both positive weights reduce race independence/separation and lower accuracy in all 12 source-matched comparisons (two tasks x three initializations x two weights). Employment weight1 has higher mean accuracy and closer independence than weight10; weight10 has a slightly smaller mean separation gap. Income weight1 preserves more accuracy, while weight10 gives much closer independence. Race sufficiency and sex independence worsen in their mean comparisons with the controls, so these are criterion-specific improvements.

![Three-initialization public accuracy and fairness](results/race_lfr_reference_stability/report_assets/public_stability_accuracy_fairness.png)

### Group-level rates and unequal costs

The selected groups below have fixed holdout people/base rates across all sources and weights. Accuracy includes public-source sample SD; TPR/FPR are source means. Full nine-race, sex and intersection tables include predictive values, selection rates and low-denominator flags.

| Task | Group | Weight | True Y=1 (%) | Accuracy (%) | TPR (%) | FPR (%) |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Black alone (n=293) | 0 | 49.49 | 77.70 +/- 0.20 | 85.06 | 29.50 |
| Employment | Black alone (n=293) | 1 | 49.49 | 72.01 +/- 0.00 | 91.03 | 46.62 |
| Employment | Black alone (n=293) | 10 | 49.49 | 71.67 +/- 0.34 | 89.89 | 46.17 |
| Employment | Some Other Race alone (n=678) | 0 | 60.18 | 74.93 +/- 0.00 | 90.93 | 49.26 |
| Employment | Some Other Race alone (n=678) | 1 | 60.18 | 74.29 +/- 0.09 | 88.15 | 46.67 |
| Employment | Some Other Race alone (n=678) | 10 | 60.18 | 72.76 +/- 0.17 | 86.60 | 48.15 |
| Income | Asian alone (n=654) | 0 | 48.62 | 74.77 +/- 0.15 | 79.14 | 29.37 |
| Income | Asian alone (n=654) | 1 | 48.62 | 72.53 +/- 0.09 | 67.61 | 22.82 |
| Income | Asian alone (n=654) | 10 | 48.62 | 71.87 +/- 0.46 | 62.68 | 19.44 |
| Income | Some Other Race alone (n=458) | 0 | 19.21 | 81.80 +/- 0.13 | 26.52 | 5.05 |
| Income | Some Other Race alone (n=458) | 1 | 19.21 | 80.64 +/- 0.25 | 50.76 | 12.25 |
| Income | Some Other Race alone (n=458) | 10 | 19.21 | 73.07 +/- 0.33 | 77.27 | 27.93 |

Group parity can improve partly by increasing errors for one group; the smaller overall gap does not establish a benefit to every group. Race independence, separation and sufficiency can move differently, and sex outcomes are audited rather than jointly optimized by this race-only penalty.

For example, Employment Black-alone mean accuracy falls 77.70% -> 72.01% under weight1 while FPR rises 29.50% -> 46.62%. Income Some Other Race-alone under weight10 loses 8.73 pp accuracy (81.80% -> 73.07%): TPR rises 26.52% -> 77.27%, but FPR also rises 5.05% -> 27.93% in a group with only 19.21% actual positives. These are persistent public-head group costs across initializations, not new held-out DP results.

![Three-initialization public group accuracy and false-positive rates](results/race_lfr_reference_stability/report_assets/public_stability_group_outcomes.png)

### Quality flags are retained rather than filtered away

17/18 combined fits pass the prespecified quality checks; 0/18 hit an iteration/function cap and 0/18 show supported-holdout decision collapse. Both successful and flagged fits remain in the means/SDs and paired statistics. A passing positive-weight fit may stop on relative loss reduction without meeting gradient tolerance; neither optimizer success nor low source variability proves a global optimum.

| Task | Source seed | Weight | Failed quality checks | Projected-gradient max | Stop reason |
| --- | --- | --- | --- | --- | --- |
| Employment | 285 | 0 | control_gradient_tolerance | 1.1735174e-05 | CONVERGENCE: RELATIVE REDUCTION OF F <= FACTR*EPSMCH |

The flagged numerical fits are not silently retried or relabeled as passing. Their effect is visible in quality counts and all-source variability. Review these optimization diagnostics and apply the full-reference quality gates before authorizing downstream training.

All 76 tests passed before fitting. The [core audit](results/race_lfr_reference_stability/validation.json) independently verifies all 18 source fits, exact warm starts and objectives/gradients, 2,088 group confusion matrices, 31,320 group values, 74,168 aggregate checks and 13,920 paired values. The [delivery audit](results/race_lfr_reference_stability/delivery_validation.json) checks 1,152 fairness gaps, 1,440 pair-membership values, compact reports, paired changes and quality flags. All 2,652 earlier artifacts, both frozen test studies and the 83-model privacy composition are unchanged. This stage adds zero private releases. Two figures were inspected. The [resume audit](results/race_lfr_reference_stability/resume_validation.json) skips all 12 completed new fits, preserves all 111 completed files and confirms seed42 was not refitted.

Public initialization stability is only one uncertainty source: one state/year, one reference split, fixed K/weights and the shared original encoder remain limitations. Race-balanced reconstruction changes the control relative to sex LFR, so retain the matched weight0 comparison. The earlier synthesis uses frozen SGD/DP-SGD tests; the subsequent race-LFR development comparison is recorded in Section 17.

Records: [frozen protocol](results/race_lfr_reference_stability/protocol.json), [six-setting mean/SD table](results/race_lfr_reference_stability/report_assets/report_summary.csv), [174 group rows](results/race_lfr_reference_stability/report_assets/group_report_summary.csv), [paired public accuracy/gap changes](results/race_lfr_reference_stability/report_assets/paired_control_changes.csv), [all source metrics](results/race_lfr_reference_stability/aggregate/seed_metrics.csv), [optimization/quality flags](results/race_lfr_reference_stability/aggregate/optimization.csv), and [all aggregate/paired records](results/race_lfr_reference_stability/aggregate/).

## 17. Race-LFR downstream development comparison: December 2

**The approved 60-model stage is complete.** These are newly trained downstream MLP results, using the original true labels, rather than predictions from the internal public LFR head. The fairness penalty reduces race independence and separation gaps in both tasks, but introduces accuracy costs, larger race sufficiency gaps and worse sex independence/separation. Nearly equal positive-prediction rates do not imply uniformly better outcomes for individual groups.

### Frozen setup and controls

| Item | Setting |
| --- | --- |
| Scope | Original CA2018 Employment and Income cohorts/splits; development only; no calibration fitting or new test evaluation |
| Public transforms | Full supported reference: Employment 29,880 / Income 19,382; K=10, source 42; matched weight 0 plus Employment weight 1 / Income weight 10 |
| Race objective | Original groups 1/2/6/8/9; equal mean over 10 pairwise prototype-membership differences; unchanged balanced reconstruction and true-label BCE |
| Gates | All four pass; controls meet strict gradient tolerance, positive weights stop on allowed relative loss reduction; independently verified before private access |
| Inputs / people | Employment 87 inputs, train 151,320/dev 30,264; Income 771 inputs, train 97,789/dev 19,594; original labels, people, roles and dimensions preserved |
| Downstream training | Input ->64->32->1 ReLU MLP,20 epochs, SGD lr0.05/momentum 0, batch 512, threshold 0.5, fixed final epoch; C=1 for clipped methods |
| Grid | Two representations x SGD/clipped Poisson no-noise/DP epsilon approximately 1 x seeds 42/123/285/2026/2027 x two tasks =60 new MLPs, including 20 private models |
| Comparisons / uncertainty | Reuse 30 matching raw models; within-task/seed pairing; sample SD over five MLP initializations and fresh DP randomness; one fixed public transform per pipeline |

The race-study weight 0 control uses the same five-group reconstruction objective as its fair counterpart. It differs from the earlier sex-study weight 0 control. All nine original races and 18 intersections receive the shared pointwise transform and remain audited; smaller races are not merged or dropped. All eight transformed matrices were independently reconstructed before training (597,934 rows), including checks of original targets and cross-task split roles. Protocol `838871e` was pushed before fitting; gate/input checkpoint `7e2052c` preceded private training; Employment midpoint `1ec6c2f` preserved its 30 completed runs.

### Accuracy: compression cost versus additional DP cost

Values are mean +/- sample SD. Accuracy is percent; SGD-minus-DP loss is pp. A negative loss means the DP mean is slightly higher than the corresponding SGD mean, not a general benefit from privacy.

| Task | Inputs | SGD accuracy | Clipped/no-noise accuracy | DP accuracy | Paired SGD-minus-DP loss |
| --- | --- | --- | --- | --- | --- |
| Employment | Raw | 77.42 +/-0.55 | 75.51 +/-0.35 | 75.52 +/-0.34 | 1.91 +/-0.71 |
| Employment | Race weight 0 | 75.64 +/-0.10 | 75.40 +/-0.03 | 75.42 +/-0.02 | 0.22 +/-0.10 |
| Employment | Race weight 1 | 74.81 +/-0.13 | 74.81 +/-0.07 | 74.85 +/-0.05 | -0.04 +/-0.13 |
| Income | Raw | 82.30 +/-0.05 | 79.29 +/-0.04 | 79.32 +/-0.04 | 2.98 +/-0.04 |
| Income | Race weight 0 | 78.36 +/-0.02 | 78.14 +/-0.01 | 78.15 +/-0.01 | 0.21 +/-0.03 |
| Income | Race weight 10 | 76.52 +/-0.02 | 76.24 +/-0.02 | 76.24 +/-0.01 | 0.28 +/-0.01 |

Representation-only preprocessing already removes much of the additional SGD-to-DP accuracy loss, while lowering absolute SGD accuracy. Adding the race penalty costs a further **0.57 +/-0.04 pp** (Employment) and **1.91 +/-0.01 pp** (Income) in paired DP comparisons with weight 0. Absolute DP accuracy also remains below raw features. Clipped/no-noise and DP means are close; the new representation grid has no separate unclipped-Poisson control, so its SGD-to-clipped comparison changes both sampling and clipping. The earlier raw-feature controls remain the evidence isolating sampling from clipping.

![Accuracy and additional DP cost](results/race_lfr_mlp/report_assets/accuracy_and_privacy_cost.png)

The left panels show actual accuracy; the right panels show the additional loss within each pipeline. A smaller bar on the right does not establish higher predictive utility on the left.

### All four fairness criteria under DP

All entries are gaps in pp, mean +/- sample SD; **smaller means closer parity**. Race uses the fixed five supported groups; sex uses both original categories. Independence compares selection rates; separation takes the larger TPR/FPR range; binary sufficiency takes the larger PPV/NPV range. These are per-seed gaps averaged afterward.

| Task | Inputs | Attribute | Accuracy parity | Independence | Separation | Binary sufficiency |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Raw | Sex | 6.17 +/-0.48 | 6.45 +/-1.26 | 5.03 +/-0.71 | 8.72 +/-0.76 |
| Employment | Raw | Race | 4.91 +/-0.48 | 25.26 +/-1.07 | 31.24 +/-1.44 | 4.28 +/-0.43 |
| Employment | Race weight 0 | Sex | 5.69 +/-0.08 | 11.05 +/-0.21 | 8.92 +/-0.20 | 6.92 +/-0.11 |
| Employment | Race weight 0 | Race | 2.12 +/-0.16 | 19.34 +/-0.39 | 20.91 +/-0.68 | 3.70 +/-0.26 |
| Employment | Race weight 1 | Sex | 5.97 +/-0.19 | 13.08 +/-0.20 | 11.07 +/-0.37 | 6.51 +/-0.11 |
| Employment | Race weight 1 | Race | 3.46 +/-0.28 | 4.96 +/-0.43 | 8.14 +/-0.39 | 14.66 +/-0.50 |
| Income | Raw | Sex | 1.34 +/-0.05 | 14.16 +/-0.28 | 8.82 +/-0.25 | 3.98 +/-0.23 |
| Income | Raw | Race | 7.71 +/-0.17 | 44.01 +/-0.45 | 49.04 +/-1.15 | 12.11 +/-0.59 |
| Income | Race weight 0 | Sex | 1.47 +/-0.01 | 16.95 +/-0.05 | 12.52 +/-0.06 | 2.76 +/-0.05 |
| Income | Race weight 0 | Race | 9.04 +/-0.13 | 43.39 +/-0.09 | 47.24 +/-0.10 | 17.83 +/-0.72 |
| Income | Race weight 10 | Sex | 1.88 +/-0.05 | 22.05 +/-0.03 | 18.89 +/-0.08 | 0.67 +/-0.10 |
| Income | Race weight 10 | Race | 9.53 +/-0.09 | 0.83 +/-0.02 | 16.55 +/-0.20 | 41.06 +/-0.07 |

Relative to its matched weight 0, the fairness penalty changes race independence by **-14.38 +/-0.66 pp** on Employment and **-42.56 +/-0.10 pp** on Income. Separation changes by -12.77 +/-0.80 and -30.69 +/-0.25 pp. Race sufficiency moves the other way: +10.96 +/-0.61 and +23.23 +/-0.75 pp. Race accuracy parity also worsens relative to weight 0 in both tasks. Sex independence/separation worsen, while sex sufficiency improves. Thus neither protected-attribute target nor fairness definition is interchangeable with the others.

![All four DP fairness gaps](results/race_lfr_mlp/report_assets/dp_fairness_gaps.png)

The race independence and separation curves fall under the fairness penalty, while race sufficiency rises. The sex curves show effects on the untargeted attribute rather than an additional sex-fairness constraint.

### Which groups bear the costs?

Each arrow is **race weight 0 -> selected race fairness weight**, using five-seed DP means. Base rate means the actual positive-label percentage in this fixed development group; it is not a White-reference comparison. Employment predicts ESR 1; Income predicts income above$50,000. All rates below are percentages; n/base rates stay fixed across pipelines.

| Task | Original race | n | Base rate | Accuracy | Selection rate | TPR | FPR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | White alone | 18,889 | 56.70 | 75.81 ->75.51 | 64.70 ->66.09 | 85.72 ->86.68 | 37.17 ->39.12 |
| Employment | Black alone | 1,500 | 49.00 | 75.47 ->73.24 | 55.13 ->65.73 | 81.22 ->89.77 | 30.07 ->42.64 |
| Employment | Asian alone | 5,017 | 58.80 | 75.53 ->75.08 | 72.79 ->66.75 | 91.09 ->85.57 | 46.68 ->39.89 |
| Employment | Some Other Race alone | 3,299 | 59.84 | 73.70 ->72.89 | 74.48 ->70.69 | 90.25 ->86.42 | 50.97 ->47.26 |
| Employment | Two or More Races | 1,179 | 58.35 | 74.33 ->72.04 | 71.09 ->66.94 | 88.92 ->83.40 | 46.11 ->43.87 |
| Income | White alone | 12,175 | 44.62 | 78.16 ->78.03 | 45.90 ->42.01 | 76.95 ->72.46 | 20.87 ->17.48 |
| Income | Black alone | 860 | 33.95 | 78.81 ->76.98 | 33.88 ->42.23 | 68.70 ->78.29 | 15.99 ->23.70 |
| Income | Asian alone | 3,281 | 48.64 | 74.00 ->73.73 | 53.23 ->42.51 | 77.99 ->66.69 | 29.78 ->19.61 |
| Income | Some Other Race alone | 2,235 | 18.48 | 83.04 ->69.44 | 9.84 ->42.85 | 30.75 ->83.24 | 5.10 ->33.69 |
| Income | Two or More Races | 820 | 33.66 | 81.61 ->78.98 | 29.85 ->42.54 | 67.03 ->81.96 | 10.99 ->22.54 |

Employment Black-alone gains TPR but also 12.57 pp in FPR and loses 2.23 pp in accuracy. Income Some Other Race-alone gains 52.49 pp in TPR and 28.59 pp in FPR while losing 13.60 pp in accuracy. Meanwhile, Asian-alone TPR/FPR both fall in both tasks. Bringing selection rates closer together changes which errors occur; a lower aggregate gap does not mean all groups benefit. The [174-row group table](results/race_lfr_mlp/report_assets/dp_group_rates.csv) includes PPV/NPV, all original races/sex/intersections, sample SDs, valid-seed counts, class/prediction denominators and flags below 30. The [paired group records](results/race_lfr_mlp/aggregate/group_policy_changes_mean_std.csv) retain changes versus both raw and weight 0, and [group method changes](results/race_lfr_mlp/aggregate/group_method_changes_mean_std.csv) retain SGD-to-DP losses.

![Group accuracy and FPR changes](results/race_lfr_mlp/report_assets/dp_group_changes.png)

Bars compare the fair pipeline with raw inputs and its matched representation-only control. Positive accuracy change is a gain; positive FPR change is more false positives. The Income Some Other Race-alone cost is much larger than the overall accuracy change.

### Comparison with existing sex LFR and EO

These are saved development results at epsilon approximately 1/C=1, not new EO fits or test outcomes. Accuracy includes sample SD; gap columns show means in pp, with all SDs available in the linked CSV. EO uses calibration and group-specific randomized rules; LFR uses a shared public-reference transform. The fairness objectives and their extra data/inference requirements differ.

| Task | Pipeline | DP accuracy (%) | Race independence | Race separation | Sex independence | Sex separation |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Raw | 75.52 +/-0.34 | 25.26 | 31.24 | 6.45 | 5.03 |
| Employment | Sex LFR 10 | 75.27 +/-0.03 | 20.66 | 22.68 | 0.15 | 9.14 |
| Employment | Race LFR 1 | 74.85 +/-0.05 | 4.96 | 8.14 | 13.08 | 11.07 |
| Employment | Race EO | 73.02 +/-0.33 | 6.37 | 3.49 | 6.43 | 5.26 |
| Employment | Sex EO | 73.63 +/-0.21 | 23.43 | 29.88 | 3.25 | 0.78 |
| Income | Raw | 79.32 +/-0.04 | 44.01 | 49.04 | 14.16 | 8.82 |
| Income | Sex LFR 10 | 77.23 +/-0.04 | 44.48 | 48.78 | 0.36 | 8.35 |
| Income | Race LFR 10 | 76.24 +/-0.01 | 0.83 | 16.55 | 22.05 | 18.89 |
| Income | Race EO | 74.01 +/-0.17 | 13.48 | 4.36 | 12.95 | 8.91 |
| Income | Sex EO | 78.99 +/-0.13 | 43.62 | 52.17 | 5.95 | 0.64 |

Race LFR has closer race independence and higher accuracy than race EO in these means; race EO achieves closer separation. Sex LFR produces much closer sex independence than race LFR, while sex EO produces closer sex separation. There is no single intervention improving every target and metric. The [full seven-pipeline comparison](results/race_lfr_mlp/report_assets/intervention_comparison.csv) includes both sex/race representation-only controls and all four fairness criteria.

![Cross-intervention DP trade-offs](results/race_lfr_mlp/report_assets/cross_intervention_tradeoffs.png)

Points farther left have smaller race gaps; points higher up have better accuracy. This compares achievable trade-offs under the specified protocols rather than establishing one universally best intervention.

### Research questions, privacy and limits

For **RQ1**, group-specific SGD-to-DP losses and fairness changes remain distinct quantities: reducing the extra DP loss can accompany worse absolute accuracy. For **RQ2**, the experiment now extends LFR to the five supported race groups on both tasks. It supports criterion-specific mitigation of race independence/separation with measurable group and cross-attribute costs. For **RQ3**, this new grid covers epsilon approximately 1 and C=1 only; it adds no intervention-by-epsilon curve and does not replace the earlier privacy-budget/clipping analyses.

The 20 new private models completed without retries. Each Employment model achieves epsilon 0.9991596011/delta 6.6085117632e-7; each Income model epsilon 1.0000209982/delta 1.0226099050e-6. Gaussian multipliers are 1.4111328125 and 1.654052734375, respectively. The [conservative composition](results/race_lfr_mlp/aggregate/privacy_composition.json) retains all 83 prior private models and all 20 new attempts: **103 total**, summed epsilon 212.95175791722/delta 8.0729226664e-5. Reused raw/EO/sex-LFR records are not charged again. These are per-training-release guarantees conditional on fixed public auxiliary data; nonprivate controls and descriptive releases prevent an end-to-end repository privacy claim. Private sampling/noise state is not exported.

These results concern one state/year, one fixed person-level split and one public transform per selected weight. Five MLP seeds do not establish uncertainty over populations, households, public fitting sources or hyperparameters. The two cohorts overlap and are not independent datasets. Positive-weight reference fits pass the allowed relative-loss criterion, which is not a proof of a stationary/global optimum. The two earlier test studies are preserved; **new race-LFR held-out evaluation remains a separate later-stage decision**.

All 86 tests pass. Independent verification reconstructs 60 checkpoints,8 transformed matrices,840 overall values,1,740 group confusion matrices,12,180 group rates,20 accountants,16,686 aggregate rows and 43,740 paired values. The report audit reproduces 6,340 compact-table checks and 70 existing/new cross-intervention seed rows. All 2,764 prior artifacts and both test studies are unchanged. Resume skips 60 models, preserves 514 files and adds no private attempt.

Records: [protocol](results/race_lfr_mlp/protocol.json), [reference gates](results/race_lfr_mlp/reference_validation.json), [independent input audit](results/race_lfr_mlp/downstream_inputs_validation.json), [compact pipeline table](results/race_lfr_mlp/report_assets/pipeline_summary.csv), [all paired/aggregate statistics](results/race_lfr_mlp/aggregate/), [model/accountant audit](results/race_lfr_mlp/validation.json), [report-table audit](results/race_lfr_mlp/delivery_validation.json) and [resume audit](results/race_lfr_mlp/resume_validation.json). Four scientific figures were visually inspected and are supplied as PNG and embedded-font PDF. Checkpoints, row-level scores and transformed private matrices remain local and ignored by Git.

## 18. COMPAS Phase 1 baselines completed December 3

**The new dataset supports unequal DP accuracy losses, but does not show uniformly worse fairness.** With the fixed threshold, DP predicts recorded recidivism less frequently; both TPR and FPR decrease. Sex and Black–White independence/separation gaps become smaller, while accuracy parity and sufficiency have mixed changes. Most of the mean accuracy change relative to Poisson-SGD is already present in the clipping-only control.

### Frozen setting and overall performance

Protocol checkpoint `349a948` was committed/pushed before fitting. All 20 approved models completed: SGD, Poisson-unclipped, Poisson-clipped/no-noise and DP-SGD epsilon approximately 1, each with seeds 42/123/285/2026/2027. The approved 6,172-person cohort and reference-fitted 15 inputs remain unchanged. Training uses 3,086 people, development 617; architecture 15→64→32→1, 20 epochs, lr=0.05, batch=128, momentum=0, C=1, unweighted BCE and threshold=0.5. Checkpoints use the final epoch, with no early stopping or settings search. No EO/LFR, calibration fitting or test performance evaluation ran; Diabetes130 training remains deferred.

| Method | Accuracy (%) | Balanced accuracy (%) | Overall TPR (%) | Overall FPR (%) |
| --- | ---: | ---: | ---: | ---: |
| SGD | 68.10 ± 0.59 | 67.13 ± 0.45 | 56.16 | 21.90 |
| Poisson-SGD | 68.53 ± 0.27 | 67.34 ± 0.38 | 54.02 | 19.35 |
| Poisson + clipping, no noise | 67.33 ± 0.39 | 65.56 ± 0.48 | 45.69 | 14.58 |
| DP-SGD, epsilon≈1 | 67.13 ± 0.50 | 65.39 ± 0.67 | 45.84 | 15.06 |

Values are five-seed means; ± is sample SD, not a confidence interval. The **paired SGD-minus-DP accuracy loss is 0.97 ± 1.02 pp**; one seed has higher DP accuracy than SGD. Relative to Poisson-unclipped, clipping lowers mean accuracy by 1.20 pp. DP is a further 0.19 ± 0.80 pp lower than clipping-only. This is consistent with clipping being an important contributor under C=1; it is not a causal per-step gradient analysis. DP sampling/noise have fresh unpublished randomness, so the DP-versus-control comparison also includes sampling variation.

Overall selection falls 37.50→29.08%, TPR 56.16→45.84% and FPR 21.90→15.06%. ROC-AUC remains similar, 73.43→73.54%, and average precision changes 68.29→68.76%. Ranking performance and accuracy at threshold 0.5 are different quantities; this result motivates later score/threshold diagnostics rather than choosing a new threshold from test data.

![COMPAS controlled baseline comparison](results/compas_baselines/report_assets/baseline_comparison.png)

### Named groups: accuracy losses and absolute rates

| Group | Development n | Actual positive rate (%) | SGD accuracy (%) | DP accuracy (%) | Paired accuracy loss (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Female | 122 | 37.70 | 71.31 | 69.18 | 2.13 ± 2.82 |
| Male | 495 | 47.47 | 67.31 | 66.63 | 0.69 ± 0.78 |
| African-American | 318 | 53.77 | 68.18 | 65.97 | 2.20 ± 1.09 |
| Caucasian | 209 | 36.36 | 67.27 | 67.18 | 0.10 ± 1.74 |

| Group | n (Y+/Y−) | Selection, SGD→DP (%) | TPR, SGD→DP (%) | FPR, SGD→DP (%) |
| --- | --- | --- | --- | --- |
| Female | 122 (46/76) | 20.16→16.39 | 38.70→30.87 | 8.95→7.63 |
| Male | 495 (235/260) | 41.78→32.20 | 59.57→48.77 | 25.69→17.23 |
| African-American | 318 (171/147) | 52.52→41.51 | 69.24→56.96 | 33.06→23.54 |
| Caucasian | 209 (76/133) | 21.05→14.26 | 33.95→24.47 | 13.68→8.42 |

Lower FPR partly offsets lower TPR in accuracy; the groups' different base rates and TPR/FPR changes affect that balance. African-American people have a higher positive-label prevalence and larger TPR decline than Caucasian people here. The African-American group is also larger in this cohort, so these outcomes do not support a rule that the smallest group must lose most. Female participants are underrepresented and have a larger mean accuracy loss, consistent with that aspect of the motivating paper, but with substantial seed variation.

Positive predictions flag recorded recidivism risk. More positive predictions or a higher TPR should not automatically be described as a benefit; reductions in false flags coexist with more missed recorded-positive cases. These are model predictions of recorded outcomes, not an assessment of an individual's worth or a claim that the source labels are free of bias.

All six races remain separate: development n is African-American 318, Caucasian 209, Hispanic 54, Other 28, Asian 5 and Native American 3. Both last groups have only one actual positive; their zero mean accuracy/FPR changes across these methods are not strong evidence of robustness or parity. All 12 race–sex intersections remain audited, including absent combinations and undefined rates. Conditional denominators below 30 are flagged, not silently dropped. [Per-seed group records](results/compas_baselines/aggregate/group_seed_metrics.csv) include all confusion counts, class/prediction denominators and flags; [absolute mean/SD rates](results/compas_baselines/report_assets/absolute_group_rates.csv) include PPV/NPV and valid-seed counts.

![COMPAS paired group changes](results/compas_baselines/report_assets/group_dp_changes.png)

The plot shows DP minus SGD, so a negative accuracy change is a loss and a negative FPR change is fewer false positives. Error bars are paired-seed sample SD. Tiny-race bars retain their support limitations.

### All four fairness notions

Smaller gaps indicate closer parity. Race headlines use the **prespecified African-American/Caucasian comparison**, not the largest gap selected after seeing outcomes. Sex uses both recorded groups. Gaps are calculated within each seed before averaging.

| Attribute | Criterion / desired equality | SGD gap (pp) | DP gap (pp) |
| --- | --- | ---: | ---: |
| Sex | Accuracy parity: equal group accuracy | 4.00 ± 0.93 | 2.55 ± 2.56 |
| Sex | Independence: equal positive-prediction rates | 21.61 ± 2.98 | 15.81 ± 2.11 |
| Sex | Separation: equal TPR and FPR; report the larger gap | 20.88 ± 3.15 | 18.09 ± 4.88 |
| Sex | Binary sufficiency: equal PPV and NPV; report the larger gap | 5.83 ± 1.59 | 6.21 ± 1.69 |
| Black–White | Accuracy parity | 0.91 ± 0.86 | 1.52 ± 0.73 |
| Black–White | Independence | 31.46 ± 3.93 | 27.25 ± 3.84 |
| Black–White | Separation | 35.29 ± 4.61 | 32.49 ± 5.10 |
| Black–White | Binary sufficiency | 11.72 ± 3.52 | 11.67 ± 2.56 |

Closer independence/separation occurs alongside reduced detection rates and uneven accuracy losses. Race accuracy parity worsens, while race sufficiency is almost unchanged in the mean (paired change −0.04 ± 5.51 pp). This is not evidence that every fairness criterion improves or that the differences are statistically established population effects. Full-six-race/intersection conditional gaps remain undefined where a required rate is undefined; the two-group headline is reported separately.

### Relation to our questions and previous datasets

- **RQ1 / Bagdasaryan extension:** unequal group accuracy costs appear again, including larger female than male loss. Fairness deterioration is criterion- and dataset-dependent: the separation gaps shrink here. Sample frequency alone does not explain every group loss.
- **RQ2 / interventions:** COMPAS EO/LFR has not run. These baselines establish the controls and group support needed to review that stage. A reduced baseline gap does not remove the remaining absolute Black–White TPR/FPR differences.
- **RQ3 / parameters:** this COMPAS study uses epsilon≈1/C=1 only, so it establishes no COMPAS epsilon trend or clipping-norm optimum. Its clipping-only control motivates a separately reviewed norm sweep.
- **Across datasets:** clipping-only tracks DP fairly closely again. In contrast to the original Employment pattern, COMPAS DP lowers rather than raises positive-prediction rates. Target meaning, class/group base rates, features, sample size and optimization differ. COMPAS has 3,086 training people rather than the much larger Census cohorts, batch 128 and its own noise/delta schedule; equal nominal epsilon does not make these otherwise identical experiments. These are possible explanations, not isolated causal findings.

### Audit, accounting and remaining scope

All 91 tests passed before fitting. Independent verification reconstructs **20 checkpoints, 12,340 scores, 400 group confusion matrices, five RDP accountants and 3,210 paired values**, plus aggregate mean/sample-SD/valid-count and report tables. All **3,312 prior result/cache/model artifacts** are unchanged. Both figures were inspected. Resume skips all 20 completed models and preserves 105 run files, retaining exactly five private attempts and adding zero training steps.

Each private model achieves epsilon **0.9999148774** at delta **1/30,860≈3.24044e-5**, sigma **3.5302734375**, q **0.04**, **500 steps**, expected-batch normalizer **123**, C **1**. Clipped/no-noise controls are non-private. The five COMPAS releases have conservative basic composition epsilon **4.9995743868**, delta **1.6202203500e-4**. The cumulative ledger retains 103 prior private models, giving 108 total attempts/models and summed bounds epsilon 217.9513323040/delta 2.4275126166e-4. This joint-release sum is conservative across different populations, not a statement that every prior person incurs every dataset's cost. Fixed public auxiliary assumptions and nonprivate descriptive/control releases prevent an end-to-end repository privacy claim. No private RNG state is exported.

Records: [frozen protocol](results/compas_baselines/protocol.json), [compact method/fairness table](results/compas_baselines/report_assets/report_summary.csv), [all seed/paired/group tables](results/compas_baselines/aggregate/), [core audit](results/compas_baselines/validation.json), [report audit](results/compas_baselines/delivery_validation.json), [resume audit](results/compas_baselines/resume_validation.json) and [privacy composition](results/compas_baselines/aggregate/privacy_composition.json). COMPAS calibration/test performance, interventions and clipping sweeps remain unrun. Diabetes130 is prepared but untrained. Review the next setting before starting another stage.

## 19. COMPAS Phase 2 clipping sensitivity completed December 3

**The clipping norm changes utility substantially even when privacy stays fixed.** C=2 has the highest mean DP accuracy in the approved grid; C=0.5 predicts very few positives and has poor accuracy/recall despite smaller independence/separation gaps. Increasing C further to 5 does not improve accuracy further. No norm improves every fairness criterion.

### Approved setup and utility results

Protocol checkpoint `c8e45f6` was committed/pushed before fitting. The full grid is C={0.5,1,2,5} at epsilon≈1, with clipping-only/no-noise and DP-SGD, seeds 42/123/285/2026/2027. Reuse 20 original Phase 1 checkpoints, including C=1 and SGD/unclipped references; train 30 new models/15 private releases at C=0.5/2/5. Data, 15→64→32→1 MLP, 20 epochs, lr 0.05, batch 128, momentum 0, unweighted BCE, threshold 0.5 and fixed final epoch remain unchanged. Evaluate the same 617 development people only. No EO/LFR/calibration/test performance evaluation or Diabetes130 training is included.

| C | Clipping-only accuracy (%) | DP accuracy (%) | DP minus clipping accuracy (pp) |
| --- | ---: | ---: | ---: |
| 0.5 | 59.00 ± 2.34 | 59.06 ± 2.42 | +0.06 ± 0.34 |
| 1 | 67.33 ± 0.39 | 67.13 ± 0.50 | -0.19 ± 0.80 |
| 2 | 68.69 ± 0.76 | 68.36 ± 0.40 | -0.32 ± 0.55 |
| 5 | 68.33 ± 0.48 | 67.81 ± 0.34 | -0.52 ± 0.53 |

Values are mean ± sample SD over five matched initialization seeds on one split, not confidence intervals. SGD remains 68.10 ± 0.59% and Poisson-unclipped 68.53 ± 0.27%. Paired DP accuracy changes relative to C=1 are **+1.23 ± 0.73 pp at C=2**, +0.68 ± 0.31 pp at C=5 and -8.07 ± 2.40 pp at C=0.5. C=2 is a development candidate, not a proven population optimum or a test-selected setting.

Clipping-only tracks the large C=0.5→C=2 utility recovery. Both clipping-only and DP peak at C=2 in these means, so C=5's lower accuracy cannot be attributed solely to Gaussian noise. DP-versus-clipping differences also contain fresh private sampling/noise variation; these are controlled empirical comparisons, not exact causal decompositions.

![COMPAS clipping sensitivity](results/compas_clipping/report_assets/clipping_comparison.png)

The dashed lines are unchanged SGD/unclipped means. C=0.5's low error rates partly reflect very infrequent positive decisions; read the accuracy and recall alongside the fairness gaps.

### All four fairness criteria at fixed epsilon

All gaps below are in pp, smaller meaning closer parity. Accuracy parity compares accuracy; independence compares positive-prediction rates; separation is the larger TPR/FPR gap; binary sufficiency is the larger PPV/NPV gap. Gaps are calculated within each seed before averaging. Sex uses both original groups; race headlines are the prespecified African-American/Caucasian comparison.

**Sex-target audit, DP models:**

| C | Accuracy parity gap | Independence | Separation | Binary sufficiency |
| --- | ---: | ---: | ---: | ---: |
| 0.5 | 4.65 ± 1.69 | 5.49 ± 3.02 | 10.20 ± 4.21 | 38.21 ± 35.86 |
| 1 | 2.55 ± 2.56 | 15.81 ± 2.11 | 18.09 ± 4.88 | 6.21 ± 1.69 |
| 2 | 2.86 ± 1.08 | 18.21 ± 1.45 | 18.40 ± 3.14 | 4.14 ± 1.05 |
| 5 | 2.03 ± 2.26 | 18.72 ± 11.02 | 20.26 ± 13.95 | 7.62 ± 3.04 |

**Black–White audit, DP models:**

| C | Accuracy parity gap | Independence | Separation | Binary sufficiency |
| --- | ---: | ---: | ---: | ---: |
| 0.5 | 10.13 ± 2.86 | 11.68 ± 5.40 | 16.78 ± 7.20 | 17.70 ± 5.26 † (3/5) |
| 1 | 1.52 ± 0.73 | 27.25 ± 3.84 | 32.49 ± 5.10 | 11.67 ± 2.56 |
| 2 | 1.43 ± 0.88 | 29.59 ± 6.69 | 32.66 ± 8.59 | 11.21 ± 1.73 |
| 5 | 2.01 ± 1.76 | 28.56 ± 7.46 | 29.04 ± 9.82 | 9.27 ± 2.16 |

† At C=0.5, only three race-sufficiency values are defined. Caucasian predicted-positive counts are zero for seeds 123/2027, making PPV and hence the strict two-group sufficiency gap undefined. The reported mean/SD uses the three valid seeds; two missing values are not replaced by zero. Sex sufficiency at C=0.5 also varies greatly because positive predictions are scarce. Every compact table exports valid-seed counts and class/prediction support flags.

C=1→C=2 improves accuracy but raises mean sex independence 15.81→18.21 pp and race independence 27.25→29.59 pp. Mean separation changes little (sex 18.09→18.40; race 32.49→32.66), while sex sufficiency falls 6.21→4.14 pp. At C=5, race separation is lower in the mean 29.03 pp but seed SD is 9.82 pp, and sex separation has SD 13.95 pp. These mixed and variable effects do not establish a universally best or uniformly fairer norm.

![All fairness criteria versus clipping norm](results/compas_clipping/report_assets/fairness_by_norm.png)

The C=0.5 race-sufficiency point uses 3/5 valid seeds. Other headline gaps use 5/5. Error bars are sample SD, not population confidence intervals. Full-six-race/intersection gaps remain undefined when a necessary rate is undefined; no group is silently removed to create a complete gap.

### Named groups and the recovered accuracy

| Group | n | Accuracy C=1→C=2 (%) | TPR C=1→C=2 (%) | FPR C=1→C=2 (%) |
| --- | ---: | ---: | ---: | ---: |
| Female | 122 | 69.18→70.66 | 30.87→39.13 | 7.63→10.26 |
| Male | 495 | 66.63→67.80 | 48.77→57.53 | 17.23→22.92 |
| African-American | 318 | 65.97→67.61 | 56.96→66.08 | 23.54→30.61 |
| Caucasian | 209 | 67.18→67.85 | 24.47→33.42 | 8.42→12.48 |

All four displayed groups improve mean accuracy from C=1 to C=2, alongside increased TPR and FPR. African-American accuracy increases 1.64 pp and Caucasian 0.67 pp; their FPR increases are 7.07 and 4.06 pp. This illustrates the different error burdens hidden by the overall accuracy gain. Against ordinary SGD rather than C=1, C=2 DP still has a 0.57 pp mean accuracy loss for African-American people and a 0.57 pp mean gain for Caucasian people; a slightly higher overall mean does not eliminate unequal group effects.

The [200-row absolute group table](results/compas_clipping/report_assets/absolute_group_rates.csv) gives every condition, all six races, both sexes and all 12 intersections, including PPV/NPV, class counts, minimum prediction counts, valid-seed counts and support warnings. [Group-paired changes](results/compas_clipping/aggregate/group_paired_mean_std.csv) give source-paired mean/SD versus SGD, versus C=1 and DP versus clipping. Smaller groups are retained, not merged or reweighted.

### Score and threshold diagnosis

| C | Selection (%) | TPR (%) | FPR (%) | ROC-AUC (%) |
| --- | ---: | ---: | ---: | ---: |
| 0.5 | 7.52 | 13.31 | 2.68 | 72.81 |
| 1 | 29.08 | 45.84 | 15.06 | 73.54 |
| 2 | 35.75 | 54.52 | 20.06 | 73.45 |
| 5 | 36.82 | 55.09 | 21.55 | 73.14 |

ROC-AUC remains around 73%, while decisions at threshold 0.5 change much more. At C=0.5,92.48% of predictions are negative, overall TPR is 13.31% and balanced accuracy is 55.32%. Smaller independence/separation gaps therefore coexist with a largely negative decision rule and weak utility. C=2 raises recall but also false positives. This is an operating-point/optimization observation, not proof of score miscalibration or a justification for choosing a threshold from test data. No threshold search was performed.

![ROC and fixed-threshold diagnostics](results/compas_clipping/report_assets/score_diagnostics.png)

The [label/group score quantiles](results/compas_clipping/aggregate/score_quantiles_by_label.csv) retain mean/quantiles and threshold-crossing rates for both true labels, with low-support flags. [ROC curves](results/compas_clipping/aggregate/roc_curve_seed.csv) retain each seed. Fixed 20-epoch training may interact with clipping-limited update sizes; the sweep does not establish converged optima or separate every optimization effect.

### Research questions, auditing and accounting

For **RQ1**, the accuracy/group costs depend on clipping choice; C=1's disparity pattern is not a universal DP penalty. For **RQ3**, substantial changes occur at the same epsilon/delta, reinforcing that privacy budget alone does not specify the utility/fairness trade-off. Increasing C changes retained gradients and absolute noise together; absolute noise size alone cannot explain performance. This sweep establishes no COMPAS epsilon trend. For **RQ2**, COMPAS EO/LFR remains unrun; C=2 and the original C=1 reference can be reviewed before choosing intervention settings. Across tasks, the clipping-only controls again help explain DP losses, but the best observed norm and fairness responses differ.

All 96 tests passed before fitting. Core/delivery audits reconstruct 50 unique checkpoints, 30,850 probabilities, 1,000 group confusion matrices and 20 RDP accountants (15 new/5 reused), verify 18,905 paired values, 16,713 aggregate statistics, 8,100 score diagnostics, 10,100 ROC values and 5,340 compact-report values. All 3,440 earlier result/cache/model files remain unchanged. Three figures were inspected. Resume skips 30 models and preserves 165 completed run files, retaining exactly 15 new private attempts with no retry or extra training step.

Every private model achieves epsilon 0.9999148774 at delta 1/30,860≈3.24044e-5, sigma 3.5302734375, q 0.04,500 steps, expected normalizer 123. Gaussian sum SD is sigma×C:1.76514/3.53027/7.06055/17.65137 for C=0.5/1/2/5; per-model privacy does not change. The 15 new releases add conservative basic composition epsilon 14.9987231603/delta 4.8606610499e-4. The ledger retains 108 prior models/attempts, giving 123 total and joint sums epsilon 232.9500554643/delta 7.2881736665e-4. Reused models are not charged again. The cross-population sum is conservative, not every person's actual cost; public-auxiliary assumptions and nonprivate audits/controls prevent an end-to-end repository privacy claim. Private RNG state is not exported.

Records: [frozen protocol](results/compas_clipping/protocol.json), [compact summary](results/compas_clipping/report_assets/report_summary.csv), [all group/paired/score tables](results/compas_clipping/aggregate/), [core audit](results/compas_clipping/validation.json), [report audit](results/compas_clipping/delivery_validation.json), [resume audit](results/compas_clipping/resume_validation.json) and [privacy ledger](results/compas_clipping/aggregate/privacy_composition.json). COMPAS test performance, interventions and Diabetes130 training remain deferred. Review the next settings before another fitting stage.

## 20. COMPAS equalized-odds comparison completed December 4

**EO substantially improves the targeted development separation gaps, with accuracy and group-error costs.** It achieves calibration equality to numerical tolerance, but residual gaps remain on different people. Improving separation does not improve every fairness definition: targeted binary sufficiency worsens markedly in this comparison. C=2's original accuracy advantage also does not persist equally under each intervention.

### Approved experiment and primary DP results

Protocol `ec130d0` was committed/pushed before fitting. Reuse 30 saved checkpoints: SGD/Poisson-unclipped plus clipping-only/DP epsilon≈1 at C=1/C=2, seeds 42/123/285/2026/2027. Fit 60 separate sex/race EO rules and 30 group-blind accuracy-threshold controls on 617 calibration people; evaluate 617 development people. Fairlearn 0.15.0 uses accuracy objective, grid 1000, flipFalse and prefitTrue. Original task remains recorded two-year recidivism, Y=1. No MLP is retrained; LFR, final test evaluation and Diabetes130 training remain deferred as approved.

| C | Rule | Accuracy (%) | Sex separation (pp) | Black–White separation (pp) |
| --- | --- | ---: | ---: | ---: |
| 1 | Original threshold 0.5 | 67.13 ± 0.50 | 18.09 ± 4.88 | 32.49 ± 5.10 |
| 1 | Global threshold control | 68.10 ± 0.66 | 14.32 ± 2.20 | 31.17 ± 4.71 |
| 1 | Sex EO | 66.75 ± 0.88 | 4.11 ± 1.65 | 29.82 ± 4.93 |
| 1 | Race EO | 65.26 ± 0.64 | 13.46 ± 2.79 | 8.24 ± 4.96 |
| 2 | Original threshold 0.5 | 68.36 ± 0.40 | 18.40 ± 3.14 | 32.66 ± 8.59 |
| 2 | Global threshold control | 68.49 ± 0.39 | 17.88 ± 2.38 | 31.14 ± 7.20 |
| 2 | Sex EO | 66.55 ± 0.74 | 5.07 ± 1.02 | 30.30 ± 3.32 |
| 2 | Race EO | 65.94 ± 0.56 | 15.34 ± 2.23 | 9.83 ± 2.14 |

These are five-seed means ± sample SD, not confidence intervals. EO uses expected randomized decision counts, not a hard threshold on its decision probabilities. PPV/NPV are ratios of expected counts. Sex EO targets both original sexes; race EO targets the prespecified African-American/Caucasian pair. Other races retain original decisions in the race variant, and all people stay in overall/group/intersection audits.

![COMPAS EO accuracy and separation](results/compas_eo/report_assets/dp_EO_comparison.png)

At C=2, sex separation falls 18.40→5.07 pp and race separation 32.66→9.83 pp under the corresponding targeted rule. Accuracy falls 68.36→66.55% for sex EO and 68.36→65.94% for race EO. These outcomes mitigate specific disparities rather than establish a uniformly better classifier.

### Accuracy costs and the threshold control

| C | Intervention | Accuracy cost vs original (pp) | Cost vs global control (pp) |
| --- | --- | ---: | ---: |
| 1 | Sex EO | 0.38 ± 1.23 | 1.35 ± 0.76 |
| 1 | Race EO | 1.87 ± 0.99 | 2.84 ± 0.68 |
| 2 | Sex EO | 1.81 ± 0.76 | 1.94 ± 0.92 |
| 2 | Race EO | 2.43 ± 0.77 | 2.56 ± 0.90 |

Costs are original/control accuracy minus EO accuracy, paired within model seed before averaging. At C=1 the group-blind calibration threshold alone raises development accuracy 67.13→68.10%; the apparent sex-EO cost is therefore larger versus that control than versus threshold 0.5. At C=2 the global control is 68.49% versus original 68.36%, while sex/race EO cost 1.94/2.56 pp relative to the control. A fairness intervention should not be credited with ordinary threshold calibration effects.

C=2 improves original DP accuracy over C=1 by 1.23 pp, but sex-EO accuracy is slightly lower at C=2 (66.55 versus 66.75%). Race-EO accuracy is higher at C=2 (65.94 versus 65.26%) with a larger mean race separation residual (9.83 versus 8.24 pp). The [C=2-minus-C=1 paired results](results/compas_eo/aggregate/overall_paired_mean_std.csv) preserve the uncertainty of these comparisons; choosing C from raw accuracy alone does not determine the postprocessed trade-off.

### Named-group outcomes at DP C=2

| Targeted rule / group | n | Accuracy original→EO (%) | TPR original→EO (%) | FPR original→EO (%) |
| --- | ---: | ---: | ---: | ---: |
| Sex EO / Female | 122 | 70.66→69.00 | 39.13→46.72 | 10.26→17.51 |
| Sex EO / Male | 495 | 67.80→65.95 | 57.53→43.47 | 22.92→13.74 |
| Race EO / African-American | 318 | 67.61→66.24 | 66.08→61.87 | 30.61→28.68 |
| Race EO / Caucasian | 209 | 67.85→62.77 | 33.42→65.01 | 12.48→38.51 |

For race EO, Caucasian FPR rises 12.48→38.51% and accuracy falls 67.85→62.77% (paired loss 5.08±2.48 pp), while African-American FPR falls 30.61→28.68% and accuracy falls 67.61→66.24% (loss 1.37±1.63 pp). TPR increases sharply for Caucasian people and decreases for African-American people. Lowering a disparity can redistribute errors and costs substantially.

For sex EO, Female FPR rises 10.26→17.51% while Male FPR falls 22.92→13.74%; Female TPR rises 39.13→46.72% while Male TPR falls 57.53→43.47%. Both groups lose mean accuracy. Since positive predictions flag recorded recidivism risk, a higher TPR or selection rate is not automatically a benefit; false flags, missed positives and predictive values must be interpreted together.

![Paired EO group effects](results/compas_eo/report_assets/group_EO_changes.png)

Bars show changes versus the same saved model's original decisions, with sample SD across five seeds. The [960-row absolute group table](results/compas_eo/report_assets/absolute_group_rates.csv) includes every calibration/development condition, all six races, both sexes and 12 intersections, PPV/NPV, support flags and valid counts. The [group-paired table](results/compas_eo/aggregate/group_paired_mean_std.csv) includes before/after costs and cross-C comparisons. Smaller groups were retained without merging; their conditional rates may be undefined or unstable.

### All four fairness definitions at DP C=2

Five-seed mean gaps below are pp; smaller means closer parity. Accuracy parity compares group accuracy; independence compares selection rates; separation is the larger TPR/FPR gap; binary sufficiency is the larger PPV/NPV gap. Every gap is calculated per seed before averaging, so it need not equal a gap reconstructed from averaged rates. All displayed headline values have 5/5 valid seeds; sample SD/counts are in the compact CSV.

| Attribute | Criterion | Original | Global control | Sex EO | Race EO |
| --- | --- | ---: | ---: | ---: | ---: |
| Sex | Accuracy parity | 2.86 | 3.31 | 3.05 | 5.38 |
| Sex | Independence | 18.21 | 18.25 | 1.11 | 16.61 |
| Sex | Separation | 18.40 | 17.88 | 5.07 | 15.34 |
| Sex | Binary sufficiency | 4.14 | 4.61 | 12.88 | 6.98 |
| Black–White | Accuracy parity | 1.43 | 0.98 | 2.91 | 3.47 |
| Black–White | Independence | 29.59 | 28.70 | 26.63 | 1.61 |
| Black–White | Separation | 32.66 | 31.14 | 30.30 | 9.83 |
| Black–White | Binary sufficiency | 11.21 | 10.35 | 9.29 | 22.32 |

Targeted separation and independence improve greatly, but sex-EO sex sufficiency rises 4.14→12.88 pp, and race-EO race sufficiency 11.21→22.32 pp. Accuracy parity also worsens for both corresponding targets. The two EO variants target one protected attribute at a time; they do not jointly equalize sex, race and intersections, nor promise predictive parity.

### Calibration equality versus development generalization

All 60 EO fits equalize their calibration TPR/FPR to numerical tolerance (<1e-8 in rate units). Development residuals remain:4.11/5.07 pp for DP sex EO at C=1/C=2 and 8.24/9.83 pp for race EO. Zero in-sample EO gaps are not a guarantee of zero gaps on a fresh sample.

Calibration support is modest: Female/Male n 124/493 with 42/239 positives; African-American/Caucasian n 331/203 with 166/87 positives. Finite calibration support and different sampled conditional score distributions are possible reasons for residual gaps; this experiment does not isolate a causal explanation. Five model seeds share the same calibration split, so their SD does not cover calibration/population sampling uncertainty.

| Saved model | Original accuracy (%) | Sex EO accuracy (%) | Race EO accuracy (%) | Sex EO target gap (pp) | Race EO target gap (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| SGD | 68.10 | 66.83 | 64.78 | 2.94 | 8.09 |
| Poisson-unclipped | 68.53 | 66.78 | 65.02 | 2.65 | 9.05 |
| Clipped C=1 | 67.33 | 67.01 | 65.29 | 4.09 | 7.74 |
| DP C=1 | 67.13 | 66.75 | 65.26 | 4.11 | 8.24 |
| Clipped C=2 | 68.69 | 67.13 | 65.41 | 4.33 | 9.57 |
| DP C=2 | 68.36 | 66.55 | 65.94 | 5.07 | 9.83 |

The same pattern appears for nonprivate SGD and Poisson controls, so residual EO generalization gaps are not uniquely caused by DP. All other-race decisions remain original in race EO:83 calibration and 90 development people per checkpoint. No EO guarantee is made for these fallback groups, but their outcomes remain in reported overall metrics and audits.

![Calibration and development parity](results/compas_eo/report_assets/calibration_development_parity.png)

The calibration EO bars are zero to numerical precision; development bars are measured outcomes. Global threshold controls and both protected-attribute audits distinguish general calibration gains, targeted fairness gains and cross-attribute effects.

### Research questions, privacy and completed checks

For **RQ2**, postprocessing mitigates DP separation disparities at both C=1 and C=2, but costs accuracy and may worsen binary sufficiency or redistribute group errors. It also helps nonprivate baselines, so it is a general constraint intervention rather than a DP-specific repair. For **RQ1**, the observed fairness cost is criterion-specific; per-group harm must be assessed from absolute rates alongside gaps. For **RQ3**, the interaction with clipping matters: the original C=2 accuracy gain is partly reduced or reversed after EO. This stage varies no epsilon, so it establishes no new epsilon trend. LFR remains the next separately reviewed method, with the existing representation-only controls and public stability lessons to inform its pilot.

All 101 tests passed before fitting. Independent core/delivery audits reconstruct 30 saved models, 37,020 scores and 148,080 decision probabilities; verify 4,800 expected group confusion matrices, 60 calibration equalities, 30 brute-force global threshold optima, 74,860 paired values, 70,260 aggregate statistics and 25,344 compact-report cells. All 3,627 earlier result/cache/model artifacts remain unchanged. The 5,190 unsupported-race decisions across both splits/source models match originals exactly. Three figures were inspected. Resume skips all 30 postprocessing tasks and preserves 180 run files, with zero additional EO fits, threshold fits or private releases.

Under the existing fixed-public-calibration assumption, these rules are postprocessing of existing private models and add **zero private training releases**. The 123-model/attempt ledger and its epsilon/delta bounds remain byte-for-byte unchanged. Nonprivate baselines/controls and descriptive audits remain nonprivate; this is not an end-to-end repository DP claim. Group membership is required to apply group-specific rules. No new MLP, LFR, test performance evaluation or Diabetes130 model is included.

Records: [frozen protocol](results/compas_eo/protocol.json), [compact summary](results/compas_eo/report_assets/report_summary.csv), [absolute group rates](results/compas_eo/report_assets/absolute_group_rates.csv), [all paired/calibration tables](results/compas_eo/aggregate/), [core audit](results/compas_eo/validation.json), [report audit](results/compas_eo/delivery_validation.json), [resume audit](results/compas_eo/resume_validation.json) and [unchanged-ledger record](results/compas_eo/aggregate/privacy_accounting.json). Review EO outcomes before selecting sex/race LFR pilot settings; the original final-test reservation remains in place.

## 21. COMPAS LFR reference-only pilot (completed December 4)

**Status:** all 12 approved fits are complete and independently audited; 10/12 pass every prespecified quality check. No fit collapsed. Two race fits fail the holdout log-loss check and remain visible below. This is a single-initialization public-reference pilot of LFR's internal predictor. It does **not** establish downstream MLP or DP-SGD performance, and these values must not be mixed with the earlier five-seed development tables.

**Setup:** separate sex and African-American/Caucasian race objectives; K=5/10 prototypes, weights 0/1/10, source seed 42, Ax=0.01/Ay=1. Each positive weight warm-starts from the same matched weight-0 fit. L-BFGS-B caps are 2,000 iterations/10,000 evaluations. A common sex-by-Y-stratified seed-285 split uses 493 of the original 617 reference examples for fitting and 124 for holdout checks. Sex uses all fitting examples; race uses 422 target-group fitting examples and evaluates its main comparison on 106 target holdout examples. All six races retain native labels, receive the same pointwise transform and remain audited; other races do not enter the race objective. Original Y and 15 encoded features are unchanged. The inherited encoder was fitted on the full original reference set; only LFR objective fitting/labels are held out here.

**How to read the tables:** weight 0 is representation compression without a fairness penalty, not the original-feature SGD baseline. Increasing the weight encourages similar average prototype membership across the two target groups. This does not guarantee equal prediction or error rates on holdout data. Accuracy/AUC measure utility; all four gap columns are in pp, with smaller gaps indicating closer parity. Separation=max(TPR gap,FPR gap), binary sufficiency=max(PPV gap,NPV gap). There are no seed SDs or confidence intervals: the pilot has one initialization and one small holdout.

**Sex target: Female versus Male, all 124 holdout people.**

| K | Weight | Accuracy (%) | AUC | Accuracy gap | Independence | Separation | Sufficiency | Quality |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 0 | 67.74 | 0.736 | 16.48 | 30.53 | 32.00 | 35.56 | Pass |
| 5 | 1 | 68.55 | 0.741 | 25.20 | 12.09 | 24.12 | 26.39 | Pass |
| 5 | 10 | 68.55 | 0.737 | 25.20 | 17.74 | 28.00 | 35.00 | Pass |
| 10 | 0 | 66.94 | 0.738 | 12.64 | 34.38 | 32.00 | 35.56 | Pass |
| 10 | 1 | 70.16 | 0.746 | 23.16 | 21.82 | 30.00 | 34.09 | Pass |
| 10 | 10 | 69.35 | 0.729 | 29.04 | 17.97 | 32.00 | 36.36 | Pass |

Sex K=5/weight 1 reduces independence from 30.53 to 12.09 pp and separation from 32.00 to 24.12 pp, with accuracy 67.74 to 68.55%. However, the accuracy gap grows from 16.48 to 25.20 pp. K=10/weight 1 gives higher accuracy (70.16%) but a larger independence gap (21.82 pp). Weight 10 is not uniformly better than weight 1: optimization and thresholded holdout rates need not vary monotonically with the fairness weight.

**Race target: African-American versus Caucasian, 106 targeted holdout people.** These accuracy values use the target pair, not all 124 people.

| K | Weight | Accuracy (%) | AUC | Accuracy gap | Independence | Separation | Sufficiency | Quality |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 0 | 67.92 | 0.712 | 2.90 | 45.94 | 45.11 | 23.68 | Pass |
| 5 | 1 | 61.32 | 0.660 | 8.48 | 5.14 | 26.99 | 51.96 | BCE flag |
| 5 | 10 | 58.49 | 0.656 | 7.32 | 1.67 | 15.06 | 41.08 | Pass |
| 10 | 0 | 67.92 | 0.721 | 0.94 | 49.78 | 54.89 | 31.50 | Pass |
| 10 | 1 | 62.26 | 0.686 | 6.30 | 14.71 | 20.30 | 42.13 | Pass |
| 10 | 10 | 57.55 | 0.632 | 9.71 | 4.93 | 15.91 | 47.25 | BCE flag |

Race K=10/weight 1 reduces independence 49.78 to 14.71 pp and separation 54.89 to 20.30 pp, while target-pair accuracy falls 67.92 to 62.26% and sufficiency worsens 31.50 to 42.13 pp. On all 124 holdout people, accuracy falls 68.55 to 62.90%. K=5/weight 10 gets closer prediction-rate parity (1.67 pp), with lower target accuracy (58.49%) and worse sufficiency than its control. Thus the strongest independence result is not an across-metric improvement.

**Named-group interpretation: sex K=5, weights 0 versus 1.** All rates below are percentages.

| Group | Weight | n (Y=1 / Y=0) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Female | 0 | 26 (9 / 17) | 80.77 | 15.38 | 44.44 | 0.00 | 100.00 | 77.27 |
| Male | 0 | 98 (48 / 50) | 64.29 | 45.92 | 60.42 | 32.00 | 64.44 | 64.15 |
| Female | 1 | 26 (9 / 17) | 88.46 | 30.77 | 77.78 | 5.88 | 87.50 | 88.89 |
| Male | 1 | 98 (48 / 50) | 63.27 | 42.86 | 56.25 | 30.00 | 64.29 | 62.50 |

Female accuracy rises 80.77 to 88.46%, while Male accuracy falls 64.29 to 63.27%; the resulting larger accuracy gap coexists with a smaller prediction-rate gap. Female TPR is based on only nine actual positives, and FPR on 17 negatives: one changed decision can shift a rate substantially. A reduction in one disparity cannot establish that every group or fairness definition improved.

**Named-group interpretation: race K=10, weights 0 versus 1.** All rates below are percentages.

| Group | Weight | n (Y=1 / Y=0) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| African-American | 0 | 60 (38 / 22) | 68.33 | 65.00 | 76.32 | 45.45 | 74.36 | 57.14 |
| Caucasian | 0 | 46 (14 / 32) | 67.39 | 15.22 | 21.43 | 12.50 | 42.86 | 71.79 |
| African-American | 1 | 60 (38 / 22) | 65.00 | 51.67 | 63.16 | 31.82 | 77.42 | 51.72 |
| Caucasian | 1 | 46 (14 / 32) | 58.70 | 36.96 | 42.86 | 34.38 | 35.29 | 72.41 |

African-American selection/TPR/FPR decrease, while Caucasian selection/TPR/FPR increase. Caucasian FPR rises 12.50 to 34.38% and accuracy falls 67.39 to 58.70%; African-American accuracy falls 68.33 to 65.00%. This resembles the error-redistribution trade-off seen with COMPAS race EO, although these are different predictors and evaluation partitions, so the magnitudes are not directly comparable. Y=1 means recorded recidivism; a higher positive rate is not automatically favorable.

**Quality and limitations.** Race K=5/weight 1 has holdout BCE 0.695623 and race K=10/weight 10 has BCE 0.710937, both worse than the fit-prevalence constant's 0.694337. These two quality failures are preserved, with no retries or altered thresholds. Every fit has informative scores and noncollapsed reconstructions; all 12 optimizers report successful stopping and no cap is reached. The four weight-0 controls meet projected-gradient tolerance; the eight positive-weight fits stop on relative objective reduction and do **not** meet that gradient tolerance. Successful stopping therefore does not prove stationarity/global optimality. Holdout n is Female/Male 26/98 and African-American/Caucasian 60/46; Asian/Hispanic/Native American/Other have 1/11/1/5 people. Keep low-denominator warnings and undefined rates, rather than reporting tiny-group estimates as reliable evidence.

![COMPAS LFR pilot utility and targeted fairness](results/compas_lfr_pilot/report_assets/pilot_utility_fairness.png)

![COMPAS LFR named-group rates](results/compas_lfr_pilot/report_assets/pilot_group_rates.png)

**Audit/delivery:** 106 tests pass before fitting. Independent reconstruction verifies 12 parameter maps, 14,274 saved scores, 960 native-group confusion matrices, 2,880 membership entries, 288 objective components, eight matched warm starts, 124 quality checks, 4,288 paired values, 56,784 aggregate cells and 1,896 report values. All 3,828 preceding result artifacts are unchanged. Both plots were inspected. Resume skips all 12 fits, preserves 120 run files and executes no optimizer. The 123-model/attempt privacy ledger is unchanged: zero new private training releases under the existing public-reference assumption. COMPAS test/development/calibration records were not evaluated; no MLP, full-reference LFR refit or Diabetes130 model was trained.

**Connection to the research questions and recommended next step:** this pilot supports the possibility that representation interventions trade prediction-rate/separation gaps against accuracy and predictive parity; it does not yet answer whether LFR mitigates DP-SGD's group losses. Before any private comparison, consider a separately approved initialization-stability check of two candidates with matched controls: sex K=5/weights 0 and 1, race K=10/weights 0 and 1. Reuse source 42 and add 123/285, on the same fixed reference split/objective/limits: eight new public fits. This is a proposal, not an approved or completed experiment. Then review full-reference quality and the downstream five-seed model grid separately. Preserve the report deadline and all deferred datasets/extensions.

Sources: [frozen protocol](results/compas_lfr_pilot/protocol.json), [all 24 population/setting summary rows](results/compas_lfr_pilot/report_assets/pilot_summary.csv), [absolute rates for all groups](results/compas_lfr_pilot/report_assets/absolute_group_rates.csv), [paired group changes](results/compas_lfr_pilot/aggregate/paired_group_changes.csv), [quality flags](results/compas_lfr_pilot/aggregate/quality_checks.csv), [independent audit](results/compas_lfr_pilot/delivery_validation.json), [resume audit](results/compas_lfr_pilot/resume_validation.json).

## 22. COMPAS LFR initialization stability (completed December 4)

**Status:** all eight approved additional reference-only fits are complete and audited. Together with four reused seed-42 fits, all **12 selected candidate outcomes pass every prespecified quality check**. COMPAS now has 20 distinct public LFR fits: the original 12-fit pilot plus eight new fits. The original pilot's two BCE failures remain unchanged in Section 21; they are not among these prespecified stability candidates. No fits were retried, removed or replaced.

**What changed:** initialization seeds 123/285 were added for sex K=5 and race K=10, weights 0/1. Keep the same common reference split (493 fit/124 holdout; race target 422 fit/106 holdout), encoding, labels, native groups, objective, quality gates and optimization limits. Each weight-1 fit warm-starts from its own target/seed weight-0 fit. Seed 42 is reused from the immutable pilot. This checks sensitivity to initialization, not new data splits or downstream MLP seeds. Mean ± sample SD below uses all three initializations 42/123/285 on one fixed small reference holdout, with all quality outcomes retained. It is not a population confidence interval.

**Targeted utility and all four fairness criteria.** Sex uses all 124 holdout people; race uses 106 African-American/Caucasian people. Accuracy is in %, AUC on its 0-1 scale, and gaps in pp (smaller indicates closer parity). Gaps are calculated separately for each seed before averaging; do not calculate them from averaged group rates. All tabled headline rates/gaps have 3/3 valid initializations.

| Target / K | Weight | Accuracy (%) | AUC | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sex / 5 | 0 | 67.20 ± 0.93 | 0.737 ± 0.005 | 15.54 ± 1.63 | 32.84 ± 2.44 | 33.33 ± 1.15 | 36.23 ± 0.70 |
| Sex / 5 | 1 | 68.01 ± 1.68 | 0.737 ± 0.010 | 24.25 ± 0.91 | 16.27 ± 5.76 | 26.75 ± 4.55 | 28.60 ± 6.15 |
| Race / 10 | 0 | 67.92 ± 0.00 | 0.721 ± 0.000 | 1.59 ± 1.13 | 49.95 ± 0.29 | 54.01 ± 1.52 | 28.90 ± 4.51 |
| Race / 10 | 1 | 61.95 ± 0.54 | 0.685 ± 0.003 | 5.75 ± 3.05 | 14.93 ± 6.85 | 18.80 ± 5.06 | 40.19 ± 3.61 |

**Main observations:** sex-targeted LFR consistently reduces independence/separation gaps, but its accuracy effect varies: paired mean change +0.81 ± 2.42 pp. Mean accuracy-gap growth is +8.71 ± 1.81 pp, despite better prediction-rate parity, and binary sufficiency improves on average. Race-targeted LFR consistently reduces independence/separation, but paired target accuracy falls 5.97 ± 0.54 pp and race sufficiency worsens 11.30 ± 0.92 pp. On all 124 people, race-LFR accuracy falls 68.55 ± 0.00% to 63.17 ± 0.47%. Therefore neither intervention is an improvement on every fairness definition, and the small positive sex accuracy mean should not be presented as a reliable accuracy gain.

**Same-seed changes before averaging.** Change columns are pp, weight 1 minus its matched weight-0 control. Negative fairness-gap changes indicate smaller gaps.

| Target | Source seed | Control accuracy (%) | Weight-1 accuracy (%) | Accuracy change | Independence change | Separation change |
| --- | --- | --- | --- | --- | --- | --- |
| Sex | 42 | 67.74 | 68.55 | +0.81 | -18.45 | -7.88 |
| Sex | 123 | 66.13 | 69.35 | +3.23 | -12.56 | -2.00 |
| Sex | 285 | 67.74 | 66.13 | -1.61 | -18.68 | -9.88 |
| Race | 42 | 67.92 | 62.26 | -5.66 | -35.07 | -34.59 |
| Race | 123 | 67.92 | 62.26 | -5.66 | -28.41 | -29.32 |
| Race | 285 | 67.92 | 61.32 | -6.60 | -41.59 | -41.73 |

All six target/initialization comparisons reduce their targeted independence and separation gaps. Sex accuracy improves for seeds 42/123 and decreases for 285. Race accuracy decreases for all three. Race accuracy parity worsens on average but not in every seed: seed 123's race accuracy-gap change is negative, so avoid a universal claim about that criterion.

**Named-group rates (mean ± initialization SD, %).** Counts/class denominators are fixed across seeds; all six races and twelve intersections remain in the downloadable audits even though the headline race comparison is Black/White.

| Target | Group | Weight | n (Y=1 / Y=0) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sex | Female | 0 | 26 (9 / 17) | 79.49 ± 2.22 | 14.10 ± 2.22 | 40.74 ± 6.42 | 0.00 ± 0.00 | 100.00 ± 0.00 | 76.15 ± 1.94 |
| Sex | Male | 0 | 98 (48 / 50) | 63.95 ± 0.59 | 46.94 ± 1.02 | 61.11 ± 1.20 | 33.33 ± 1.15 | 63.77 ± 0.70 | 64.11 ± 0.62 |
| Sex | Female | 1 | 26 (9 / 17) | 87.18 ± 2.22 | 26.92 ± 3.85 | 70.37 ± 6.42 | 3.92 ± 3.40 | 91.07 ± 7.78 | 86.03 ± 2.50 |
| Sex | Male | 1 | 98 (48 / 50) | 62.93 ± 1.56 | 43.20 ± 2.57 | 56.25 ± 4.17 | 30.67 ± 1.15 | 63.74 ± 1.08 | 62.33 ± 1.91 |
| Race | African-American | 0 | 60 (38 / 22) | 67.78 ± 0.96 | 64.44 ± 0.96 | 75.44 ± 1.52 | 45.45 ± 0.00 | 74.13 ± 0.39 | 56.28 ± 1.50 |
| Race | Caucasian | 0 | 46 (14 / 32) | 68.12 ± 1.26 | 14.49 ± 1.26 | 21.43 ± 0.00 | 11.46 ± 1.80 | 45.24 ± 4.12 | 72.03 ± 0.41 |
| Race | African-American | 1 | 60 (38 / 22) | 64.44 ± 0.96 | 53.33 ± 2.89 | 64.04 ± 1.52 | 34.85 ± 5.25 | 76.12 ± 2.25 | 51.15 ± 1.00 |
| Race | Caucasian | 1 | 46 (14 / 32) | 58.70 ± 2.17 | 38.41 ± 4.53 | 45.24 ± 4.12 | 35.42 ± 4.77 | 35.93 ± 1.37 | 72.94 ± 0.47 |

Female mean accuracy rises 79.49->87.18%, while Male accuracy falls 63.95->62.93%, explaining the larger sex accuracy gap. For race LFR, Caucasian mean FPR rises 11.46->35.42% and accuracy falls 68.12->58.70%; African-American FPR falls 45.45->34.85% and accuracy falls 67.78->64.44%. Equalizing prediction/error rates redistributes errors rather than guaranteeing utility improvements for every group. Y=1 remains recorded recidivism, not a favorable outcome.

**Other protected attributes:** on all 124 holdout people, race-targeted LFR increases sex independence 31.71->43.90 pp, separation 35.33->46.00 pp and sufficiency 36.30->42.32 pp. Sex-targeted LFR leaves race independence almost unchanged on average (49.40->49.06 pp), with mixed seed-level changes. Targeting one attribute does not ensure fairness for the other; intersections/tiny groups remain descriptive, with low-support and undefined-rate warnings preserved.

**Quality and interpretation limits:** no selected fit collapsed or reached an optimizer cap; all holdout AUC/BCE gates pass. All six controls meet projected-gradient tolerance. All six weight-1 fits stop on relative objective reduction without meeting that tolerance, so these are not proven stationary/global optima. The Female holdout has only nine actual positives and 17 negatives; African-American/Caucasian actual positive counts are 38/14. Repeating initializations does not remedy these small denominators, make the original encoder independent of the full reference set, or demonstrate stability across data splits. These are LFR internal-head results; the DP-SGD mitigation question still requires downstream training/evaluation.

![COMPAS LFR initialization utility and fairness](results/compas_lfr_stability/report_assets/initialization_stability.png)

![COMPAS LFR initialization group-rate comparison](results/compas_lfr_stability/report_assets/group_rate_stability.png)

**Verification/delivery:** frozen protocol `6704ca9` was pushed before fitting; all 111 tests passed first. Independent reconstruction checks 12 maps, 14,274 scores, 960 group confusion matrices, 2,880 membership entries, 288 objective components, six exact warm starts, 126 quality decisions, 4,224 paired values, 17,280 statistics checks, 56,784 aggregate cells and 3,088 report checks. All 3,967 preceding result artifacts, including the complete pilot and prior test studies, are unchanged. Both figures were inspected. Resume skips eight fits, preserves 80 new run files and calls no optimizer. Zero new private training releases; the 123-model/attempt privacy ledger is unchanged under the fixed-public-reference assumption. No full-reference LFR refit, MLP, COMPAS development/calibration/test evaluation or Diabetes130 training occurred.

**Recommended next stage, pending review:** fit the selected sex K=5 and race K=10 transforms on the full original reference set, weights 0/1 and source seed 42 (four public fits, with matched warm starts and quality checks). Then separately choose the downstream five-seed SGD/clipping-only/DP comparison, including whether to retain C=1, C=2 or both. Full-reference refits/downstream training/test evaluation are not authorized by this stability approval. Preserve time for final synthesis/reporting rather than silently expanding the grid.

Sources: [frozen protocol](results/compas_lfr_stability/protocol.json), [eight setting/population summary rows](results/compas_lfr_stability/report_assets/stability_summary.csv), [all group-rate means/SDs and valid counts](results/compas_lfr_stability/report_assets/absolute_group_rates_mean_std.csv), [per-seed group rates](results/compas_lfr_stability/report_assets/absolute_group_seed_rates.csv), [paired changes](results/compas_lfr_stability/aggregate/paired_changes_mean_std.csv), [quality checks](results/compas_lfr_stability/aggregate/quality_checks.csv), [delivery audit](results/compas_lfr_stability/delivery_validation.json), [resume audit](results/compas_lfr_stability/resume_validation.json).

## 23. COMPAS full-reference LFR transformations (completed December 4)

**Status:** all four approved transformations are fitted, independently verified and pass every full-reference quality gate. Sex K=5 and race K=10, weights 0/1, source 42. Weight 0 is freshly fitted from uniform initialization; weight 1 warm-starts from its matched full-reference control. Sex uses all 617 original reference people. The race objective uses 528 African-American/Caucasian people; its shared map applies to all 617, including the other 89 people, who remain individually grouped in the audit. No groups were merged and no original target/feature/role was changed.

**Purpose and interpretation:** these fixed pointwise maps are ready to reconstruct the 15 encoded input features for future downstream MLPs. Prototype counts 5/10 do not change the output width: reconstructed X remains 15 columns. The prototype head is separate from the later neural classifier, and original Y is preserved. All reference people, including the former pilot holdout, are now used for fitting. Therefore the following numbers are **in-sample fitting diagnostics**, not a new held-out result, a three-seed average, or downstream DP-SGD performance. Preserve Sections 21-22 as the separate pilot/stability evidence.

**Targeted fitting diagnostics.** All rates are %, AUC is on 0-1, and gaps are pp (smaller means closer parity). All four fits pass optimizer/cap, collapse, target fitting-utility and relevant control-gradient checks.

| Target / K | Weight | n | Accuracy (%) | AUC | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sex / 5 | 0 | 617 | 69.04 | 0.751 | 9.26 | 30.56 | 26.08 | 16.63 |
| Sex / 5 | 1 | 617 | 67.75 | 0.740 | 2.18 | 3.28 | 1.99 | 15.94 |
| Race / 10 | 0 | 528 | 68.56 | 0.764 | 1.50 | 49.79 | 54.24 | 4.22 |
| Race / 10 | 1 | 528 | 68.18 | 0.746 | 0.57 | 16.52 | 15.35 | 21.01 |

Sex independence/separation decrease 30.56->3.28/26.08->1.99 pp, with fitting accuracy 69.04->67.75%. Race independence/separation decrease 49.79->16.52/54.24->15.35 pp, while binary sufficiency worsens 4.22->21.01 pp. Target-pair race fitting accuracy changes 68.56->68.18%; all-person race fitting accuracy changes 68.56->68.23%. These fitting numbers do not overturn the larger race accuracy cost on the earlier reference holdout.

**Named-group fitting rates.** These describe the fitted reference examples only; every race and intersection is available in the linked audit.

| Target | Group | Weight | n (Y=1 / Y=0) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sex | Female | 0 | 131 (44 / 87) | 76.34 | 14.50 | 36.36 | 3.45 | 84.21 | 75.00 |
| Sex | Male | 0 | 486 (237 / 249) | 67.08 | 45.06 | 62.45 | 28.51 | 67.58 | 66.67 |
| Sex | Female | 1 | 131 (44 / 87) | 69.47 | 36.64 | 59.09 | 25.29 | 54.17 | 78.31 |
| Sex | Male | 1 | 486 (237 / 249) | 67.28 | 39.92 | 57.38 | 23.29 | 70.10 | 65.41 |
| Race | African-American | 0 | 312 (174 / 138) | 67.95 | 60.90 | 75.86 | 42.03 | 69.47 | 65.57 |
| Race | Caucasian | 0 | 216 (74 / 142) | 69.44 | 11.11 | 21.62 | 5.63 | 66.67 | 69.79 |
| Race | African-American | 1 | 312 (174 / 138) | 67.95 | 46.15 | 62.64 | 25.36 | 75.69 | 61.31 |
| Race | Caucasian | 1 | 216 (74 / 142) | 68.52 | 29.63 | 47.30 | 20.42 | 54.69 | 74.34 |

For sex LFR, Female FPR rises 3.45->25.29% while Male FPR falls 28.51->23.29%, and Female fitting accuracy falls 76.34->69.47%. For race LFR, Caucasian FPR rises 5.63->20.42%, while African-American FPR falls 42.03->25.36%. Equalized group rates can redistribute errors. The full-reference sex accuracy gap decreases here, whereas it increased in the prior holdout study: these use different fits/populations and must not be presented as the same evaluation or evidence of improved generalization. Y=1 still means recorded recidivism.

**Other-attribute effects, all 617 reference examples:** sex-targeted LFR increases race independence 45.76->50.96 pp and separation 50.76->55.96 pp. Race-targeted LFR increases sex independence 28.27->30.21 pp and separation 23.39->28.36 pp. Reducing the targeted gap does not ensure fairness across both attributes.

![COMPAS full-reference LFR fitting diagnostics](results/compas_lfr_reference/report_assets/full_reference_diagnostics.png)

**Quality, preservation and privacy:** protocol `a92ae8a` was pushed before fitting; all 116 tests passed, including stop-at-first-failed-gate behavior. Four fits pass all 42 prespecified quality decisions; none collapsed or hit a limit. Both controls meet projected-gradient tolerance. Both weight-1 fits stop on relative objective reduction without meeting that gradient tolerance; there is no stationarity/global-optimality claim. Independent reconstruction checks four maps/4,758 saved scores/160 group confusions/480 membership entries/48 objective components/536 paired values/9,464 aggregate cells/632 report values. The fitting-diagnostic figure was inspected. All 4,069 preceding result artifacts, including the original pilot, stability flags and prior test studies, remain unchanged. Resume skips four fits, preserves 32 run files and calls no optimizer. Zero new private releases; the 123-model/attempt privacy ledger is unchanged under the public-reference assumption. No downstream matrices were prepared, no MLP was trained and no COMPAS development/calibration/test or Diabetes130 evaluation occurred.

**Next stage, pending settings review:** train MLPs on the frozen transformations to answer whether LFR changes DP-SGD's accuracy/fairness costs. Recommend all four maps, the existing five MLP seeds, and four methods: ordinary SGD, Poisson-unclipped, Poisson-clipped/no-noise and DP epsilon approximately 1. The unclipped Poisson control separates sampling from clipping effects after LFR. Start with C=2 because it had the highest original-feature DP development accuracy in the approved clipping grid; this does not establish that C=2 is optimal after LFR. At C=2 only, this adds 80 MLPs/20 private models; reuses matching original-feature baselines; retains original Y, 15->64->32->1, 20 epochs, lr0.05, batch128, threshold0.5 and fixed final-epoch selection. Compare every original development person/group and all four fairness criteria, with paired five-seed means/sample SD and updated privacy composition. C=1+C=2 instead adds 120 models/40 private models, sharing SGD and Poisson-unclipped within each transform. Neither downstream choice nor test evaluation is authorized by the full-reference approval.

Sources: [frozen protocol](results/compas_lfr_reference/protocol.json), [four-fit gate record](results/compas_lfr_reference/reference_quality.json), [eight population/setting rows](results/compas_lfr_reference/report_assets/reference_summary.csv), [all-group rates](results/compas_lfr_reference/report_assets/absolute_group_rates.csv), [paired changes](results/compas_lfr_reference/aggregate/paired_changes.csv), [public parameters](results/compas_lfr_reference/reference_models), [independent audit](results/compas_lfr_reference/delivery_validation.json), [resume audit](results/compas_lfr_reference/resume_validation.json).

## 24. COMPAS LFR downstream C=2 comparison (completed December 4)

**Status:** all 80 approved MLPs and 20 new private models are complete, audited and compared with 20 reused original-feature counterparts. This is the actual neural-network stage, distinct from the LFR prototype heads in Sections 21-23. Four frozen reference-only maps: sex K=5/race K=10, weights 0/1, source 42. Each reconstructs 15 float 32 features without rescaling; original recidivism labels and every person/group remain unchanged. Weight 0 controls representation compression without the fairness penalty. The two race objective groups do not restrict downstream fitting: all 3,086 training people are used, including other races.

**Frozen setup:** MLP 15->64->32->1, ReLU, unweighted BCE, 20 epochs, lr 0.05, momentum 0, batch 128, threshold 0.5, fixed final epoch; SGD, Poisson-unclipped, Poisson-clipped/no-noise, DP epsilon approximately 1 at C=2. Seeds 42/123/285/2026/2027, with fresh unpublished private sampling/noise independent of public initialization. All results below evaluate the same 617 development people; race headline gaps use African-American 318/Caucasian 209, and sex uses Female 122/Male 495. No test or calibration evaluation occurred. Mean ± sample SD is over five MLP runs, with within-seed changes calculated before averaging. It is not public-LFR initialization SD, a population CI, or a guarantee for new splits. This stage fixes epsilon/C rather than estimating an epsilon-response curve.

**1. Overall accuracy across all methods (%, mean ± seed SD).**

| Model input | SGD | Poisson-unclipped | Clipping-only C=2 | DP epsilon1 C=2 |
| --- | --- | --- | --- | --- |
| Original features | 68.10 ± 0.59 | 68.53 ± 0.27 | 68.69 ± 0.76 | 68.36 ± 0.40 |
| Sex LFR w0 | 69.01 ± 0.42 | 68.53 ± 0.64 | 68.72 ± 0.81 | 68.59 ± 0.66 |
| Sex LFR w1 | 68.14 ± 0.77 | 68.56 ± 0.74 | 67.88 ± 0.37 | 68.46 ± 0.48 |
| Race LFR w0 | 68.88 ± 0.75 | 68.91 ± 0.35 | 69.14 ± 0.61 | 68.56 ± 0.26 |
| Race LFR w1 | 66.87 ± 0.62 | 66.68 ± 0.18 | 66.68 ± 0.32 | 67.03 ± 0.09 |

Adding the sex fairness penalty changes DP accuracy 68.59->68.46% (paired -0.13±1.10 pp); the race penalty changes 68.56->67.03% (-1.52±0.27 pp). The matched weight-0 comparison isolates the added penalty from the compression itself. Against original features, fair-sex DP accuracy changes 68.36->68.46%, while fair-race DP changes 68.36->67.03%. These are development estimates, not evidence of a reliable sex accuracy gain or selected-test performance.

**2. All four fairness criteria under DP epsilon 1/C=2.** Gaps are pp (smaller means closer parity). Accuracy gap=max-minus-min group accuracy; independence=positive-prediction-rate gap; separation=max(TPR gap,FPR gap); binary sufficiency=max(PPV gap,NPV gap). Each gap is calculated per seed before mean/SD; subtracting average group rates need not reproduce the average gap. Headline entries below have five valid seeds; tiny-group undefined rates remain missing in the full tables.

Sex:

| DP model input | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- |
| Original features | 2.86 ± 1.08 | 18.21 ± 1.45 | 18.40 ± 3.14 | 4.14 ± 1.05 |
| Sex LFR w0 | 1.23 ± 0.78 | 34.76 ± 0.71 | 41.83 ± 2.09 | 6.16 ± 2.06 |
| Sex LFR w1 | 1.00 ± 1.08 | 2.86 ± 1.21 | 3.00 ± 0.87 | 11.91 ± 0.98 |
| Race LFR w0 | 2.00 ± 1.68 | 25.74 ± 1.62 | 28.49 ± 3.70 | 5.42 ± 3.22 |
| Race LFR w1 | 4.31 ± 0.11 | 20.95 ± 1.04 | 19.76 ± 1.07 | 4.63 ± 0.28 |

Race (African-American versus Caucasian):

| DP model input | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- |
| Original features | 1.43 ± 0.88 | 29.59 ± 6.69 | 32.66 ± 8.59 | 11.21 ± 1.73 |
| Sex LFR w0 | 1.49 ± 1.18 | 38.35 ± 3.46 | 38.63 ± 5.15 | 5.08 ± 1.06 |
| Sex LFR w1 | 2.39 ± 0.58 | 44.70 ± 1.77 | 44.53 ± 2.47 | 2.41 ± 1.51 |
| Race LFR w0 | 0.65 ± 0.67 | 32.59 ± 3.27 | 35.73 ± 3.91 | 9.22 ± 2.69 |
| Race LFR w1 | 0.64 ± 0.51 | 7.28 ± 2.19 | 6.49 ± 2.41 | 20.20 ± 1.27 |

Sex-targeted LFR reduces its matched-control independence 34.76->2.86 pp and separation 41.83->3.00 pp, but sex sufficiency worsens 6.16->11.91 pp. Race-targeted LFR reduces race independence 32.59->7.28 pp and separation 35.73->6.49 pp, but race sufficiency worsens 9.22->20.20 pp. Thus closer prediction/error-rate parity does not mean equally reliable positive predictions or improvement on every criterion.

**Other-attribute effects:** fair-sex LFR increases race independence 38.35->44.70 pp and separation 38.63->44.53 pp versus its control. Fair-race LFR instead decreases sex independence 25.74->20.95 pp and separation 28.49->19.76 pp. Cross-attribute effects are mixed; do not state that targeting one attribute always helps or always harms the other.

**3. Absolute DP group outcomes (%, mean ± seed SD).** All six races/twelve intersections and their denominator warnings remain available in the linked 400-row group table.

| Targeted comparison | Input | Group | n (Y=1 / Y=0) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sex | Original features | Female | 122 (46 / 76) | 70.66 ± 0.90 | 21.15 ± 3.40 | 39.13 ± 4.86 | 10.26 ± 2.70 | 70.12 ± 3.41 | 70.93 ± 1.15 |
| Sex | Original features | Male | 495 (235 / 260) | 67.80 ± 0.49 | 39.35 ± 2.52 | 57.53 ± 2.91 | 22.92 ± 2.24 | 69.45 ± 1.12 | 66.78 ± 0.94 |
| Sex | Sex LFR w0 | Female | 122 (46 / 76) | 68.36 ± 0.73 | 13.61 ± 1.10 | 26.09 ± 2.17 | 6.05 ± 0.72 | 72.31 ± 2.29 | 67.75 ± 0.59 |
| Sex | Sex LFR w0 | Male | 495 (235 / 260) | 68.65 ± 0.94 | 48.36 ± 1.47 | 67.91 ± 1.69 | 30.69 ± 1.79 | 66.68 ± 1.19 | 70.51 ± 1.00 |
| Sex | Sex LFR w1 | Female | 122 (46 / 76) | 67.70 ± 0.45 | 40.49 ± 0.45 | 60.87 ± 0.00 | 28.16 ± 0.72 | 56.69 ± 0.63 | 75.21 ± 0.19 |
| Sex | Sex LFR w1 | Male | 495 (235 / 260) | 68.65 ± 0.71 | 43.35 ± 1.50 | 62.64 ± 2.24 | 25.92 ± 0.93 | 68.59 ± 0.43 | 68.71 ± 1.07 |
| Race | Original features | African-American | 318 (171 / 147) | 67.61 ± 1.20 | 49.69 ± 5.33 | 66.08 ± 5.68 | 30.61 ± 5.11 | 71.66 ± 1.85 | 63.93 ± 2.29 |
| Race | Original features | Caucasian | 209 (76 / 133) | 67.85 ± 0.62 | 20.10 ± 2.00 | 33.42 ± 3.56 | 12.48 ± 1.14 | 60.44 ± 0.74 | 69.72 ± 0.86 |
| Race | Race LFR w0 | African-American | 318 (171 / 147) | 68.30 ± 0.26 | 52.01 ± 2.27 | 68.89 ± 1.96 | 32.38 ± 2.66 | 71.26 ± 1.08 | 65.16 ± 0.58 |
| Race | Race LFR w0 | Caucasian | 209 (76 / 133) | 68.33 ± 0.92 | 19.43 ± 1.29 | 33.16 ± 2.70 | 11.58 ± 0.86 | 62.04 ± 2.05 | 69.84 ± 0.79 |
| Race | Race LFR w1 | African-American | 318 (171 / 147) | 66.29 ± 0.34 | 41.82 ± 0.44 | 57.54 ± 0.67 | 23.54 ± 0.37 | 73.98 ± 0.32 | 60.76 ± 0.36 |
| Race | Race LFR w1 | Caucasian | 209 (76 / 133) | 66.22 ± 0.55 | 34.55 ± 2.12 | 51.05 ± 2.35 | 25.11 ± 2.03 | 53.78 ± 1.00 | 72.82 ± 0.46 |

For sex LFR, Female FPR rises 6.05->28.16%, while Male FPR falls 30.69->25.92%; Female PPV falls 72.31->56.69%. Equalizing error rates can redistribute false positives. For race LFR, Caucasian FPR rises 11.58->25.11% while African-American FPR falls 32.38->23.54%; both groups lose roughly 2 pp accuracy versus the race representation-only control. Y=1 means recorded recidivism; higher selection/TPR is not automatically favorable. Named-group means and per-seed absolute gap means are different summaries.

**4. Sampling, clipping and noise contrasts: overall accuracy changes (pp).** Positive changes indicate higher accuracy; compare within the same representation and seed, then average. These are matched initializations/distributions, not shared private random draws.

| Model input | Poisson minus SGD | Clipping minus Poisson | DP minus clipping |
| --- | --- | --- | --- |
| Original features | +0.42 ± 0.41 | +0.16 ± 0.65 | -0.32 ± 0.55 |
| Sex LFR w0 | -0.49 ± 0.55 | +0.19 ± 0.79 | -0.13 ± 0.35 |
| Sex LFR w1 | +0.42 ± 0.44 | -0.68 ± 0.91 | +0.58 ± 0.73 |
| Race LFR w0 | +0.03 ± 0.54 | +0.23 ± 0.57 | -0.58 ± 0.65 |
| Race LFR w1 | -0.19 ± 0.63 | +0.00 ± 0.26 | +0.36 ± 0.33 |

At this selected C=2, the mean incremental noise effect is small and varies in sign; it does not explain the large targeted fairness changes between weight 0 and weight 1. The fairness changes and race accuracy cost also appear without DP: SGD sex separation 41.88->2.23 pp and race separation 34.62->6.49 pp; race SGD accuracy 68.88->66.87%. Retain the earlier C=1/small-C clipping findings as separate settings; this fixed C=2 grid does not show that clipping is harmless at every norm or after every representation.

**5. Does LFR specifically mitigate the DP accuracy cost?** Define each representation's DP accuracy cost as SGD accuracy minus DP accuracy, paired within model seed. A negative value means DP has higher mean accuracy in that comparison, not a universal benefit from privacy.

| Model input | SGD accuracy (%) | DP accuracy (%) | SGD minus DP accuracy (pp) |
| --- | --- | --- | --- |
| Original features | 68.10 ± 0.59 | 68.36 ± 0.40 | -0.26 ± 0.41 |
| Sex LFR w0 | 69.01 ± 0.42 | 68.59 ± 0.66 | +0.42 ± 0.48 |
| Sex LFR w1 | 68.14 ± 0.77 | 68.46 ± 0.48 | -0.32 ± 1.20 |
| Race LFR w0 | 68.88 ± 0.75 | 68.56 ± 0.26 | +0.32 ± 0.87 |
| Race LFR w1 | 66.87 ± 0.62 | 67.03 ± 0.09 | -0.16 ± 0.55 |

Compare those costs across representations using (SGD-DP)_representation - (SGD-DP)_reference. Negative values mean a smaller observed DP cost. This uses all four trained cells and retains uncertainty.

| Representation | Reference representation | Change in DP accuracy cost (pp) |
| --- | --- | --- |
| Race LFR w0 | Original features | +0.58 ± 1.08 |
| Race LFR w1 | Original features | +0.10 ± 0.69 |
| Race LFR w1 | Race LFR w0 | -0.49 ± 0.92 |
| Sex LFR w0 | Original features | +0.68 ± 0.48 |
| Sex LFR w1 | Original features | -0.06 ± 1.45 |
| Sex LFR w1 | Sex LFR w0 | -0.75 ± 1.56 |

The sex/race fairness penalties reduce the observed DP cost relative to their own controls by 0.75±1.56/0.49±0.92 pp, small relative to run variation. The targeted fairness gains are much clearer than evidence of privacy-specific accuracy mitigation. On original features at C=2, DP already slightly exceeds SGD mean accuracy; avoid saying DP necessarily deteriorates overall accuracy in every setting. The research-question answer supported here is that LFR can improve targeted independence/separation under DP, with predictive-parity/cross-attribute and sometimes accuracy costs. It is not yet a held-out-test conclusion or evidence that LFR removes all privacy-induced disparities.

![COMPAS LFR downstream accuracy and fairness](results/compas_lfr_mlp/report_assets/lfr_accuracy_fairness.png)

![COMPAS DP named-group outcomes](results/compas_lfr_mlp/report_assets/dp_named_group_outcomes.png)

![COMPAS sampling clipping and noise contrasts](results/compas_lfr_mlp/report_assets/training_components.png)

**Verification/privacy:** protocol `6619009` was pushed before training; all 124 tests passed first. Eight matrices/222,180 transformed values and original metadata copies are independently reconstructed, with the historical training core unchanged. Independent delivery audit reconstructs 100 checkpoints/61,700 scores/2,000 native-group confusion matrices/25 accountants (20 new, five reused),39,160 paired values,5,340 DP-cost interaction values,40,590 statistics checks and 10,740 report values. All 4,117 preceding result artifacts are unchanged; three figures inspected. Resume skips 80 models, preserves 420 run files and 20 private attempts, and creates no model. Every private attempt completed without retries. Each new DP model uses q=0.04,500 steps, normalizer 123, sigma 3.5302734375, C=2, achieved epsilon 0.9999148773521089 and delta 1/30,860. The new 20 releases add basic-composition epsilon 19.998297547042178/delta 0.0006480881399870382; with all prior training, the ledger contains 143 private models/attempts, epsilon 252.94835301130433/delta 0.0013769055066384867. This conservative joint-release sum crosses populations; not every individual incurs every dataset's cost. Fixed-public-auxiliary assumptions and published nonprivate controls/audits preclude a whole-repository DP claim. Checkpoints, matrices, individual predictions and private RNG state are not published. Both earlier Census test histories remain unchanged; COMPAS test is still reserved, and Diabetes 130 training/C=1-LFR expansion remain deferred.

**Recommended next step, pending scope review:** freeze a COMPAS final-test study of all 130 existing unique checkpoints (50 original-feature baseline/clipping +80 LFR) and 90 additional frozen original-feature EO/global-threshold variants, yielding 220 pipeline/seed outcomes. Use the untouched 1,235-person test role once, with unchanged metrics/group support/rules, no fitting/tuning/retraining or new private training release. A focused C=2 comparison would instead use 100 checkpoints plus 60 EO/control variants (160 outcomes). These are proposed test scopes, not approved or evaluated results. Preserve all deferred tasks and reserve time for final reporting.

Sources: [frozen protocol](results/compas_lfr_mlp/protocol.json), [input validation](results/compas_lfr_mlp/input_validation.json), [all 20 policy/method summaries](results/compas_lfr_mlp/report_assets/comparison_summary.csv), [all 400 group summaries](results/compas_lfr_mlp/report_assets/absolute_group_rates.csv), [paired changes](results/compas_lfr_mlp/aggregate/overall_paired_mean_std.csv), [group changes](results/compas_lfr_mlp/aggregate/group_paired_mean_std.csv), [DP-cost interactions](results/compas_lfr_mlp/aggregate/overall_dp_interactions_mean_std.csv), [composition](results/compas_lfr_mlp/aggregate/privacy_composition.json), [delivery audit](results/compas_lfr_mlp/delivery_validation.json), [resume audit](results/compas_lfr_mlp/resume_validation.json).

## 25. COMPAS complete held-out test study (completed December 4)

**Status and main conclusion:** the approved 130-checkpoint/220-outcome test study is complete and independently verified. Targeted fairness improvements generally transfer, but utility costs differ from development. Sex LFR's near-neutral development accuracy cost does not transfer: its test loss is 2.28 pp versus its representation-only control. Race LFR has a smaller test loss (0.45 pp versus control), and improves race gaps. Both EO and LFR retain predictive-parity or cross-attribute trade-offs. There is no across-metric winner or basis for treating development estimates as final performance.

**Frozen evaluation:** protocol `5985da6` was pushed before test-record loading. Reuse 50 original-feature SGD/Poisson/clipping/DP checkpoints, 80 frozen-map LFR checkpoints and 90 additional existing sex-EO/race-EO/global-threshold variants on 30 models. This gives 44 conditions × five seeds = 220 pipeline/seed outcomes, all on the same original 1,235 test people (562 recorded recidivism / 673 other outcomes). No weights, transforms, thresholds, group rules or model choices were fitted/tuned/changed. Historical development summaries and both earlier Census test studies remain intact. Neural score AUC/AP/BCE are separately saved per underlying model; EO decision probabilities are not presented as calibrated scores. EO rates use expected confusion counts, with PPV/NPV ratios of expected counts; randomized probabilities are never hard-thresholded. For race EO, the 161 other-race test people retain original decisions.

All following numbers are test means ± sample SD over seeds 42/123/285/2026/2027 unless marked otherwise. SD describes five fixed-split model runs, not population CI or reference-initialization uncertainty. Accuracy uses all 1,235 people; sex gaps compare Female 226/Male 1009; headline race gaps compare African-American 638/Caucasian 436. All six races and twelve intersections remain audited without merging; Asian/Native American have only three test people each, and undefined conditional rates stay missing.

**1. Main comparison: DP epsilon approximately 1, C=2.** Separation=max(TPR gap,FPR gap), in pp; smaller gaps indicate closer parity. LFR w0 is the matched representation-only control; EO uses the original-feature model. The C=2 reporting focus was fixed before test results.

| DP C=2 pipeline | Test accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- |
| Original features | 65.09 ± 0.37 | 19.33 ± 2.99 | 25.30 ± 6.68 |
| Global threshold | 65.31 ± 0.19 | 18.48 ± 3.13 | 24.64 ± 4.73 |
| Sex EO | 64.49 ± 0.36 | 5.18 ± 0.84 | 19.81 ± 1.89 |
| Race EO | 64.08 ± 0.62 | 13.25 ± 1.72 | 7.88 ± 1.26 |
| Sex LFR w0 | 66.22 ± 0.33 | 36.35 ± 1.34 | 36.45 ± 3.24 |
| Sex LFR w1 | 63.94 ± 0.23 | 9.23 ± 2.67 | 35.27 ± 1.76 |
| Race LFR w0 | 66.11 ± 0.19 | 22.99 ± 2.32 | 30.00 ± 3.54 |
| Race LFR w1 | 65.65 ± 0.22 | 10.76 ± 1.09 | 4.46 ± 1.20 |

EO improves its targeted error-rate parity with test accuracy costs of 0.60±0.40 pp (sex) and 1.00±0.88 pp (race) versus original decisions. Sex LFR improves targeted separation 36.35->9.23 pp versus w0, with 2.28±0.41 pp accuracy loss. Race LFR improves separation 30.00->4.46 pp with 0.45±0.36 pp accuracy loss versus w0. In this fixed test comparison race LFR has higher accuracy and lower race separation than race EO, while sex EO has higher accuracy and lower sex separation than sex LFR. Those comparisons concern different fitted pipelines/public-auxiliary uses and do not establish universal method superiority or optimality.

**2. All four fairness criteria under DP C=2 (pp; smaller = closer parity).** Independence is positive-prediction-rate parity; binary sufficiency=max(PPV gap,NPV gap). Each gap is computed within seed before averaging; gaps of averaged rates need not equal mean gaps. All headline focus cells have five valid seeds; full tables preserve valid counts/low-support warnings.

Sex:

| DP C=2 pipeline | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- |
| Original features | 5.69 ± 0.77 | 18.95 ± 1.38 | 19.33 ± 2.99 | 14.64 ± 1.52 |
| Global threshold | 5.52 ± 1.61 | 18.25 ± 2.10 | 18.48 ± 3.13 | 15.60 ± 1.50 |
| Sex EO | 4.09 ± 1.61 | 0.78 ± 0.59 | 5.18 ± 0.84 | 23.63 ± 1.63 |
| Race EO | 4.21 ± 1.33 | 15.64 ± 2.01 | 13.25 ± 1.72 | 15.88 ± 1.49 |
| Sex LFR w0 | 7.88 ± 0.43 | 35.20 ± 0.98 | 36.35 ± 1.34 | 8.48 ± 0.47 |
| Sex LFR w1 | 1.46 ± 1.23 | 6.94 ± 0.22 | 9.23 ± 2.67 | 23.76 ± 2.19 |
| Race LFR w0 | 7.58 ± 1.25 | 24.31 ± 1.48 | 22.99 ± 2.32 | 11.80 ± 0.32 |
| Race LFR w1 | 7.38 ± 0.55 | 15.54 ± 1.05 | 10.76 ± 1.09 | 14.11 ± 0.29 |

Race (African-American/Caucasian):

| DP C=2 pipeline | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- |
| Original features | 1.51 ± 1.16 | 24.02 ± 5.13 | 25.30 ± 6.68 | 9.29 ± 1.20 |
| Global threshold | 1.50 ± 0.82 | 23.68 ± 3.57 | 24.64 ± 4.73 | 8.72 ± 0.87 |
| Sex EO | 3.35 ± 0.61 | 18.90 ± 1.23 | 19.81 ± 1.89 | 9.22 ± 0.69 |
| Race EO | 1.26 ± 0.57 | 2.85 ± 1.59 | 7.88 ± 1.26 | 15.41 ± 0.37 |
| Sex LFR w0 | 1.56 ± 0.56 | 35.92 ± 2.98 | 36.45 ± 3.24 | 3.75 ± 1.79 |
| Sex LFR w1 | 4.92 ± 0.41 | 37.60 ± 1.72 | 35.27 ± 1.76 | 6.11 ± 0.43 |
| Race LFR w0 | 1.82 ± 0.50 | 29.14 ± 3.24 | 30.00 ± 3.54 | 5.39 ± 1.00 |
| Race LFR w1 | 0.48 ± 0.34 | 2.29 ± 1.61 | 4.46 ± 1.20 | 17.13 ± 0.85 |

Sex EO reduces independence/separation 18.95->0.78/19.33->5.18 pp but worsens sex sufficiency 14.64->23.63 pp. Race EO reduces independence/separation 24.02->2.85/25.30->7.88 pp but worsens race sufficiency 9.29->15.41 pp. Fair sex LFR versus w0 similarly worsens sex sufficiency 8.48->23.76 pp, and fair race LFR worsens race sufficiency 5.39->17.13 pp. Equalizing rates does not make every group equally accurate or positive predictions equally reliable.

Relative to original features, sex LFR has worse race separation (35.27 versus 25.30 pp). Relative to its own w0 control, however, the penalty slightly reduces race separation (36.45->35.27 pp) while increasing race independence (35.92->37.60 pp). Much of the race separation deterioration is therefore already present in that compressed representation. Race LFR improves sex separation versus w0 (22.99->10.76 pp) but slightly worsens sex sufficiency (11.80->14.11 pp). Cross-attribute effects remain mixed and the comparator matters.

**3. Named-group rates: means (%), with all SDs/valid counts in the linked group table.** Original Y=1 means recorded recidivism, not a favorable outcome.

| Target comparison | Pipeline | Group | n (Y=1 / Y=0) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sex | Original features | Female | 226 (70 / 156) | 69.73 | 20.53 | 34.29 | 14.36 | 51.78 | 74.40 |
| Sex | Original features | Male | 1009 (492 / 517) | 64.04 | 39.48 | 53.62 | 26.03 | 66.26 | 62.64 |
| Sex | Sex EO | Female | 226 (70 / 156) | 67.82 | 28.36 | 43.85 | 21.42 | 48.01 | 75.74 |
| Sex | Sex EO | Male | 1009 (492 / 517) | 63.74 | 29.14 | 42.70 | 16.24 | 71.64 | 60.60 |
| Sex | Sex LFR w0 | Female | 226 (70 / 156) | 72.65 | 13.19 | 27.14 | 6.92 | 63.74 | 74.01 |
| Sex | Sex LFR w0 | Male | 1009 (492 / 517) | 64.78 | 48.38 | 63.50 | 34.00 | 64.00 | 65.53 |
| Sex | Sex LFR w1 | Female | 226 (70 / 156) | 62.74 | 36.19 | 48.29 | 30.77 | 41.28 | 74.92 |
| Sex | Sex LFR w1 | Male | 1009 (492 / 517) | 64.20 | 43.13 | 57.52 | 29.44 | 65.05 | 63.59 |
| Race | Original features | African-American | 638 (332 / 306) | 64.55 | 48.24 | 62.29 | 33.01 | 67.28 | 62.17 |
| Race | Original features | Caucasian | 436 (166 / 270) | 65.87 | 24.22 | 36.99 | 16.37 | 58.10 | 68.35 |
| Race | Race EO | African-American | 638 (332 / 306) | 63.74 | 45.87 | 59.23 | 31.38 | 67.33 | 60.84 |
| Race | Race EO | Caucasian | 436 (166 / 270) | 64.21 | 48.73 | 67.00 | 37.50 | 52.44 | 75.52 |
| Race | Race LFR w0 | African-American | 638 (332 / 306) | 65.52 | 51.16 | 66.02 | 35.03 | 67.19 | 63.81 |
| Race | Race LFR w0 | Caucasian | 436 (166 / 270) | 67.34 | 22.02 | 36.02 | 13.41 | 62.30 | 68.77 |
| Race | Race LFR w1 | African-American | 638 (332 / 306) | 65.55 | 39.91 | 55.24 | 23.27 | 72.04 | 61.24 |
| Race | Race LFR w1 | Caucasian | 436 (166 / 270) | 65.60 | 37.61 | 54.22 | 27.41 | 54.91 | 72.06 |

Sex EO raises Female FPR 14.36->21.42% and lowers Male FPR 26.03->16.24%. Race EO raises Caucasian FPR 16.37->37.50% while African-American FPR changes 33.01->31.38%. Sex LFR versus w0 raises Female FPR 6.92->30.77% and lowers Female accuracy 72.65->62.74%, while Male accuracy changes 64.78->64.20%. This concentrated cost explains why a much smaller accuracy gap is not a uniform utility improvement. Race LFR versus w0 raises Caucasian FPR 13.41->27.41% and lowers its accuracy 67.34->65.60%; African-American FPR falls 35.03->23.27% and accuracy is nearly unchanged (65.52->65.55%). All other races remain in the audit, including race-EO fallback decisions and shared race-LFR transformations.

**4. Development effects versus test effects (pp).** Accuracy and targeted-separation changes are intervention minus its stated reference, paired within model seed. Negative accuracy changes are losses; negative gap changes are closer parity.

| Intervention (reference) | Dev accuracy change | Test accuracy change | Dev targeted-separation change | Test targeted-separation change |
| --- | --- | --- | --- | --- |
| Sex EO (original) | -1.81 ± 0.76 | -0.60 ± 0.40 | -13.34 ± 3.95 | -14.15 ± 3.11 |
| Race EO (original) | -2.43 ± 0.77 | -1.00 ± 0.88 | -22.83 ± 8.54 | -17.42 ± 5.78 |
| Sex LFR w1 (matched w0) | -0.13 ± 1.10 | -2.28 ± 0.41 | -38.83 ± 2.93 | -27.12 ± 3.51 |
| Race LFR w1 (matched w0) | -1.52 ± 0.27 | -0.45 ± 0.36 | -29.24 ± 3.00 | -25.54 ± 4.10 |

Original-feature DP C=2 accuracy falls from 68.36% on development to 65.09% on test, a paired -3.28±0.53 pp change. Sex LFR w1 falls 68.46->63.94% (-4.53±0.32 pp), and its sex separation increases 3.00->9.23 pp. The earlier statement of little sex-LFR accuracy cost must therefore remain a development-only observation. Race-LFR targeted separation stays small (6.49->4.46 pp), with a smaller utility penalty on test than development. EO calibration equality remains neither a development nor test guarantee.

The split is stratified on Y, not protected-group × Y cells. Overall prevalence is similar, but Female prevalence changes 46/122=37.70% in development to 70/226=30.97% in test, while Male prevalence is 47.47% versus 48.76%. African-American/Caucasian test prevalence is 52.04%/38.07%, versus 53.77%/36.36% on development. Different subgroup composition and finite reference/calibration/evaluation sizes are plausible contributors to changed gaps and precision; these observations do not identify a single cause. Five-seed SD does not quantify data-split uncertainty. We retain the pre-test model/norm choices rather than retuning to these results.

**5. Clipping sweep on held-out test: original features.** Epsilon remains approximately 1 and delta remains 1/30,860; changing C scales absolute Gaussian noise. Both clipping-only and DP results are retained. Separation columns are pp.

| C | Clipping-only accuracy (%) | DP accuracy (%) | DP positive predictions (%) | DP sex separation | DP race separation |
| --- | --- | --- | --- | --- | --- |
| 0.5 | 59.63 ± 2.66 | 59.66 ± 2.41 | 7.95 ± 4.25 | 7.98 ± 3.16 | 11.27 ± 4.48 |
| 1 | 65.18 ± 0.21 | 65.10 ± 0.39 | 30.30 ± 1.60 | 16.75 ± 2.58 | 24.52 ± 4.41 |
| 2 | 65.52 ± 0.41 | 65.09 ± 0.37 | 36.02 ± 2.17 | 19.33 ± 2.99 | 25.30 ± 6.68 |
| 5 | 65.55 ± 0.33 | 65.72 ± 1.13 | 36.74 ± 2.51 | 18.43 ± 9.63 | 24.52 ± 6.46 |

SGD test accuracy is 65.41±0.69%; Poisson-unclipped is 65.46±0.20%. At C=0.5, clipping-only and DP both have about 59.6% accuracy and predict positives for only about 8% of people; smaller separation gaps accompany poor utility/recall. This supports a clipping contribution in that regime, rather than attributing the entire loss to Gaussian noise. At C=1/2, DP accuracy is nearly identical (65.10/65.09%); C=5 has the highest observed test grid mean (65.72%) but larger run variability. C=2 was selected from development and remains the predeclared intervention setting; this held-out ranking is reported without changing the experiment or declaring a universally optimal C.

**6. Does fairness preprocessing specifically reduce the DP accuracy penalty?** Define the cost as SGD accuracy minus DP accuracy within each representation, then compare costs across representations. Negative changes mean a smaller DP cost; all four SGD/DP cells enter the comparison.

| Fairness penalty versus matched w0 | Dev change in DP accuracy cost | Test change in DP accuracy cost |
| --- | --- | --- |
| Sex LFR | -0.75 ± 1.56 | +0.45 ± 0.20 |
| Race LFR | -0.49 ± 0.92 | -0.21 ± 0.40 |

The sex-LFR penalty's effect on DP cost reverses direction: -0.75 pp on development to +0.45 pp on test. Race LFR changes -0.49 to -0.21 pp. Thus the stronger supported claim is improved targeted independence/separation under DP with other costs, not robust elimination of an extra privacy penalty. On raw C=2 features the test DP-versus-SGD accuracy cost is only 0.32±0.60 pp. Group costs are Female 0.44±0.83/Male 0.30±0.69 pp and African-American 0.47±0.97/Caucasian 0.14±0.66 pp, not a clear rule that the smaller group always loses more. This extends the motivating research question with setting-dependent evidence rather than assuming DP must uniformly worsen every measure.

![Held-out DP interventions](results/compas_final_test/report_assets/test_DP_interventions.png)

![Held-out clipping sweep](results/compas_final_test/report_assets/test_clipping_sweep.png)

![Held-out named-group rates](results/compas_final_test/report_assets/test_DP_group_rates.png)

![Development versus test](results/compas_final_test/report_assets/test_development_comparison.png)

**Audit and preservation:** 129 tests passed before the frozen evaluation; all 131 now pass after adding two numeric-comparison compatibility tests. Independent audit reconstructs 130 checkpoints, 160,550 raw scores, 271,700 decision probabilities, 4,400 test group confusion matrices, 74,100 transformed values and 40 RDP accountants; verifies 230,560 paired values, 10,560 DP-cost interaction values, 208,866 statistics checks and 46,464 report values. All 4,586 preceding result files are unchanged, including all model/rule bytes, previous development outputs and both Census test studies. All 4,830 unsupported-race EO decisions match original predictions. Four figures inspected. Resume skips 130 checkpoints, preserves 520 run files and 220 outcomes with inference disabled; no second model scoring, fitting or tuning occurs on resume.

The first audit run verified checkpoints/rules/counts but hit a Pandas/NumPy numeric-type error when comparing concatenated tables. Comparison-only driver `6af909a` coerces nullable numeric values to float64 with unchanged tolerances; the frozen protocol/original auditor remain unchanged. [Compatibility provenance](results/compas_final_test/numeric_audit_compatibility.json) verifies all 520 run files were preserved. No scientific result was changed to make verification pass.

**Privacy/status:** no training, rule/map fitting, tuning or new private training release was added. The current training ledger stays at 143 private models/attempts and its epsilon/delta bounds are unchanged. Historical training-summary flags remain development-only; this separate test study records held-out evaluation. EO applies postprocessing under the existing public-auxiliary assumption; nonprivate controls and descriptive outputs still prevent a whole-repository DP claim. Individual predictions/transformed matrices remain local/ignored. COMPAS phases 0-4 are complete for this approved scope. Remaining core work is report/synthesis/delivery; Diabetes130 training, Census race-LFR test extensions, more seeds and optional budgets/norms are retained as deferred tasks, not silently completed or canceled.

Sources: [pre-outcome freeze](results/compas_final_test/protocol.json), [130-model inventory](results/compas_final_test/inventory.json), [all 44 test condition summaries](results/compas_final_test/report_assets/test_summary.csv), [88 test/development summaries](results/compas_final_test/report_assets/test_development_summary.csv), [all 1760 group summaries](results/compas_final_test/report_assets/absolute_group_rates.csv), [base-score metrics](results/compas_final_test/aggregate/base_score_mean_std.csv), [paired contrasts](results/compas_final_test/aggregate/overall_paired_mean_std.csv), [group contrasts](results/compas_final_test/aggregate/group_paired_mean_std.csv), [test/development changes](results/compas_final_test/aggregate/overall_test_development_mean_std.csv), [DP-cost interactions](results/compas_final_test/aggregate/overall_dp_interactions_mean_std.csv), [privacy accounting](results/compas_final_test/aggregate/privacy_accounting.json), [delivery audit](results/compas_final_test/delivery_validation.json), [resume validation](results/compas_final_test/resume_validation.json).

## 26. Employment and Income race-LFR test extensions (completed December 5)

**Status:** all 60 approved saved race-LFR models are now evaluated and independently audited on the original test roles. Alongside the earlier frozen comparisons, the main baseline/clipping/intervention development work and baseline/sex-LFR/race-LFR/EO test comparisons are complete for Employment, Income and COMPAS. Some later Census clipping/EO follow-ups remain development-only. Diabetes130 and optional robustness/budget extensions remain deferred; completing this scope does not mark them done.

**Test history:** this is a later extension on test sets previously used to evaluate other methods, not a fresh untouched holdout or a new split. Protocol `45efe8e` was pushed before any new race-LFR model scoring. All model/map/threshold/group choices are inherited from the completed development study; no test-based selection, retraining or refitting occurred. Both earlier Census test studies and the COMPAS test history remain unchanged.

| Setting | Employment | Income |
| --- | --- | --- |
| Original test people / inputs | 60,528 / 87 | 39,144 / 771 |
| Frozen race-LFR weights | 0 and 1 | 0 and 10 |
| New evaluations | 30 existing checkpoints | 30 existing checkpoints |
| Shared settings | K=10, public source 42, original Y, output width preserved | Same |
| Training methods already fitted | SGD, Poisson clipping/no-noise, DP epsilon approximately 1; C=1 | Same |
| MLP seeds / deployment | 42/123/285/2026/2027; fixed final epoch and threshold 0.5 | Same |
| Headline race groups | Original codes 1/2/6/8/9, fixed from development | Same |
| Other groups | All nine races, two sexes and 18 intersections retained | Same |

Thirty matching raw test outcomes are reused. Existing sex-LFR/EO/global-threshold test and development records supply context without new fitting. All following accuracy/rate entries use percentages and fairness gaps use pp. Mean ± sample SD describes five fixed-split MLP runs with fixed public maps, not population confidence intervals. Paired changes are calculated within task/seed before aggregation. Undefined rates stay missing and denominators below 30 are flagged; five supported races are never reselected on test. Binary sufficiency here is max(PPV gap, NPV gap), not full continuous-score calibration.

**1. Absolute utility and the additional DP cost.** Negative SGD-minus-DP values mean a slightly higher DP mean in this grid; they are not a general benefit of privacy.

| Task | Inputs | SGD accuracy (%) | Clipping-only accuracy (%) | DP accuracy (%) | SGD minus DP (pp) |
| --- | --- | --- | --- | --- | --- |
| Employment | Original features | 77.08 ± 0.47 | 75.49 ± 0.38 | 75.50 ± 0.36 | +1.58 ± 0.67 |
| Employment | Race LFR w0 | 75.46 ± 0.07 | 75.22 ± 0.02 | 75.23 ± 0.03 | +0.23 ± 0.07 |
| Employment | Race LFR w1 | 74.79 ± 0.09 | 74.78 ± 0.02 | 74.78 ± 0.02 | +0.01 ± 0.11 |
| Income | Original features | 82.31 ± 0.08 | 79.37 ± 0.03 | 79.38 ± 0.05 | +2.93 ± 0.06 |
| Income | Race LFR w0 | 78.53 ± 0.03 | 78.53 ± 0.02 | 78.53 ± 0.02 | -0.00 ± 0.03 |
| Income | Race LFR w10 | 77.07 ± 0.02 | 76.93 ± 0.01 | 76.93 ± 0.01 | +0.14 ± 0.02 |

Race representation-only compression already removes much of the additional SGD-to-DP loss while reducing absolute SGD accuracy. Under DP, adding the race penalty costs 0.45±0.04 pp for Employment and 1.60±0.01 pp for Income versus matched weight 0; fair DP accuracy also remains below raw inputs. Clipping-only and DP means remain close. This representation grid lacks a separate unclipped-Poisson control, so its SGD-to-clipped contrast changes both sampling and clipping; the earlier raw-feature ablations isolate those components.

**2. All four fairness criteria under DP.** Smaller gaps mean closer parity. Each per-seed gap is calculated before averaging; mean gaps can differ from gaps between averaged rates.

| Task | Inputs | Attribute | Accuracy parity gap | Independence | Separation | Binary sufficiency |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Original features | Race | 1.87 ± 0.21 | 24.89 ± 1.03 | 26.21 ± 1.57 | 8.16 ± 0.79 |
| Employment | Original features | Sex | 6.70 ± 0.43 | 7.61 ± 1.19 | 6.05 ± 0.79 | 9.15 ± 0.67 |
| Employment | Race LFR w0 | Race | 2.86 ± 0.09 | 21.16 ± 0.32 | 18.57 ± 0.44 | 7.27 ± 0.17 |
| Employment | Race LFR w0 | Sex | 6.52 ± 0.02 | 11.95 ± 0.18 | 10.03 ± 0.18 | 7.68 ± 0.06 |
| Employment | Race LFR w1 | Race | 3.83 ± 0.11 | 6.94 ± 0.33 | 8.00 ± 0.37 | 16.05 ± 0.28 |
| Employment | Race LFR w1 | Sex | 6.68 ± 0.09 | 13.58 ± 0.15 | 11.70 ± 0.26 | 7.30 ± 0.04 |
| Income | Original features | Race | 7.15 ± 0.18 | 44.02 ± 0.53 | 52.62 ± 1.08 | 9.46 ± 0.73 |
| Income | Original features | Sex | 1.93 ± 0.02 | 15.57 ± 0.29 | 9.03 ± 0.29 | 4.13 ± 0.19 |
| Income | Race LFR w0 | Race | 7.91 ± 0.05 | 43.95 ± 0.08 | 49.12 ± 0.09 | 11.79 ± 0.28 |
| Income | Race LFR w0 | Sex | 1.70 ± 0.02 | 18.02 ± 0.03 | 12.56 ± 0.09 | 3.50 ± 0.02 |
| Income | Race LFR w10 | Race | 9.27 ± 0.07 | 2.80 ± 0.08 | 15.33 ± 0.16 | 38.44 ± 0.02 |
| Income | Race LFR w10 | Sex | 2.21 ± 0.02 | 22.92 ± 0.04 | 18.63 ± 0.08 | 1.17 ± 0.03 |

The race penalty reduces independence/separation on both tasks. Against w0, Employment independence changes 21.16→6.94 pp and separation 18.57→8.00 pp; Income changes 43.95→2.80 and 49.12→15.33 pp. Race sufficiency worsens 7.27→16.05 pp and 11.79→38.44 pp. Race accuracy-parity gaps also worsen. Sex independence/separation worsen in both tasks, while sex sufficiency improves. These are criterion-specific, attribute-specific improvements rather than a uniform fairness gain.

**3. Do the development findings transfer?** Entries are fair minus matched race w0, in pp. Negative accuracy changes are losses; negative gap changes are closer parity.

| Task | Split | Accuracy change | Race independence change | Race separation change | Race sufficiency change | Sex separation change |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Development | -0.57 ± 0.04 | -14.38 ± 0.66 | -12.77 ± 0.80 | +10.96 ± 0.61 | +2.15 ± 0.36 |
| Employment | Test | -0.45 ± 0.04 | -14.21 ± 0.53 | -10.57 ± 0.58 | +8.77 ± 0.44 | +1.67 ± 0.26 |
| Income | Development | -1.91 ± 0.01 | -42.56 ± 0.10 | -30.69 ± 0.25 | +23.23 ± 0.75 | +6.37 ± 0.10 |
| Income | Test | -1.60 ± 0.01 | -41.16 ± 0.14 | -33.79 ± 0.23 | +26.65 ± 0.30 | +6.07 ± 0.07 |

The main directions transfer to test: race independence/separation improve, and accuracy/race sufficiency/sex separation deteriorate. Accuracy penalties are somewhat smaller on test than development (Employment 0.45 versus 0.57 pp; Income 1.60 versus 1.91 pp). Fair Income independence is 2.80 pp on test rather than development's 0.83 pp; near equality on development is not a guarantee of equality for other people. No settings were changed to restore the development figures.

![Race LFR development and test](results/race_lfr_final_test/report_assets/race_LFR_test_development.png)

**4. Which groups bear the costs?** Arrows show race w0 → fair weight under DP. Values are five-seed means; the complete group table also gives SD, valid-seed counts and denominator flags. Employment Y=1 is ESR 1; Income Y=1 is income above $50,000. Original race categories remain separate; Some Other Race alone is code 8, not a merge of smaller races.

| Task | Race | Test n | Y=1 (%) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | White alone | 37937 | 56.56 | 75.64 → 75.34 | 64.81 → 66.02 | 85.76 → 86.56 | 37.52 → 39.27 | 74.85 → 74.16 | 77.11 → 77.64 |
| Employment | Black alone | 2975 | 46.79 | 72.78 → 71.52 | 53.55 → 64.13 | 78.13 → 88.10 | 31.93 → 43.06 | 68.27 → 64.28 | 77.97 → 84.48 |
| Employment | Asian alone | 9893 | 60.25 | 75.51 → 75.24 | 73.46 → 67.39 | 90.63 → 85.37 | 47.42 → 40.12 | 74.34 → 76.34 | 78.74 → 72.98 |
| Employment | Some Other Race alone | 6600 | 60.53 | 74.31 → 73.23 | 74.70 → 71.08 | 90.49 → 86.60 | 50.50 → 47.27 | 73.32 → 73.75 | 77.24 → 71.97 |
| Employment | Two or More Races | 2305 | 60.87 | 74.20 → 73.25 | 69.00 → 66.41 | 85.49 → 82.58 | 43.35 → 41.26 | 75.42 → 75.69 | 71.51 → 68.43 |
| Income | White alone | 24278 | 44.18 | 78.85 → 78.68 | 46.27 → 42.49 | 78.44 → 73.95 | 20.82 → 17.59 | 74.88 → 76.89 | 82.27 → 79.99 |
| Income | Black alone | 1678 | 36.23 | 76.11 → 75.83 | 35.69 → 42.07 | 66.28 → 74.70 | 18.30 → 23.53 | 67.30 → 64.33 | 81.00 → 84.18 |
| Income | Asian alone | 6601 | 47.39 | 74.71 → 74.43 | 53.63 → 42.63 | 79.90 → 68.00 | 29.97 → 19.78 | 70.60 → 75.59 | 79.46 → 73.57 |
| Income | Some Other Race alone | 4461 | 20.04 | 82.62 → 70.38 | 9.68 → 41.45 | 30.78 → 79.53 | 4.39 → 31.91 | 63.73 → 38.45 | 84.64 → 92.99 |
| Income | Two or More Races | 1623 | 35.86 | 80.21 → 79.65 | 31.47 → 44.25 | 66.29 → 83.33 | 12.01 → 22.40 | 75.53 → 67.53 | 82.36 → 89.28 |

Employment Black-alone FPR increases 31.93→43.06%, with TPR increasing 78.13→88.10% and accuracy falling 72.78→71.52%. On Income, Some Other Race-alone FPR increases 4.39→31.91% and TPR 30.78→79.53%, while accuracy falls 82.62→70.38% (12.23 pp). Its PPV falls 63.73→38.45%. Equalizing positive rates can create many more false positives for a group with lower positive-label prevalence. Asian-alone TPR/FPR both decrease on both tasks. Smaller aggregate gaps do not imply that every group gains accuracy or that positive predictions are equally reliable. Different group prevalences are descriptive context, not a causal explanation established by this experiment.

![Test group changes under race LFR](results/race_lfr_final_test/report_assets/race_LFR_test_group_changes.png)

**5. Context against existing interventions, same DP epsilon approximately 1/C=1.** Accuracy includes SD; gap columns give mean pp, with all SDs/valid counts in the complete table. EO uses frozen calibration-fitted randomized rules and expected confusion rates; its PPV/NPV are ratios of expected counts. No EO or threshold rule was fitted again.

| Task | Pipeline | Accuracy (%) | Race independence | Race separation | Race sufficiency | Sex independence | Sex separation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | Original features | 75.50 ± 0.36 | 24.89 | 26.21 | 8.16 | 7.61 | 6.05 |
| Employment | Global threshold | 75.71 ± 0.31 | 25.51 | 25.43 | 7.26 | 7.72 | 7.09 |
| Employment | Sex LFR w0 | 75.22 ± 0.02 | 19.87 | 17.12 | 7.11 | 13.36 | 11.43 |
| Employment | Sex LFR w10 | 75.22 ± 0.01 | 21.71 | 20.70 | 7.00 | 1.22 | 8.91 |
| Employment | Race LFR w0 | 75.23 ± 0.03 | 21.16 | 18.57 | 7.27 | 11.95 | 10.03 |
| Employment | Race LFR w1 | 74.78 ± 0.02 | 6.94 | 8.00 | 16.05 | 13.58 | 11.70 |
| Employment | Sex EO | 73.60 ± 0.26 | 23.41 | 26.04 | 9.12 | 4.23 | 0.25 |
| Employment | Race EO | 72.97 ± 0.25 | 6.70 | 2.76 | 12.33 | 7.28 | 6.01 |
| Income | Original features | 79.38 ± 0.05 | 44.02 | 52.62 | 9.46 | 15.57 | 9.03 |
| Income | Global threshold | 79.34 ± 0.06 | 42.62 | 53.18 | 9.27 | 15.60 | 10.28 |
| Income | Sex LFR w0 | 78.53 ± 0.01 | 43.86 | 49.05 | 12.38 | 18.06 | 12.44 |
| Income | Sex LFR w10 | 77.24 ± 0.02 | 45.13 | 52.48 | 18.14 | 0.64 | 8.64 |
| Income | Race LFR w0 | 78.53 ± 0.02 | 43.95 | 49.12 | 11.79 | 18.02 | 12.56 |
| Income | Race LFR w10 | 76.93 ± 0.01 | 2.80 | 15.33 | 38.44 | 22.92 | 18.63 |
| Income | Sex EO | 78.96 ± 0.10 | 43.07 | 54.81 | 9.19 | 7.22 | 0.23 |
| Income | Race EO | 74.26 ± 0.14 | 13.34 | 5.30 | 28.68 | 14.18 | 9.24 |

Race EO achieves closer race separation than race LFR on both Census tasks (2.76 versus 8.00 pp for Employment; 5.30 versus 15.33 pp for Income), at lower accuracy (72.97 versus 74.78%; 74.26 versus 76.93%). The development claim that race LFR has closer independence than race EO on both tasks does not fully transfer: Employment EO has a slightly smaller test independence gap (6.70 versus 6.94 pp). Income race LFR retains much closer independence (2.80 versus 13.34 pp), but larger sufficiency gaps. Sex LFR targets sex independence; sex EO targets sex separation. None optimizes every criterion, and their auxiliary-data/inference requirements differ.

![Frozen DP test intervention trade-offs](results/race_lfr_final_test/report_assets/test_intervention_tradeoffs.png)

**6. Fairness mitigation versus privacy-specific mitigation.** DP accuracy cost means SGD minus DP within a representation. The table compares these costs across representations; negative changes indicate a smaller additional DP cost.

| Task | Representation comparison | Dev change in DP accuracy cost | Test change in DP accuracy cost |
| --- | --- | --- | --- |
| Employment | Race LFR w0 versus Original features | -1.68 ± 0.74 | -1.35 ± 0.74 |
| Employment | Race LFR w1 versus Original features | -1.95 ± 0.69 | -1.57 ± 0.70 |
| Employment | Race LFR w1 versus Race LFR w0 | -0.27 ± 0.10 | -0.22 ± 0.10 |
| Income | Race LFR w0 versus Original features | -2.77 ± 0.06 | -2.93 ± 0.07 |
| Income | Race LFR w10 versus Original features | -2.70 ± 0.03 | -2.79 ± 0.07 |
| Income | Race LFR w10 versus Race LFR w0 | +0.08 ± 0.04 | +0.15 ± 0.03 |

Much of the apparent reduction relative to raw features already occurs at weight 0. Adding the fairness penalty further reduces the DP cost on Employment by 0.22±0.10 pp, but increases it on Income by 0.15±0.03 pp. The race penalty therefore improves targeted parity under DP without uniformly reducing the extra privacy-related accuracy cost. Absolute predictive utility and SGD-to-DP loss must remain separate conclusions.

**Connection to the research questions and the three datasets:**

- For RQ1, retain within-dataset SGD/DP group comparisons and clipping controls; do not infer that DP uniformly worsens every fairness measure or always harms the smallest group most.
- For RQ2, race LFR improves targeted independence/separation on test across both Census tasks and COMPAS, with accuracy and sufficiency costs against matched weight 0. Method rankings differ: race EO gives closer separation on Census, whereas the completed COMPAS C=2 comparison favors race LFR over race EO in accuracy and race separation. This is evidence of setting dependence, not universal method superiority.
- For RQ3, these extensions add no new privacy budget or clipping norm. Intervention test results cover epsilon approximately 1 at Census C=1 and COMPAS C=2; the earlier epsilon/clipping studies remain the basis for parameter trends. More intervention-by-epsilon coverage is optional work.
- Dataset comparisons are not controlled causal explanations: Census tasks overlap in people, use five-group race LFR and share one state/year; COMPAS uses a smaller cohort, a binary race-fitting objective, different target/base rates and a different C/privacy sampling schedule. Group support and auxiliary-data sizes also differ. Compare effects within each dataset and describe these limitations when interpreting differences. Five model seeds do not measure data-split, household, reference-initialization or population uncertainty.

**Verification and privacy:** all 137 tests pass before scoring. Independent audit reconstructs 60 checkpoints/2,990,160 scores, 35,445,960 original encoded values, 70,891,920 transformed values, 1,740 native group confusions and 20 RDP accountants. It verifies 12,600 rate checks, 1,920 gaps, 122,850 paired values, 5,400 DP-cost values, 142,712 statistics checks and 36,348 report checks. All 5,144 preceding artifacts are unchanged, including prior development results, all three original test histories and model/map/rule bytes. Three figures inspected; clarified plot labels leave every numeric report CSV unchanged. Resume skips all 60, preserves 240 run files and performs no loading, transformation or model inference.

The first frozen auditor completed numerical reconstruction but hit a missing SHA-helper import at its final preservation check. The delivery driver supplies only that alias; the original auditor, frozen protocol, equations and tolerances remain unchanged. The full delivery audit then passes, and [compatibility provenance](results/race_lfr_final_test/audit_helper_compatibility.json) confirms all 240 run files are unchanged. No scientific result was altered to pass verification.

No training, map/rule fitting, tuning or new private training release occurred. The current ledger remains at 143 private models/attempts with unchanged conservative basic-composition bounds. Training guarantees remain conditional on fixed public auxiliary data; nonprivate baselines and descriptive test releases prevent a whole-repository DP claim. Individual predictions, checkpoints and transformed matrices remain local/ignored. Historical training-summary flags remain development-only; this separate study records test evaluation. Main three-dataset experiments are complete for the approved scope. Next priority is final cross-dataset report/presentation and delivery; later clipping/EO test extensions, Diabetes130, more seeds and budget/norm coverage remain optional/deferred.

Sources: [frozen protocol](results/race_lfr_final_test/protocol.json), [completion](results/race_lfr_final_test/completion.json), [all pipeline summaries](results/race_lfr_final_test/report_assets/pipeline_summary.csv), [all group rates](results/race_lfr_final_test/report_assets/absolute_group_rates.csv), [existing/new intervention comparison](results/race_lfr_final_test/report_assets/intervention_comparison.csv), [paired contrasts](results/race_lfr_final_test/aggregate/paired_mean_std.csv), [paired group contrasts](results/race_lfr_final_test/aggregate/group_paired_mean_std.csv), [development-test differences](results/race_lfr_final_test/aggregate/test_minus_development_mean_std.csv), [DP-cost comparisons](results/race_lfr_final_test/aggregate/DP_cost_mean_std.csv), [unchanged privacy accounting](results/race_lfr_final_test/aggregate/privacy_accounting.json), [delivery audit](results/race_lfr_final_test/delivery_validation.json), [resume audit](results/race_lfr_final_test/resume_validation.json), [plot provenance](results/race_lfr_final_test/report_assets/provenance.json). See [COMPAS test findings](#25-compas-complete-held-out-test-study-completed-december-4) for the separate C=2 study.
