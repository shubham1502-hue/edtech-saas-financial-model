# Legacy workbook formula audit

The original workbook is preserved unchanged (Git blob 89c72d11f388d2084ebc09b61d48eb00dd2538a9). Read-only OOXML inspection on December 15, 2026 found six worksheets, 829 formula cells, zero missing formula caches, zero cached error cells and no external-link XML parts. This is a structural/cached-value audit, not Excel recalculation.

| Location | Finding | Implication |
| --- | --- | --- |
| Assumptions B17; UnitEconomics B4; PnL B9 | INR 25,000 fully loaded CAC feeds unit economics, while S&M expense is 35% of revenue | 120 new customers imply INR 3,000,000 acquisition cost vs cached INR 2,245,720.81 S&M. The model has no explicit bridge. |
| Dashboard H9 | ABS(PnL!B14)/12 | Positive EBITDA INR 641,634.52 is incorrectly labeled monthly burn INR 53,469.54. |
| Burn & Runway C44/C45 | ABS(AVERAGE(J3:J14)) and ABS(AVERAGE(J15:J26)) | Positive cash generation is misrepresented as burn. |
| Burn & Runway C46 | IF(L38>=0,"Cash positive throughout 36-month model",...) | Final balance alone cannot establish that cash stayed positive at every prior month. |
| UnitEconomics B9/B10/B11/B12 | Sentinel lifetime 999 or zero LTV/ratios for zero denominators | Undefined economics are not equivalent to zero or a known lifetime. |
| PnL B5:B12 and corresponding years | All modeled operating costs are revenue-linked | Constant 10% EBITDA margin is built into assumptions rather than evidence of resilience. |

The original workbook closes with INR 8,883,817.96 cached cash; this is not a validated forecast. No historical metrics or employer data are used.

## Remediation boundary

The independent [planning companion](../scenarios/README.md) makes acquisition cost and cash timing explicit, tests alternative operating assumptions, and tracks earliest cash exhaustion. Its results are not a recalculation of the original workbook. The original workbook remains a legacy learning artifact pending native spreadsheet formula remediation and recalculation. See the separate [companion recalculation](spreadsheet-companion.md#desktop-excel-recalculation). That comparison covers the generated workbook only.
