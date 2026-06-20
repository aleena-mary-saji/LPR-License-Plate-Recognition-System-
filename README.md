# LPR Console

Flask + HTML/CSS/JS app for  number plate recognition: user/admin
accounts, camera/upload capture, YOLO + EasyOCR recognition, and a record
history. Builds on the detection pipeline from our earlier conversation
(duplicate-box merging, Indian plate letter/digit + state-code correction).

## Setup

```bash
cd anpr_app
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Add your YOLO model

Place your trained plate-detector weights at:

```
LPR/models/best.pt
```

The app won't run detection without this file - if it's missing, the
upload page will show a clear error instead of crashing.

### Run

```bash
python app.py
```

Visit `http://127.0.0.1:5000`. The database (`anpr.db`, SQLite) and the
`static/uploads/` folder are created automatically on first run.

**The first account you register automatically becomes an admin.**
Every account after that is a regular user. Promote/demote later from
the admin Users page.

## What's included

**User / Admin module**
- Registration + login (passwords hashed with Werkzeug, sessions via
  Flask-Login)
- Regular users: dashboard, capture/upload, personal history
- Admins: system overview, user management (promote/demote/delete),
  view + delete any record across all users

**Image capture module**
- Live camera capture in-browser (`getUserMedia` + canvas snapshot),
  submitted to the server as a base64 JPEG
- Drag-and-drop or click-to-browse file upload, with image preview

**Database module**
- SQLite via SQLAlchemy, two tables: `User` and `PlateRecord`
- Every recognized plate is stored with the user who captured it,
  source type (camera/upload), and timestamps
- Annotated detection images are kept in `static/uploads/` and linked
  from history/admin views

## Notes / things to adjust before production use

- `SECRET_KEY` in `config.py` is a dev placeholder - set a real one via
  the `SECRET_KEY` environment variable.
- No CSRF protection is wired in (kept out to keep the codebase simple
  for a demo/coursework project). Add `Flask-WTF` if this goes further
  than that.
- EasyOCR + YOLO load once per process on first request, so the very
  first capture will be noticeably slower than the rest.
- The text-correction logic (`detection.py`) assumes standard Indian
  plate formats (9 or 10 characters). If you're targeting other
  countries' plates, that part will need reworking.
