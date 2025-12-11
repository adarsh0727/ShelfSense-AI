# services/grouping_service/app.py
import os
from flask import Flask
from routes import grouping_bp

def create_app():
    app = Flask(__name__)
    app.register_blueprint(grouping_bp)
    return app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5002))
    app.run(host="0.0.0.0", port=port)
