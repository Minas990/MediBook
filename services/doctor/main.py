from common.app_factory import create_app, run
from services.doctor import config
from services.doctor.routes import doctors_bp

app = create_app(config.SERVICE_NAME)
app.register_blueprint(doctors_bp)

if __name__ == "__main__":
    run(app, config.PORT)
