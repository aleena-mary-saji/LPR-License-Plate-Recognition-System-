import os

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-this-in-production")

    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(basedir, "anpr.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER = os.path.join(basedir, "static", "uploads")
    MODEL_PATH = os.path.join(basedir, "models", "best.pt")

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB upload limit
