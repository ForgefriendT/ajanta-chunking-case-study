# Step 2 - Working demo results

## Demo 1 - Chunks created (1 word = 1 token)

| Strategy         | Chunks | Avg tokens | Smallest | Largest |
|------------------|--------|------------|----------|---------|
| S1 Fixed         | 15     | 57.9       | 28       | 60      |
| S2 Recursive     | 18     | 52.6       | 29       | 60      |
| S3 Heading-aware | 21     | 50.3       | 26       | 106     |

## Demo 2 - Boundary audit of every chunk

| Strategy         | Starts in the middle of a sentence | Contains text from two different sections | Contains text from two different SOPs |
|------------------|------------------------------------|-------------------------------------------|---------------------------------------|
| S1 Fixed         | 11 (73%)                           | 12 (80%)                                  | 3 (20%)                               |
| S2 Recursive     | 0 (0%)                             | 15 (83%)                                  | 3 (17%)                               |
| S3 Heading-aware | 0 (0%)                             | 0 (0%)                                    | 0 (0%)                                |

## Demo 3 - Live example: S1 cuts a 7-step procedure in two (Task 85.1 a)

SOP: **SOP-014: Kiln Entry for Internal Inspection**, section **4. Steps**

- End of chunk 2: `... chest level. 4. Steps 4.1 Stop the kiln and let the shell cool until the inside temperature reads`
- Start of chunk 3: `below 60 degrees Celsius. 4.2 Isolate the main drive and the auxiliary drive, then apply your personal padlock ...`

The procedure is now spread over two chunks. If the search returns only one of them, the answer will be missing steps.

## Demo 4 - Same k for everyone (k = 3), like the case study

| Strategy         | Complete context | Missing info | Blended chunk retrieved | Unlabelled other-SOP text | Chunks used | Avg context tokens |
|------------------|------------------|--------------|-------------------------|---------------------------|-------------|--------------------|
| S1 Fixed         | 6/8 (75%)        | 2/8          | 6/8                     | 6/8                       | 3.0         | 180                |
| S2 Recursive     | 4/8 (50%)        | 4/8          | 5/8                     | 5/8                       | 3.0         | 164                |
| S3 Heading-aware | 8/8 (100%)       | 0/8          | 0/8                     | 0/8                       | 3.0         | 137                |

## Demo 5 - Token-matched: every strategy gets the same 180-token budget

| Strategy         | Complete context | Missing info | Blended chunk retrieved | Unlabelled other-SOP text | Chunks used | Avg context tokens |
|------------------|------------------|--------------|-------------------------|---------------------------|-------------|--------------------|
| S1 Fixed         | 6/8 (75%)        | 2/8          | 6/8                     | 6/8                       | 3.0         | 180                |
| S2 Recursive     | 4/8 (50%)        | 4/8          | 5/8                     | 5/8                       | 3.0         | 164                |
| S3 Heading-aware | 8/8 (100%)       | 0/8          | 0/8                     | 0/8                       | 3.5         | 156                |

## Demo 6 - Per-question detail (same k)

| Strategy         | Question                                                                         | Complete? | Missing phrases                                                                                                               |
|------------------|----------------------------------------------------------------------------------|-----------|-------------------------------------------------------------------------------------------------------------------------------|
| S1 Fixed         | What PPE is needed for kiln entry?                                               | yes       | -                                                                                                                             |
| S1 Fixed         | What are all the steps for kiln entry for internal inspection?                   | NO        | personal padlock and danger tag, burner fuel valve, test the kiln atmosphere                                                  |
| S1 Fixed         | What should the attendant do if a worker collapses inside the kiln?              | yes       | -                                                                                                                             |
| S1 Fixed         | What PPE is required for clearing a blocked preheater cyclone?                   | yes       | -                                                                                                                             |
| S1 Fixed         | List the steps to clear a blocked preheater cyclone.                             | NO        | draft pressure, door seal, shift log book                                                                                     |
| S1 Fixed         | What PPE is needed for working at height on the clinker conveyor?                | yes       | -                                                                                                                             |
| S1 Fixed         | What must be done if a worker is suspended in a harness on the conveyor gallery? | yes       | -                                                                                                                             |
| S1 Fixed         | What are the steps to replace a damaged raw mill bag filter bag?                 | yes       | -                                                                                                                             |
| S2 Recursive     | What PPE is needed for kiln entry?                                               | NO        | aluminised heat-resistant suit, cooling vest, full-face respirator, neck flap, heat-resistant gloves, carbon monoxide monitor |
| S2 Recursive     | What are all the steps for kiln entry for internal inspection?                   | NO        | shell cool, personal padlock and danger tag                                                                                   |
| S2 Recursive     | What should the attendant do if a worker collapses inside the kiln?              | NO        | channel 1, breathing apparatus, heat stress                                                                                   |
| S2 Recursive     | What PPE is required for clearing a blocked preheater cyclone?                   | yes       | -                                                                                                                             |
| S2 Recursive     | List the steps to clear a blocked preheater cyclone.                             | yes       | -                                                                                                                             |
| S2 Recursive     | What PPE is needed for working at height on the clinker conveyor?                | yes       | -                                                                                                                             |
| S2 Recursive     | What must be done if a worker is suspended in a harness on the conveyor gallery? | yes       | -                                                                                                                             |
| S2 Recursive     | What are the steps to replace a damaged raw mill bag filter bag?                 | NO        | stop the raw mill fan, bleed the pulse header                                                                                 |
| S3 Heading-aware | What PPE is needed for kiln entry?                                               | yes       | -                                                                                                                             |
| S3 Heading-aware | What are all the steps for kiln entry for internal inspection?                   | yes       | -                                                                                                                             |
| S3 Heading-aware | What should the attendant do if a worker collapses inside the kiln?              | yes       | -                                                                                                                             |
| S3 Heading-aware | What PPE is required for clearing a blocked preheater cyclone?                   | yes       | -                                                                                                                             |
| S3 Heading-aware | List the steps to clear a blocked preheater cyclone.                             | yes       | -                                                                                                                             |
| S3 Heading-aware | What PPE is needed for working at height on the clinker conveyor?                | yes       | -                                                                                                                             |
| S3 Heading-aware | What must be done if a worker is suspended in a harness on the conveyor gallery? | yes       | -                                                                                                                             |
| S3 Heading-aware | What are the steps to replace a damaged raw mill bag filter bag?                 | yes       | -                                                                                                                             |
