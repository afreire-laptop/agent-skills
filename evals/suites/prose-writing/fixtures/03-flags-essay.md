# Feature flags are loans

Every feature flag is a loan. You borrow safety today, and you pay it back when you delete the flag. Most teams never pay. Studies show that 80% of feature flags are never removed.

## How the debt builds

Last spring I counted the flags in our main web app: 312. Of those, 61 were more than a year old, and 19 guarded code paths that no longer had a test. Nobody could say who owned 40 of them. I started calling this "flag debt", because it behaves like debt: it compounds, and the interest is paid by whoever touches the code next.

The interest is real. Each flag doubles the number of states a function can be in. A function behind 3 flags has 8 possible paths, and we tested 2 of them.

## The outage

On 9 February a stale flag took down checkout for 47 minutes. Someone had deleted the new code path but left the flag, which was still on in production config. The deploy passed every test, because every test ran with the flag off.

## Why debt builds

Flags pile up because adding one is cheap and removing one is not. Adding a flag is a one-line change that ships with the feature. Removing it means finding every caller, deleting the dead branch, and convincing someone that the old path is safe to lose. So flags accumulate, and nobody pays them back.

## What we did

We now give every flag an owner and an expiry date when it is created. A CI check fails the build when a flag passes its expiry. Once a month we hold a flag cleanup day.

After we adopted flag cleanup days, our incident rate fell 40%. The same quarter, we also finished moving deploys to the new pipeline, which added canary releases.

## Conclusion

To sum up, feature flags are loans, flag debt compounds, and you should give every flag an owner and an expiry date. Pay your loans back before they take down checkout.
