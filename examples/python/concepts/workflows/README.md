# How do you pass a server-generated ID to the next operation?

`InvitationWorkflow` receives a typed client. It creates a team, passes its ID to the
invitation call and returns the invitation. The tests verify both calls and stop at the
first failure.

[Implementation](invitations.py) · [Test](test_invitations.py) · [Full project][chat]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q workflows
```

**Try it.** Pass the team name to `invite`. The returned invitation still looks correct,
but the call check exposes the wrong argument.

[chat]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/workflows/chat.py
