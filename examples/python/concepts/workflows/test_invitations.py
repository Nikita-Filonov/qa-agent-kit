from unittest.mock import create_autospec

import pytest

from workflows.invitations import Invitation, InvitationWorkflow, Team, TeamsClient


def test_invite_uses_the_returned_team_id() -> None:
    client = create_autospec(TeamsClient, instance=True)
    client.create_team.return_value = Team(id="team-7", name="QA")
    client.invite.return_value = Invitation(team_id="team-7", email="ada@example.org")

    result = InvitationWorkflow(client).invite_to_new_team("QA", "ada@example.org")

    client.create_team.assert_called_once_with("QA")
    client.invite.assert_called_once_with("team-7", "ada@example.org")
    assert result is client.invite.return_value


def test_failed_creation_stops_the_workflow() -> None:
    client = create_autospec(TeamsClient, instance=True)
    client.create_team.side_effect = TimeoutError("create team")

    with pytest.raises(TimeoutError, match="create team"):
        InvitationWorkflow(client).invite_to_new_team("QA", "ada@example.org")

    client.invite.assert_not_called()
