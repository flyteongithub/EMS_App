import os


class BaseConfig:
    SECRET_KEY = "dev-secret-change-me"
    DATABASE = "expenses.sqlite"


class DevConfig(BaseConfig):
    DEBUG = True
    # store db inside the instance folder so it's not in source control
    DATABASE = os.path.join("instance", "expenses.sqlite")


class TestConfig(BaseConfig):
    TESTING = True
    DATABASE = ":memory:"
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "test-secret"
