# services/detection_service/app.py
import os
from flask import Flask
from routes import detection_bp

def create_app():
    app = Flask(__name__)
    app.register_blueprint(detection_bp)
    return app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port)
