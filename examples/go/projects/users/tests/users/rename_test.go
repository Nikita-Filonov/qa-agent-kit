package users

import "github.com/Nikita-Filonov/axiom"

func (s *suite) TestRename() {
	testCase := axiom.NewCase(
		axiom.WithCaseID("USERS-001"),
		axiom.WithCaseName("Renaming a user preserves the other fields across HTTP and gRPC"),
		axiom.WithCaseMeta(axiom.WithMetaStory("Update user"), axiom.WithMetaTag("smoke")),
	)

	s.RunCase(testCase, suiteToolset.Action(func(cfg *axiom.Config, tools suiteTools) {
		expected := tools.User()
		expected.FirstName = "Grace"
		change := tools.Builder.Rename(expected.FirstName)

		response, err := tools.HTTPUsers().Update(cfg.Context.Raw, expected.ID, change)
		tools.Assert.HTTPUpdateUserResponse(response, err, expected)

		stored, err := tools.GRPCUsers().GetMe(cfg.Context.RPC)
		tools.Assert.GRPCGetMeResponse(stored, err, expected)
	}))
}

func (s *suite) TestRejectEmptyName() {
	testCase := axiom.NewCase(
		axiom.WithCaseID("USERS-002"),
		axiom.WithCaseName("An empty first name leaves the profile unchanged"),
		axiom.WithCaseMeta(axiom.WithMetaStory("Update user")),
	)

	s.RunCase(testCase, suiteToolset.Action(func(cfg *axiom.Config, tools suiteTools) {
		original := tools.User()
		before, err := tools.GRPCUsers().GetMe(cfg.Context.RPC)
		tools.Assert.GRPCGetMeResponse(before, err, original)

		response, err := tools.HTTPUsers().Update(cfg.Context.Raw, original.ID, tools.Builder.Rename(""))
		tools.Assert.HTTPEmptyNameError(response, err)

		after, err := tools.GRPCUsers().GetMe(cfg.Context.RPC)
		tools.Assert.GRPCGetMeResponse(after, err, original)
	}))
}
