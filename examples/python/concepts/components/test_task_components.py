from playwright.sync_api import Page

from components.task_form_component import TaskFormComponent
from components.task_view_component import TaskViewComponent
from elements.controls import Text


def test_remove_only_one_of_two_identical_titles(page: Page) -> None:
    page.set_content("""
        <div><span data-testid="task-7-title">Ship</span>
        <button data-testid="task-7-delete" onclick="this.parentElement.remove()">Delete</button></div>
        <div><span data-testid="task-9-title">Ship</span>
        <button data-testid="task-9-delete" onclick="this.parentElement.remove()">Delete</button></div>
    """)
    task = TaskViewComponent(page)
    task.check_visible(7, "Ship")
    task.check_visible(9, "Ship")

    task.delete(9)

    task.check_removed(9)
    task.check_visible(7, "Ship")


def test_submit_a_new_title(page: Page) -> None:
    page.set_content("""
        <input data-testid="new-title">
        <button data-testid="create">Create</button>
        <script>
          document.querySelector("button").onclick = () => {
            document.querySelector("output").value = document.querySelector("input").value
          }
        </script>
        <output data-testid="result"></output>
    """)
    form = TaskFormComponent(page)

    form.create_task("Ship")

    Text(page, "result").check_text("Ship")
