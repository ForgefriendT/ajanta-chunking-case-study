# Step 1 - Case study calculations

## Task 85.2 (a) - Boundary defects in the 9,800 S1 chunks

| Defect                                    | Chunks | Calculation   | Percentage |
|-------------------------------------------|--------|---------------|------------|
| Starts in the middle of a sentence        | 2,350  | 2,350 / 9,800 | 23.98%     |
| Contains text from two different sections | 1,960  | 1,960 / 9,800 | 20.00%     |
| Contains text from two different SOPs     | 410    | 410 / 9,800   | 4.18%      |

## Task 85.2 (b) - Chance that at least one of the 5 retrieved S1 chunks has the defect

| Defect                                    | Share of chunks | Calculation        | Chance per question |
|-------------------------------------------|-----------------|--------------------|---------------------|
| Starts in the middle of a sentence        | 23.98%          | 1 - (1 - 0.2398)^5 | 74.6%               |
| Contains text from two different sections | 20.00%          | 1 - (1 - 0.2000)^5 | 67.2%               |
| Contains text from two different SOPs     | 4.18%           | 1 - (1 - 0.0418)^5 | 19.2%               |

## Task 85.2 - Data sanity check

310 SOPs joined into one text have only 309 joins between files, so at most 309 fixed chunks can contain two SOPs. The audit reports 410. Possible reasons: some files hold more than one SOP, or the audit also counted cross-references (e.g. 'see SOP-027'). This should be checked with the safety team.

## Task 85.3 (a) - Error rate of each strategy

| Strategy         | Missing-step rate | Mixed-SOP rate | Either error (upper bound) |
|------------------|-------------------|----------------|----------------------------|
| S1 Fixed         | 19/90 = 21.1%     | 11/90 = 12.2%  | 30/90 = 33.3%              |
| S2 Recursive     | 13/90 = 14.4%     | 9/90 = 10.0%   | 22/90 = 24.4%              |
| S3 Heading-aware | 5/90 = 5.6%       | 2/90 = 2.2%    | 7/90 = 7.8%                |

## Task 85.3 (a) - Relative reduction in errors

| Error type   | Change   | Calculation    | Relative reduction |
|--------------|----------|----------------|--------------------|
| Missing step | S1 -> S3 | (19 - 5) / 19  | 73.7%              |
| Missing step | S1 -> S2 | (19 - 13) / 19 | 31.6%              |
| Missing step | S2 -> S3 | (13 - 5) / 13  | 61.5%              |
| Mixed SOP    | S1 -> S3 | (11 - 2) / 11  | 81.8%              |
| Mixed SOP    | S1 -> S2 | (11 - 9) / 11  | 18.2%              |
| Mixed SOP    | S2 -> S3 | (9 - 2) / 9    | 77.8%              |

## Task 85.3 (b) - Monthly input cost (15,000 questions, Rs. 30 per million tokens)

| Strategy         | Prompt tokens / question | Tokens / month | Million tokens | Cost / month | Cost per 1,000 questions | Cost / year   |
|------------------|--------------------------|----------------|----------------|--------------|--------------------------|---------------|
| S1 Fixed         | 1,500                    | 22,500,000     | 22.50          | Rs. 675.00   | Rs. 45.00                | Rs. 8,100.00  |
| S2 Recursive     | 1,350                    | 20,250,000     | 20.25          | Rs. 607.50   | Rs. 40.50                | Rs. 7,290.00  |
| S3 Heading-aware | 2,050                    | 30,750,000     | 30.75          | Rs. 922.50   | Rs. 61.50                | Rs. 11,070.00 |

## Task 85.3 (b) - Is S3 worth the extra cost?

| Comparison | Extra cost / month | Extra % | Missing-step answers avoided / month | Mixed-SOP answers avoided / month | Extra cost per bad answer avoided |
|------------|--------------------|---------|--------------------------------------|-----------------------------------|-----------------------------------|
| S3 vs S1   | Rs. 247.50         | 36.7%   | 2,333                                | 1,500                             | Rs. 0.065                         |
| S3 vs S2   | Rs. 315.00         | 51.9%   | 1,333                                | 1,167                             | Rs. 0.126                         |

## Task 85.5 (a) - Context size each strategy received with k = 5

| Strategy         | Avg tokens / chunk | k x chunk size  | Reported prompt tokens | More context than S1 |
|------------------|--------------------|-----------------|------------------------|----------------------|
| S1 Fixed         | 300                | 5 x 300 = 1,500 | 1,500                  | baseline             |
| S2 Recursive     | 270                | 5 x 270 = 1,350 | 1,350                  | -10.0%               |
| S3 Heading-aware | 410                | 5 x 410 = 2,050 | 2,050                  | 36.7%                |

## Task 85.5 (b) - Token-matched design: chunks that fit in the same budget

| Token budget | Strategy         | Budget / chunk size | Chunks retrieved (k) | Tokens actually used |
|--------------|------------------|---------------------|----------------------|----------------------|
| 1,500        | S1 Fixed         | 1,500 / 300 = 5.00  | 5                    | 1,500                |
| 1,500        | S2 Recursive     | 1,500 / 270 = 5.56  | 5                    | 1,350                |
| 1,500        | S3 Heading-aware | 1,500 / 410 = 3.66  | 3                    | 1,230                |
| 2,050        | S1 Fixed         | 2,050 / 300 = 6.83  | 6                    | 1,800                |
| 2,050        | S2 Recursive     | 2,050 / 270 = 7.59  | 7                    | 1,890                |
| 2,050        | S3 Heading-aware | 2,050 / 410 = 5.00  | 5                    | 2,050                |

## Task 85.5 - 95% confidence range of each error rate (only 90 questions)

| Error type   | Strategy | Errors | 95% range (Wilson) |
|--------------|----------|--------|--------------------|
| Missing step | S1       | 19/90  | 14.0% to 30.6%     |
| Missing step | S2       | 13/90  | 8.6% to 23.2%      |
| Missing step | S3       | 5/90   | 2.4% to 12.4%      |
| Mixed SOP    | S1       | 11/90  | 7.0% to 20.6%      |
| Mixed SOP    | S2       | 9/90   | 5.4% to 17.9%      |
| Mixed SOP    | S3       | 2/90   | 0.6% to 7.7%       |

## Task 85.5 - Is the difference bigger than luck? (Fisher exact test)

| Error type   | Comparison | p-value | Verdict                    |
|--------------|------------|---------|----------------------------|
| Missing step | S1 vs S3   | 0.0036  | real difference (p < 0.05) |
| Missing step | S2 vs S3   | 0.0797  | could be luck (p >= 0.05)  |
| Missing step | S1 vs S2   | 0.3298  | could be luck (p >= 0.05)  |
| Mixed SOP    | S1 vs S3   | 0.0180  | real difference (p < 0.05) |
| Mixed SOP    | S2 vs S3   | 0.0574  | could be luck (p >= 0.05)  |
| Mixed SOP    | S1 vs S2   | 0.8131  | could be luck (p >= 0.05)  |
