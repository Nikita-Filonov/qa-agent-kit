package fixtures

import (
	"context"
	"errors"
	"fmt"

	"github.com/Nikita-Filonov/axiom"
	"github.com/Nikita-Filonov/axiom/plugins/testallure"

	"example.org/qa/examples/projects/users/builders"
)

type account struct {
	builders.Registration
	token string
}

var Account = axiom.DefineFixture("users.account", registerAccount)

func registerAccount(cfg *axiom.Config) (*account, func(), error) {
	registration := builders.Builder{}.Registration()
	response, err := usersClient(cfg, "").Create(cfg.Context.RPC, registration.CreateRequest())
	if err != nil {
		return nil, nil, fmt.Errorf("register user: %w", err)
	}
	id := response.GetUser().GetId()
	if id == "" {
		return nil, nil, errors.New("CreateUser returned no ID")
	}

	registration.User.ID = id
	user := &account{Registration: registration}
	cleanup := func() {
		cfg.Teardown("Delete test account", func() {
			if err := user.delete(cfg); err != nil {
				testallure.T(cfg).Errorf("delete user %s: %v", id, err)
			}
		})
	}
	return user, cleanup, nil
}

func (a *account) delete(cfg *axiom.Config) error {
	// A failed setup may have cancelled the test context before a token was issued.
	ctx := context.Background()
	if a.token == "" {
		if err := a.login(ctx, cfg); err != nil {
			return err
		}
	}
	_, err := usersClient(cfg, a.token).Delete(ctx, a.User.ID)
	return err
}
