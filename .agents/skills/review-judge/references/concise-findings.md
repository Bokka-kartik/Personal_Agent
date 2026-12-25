<!-- Modified from Caveman for the Personal Agent skill library. -->
# Concise findings

Adapted from Caveman Review. Give the exact location, a reachable trigger,
the impact and a concrete fix. Use exact symbol names. Skip praise, hedging
and narration of the diff. For complex security or architectural findings,
add the reasoning needed to verify the risk.

```text
accounts.ts:42 [must-fix] — A missing user makes user.email throw. Guard the lookup before reading email.
client.ts:23 [should-fix] — A 429 drops queued reads. Retry within the existing backoff limit.
```
