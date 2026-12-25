---
rules:
  - Preserve the distinction between omitted fields, explicit `None` and valid falsy values.
---

# Which fields may be absent, null or coerced?

A PATCH needs to distinguish an omitted field from a deliberate clear. A read response may
require the field even when its value is null. Separate models let those contracts evolve
independently.

[python/concepts/schemas/profile.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/schemas/profile.py#L4-L8)

```python
class ProfilePatch(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    display_name: str | None = Field(default=None, serialization_alias="displayName")
    notifications: bool = True
```

For this Pydantic v2 model, serialize with
`model_dump(mode="json", by_alias=True, exclude_unset=True)`. The choice applies to this PATCH
contract. A create request may need explicit defaults.

| Supplied input        | Expected wire fragment     | Lossy alternative                         |
| --------------------- | -------------------------- | ----------------------------------------- |
| No values             | `{}`                       | Unconditional dump sends defaults         |
| `display_name=None`   | `{"displayName": null}`    | Excluding null erases the clear           |
| `notifications=False` | `{"notifications": false}` | Filtering by truthiness drops false       |
| `notifications=True`  | `{"notifications": true}`  | Excluding defaults erases explicit intent |

## Read from the wire

Check status before choosing the model. Validate the actual bytes when the contract is JSON.
Strict validation of JSON and already-decoded Python objects can differ for types such as
UUIDs. Choose strictness and extra-field policy from the compatibility contract. Rejecting
every additive response field can break a client whose contract permits extension.

Run [the patch cases][schemas-guide] with a missing
response key and with a key set to null. Also inspect the actual client serializer. A correct
model can still travel under the wrong alias. See
[Pydantic serialization](https://docs.pydantic.dev/latest/concepts/serialization/).

[schemas-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/schemas/README.md
