from common.app_factory import create_app, run
from services.appointment import config

app = create_app(config.SERVICE_NAME)

if __name__ == "__main__":
    run(app, config.PORT)
