from engine.app.models import db
from datetime import timedelta
import logging

log = logging.getLogger("mercado_livre." + __name__)

swagger_conf = {'title': 'API Docs - organization - mercado_livre'}


def get_database_uri(environment):

    uri = f'mysql+pymysql://{environment["MYSQL_USER"]}:' \
          f'{environment["MYSQL_PASSWORD"]}' \
          f'@{environment["MYSQL_HOST"]}:{environment["MYSQL_PORT"]}/' \
          f'{environment["MYSQL_DATABASE"]}'

    return uri


def production_config(environment):
    return type('ProductionConfig', (object,), {
        "DEBUG": False,
        "TESTING": False,
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "SQLALCHEMY_DATABASE_URI": get_database_uri(environment),
        "SQLALCHEMY_BINDS": {'primary': get_database_uri(environment),
                             'background': get_database_uri(environment)
                             },
        "SESSION_SQLALCHEMY": db,
        "PERMANENT_SESSION_LIFETIME": timedelta(days=int(environment['PERMANENT_SESSION_LIFETIME'])),
        "SWAGGER": swagger_conf
    })


def development_config(environment):
    return type('DevelopmentConfig', (object,), {
        "DEBUG": True,
        "TESTING": False,
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///foo.db",
        # "SQLALCHEMY_DATABASE_URI": get_database_uri(environment),
        # "SQLALCHEMY_BINDS": {'primary': get_database_uri(environment),
        #                      'background': get_database_uri(environment)
        #                      },
        "SESSION_SQLALCHEMY": db,
        "PERMANENT_SESSION_LIFETIME": timedelta(days=int(environment['PERMANENT_SESSION_LIFETIME'])),
        "SWAGGER": swagger_conf
    })


def testing_config(environment):
    return type('TestingConfig', (object,), {
        "DEBUG": False,
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_BINDS": {'primary': 'sqlite:///:memory:',
                             'background': 'sqlite:///:memory:'
                             },
        "SESSION_SQLALCHEMY": db,
        "PERMANENT_SESSION_LIFETIME": timedelta(days=int(environment['PERMANENT_SESSION_LIFETIME'])),
        "SWAGGER": swagger_conf
    })


def get_config_by_environment(environment: dict):

    log.info("Checking app env vars")
    required_keys = ['FLASK_APP', 'ENVIRONMENT']

    log.info("Checking required env vars")
    for key in required_keys:
        if key not in environment.keys():
            exit(f"Missing env var: {key}")

    log.info("Checking optional env vars")
    environment['PERMANENT_SESSION_LIFETIME'] = str(environment.get("PERMANENT_SESSION_LIFETIME", 1460))

    configurations = {
        "development": development_config,
        "production": production_config,
        "testing": testing_config
    }

    env = environment.get('ENVIRONMENT')
    configuration = configurations.get(env)(environment)
    log.info(f"Environment Configuration set to: {env}")
    return configuration