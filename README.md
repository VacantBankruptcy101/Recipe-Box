# Recipe Box

A small Flask JSON API for storing recipes, structured as a layered
package: each feature (`auth`, `recipes`) splits into routes (HTTP),
service (business logic), and data (persistence) layers. See
[REFACTOR_PLAN.md](REFACTOR_PLAN.md) for the layout and the rules.

## Layout

```
.
├── app.py                  # thin entry point: app = create_app()
├── config.py               # env-driven configuration
├── recipe_box/
│   ├── __init__.py         # application factory
│   ├── auth/               # register / login / logout / me
│   └── recipes/            # recipe CRUD with ownership rules
├── tests/
└── requirements.txt
```

## Run it

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
flask --app app run              # or: python app.py
```

Then:

```bash
curl -X POST localhost:5000/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"username": "daniel", "password": "correct horse battery"}' -c cookies.txt

curl -X POST localhost:5000/recipes \
  -H 'Content-Type: application/json' -b cookies.txt \
  -d '{"title": "Pancakes", "ingredients": ["flour", "eggs", "milk"],
       "instructions": "Mix, fry, flip.", "servings": 4, "prep_minutes": 15}'

curl localhost:5000/recipes
```

## API

| Method | Path              | Auth | Description                    |
| ------ | ----------------- | ---- | ------------------------------ |
| POST   | `/auth/register`  | –    | Create account, starts session |
| POST   | `/auth/login`     | –    | Log in                         |
| POST   | `/auth/logout`    | –    | Log out                        |
| GET    | `/auth/me`        | yes  | Current user                   |
| GET    | `/recipes`        | –    | List recipes (`?owner=name`)   |
| POST   | `/recipes`        | yes  | Create recipe                  |
| GET    | `/recipes/<id>`   | –    | Get one recipe                 |
| PUT/PATCH | `/recipes/<id>` | yes (owner) | Update recipe           |
| DELETE | `/recipes/<id>`   | yes (owner) | Delete recipe           |
| GET    | `/health`         | –    | Health check                   |

## Configuration

Environment variables: `SECRET_KEY`, `RECIPE_BOX_DATA_DIR`
(defaults to `./instance/`). Data is stored as JSON files in the data
directory; see the refactor plan for the database migration path.

## Tests

```bash
python -m unittest discover -s tests -v
```
