import pytest
from pydantic import ValidationError

from schemas.profile import Profile, ProfilePatch


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        (ProfilePatch(), {}),
        (ProfilePatch(display_name=None), {"displayName": None}),
        (ProfilePatch(display_name=""), {"displayName": ""}),
        (ProfilePatch(notifications=False), {"notifications": False}),
        (ProfilePatch(notifications=True), {"notifications": True}),
        (
            ProfilePatch(display_name="Ada", notifications=False),
            {"displayName": "Ada", "notifications": False},
        ),
    ],
    ids=["omit", "clear", "empty", "disable", "explicit-default", "rename-and-disable"],
)
def test_patch_preserves_intent(change: ProfilePatch, expected: dict[str, object]) -> None:
    assert change.model_dump(mode="json", by_alias=True, exclude_unset=True) == expected


def test_nullable_response_field_must_be_present() -> None:
    profile = Profile.model_validate({"displayName": None, "notifications": True})
    assert profile.display_name is None

    with pytest.raises(ValidationError, match="displayName"):
        Profile.model_validate({"notifications": True})
