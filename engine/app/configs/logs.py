import logging
import logging.handlers
from os import makedirs, path
from time import strftime


log = logging.getLogger("mercado_livre." + __name__)

levels = {"notset": 0, "debug": 10, "info": 20, "warn": 30, "error": 40, "critical": 50}

app_handler = logging.Handler


def configure_handlers(environ):
    global app_handler

    environment = environ.get('ENVIRONMENT', 'development').lower()

    default_formatter = logging.Formatter(f'{strftime("[%d/%b/%Y %H:%M:%S]")} %(levelname)s - %(name)s - %(message)s')

    if environment == 'production':
        if not path.exists('logs'):
            makedirs('logs')

        app_handler = logging.handlers.TimedRotatingFileHandler('logs/app.log', when='d', interval=1, backupCount=30)
        app_handler.setFormatter(default_formatter)
    else:
        app_handler = logging.StreamHandler()
        app_handler.setFormatter(default_formatter)



def add_handler(logger_name, handler, propagate=False):
    logger = logging.getLogger(logger_name)
    logger.setLevel(logging.ERROR)
    logger.propagate = propagate
    logger.handlers = []
    logger.addHandler(handler)
    logger.setLevel(20)


def get_level(environ):
    level_name = environ.get('LOG_LEVEL', 'info').lower()
    if not level_name or level_name not in levels.keys():
        level_name = 'info'
    level = levels.get(level_name)
    return level


def disable_handlers(logger_name):
    logger = logging.getLogger(logger_name)
    logger.setLevel(logging.CRITICAL)
    logger.handlers = []
    logger.propagate = False


def configure_logger_for_environ(name):
    global app_handler
    disable_handlers('werkzeug')
    logger = logging.getLogger(name)
    logger.handler = []
    logger.propagate = False
    logger.addHandler(app_handler)


def configure_log_level(level):
    loggers = [logging.getLogger(name) for name in logging.root.manager.loggerDict]
    for logger in loggers:
        logger_name = logger.name
        if logger_name.startswith('mercado_livre'):
            logger.setLevel(level)


def configure_logging(environ):
    configure_handlers(environ)
    level = get_level(environ)
    logging.root.setLevel(level) or 20
    configure_logger_for_environ('mercado_livre')
    configure_log_level(level)