# Earnings bridge CLI

An adjusted earnings figure is only as useful as its reconciliation. This CLI adds back or removes explicit items, records their sources and tax effects, and calculates the adjusted net result two ways: from reported net earnings and from pre-tax earnings less tax.

```sh
python earnings_bridge_cli.py example.json
```

The synthetic bridge in [example.json](example.json) starts at 750 reported net earnings:

| Item | Pre-tax change | Tax expense change | After-tax change |
| --- | ---: | ---: | ---: |
| Restructuring add-back | +100 | +25 | +75 |
| Disposal gain removal | -80 | -20 | -60 |

Both adjusted results equal 765.00 and the opening net reconciliation passes. If the starting numbers disagree, both adjusted values and a residual remain visible rather than silently correcting the input.

## Adding an adjustment

Use one consistent currency and reporting period. Tax represents expense. For each signed pre-tax change, supply a source and either a marginal tax rate in [0, 1] or the explicit signed change in tax expense, not both.

The output is a mechanical bridge based on stated assumptions. It does not decide which gains and charges should be excluded, calculate deferred taxes, or certify external disclosures. For reporting context see the [SEC's non-GAAP guidance](https://www.sec.gov/rules-regulations/staff-guidance/corporation-finance-interpretations/non-gaap-financial-measures).

No packages needed (Python 3.10+). Numbers are serialized as decimal strings. Run `python -m unittest -v` for the tests. MIT.
