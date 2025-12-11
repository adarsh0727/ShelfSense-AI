from flask import Flask, render_template
from routes import gateway_bp

def create_app():
    app = Flask(__name__)
    app.register_blueprint(gateway_bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    return app

app = create_app()

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

