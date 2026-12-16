# Set up Go tests with Axiom

Use `go-setup-axiom`.

Build the smallest useful Axiom test foundation for [public contract]. Reuse this project's
Go tooling and select compatible module versions explicitly. Implement one runnable case
with owned setup/cleanup and an independent assertion. Add layers only where their
responsibility is needed. Document how to run it and verify that an incorrect result fails.
