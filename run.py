# ==========================================================
# Filename      : run.py
# Descriptions  : アプリケーション起動ファイル
# ==========================================================
from app import create_app

# create_app関数でアプリケーション本体を組み立てる
app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
