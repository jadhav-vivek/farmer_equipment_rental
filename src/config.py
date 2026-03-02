import os

base_dir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = "secret123"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(base_dir, 'farmer.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
