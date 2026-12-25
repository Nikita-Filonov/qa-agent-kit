---
rules:
  - Derive expected values from the contract and independent inputs. Report contract conflicts.
---

# Where does the expected result come from?

A successful response can supply a handle for the next read. It cannot independently establish
that the service honored the request. Identify the source of each expected value before
choosing an assertion library.

| Value                   | Reliable source                                          | Defect that would otherwise pass                      |
| ----------------------- | -------------------------------------------------------- | ----------------------------------------------------- |
| SKU and quantity        | Inputs chosen before submission                          | The service normalizes every quantity to one          |
| Generated ID            | Check the receipt for a usable ID, then read that entity | A list check finds a different recent order           |
| Immutable creation time | Verified creation snapshot                               | Update rewrites the timestamp                         |
| Remaining stock         | Named initial balance and expected outcome               | Reservation exists but stock is deducted twice        |
| Rejection               | Status, contractual reason and relevant unchanged state  | Handler stores invalid data before returning an error |

## Check in dependency order

Check transport completion before decoding a success-only payload. Validate required presence
before walking a nested object. Compare significant values and any independently promised
effect. If a protocol carries rich error data, preserve it through the call. A parser failure
can hide the useful server rejection.

In [Chat][chat], checking whether the
error contains `text` also accepts `unexpected context`. The service renders its validation
detail as a string. The check identifies both the field and minimum-length rule. Prefer
structured fields when available.

## A valid use of actual data

To check that two WebSocket peers received one publication, compare their events including the
generated identity. Separately check the author and content against the sender and original
input. Two equal but incorrect copies must still fail.

Exercise one believable wrong value while keeping the rest of the envelope valid. A schema
error is useful evidence about parsing, but leaves the domain comparison untested.

[chat]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/assertions/chat.py
