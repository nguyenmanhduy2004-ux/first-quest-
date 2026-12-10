# ==========================================================
# Filename      : app/__init__.py
# Descriptions  : Application Factory（アプリの組み立て工場）
# ==========================================================
from flask import Flask, render_template


def create_app():
    # Flaskアプリケーション本体を作る
    app = Flask(__name__)

    # config.py の Config クラスから設定を読み込む
    app.config.from_object('config.Config')

    # --- Blueprintの登録 ---
    from .views import main
    app.register_blueprint(main.main_bp)

    # --- エラーページ ---
    @app.errorhandler(404)
    def page_not_found(error):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        return render_template('500.html'), 500

    return app
