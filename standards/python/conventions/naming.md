# Describe what the Python caller receives

Read a call without opening its implementation. A name that implies an immediate lookup should
not conceal a wait, a setup operation or a success-only assertion.

| Family            | Example                                     | Caller’s responsibility                          |
| ----------------- | ------------------------------------------- | ------------------------------------------------ |
| Raw method        | `get_order_api`                             | Inspect status, headers and error payload        |
| Typed convenience | `get_order` in the [client concept][orders] | Use the validated result for an expected success |
| Builder           | `build_order_created`                       | Choose the domain data and identity              |
| Waiting reader    | `wait_for_decision`                         | Judge the returned terminal state                |
| Comparison        | `assert_delivered`                          | Supply the actor and original message            |
| UI check          | `check_removed`                             | Identify the selected task                       |

Use `*_api` when the project exposes both forms and the distinction helps.
[Orders][http-orders] returns raw
responses without a suffix. Preserve that convention inside Orders. Do not add a second method
solely to satisfy a spelling rule.

Give fixtures role names when two instances of the same type must coexist. `sender` and
`receiver` make an accidental reversal visible. A single `user` is fine in a one-actor
scenario.

Check the generated pytest ID and Allure title as well as the Python name. Prefer a stable
business variant such as `last-item` to the full repr of a generated object. See
[parameter IDs][parametrization].

[orders]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/clients/http/orders.py
[http-orders]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/clients/http/orders.py
[parametrization]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/pytest/parametrization.md
