from common.app_factory import create_app, run
from services.appointment import config
from services.appointment.routes import appointments_bp

app = create_app(config.SERVICE_NAME)
app.register_blueprint(appointments_bp)

if __name__ == "__main__":
    run(app, config.PORT)
