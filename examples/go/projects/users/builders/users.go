package builders

import (
	"crypto/rand"

	v1 "github.com/Nikita-Filonov/api-go-autotests-server/gen/go/v1"
	"github.com/google/uuid"

	"example.org/qa/examples/projects/users/models"
)

type Registration struct {
	User     models.User
	Password string
}

type Builder struct{}

func (Builder) Registration() Registration {
	return Registration{
		User: models.User{
			Email:      uuid.NewString() + "@example.org",
			FirstName:  "Ada",
			LastName:   "Byron",
			MiddleName: "Augusta",
		},
		Password: rand.Text(),
	}
}

func (r Registration) CreateRequest() *v1.CreateUserRequest {
	return &v1.CreateUserRequest{
		Email:      r.User.Email,
		Password:   r.Password,
		FirstName:  r.User.FirstName,
		LastName:   r.User.LastName,
		MiddleName: r.User.MiddleName,
	}
}

func (r Registration) LoginRequest() *v1.LoginRequest {
	return &v1.LoginRequest{Email: r.User.Email, Password: r.Password}
}

func (Builder) Rename(name string) models.UpdateUserRequest {
	return models.UpdateUserRequest{FirstName: &name}
}
