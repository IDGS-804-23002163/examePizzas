import os

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = "SECRET_KEY"
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:root@localhost/pizzeria"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True
