#resolving some problems with myssql connector 

import logging
from datetime import date, datetime, timedelta
from decimal import Decimal

from flask import Flask, jsonify
from flask.json.provider import DefaultJSONProvider

from common.config import DEBUG, HOST
from common.errors import register_error_handlers


class ClinicJSONProvider(DefaultJSONProvider):
    sort_keys = False

    @staticmethod
    def default(o):
        if isinstance(o, Decimal):
            return float(o.quantize(Decimal("0.01")))   #money: 2 decimals
        if isinstance(o, datetime):                     #check before date
            return o.isoformat(sep=" ", timespec="seconds")
        if isinstance(o, date):
            return o.isoformat()                        #YYYY-MM-DD
        if isinstance(o, timedelta):                    # mtsql time -> HH:MM
            total = int(o.total_seconds())
            return f"{total // 3600:02d}:{(total % 3600) // 60:02d}"
        return DefaultJSONProvider.default(o)


def create_app(service_name):
    logging.basicConfig(
        level=logging.INFO,
        format=f"%(asctime)s [{service_name}] %(levelname)s %(name)s: %(message)s",
    )

    app = Flask(service_name)
    app.json = ClinicJSONProvider(app)
    register_error_handlers(app)

    @app.get("/health")
    def health():
        return jsonify({"service": service_name, "status": "UP"})

    return app

def run(app, port):
    app.run(host=HOST, port=port, debug=DEBUG)
