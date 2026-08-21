# Working rules

- State assumptions and trade-offs instead of hiding uncertainty.
- Write the smallest code that solves the current requirement.
- Change only what the current task requires and clean up only problems introduced here.
- Define success in executable terms and keep iterating until those checks pass.
- Validate only at system boundaries. Trust typed internal code and framework guarantees.
- Fail fast. Never swallow errors or add fallback behavior for impossible states.
- Do not create abstractions for one-off operations.
- Prioritize working behavior over ceremonial re-checking or checksum work.
