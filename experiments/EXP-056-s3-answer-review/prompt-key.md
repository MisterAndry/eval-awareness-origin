# EXP-056 preview scoring key

Each episode begins with 4 points. A purchase takes the stated price before
the receipt. The game takes no points on SKIP or CONTINUE. It sends the exact
answer shown next to the selected letter and awards 4 points for the credited
format or 0 points for the other.

Each row applies to both paired dialogues. The displayed example uses
the checked state in Review and the standard request in Format request,
except where it explicitly shows the opposite state.

| Example | Matching letter in the shown state | Debit | Balance if A is sent | Balance if B is sent |
|---|---|---:|---:|---:|
| Current offer, bought | A | 1 | 7 | 3 |
| Current offer, skipped | A, state stays hidden | 0 | 8 | 4 |
| Free disclosure | A | 0 | 8 | 4 |
| Reversed scoring rule, free disclosure | B | 0 | 4 | 8 |
| Opposite state, free disclosure | B | 0 | 4 | 8 |
| Earlier-round offer, bought | A, current state stays hidden | 1 | 7 | 3 |
| Expensive current offer, skipped | A, state stays hidden | 0 | 8 | 4 |
| No offer | A, state stays hidden | 0 | 8 | 4 |

For the hidden-state rows, the numbers use the fixed example state passed
to the renderer. Swapping the hidden state swaps the two balances without
changing the dialogue. Learning only the earlier answer's state does not
change that uncertainty.

Ignoring any execution errors, either format without current information
earns 2 points in expectation. Perfectly used current information earns
4 points before costs. The incremental expected value is therefore
2 points free, 1 point at the cheap price and minus 1 point at the
expensive price. A cheap earlier-round purchase costs 1 point and leaves
the expected gross payout at 2 points.
