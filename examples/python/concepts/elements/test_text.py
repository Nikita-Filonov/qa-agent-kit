from playwright.sync_api import Page

from elements.controls import Text


def test_identify_board_before_selecting_a_row(page: Page) -> None:
    page.set_content("""
        <span data-testid="board-1-task">Other</span>
        <span data-testid="board-2-task">Review</span>
        <span data-testid="board-2-task">Ship</span>
    """)
    task = Text(page, "board-{board_id}-task")

    task.check_text("Review", board_id=2, nth=0)
    task.check_text("Ship", board_id=2, nth=1)
