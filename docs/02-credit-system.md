# RAMduck Credit System (v0.8)

Credits are granted **automatically**.

## Rates

| Action | Credits |
|--------|---------|
| Ask a question | **+0.01** |
| Answer a question | **0.01 + (0.001 × continuous mining hours)** |

### Answer examples
| Continuous hours online | Credits per answer |
|-------------------------|--------------------|
| 0 | 0.010 |
| 1 | 0.011 |
| 2 | 0.012 |
| 10 | 0.020 |

Continuous hours = full hours with **Start Offering Power** on without a long offline gap (~3+ minutes resets the streak).

## API
- `GET /credits?user_id=...` → balance
- Answer rewards use the worker’s current continuous-hour rate at the moment they finish the job.
