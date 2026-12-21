# StudySpace: Student Learning Management App
**ET721 Full-Stack Project — Jaden Wiltshire**

## 1. Introduction
StudySpace combines academic task tracking, community blogging and image-based study notes in a single web application. Its goal is to reduce the need to switch between separate tools.

## 2. Development process
The implementation is organized around a Flask backend, Jinja HTML templates, a shared CSS stylesheet and a MySQL database. The first development stage establishes the database and authentication. The second stage adds tasks, blogs and notes. The final stage integrates the dashboard, responsive styling and documentation. The separate draft1 folder provides the login-only milestone; the final application adds the remaining features.

## 3. Database design
Six tables store the application data: users, tasks, posts, comments, likes and notes. Each user can own multiple tasks, posts and notes. Each post can have multiple comments and likes. The likes table uses a composite primary key to prevent duplicate likes from one user. Foreign keys connect records to users and posts. MySQL 8.4 is initialized by setup_db.sql on the first Docker Compose startup. Flask uses mysql-connector-python and environment-based connection settings. Uploaded images are stored in a private uploads directory; their filenames and metadata are stored in MySQL.

## 4. Feature implementation
Authentication uses password hashes rather than plaintext passwords. Flask sessions identify the logged-in user. The task page supports creating, editing, deleting and toggling completion, with categories and due dates. The blog page allows authenticated students to publish and read posts, comment and toggle likes. Notes support PNG, JPEG and WebP uploads, subject labels, previews, downloads and deletion. Pillow validates and converts images to PNG. The dashboard queries MySQL for the current user's activity totals.

## 5. Security and interface
Parameterized SQL queries separate values from SQL statements. Ownership checks restrict private tasks and notes to their owner. CSRF tokens protect POST forms. Jinja escapes displayed user content. The interface uses a shared navigation sidebar, responsive cards, crimson and golden yellow colors, and confirmation prompts for deletion. A production deployment would require HTTPS, a persistent secret, rate limiting and additional operational controls.

## 6. Verification plan
Register two accounts, verify login and logout, create and edit tasks, toggle completion, publish a post, comment and like, upload and download an image, and verify that another account cannot access private notes or tasks. Restart the server and verify data persistence. Test desktop and mobile layouts in a browser. Record actual results before submission. Python syntax was checked; live MySQL integration and browser testing remain to be performed.

## 7. Conclusion
StudySpace demonstrates the connection between frontend forms, Flask routes, MySQL queries and dynamically rendered HTML. Optional future improvements include automated reminders, rich-text editing, blog tags and production deployment.

## Revision
Database helpers were separated into db.py; init_db.py verifies and creates missing tables. Authors can edit their posts. Invalid blog inputs now display feedback, failed uploads clean up saved files, and custom error pages handle common HTTP and database errors. Draft 1 runs independently with its own MySQL database and ports. Live integration testing remains pending.
