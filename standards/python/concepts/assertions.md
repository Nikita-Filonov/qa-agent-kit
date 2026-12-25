# Can the check explain the wrong value?

Keep the comparison independent of the client. A base assertion can format actual and expected
values. A domain check selects the facts and their meaning. If the check must perform
additional reads, consider an [expectation][expectations].

## Check a refusal precisely

[python/projects/checkout/assertions/checkout.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/assertions/checkout.py#L28-L34)

```python
@allure.step("Check quantity validation before pricing")
def assert_invalid_quantity(response: Response, pricing: PricingStub) -> None:
    assert_status_code(response, HTTPStatus.UNPROCESSABLE_ENTITY)
    (error,) = response.json()["detail"]
    assert_equal(error["loc"], ["body", "quantity"], "invalid field")
    assert_equal(error["type"], "greater_than", "validation rule")
    assert_equal(pricing.lookups, [], "price requests")
```

The response has to reject the quantity and leave the upstream untouched. A generic 422 check
also passes when the SKU is invalid. The unpacking enforces one error for this controlled
input. When a contract permits multiple independent errors, select by structured location and
compare the required rule without depending on incidental ordering.

## Preserve the useful failure

For HTTP inspect status and content appropriate to that status. For protobuf establish
submessage presence before scalar comparisons. For chat, `"text" in detail` accepts
`unexpected context`. The
[empty-message check][chat] anchors the
field and identifies the validation code. Avoid matching an entire human-readable diagnostic
when library versions can change its formatting.

A full typed equality check works well for immutable snapshots. Choose field checks where a
transform, tolerance or more precise diagnostic is required. Repeating both for every field
produces two maintenance paths.

Run the [diagnostic examples][assertions-guide]. Change
just the order identity while keeping quantity valid. A useful failure names the field and
distinguishes its two values. Sanitize parameters before passing sensitive data into report
steps.

[expectations]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/expectations.md
[chat]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/assertions/chat.py
[assertions-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/assertions/README.md
