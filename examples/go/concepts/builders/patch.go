package builders

type ProfilePatch struct {
	Name    *string `json:"name,omitempty"`
	Enabled *bool   `json:"enabled,omitempty"`
}

func (p ProfilePatch) WithName(name string) ProfilePatch {
	p.Name = &name
	return p
}

func (p ProfilePatch) WithEnabled(enabled bool) ProfilePatch {
	p.Enabled = &enabled
	return p
}
