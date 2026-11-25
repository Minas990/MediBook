from common.app_factory import create_app, run
from services.billing import config
from services.billing.routes import billing_bp

app = create_app(config.SERVICE_NAME)
app.register_blueprint(billing_bp)

if __name__ == "__main__":
    run(app, config.PORT)
