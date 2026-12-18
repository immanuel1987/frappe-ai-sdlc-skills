# Rollback plan: {{version}} on {{site}}

**Roll back if:** {{measurable triggers, such as invoices cannot be submitted for 10 minutes}}

**Decided by:** {{name}} | **Latest time to decide:** {{time}}

| Part | Can be undone? | How | Time | Tested on |
|---|---|---|---|---|
| Code | {{yes}} | {{previous tag}} | {{minutes}} | {{site, date}} |
| Schema | {{yes or no}} | {{how}} | {{minutes}} | {{site, date}} |
| Data changed by patches | {{yes or no}} | {{reverse patch or restore}} | {{minutes}} | {{site, date}} |
| Configuration | {{yes}} | {{how}} | {{minutes}} | {{site, date}} |
| Sent to other systems | {{often no}} | {{correction}} | {{minutes}} | {{note}} |

**Backup:** {{location, time taken, how it was verified}}

**Data lost if restored:** {{everything entered after the backup; accepted by name}}

**After rollback:** {{checks, and who is told}}
