from common.app_factory import create_app, run
from services.patient import config
from services.patient.routes import patients_bp

app = create_app(config.SERVICE_NAME)
app.register_blueprint(patients_bp)

if __name__ == "__main__":
    run(app, config.PORT)
