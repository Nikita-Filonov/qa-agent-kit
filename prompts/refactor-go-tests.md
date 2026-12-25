# Refactor an Axiom suite

Use `go-refactor-axiom-tests`.

Refactor [Axiom suite] to address [maintenance issue]. Compare registered subtests,
attempt lifetimes, checks and cleanup before and after the change. Preserve plugin
behavior. Run the same uncached selection and use a controlled mismatch to verify that
the active test fails. Report any differences.
