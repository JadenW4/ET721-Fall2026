# StudySpace — ET721 Student Learning Management App
A Flask and MySQL student workspace for private tasks and notes and a shared community blog.

## Run in GitHub Codespaces
Create a repository named `ET721_project_student_app`, open a Codespace, and upload the contents of this folder to the repository root. In the terminal run:

```bash
test -f .env || cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
# Replace SECRET_KEY in .env with the printed value.
pip install -r requirements.txt
docker compose up -d --wait
python app.py
```
Open port 5000 in the Ports tab. Keep the port private. Create an account with a password of at least eight characters. The MySQL container creates the database and tables on its first start; Flask creates the uploads directory. For persistent sessions across restarts, set a private `SECRET_KEY` environment variable. Do not commit secrets or personal data.

## Files
- `app.py`: Flask routes, authentication and application logic.
- `db.py`: connection lifecycle and parameterized query helpers.
- `init_db.py`: initialize missing tables in an existing configured database and list them.
- `templates/edit_blog.html`: author-only blog editing.
- `templates/errors.html`: friendly HTTP and database error pages.
- `setup_db.sql`: MySQL schema, initially empty.
- `compose.yaml`: MySQL 8.4 service and persistent volume.
- `.env.example`: local connection settings; copy to `.env`.
- `.devcontainer/devcontainer.json`: Python and Docker setup for Codespaces.
- `test_app.py`: integration tests against a running MySQL service.
- `DEMO.md`: interview and grading checklist.
- `draft1/`: separate earlier login-only draft, updated to MySQL.
- `requirements.txt`: Flask, MySQL Connector, dotenv and Pillow dependencies.
- `templates/base.html`: shared sidebar, navigation and footer.
- `templates/auth.html`: login and signup forms.
- `templates/dashboard.html`: live activity counts and navigation.
- `templates/tasks.html`: task creation, listing and completion.
- `templates/edit_task.html`: edit form.
- `templates/blogs.html`: publish and browse posts.
- `templates/blog_detail.html`: full post, comments and likes.
- `templates/notes.html`: upload, preview and download notes.
- `static/style.css`: responsive crimson and golden yellow theme.
- `static/script.js`: deletion confirmation.
- `uploads/`: generated private image storage outside static.
- `.gitignore`: excludes runtime data and secrets.
- `Project_Report.md`: development report.

## Routes
| Route | Method | Purpose |
|---|---|---|
| /signup | GET, POST | Register |
| /login | GET, POST | Authenticate |
| /logout | POST | End session |
| / | GET | Dashboard |
| /tasks | GET, POST | List and create tasks |
| /tasks/<id>/edit | GET, POST | Edit task |
| /tasks/<id>/toggle or delete | POST | Complete or remove task |
| /blogs | GET, POST | List and publish posts |
| /blogs/<id> | GET | Read post |
| /blogs/<id>/edit | GET, POST | Edit own post |
| /blogs/<id>/comment, like or delete | POST | Engage or remove own post |
| /notes | GET, POST | List and upload notes |
| /notes/<id>/image | GET | Preview; download with ?download=1 |
| /notes/<id>/delete | POST | Remove own note |

## Demonstration
Register, log in, create a task, edit it, complete it, publish a blog, add a comment and like, upload a PNG or JPEG, preview and download it, then return to the dashboard. Create a second account to demonstrate private tasks and shared blogs. Log out. Inspect MySQL directly:

```bash
docker compose exec mysql mysql -u studyspace -p studyspace
```
Enter DB_PASSWORD from `.env`, then run `SHOW TABLES;`, `DESCRIBE tasks;`, `SELECT id,name,email FROM users;`, `SELECT * FROM tasks;` and `exit`.

## Database components
`users` stores unique emails and password hashes; `tasks` stores owner, title, category, due date and completion; `posts` stores author, title, body and timestamp; `comments` links users to posts; `likes` uses a composite primary key (post_id,user_id); `notes` stores owner, subject and image filename. Foreign keys enforce relationships; deleting a post cascades to its comments and likes. Images are private files outside static. MySQL data persists in the named Docker volume.

## Codespaces troubleshooting
Upload hidden files too (especially `.devcontainer` and `.env.example`). If using an existing Codespace, run **Codespaces: Rebuild Container** from the command palette to enable Docker. If `docker compose up -d --wait` fails, inspect `docker compose logs mysql`. Do not delete the volume unless you intend to erase data. For an existing MySQL 8.4 server, run `setup_db.sql` as an administrator, grant a dedicated account access to `studyspace`, and set `.env` accordingly. Keep port 3306 private. Port 5000 can be opened in the browser for the class demo. For HTTPS-only hosting set COOKIE_SECURE=1 and use a persistent secret. Do not publish the development server publicly.

## Integration tests
With the database running, execute `python -m unittest -v test_app`. Tests create unique demo accounts and remove them afterwards. See DEMO.md for manual checks. Tests were supplied but not executed against a live MySQL server in the authoring environment.

## Scope
Due dates and note subjects are included. Automated reminders, rich text, blog tags and public deployment are not included. The Flask development server is intended for classroom use, not production.

## Draft 1 and updates
Draft 1 is independently runnable; see draft1/README.md. It uses port 5001 and a separate MySQL instance on 3307. The main app remains on port 5000. Existing main database volumes need not be deleted. Run `python init_db.py` after MySQL starts to verify or create missing tables. The bundled Docker setup uses the fixed database/user studyspace and port 3306; external servers may use different settings.
