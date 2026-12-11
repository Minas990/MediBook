from common.app_factory import create_app, run
from services.notification import config
from services.notification.routes import notifications_bp

app = create_app(config.SERVICE_NAME)
app.register_blueprint(notifications_bp)

if __name__ == "__main__":
    run(app, config.PORT)
