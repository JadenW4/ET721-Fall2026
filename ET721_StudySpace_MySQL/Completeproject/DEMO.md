# Interview and grading checklist
- Draft 1 (5): run draft1/app.py; register, sign in, log out.
- Styling (10): show red/gold dashboard, mobile layout and consistent navigation.
- Login (8): demonstrate registration, incorrect password, correct login and logout.
- Blog (8): publish a post, sign in as another student, comment, like and unlike.
- Tasks (8): create, edit, categorize, complete and delete a task.
- Notes (8): upload a real PNG/JPEG, preview, download and delete.
- Database (10): open MySQL shell, SHOW TABLES, DESCRIBE tasks, SELECT * FROM tasks. Explain PK, FK and unique email.
- README (6): show installation, file descriptions, routes and database components.
- Report (10): submit Project_Report.md.
- Working/deployment (10): demonstrate the full app in Codespaces. Public deployment is optional and not performed.

## Interview explanation
A browser sends form data to a Flask route. The route validates it and uses parameterized MySQL queries. Jinja renders the returned data into HTML; CSS controls appearance. Sessions identify the current user. Passwords are hashed. Tasks and notes are private; blogs are shared among authenticated users. Uploaded images are validated with Pillow and stored outside static. MySQL stores metadata and relationships. The Docker volume preserves database records after restart.

## Before submission
Run the integration test and the manual workflow above. Restart Flask and verify data persists. Check the mobile layout. Push the repository and confirm the professor has access. Do not commit .env or personal data. No live test results are claimed in this package.
