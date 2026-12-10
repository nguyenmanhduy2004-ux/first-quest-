# ==========================================================
# Filename      : app/views/main.py
# Descriptions  : 画面の処理（入力画面・結果画面）
# ==========================================================
from flask import Blueprint, render_template, request, redirect, url_for, flash
from ..api_client import ApiError, get_address, get_location, get_forecast, get_air_quality

# Blueprint の作成（url_prefix なし：/ と /check）
main_bp = Blueprint('main', __name__)


# --------------------------------------------------------
# 入力画面（郵便番号を入れる）
# --------------------------------------------------------
@main_bp.route('/', methods=['GET'])
def index():
    return render_template('index.html')


# --------------------------------------------------------
# 結果画面（住所・地点・1週間の天気）
#   URL の例：/check?zipcode=1500002
# --------------------------------------------------------
@main_bp.route('/check', methods=['GET'])
def check():
    # 入力された郵便番号。前後の空白とハイフンを除く（150-0002 → 1500002）
    zipcode = request.args.get('zipcode', '').strip().replace('-', '')

    # 7桁の数字でなければ、API を呼ぶ前に入力画面へ戻す（むだに呼ばない）
    if len(zipcode) != 7 or not zipcode.isdigit():
        flash('郵便番号は7桁の数字で入力してください。')
        return redirect(url_for('main.index'))

    try:
        # ① 郵便番号 → 住所
        address = get_address(zipcode)
        if address is None:
            flash(f'郵便番号 {zipcode} の住所は見つかりませんでした。')
            return redirect(url_for('main.index'))

        # ② 住所 → 緯度・経度
        location = get_location(address)

        # ③ 緯度・経度 → 1週間の天気
        forecast = get_forecast(location['latitude'], location['longitude'])

        # ④ 緯度・経度 → PM2.5・紫外線（作っていなければ None が返る）
        air = get_air_quality(location['latitude'], location['longitude'])

    except ApiError as e:
        # 外部APIを使えなかったときは、理由を出して入力画面へ戻す
        flash(str(e))
        return redirect(url_for('main.index'))

    return render_template('result.html', zipcode=zipcode, address=address,
                           location=location, forecast=forecast, air=air)
