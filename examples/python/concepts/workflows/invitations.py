from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Team:
    id: str
    name: str


@dataclass(frozen=True)
class Invitation:
    team_id: str
    email: str


class TeamsClient(Protocol):
    def create_team(self, name: str) -> Team: ...
    def invite(self, team_id: str, email: str) -> Invitation: ...


class InvitationWorkflow:
    def __init__(self, client: TeamsClient) -> None:
        self.client = client

    def invite_to_new_team(self, team_name: str, email: str) -> Invitation:
        team = self.client.create_team(team_name)
        return self.client.invite(team.id, email)
