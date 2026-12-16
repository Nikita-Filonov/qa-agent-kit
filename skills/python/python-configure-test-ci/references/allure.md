# Allure in Python test CI

Use the project's allure-pytest adapter and add meaningful domain steps and assertion
messages. Attach relevant trace/log/request evidence without credentials or personal data.
Store raw results with pytest --alluredir=<directory>; generating an HTML report is a
separate operation using the project's selected Allure version.

Allure 2 and 3 differ in CLI and history handling. Check the installed version and official
integration guide before choosing generation or publication commands. Preserve test exit
status while uploading artifacts with the provider's always/failure mechanism.

Test failures must remain visible even when report generation also fails. Matrix runs need
separate result directories or artifact names. Do not use passing report-generation status
as a substitute for the pytest result.

[Allure pytest documentation](https://allurereport.org/docs/pytest/)
