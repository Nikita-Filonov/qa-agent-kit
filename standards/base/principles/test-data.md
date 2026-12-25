# Keep identity, variation and expected results separate

A replay can preserve the order ID and change the event ID. Generating both in a
general-purpose helper on every call silently changes the business case. Decide which values
survive the transition first.

## Facts in a replay

| Value    | First delivery                    | Second delivery                        |
| -------- | --------------------------------- | -------------------------------------- |
| Product  | Fresh SKU owned by the case       | Same SKU                               |
| Order    | One business ID                   | Same ID                                |
| Event    | One delivery identity             | Same or fresh according to the variant |
| Quantity | Three                             | Three                                  |
| Stock    | Ten before the order, seven after | Still seven                            |

Keep the stock arithmetic in a
[named case][products]. The
[replay builder][events] changes only the
selected identity. The observer uses the actual second record’s position. Event identity and
broker position answer different questions.

## Choose a representation

A local literal is fine when it is used once and its unit is obvious. Introduce a domain value
when several fields must stay coherent across setup, action and verification. A fixture can
own creation of a real product. A builder should also work offline.

Generate uniqueness where collisions matter. Keep branch-selecting values explicit. An
unconstrained random quantity can move a successful scenario into insufficient stock. For
generated edge cases, retain enough non-sensitive input to reproduce the failed branch.

## Detect a mistaken default

Send zero, false or an empty string through the actual serialization path. Compare the
transmitted field with the chosen value. A fallback triggered by truthiness may replace the
input with a valid default and test a different scenario. Compare
[Python request semantics][schemas] and
[Go patch variants][builders].

[products]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/testdata/products.py
[events]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/builders/events.py
[schemas]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/schemas.md
[builders]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/builders.md
