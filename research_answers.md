# Research answers

## 1. How HTTP applications preserve state across requests

HTTP is a stateless protocol, which means that each request is handled on its own and the server does not automatically remember what happened before. To preserve state, web applications give the browser a small piece of identifying data that it sends back with later requests. The most common approach is the session cookie. After a user submits a correct username and password, the server creates a session record, stores it in a database, cache or file, and returns a random session ID in a Set-Cookie header. The browser attaches that cookie to every following request, so the server can look up the session and recognise the user. Django provides this through its session and authentication middleware, which make the logged-in user available as request.user. An alternative is token-based authentication, such as JSON Web Tokens, where the client sends a signed token, usually in the Authorization header, and the server verifies the signature without necessarily storing a session. Because anyone holding a cookie or token can act as the user, it should be sent only over HTTPS and given an expiry time. Cookies should also use the Secure, HttpOnly and SameSite attributes, the session ID should change at login, and forms need protection against cross-site request forgery.

## 2. Running Django migrations on MariaDB

Django supports MariaDB through its MySQL backend, and Django 5.2 requires MariaDB 10.5 or later. First, install the MariaDB server and start it. Next, log in and create the database with a UTF-8 character set, for example `CREATE DATABASE sticky_notes CHARACTER SET utf8mb4;`, then create a user and grant it privileges on that database. In the virtual environment, install the recommended driver with `pip install mysqlclient`; some systems also need the MariaDB development libraries and a C compiler. Then update DATABASES in settings.py so that ENGINE is `django.db.backends.mysql`, and supply NAME, USER, PASSWORD, HOST and PORT (normally 3306). Passwords are best read from environment variables rather than written into the code. Django also recommends enabling strict mode to prevent data from being silently truncated, and using the InnoDB storage engine, which supports transactions and foreign keys. Finally, run `python manage.py makemigrations` if the models have changed, followed by `python manage.py migrate` to create the tables. The `showmigrations` command confirms what has been applied. Migrating creates the structure only, so existing SQLite data must be moved separately, for example with `dumpdata` and `loaddata`.

## References

- Django documentation, Databases: https://docs.djangoproject.com/en/5.2/ref/databases/
- Django documentation, How to use sessions: https://docs.djangoproject.com/en/5.2/topics/http/sessions/
- MDN Web Docs, Using HTTP cookies: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies
