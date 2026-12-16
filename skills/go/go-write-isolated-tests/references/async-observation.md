# Observe asynchronous behavior

Choose the observable contract first: a final public state, an emitted event or a specific
transactional boundary. Use a component test for an internal transient state when that is
the intended boundary; do not race a continuously running worker from a black-box suite.

For event delivery, establish the consumer/subscription before triggering the action.
Make readiness explicit in a hook or prepared fixture instead of relying on a lazy accessor
that first resolves during verification. Own cancellation and closure with that fixture.

Trigger the mutation once. Observe with a bounded context and the scenario's correlation
key. Separate unrelated traffic from the expected event without discarding relevant errors.
Record the last observations when a deadline expires. Final-state polling can start after
the action; event capture often cannot.

Use a read/observer workflow for polling or stream handling. It returns observations or an
error; an expectation applies the business contract. Do not introduce universal "eventually"
helpers that silently retry the mutation, swallow transport failures or accept any event.

Assert exact values/cardinality only when guaranteed by the contract and isolated state.
Order must be contractual. Absence needs a justified observation window. Cancellation,
goroutine completion and dependency cleanup must also work after a failed assertion.
