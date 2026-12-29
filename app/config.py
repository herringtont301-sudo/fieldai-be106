import os


class BaseConfig:
    APP_NAME = "AI’IPE"
    APP_SLUG = "aiipe"
    APP_TAGLINE = "Intelligence. Precision. Evidence."

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    JWT_SECRET = os.getenv("JWT_SECRET")
    JWT_ACCESS_TOKEN_MINUTES = 30


class DevelopmentConfig(BaseConfig):
    SQLALCHEMY_DATABASE_URI = BaseConfig.SQLALCHEMY_DATABASE_URI or "sqlite:///dev.db"


class TestingConfig(BaseConfig):
    TESTING = True


class ProductionConfig(BaseConfig):
    pass


CONFIG_CLASSES = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}