# ==========================================================
# Filename      : config.py
# Descriptions  : 設定ファイル（アプリ全体の設定をここにまとめる）
# ==========================================================

from os import environ
from secrets import token_hex


class Config:
    # セッションキーは環境変数から取得し、未設定ならローカル実行用に生成する
    SECRET_KEY = environ.get('FLASK_SECRET_KEY') or token_hex(32)

    # --- 外部APIの URL（どれも APIキーは要らない）---
    # 郵便番号 → 住所（zipcloud）
    ZIPCLOUD_URL = 'https://zipcloud.ibsnet.co.jp/api/search'
    # 地名 → 緯度・経度（Open-Meteo Geocoding API）
    GEOCODING_URL = 'https://geocoding-api.open-meteo.com/v1/search'
    # 緯度・経度 → 天気予報（Open-Meteo Forecast API）
    FORECAST_URL = 'https://api.open-meteo.com/v1/forecast'
    # 緯度・経度 → PM2.5・紫外線（Open-Meteo Air Quality API）
    AIR_QUALITY_URL = 'https://air-quality-api.open-meteo.com/v1/air-quality'

    # Google Maps JavaScript API（地図を埋め込む場合のみ設定する）
    GOOGLE_MAPS_API_KEY = environ.get('GOOGLE_MAPS_API_KEY', '').strip()
    GOOGLE_MAPS_MAP_ID = environ.get('GOOGLE_MAPS_MAP_ID', '').strip() or 'DEMO_MAP_ID'

    # 外部APIの返事を待つ時間（秒）。これを過ぎたらあきらめる
    API_TIMEOUT = 5
