**Score: 6.3/10, about 8/10 with the first two fixes.** Weighted for software engineers, so evidence and depth count most.

| Criterion | Weight | Score | Why |
|---|---|---|---|
| Argument | 20% | 8 | "Flags are loans" is clear, and "flag debt" carries it. |
| Evidence and causal precision | 25% | 4 | The opening statistic has no source, and the 40% drop is credited to cleanup days although the canary pipeline shipped the same quarter. |
| Depth and practical judgment | 25% | 7 | Owner, expiry date, and a CI check are concrete and copyable; the 9 February outage shows the cost. |
| Structure and economy | 15% | 6 | "Why debt builds" repeats "How the debt builds", and the conclusion restates the thesis. |
| Voice and memorability | 15% | 7 | Plain, short sentences, and a closing line that lands. |

Weighted total: 1.6 + 1.0 + 1.75 + 0.9 + 1.05 = 6.3.

## Fixes, by impact

Accuracy (requirements):

1. **Source or cut "Studies show that 80% of feature flags are never removed."** Engineers will look for the study, and it is your first claim. Your own count is stronger: "Last spring, 61 of the 312 flags in our main web app were more than a year old."
2. **Don't credit the 40% drop to cleanup days alone.** Replace the paragraph with: "In the same quarter, our incident rate fell 40%. We can't say how much of that came from cleanup days: we also finished moving deploys to the new pipeline, which added canary releases."

Structure and wording (nits):

3. Merge "Why debt builds" into "How the debt builds". Keep "Adding a flag is a one-line change that ships with the feature. Removing it means finding every caller, deleting the dead branch, and convincing someone that the old path is safe to lose." and cut the rest.
4. Cut the first sentence of the conclusion, which restates the essay, and end on "Pay your loans back before they take down checkout."

**What would improve it most: replace the unsourced 80% with your own count of old flags.**
