package users

import (
	"testing"

	"github.com/Nikita-Filonov/axiom"
)

func TestUsers(t *testing.T) {
	tests := axiom.NewSuiteFactory(
		t,
		func() *suite { return &suite{} },
		axiom.WithSuiteConfigRunner(runner),
	)

	tests.Test("Rename", (*suite).TestRename)
	tests.Test("RejectEmptyName", (*suite).TestRejectEmptyName)
	tests.Run()
}
