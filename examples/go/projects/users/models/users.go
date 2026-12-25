package models

type User struct {
	ID         string `json:"id"`
	Email      string `json:"email"`
	FirstName  string `json:"firstName"`
	LastName   string `json:"lastName"`
	MiddleName string `json:"middleName"`
}

type UserResponse struct {
	User User `json:"user"`
}

type UpdateUserRequest struct {
	FirstName *string `json:"firstName,omitempty"`
}

type ErrorResponse struct {
	Detail string `json:"detail"`
}
