package fixtures

import (
	"context"
	"errors"
	"fmt"

	"github.com/Nikita-Filonov/axiom"
)

var AccessToken = axiom.DefineFixture("users.token", loginAccount)

func loginAccount(cfg *axiom.Config) (string, func(), error) {
	user := Account.Get(cfg)
	if err := user.login(cfg.Context.RPC, cfg); err != nil {
		return "", nil, err
	}
	return user.token, nil, nil
}

func (a *account) login(ctx context.Context, cfg *axiom.Config) error {
	response, err := authenticationClient(cfg).Login(ctx, a.LoginRequest())
	if err != nil {
		return fmt.Errorf("login for user %s: %w", a.User.ID, err)
	}
	a.token = response.GetToken().GetAccessToken()
	if a.token == "" {
		return errors.New("Login returned no token")
	}
	return nil
}
