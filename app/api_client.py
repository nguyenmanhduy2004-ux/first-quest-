# ==========================================================
# Filename      : app/api_client.py
# Descriptions  : 外部APIを呼び出す関数をまとめたファイル
#                 ① 郵便番号 → 住所          （zipcloud）
#                 ② 住所     → 緯度・経度    （Open-Meteo Geocoding API）
#                 ③ 緯度・経度 → 天気予報    （Open-Meteo Forecast API）
#                 ④ 緯度・経度 → PM2.5・紫外線（Open-Meteo Air Quality API）
# ==========================================================
import requests
from datetime import date
from flask import current_app
from .prefectures import PREF_CAPITALS
from .weather_codes import weather_text


class ApiError(Exception):
    """外部APIを使えなかったときに出す例外（画面に出すメッセージを持つ）"""
    pass


# --------------------------------------------------------
# 外部APIの呼び出し（4つの API で共通）
#   受け取るもの：url（API の URL）、params（URL の ? のあとに付ける値の辞書）
#   返すもの    ：API から返ってきた JSON（辞書）
#   失敗したとき：ApiError を出す
# --------------------------------------------------------
def call_api(url, params):
    try:
        response = requests.get(url, params=params, timeout=current_app.config['API_TIMEOUT'])
        # エラーのステータスコードなら列外を発生される
        response.raise_for_status()
        # JSONを辞書に交換して返す
        return response.json()

    except requests.exceptions.Timeout:
        # 決めた秒数のあいだに返事がなかった
        raise ApiError('外部のサービスから返事がありませんでした。時間をおいて試してください。')
    except requests.exceptions.ConnectionError:
        # インターネットにつながっていない、URL の書き間違い など
        raise ApiError('外部のサービスにつながりませんでした。ネットワークを確かめてください。')
    except requests.exceptions.HTTPError:
        # ステータスコードがエラー（400・500 など）だった
        raise ApiError(f'外部のサービスがエラーを返しました（{response.status_code}）。')
    except ValueError:
        # 返ってきたものが JSON ではなかった
        raise ApiError('外部のサービスから、読み取れない返事が返ってきました。')


# --------------------------------------------------------
# ① 郵便番号 → 住所（zipcloud）
#   受け取るもの：zipcode（7桁の数字の文字列。例 '1500002'）
#   返すもの    ：{'pref': 都道府県, 'city': 市区町村, 'town': 町域} の辞書
#                 見つからないときは None
# --------------------------------------------------------
def get_address(zipcode):
    data = call_api(current_app.config['ZIPCLOUD_URL'],{'zipcode':zipcode})
    # zipcloud はエラーの時もステータスコードは200。JSON の　status　で確認する
    if data['status'] !=200:
        raise ApiError(f'郵便番号を調べられませんでした　({data["message"]})。')
    # 見つからない時は results が None
    if data['results'] is None:
        return None
    # results はリスト。先頭の1件を使う
    result = data['results'][0]
    return {
        'pref': result['address1'],    #thanh pho, duong, phu, tinh
        'city': result['address2'],    #pho, quan, street, village
        'town': result['address3'],    #dia chi nha
    }

# --------------------------------------------------------
# 地名検索で試す名前の候補を作る（② で使う）
#   例：'札幌市中央区' → ['札幌市中央区', '札幌市', '札幌', '北一条西']
#   Geocoding API は日本語の地名を引けないことがあるので、形を変えて何回か試す
# --------------------------------------------------------
def make_place_names(address):
    city = address['city']
    names = [city]

    # 郡の付く町村は、郡を外す（例：北佐久郡軽井沢町 → 軽井沢町）
    if '郡' in city:
        city = city.split('郡')[1]
        names.append(city)

    # 政令指定都市の区は、市までにする（例：札幌市中央区 → 札幌市）
    if '市' in city and city.endswith('区'):
        names.append(city[:city.index('市') + 1])

    # 最後の「市・区・町・村」を外す（例：渋谷区 → 渋谷、札幌市 → 札幌）
    #   2文字の名前（津市など）と、途中に市・郡がある名前（札幌市中央区など）は外さない
    for name in list(names):
        if name[-1] in '市区町村' and len(name) > 2 and '市' not in name[:-1] and '郡' not in name:
            names.append(name[:-1])

    # 最後に町域も試す（例：渋谷）
    names.append(address['town'])

    # 同じ名前を2回試さないように、重なりを除く（順番はそのまま）
    return list(dict.fromkeys(names))


# --------------------------------------------------------
# ② 住所 → 緯度・経度（Open-Meteo Geocoding API）
#   受け取るもの：address（get_address が返した辞書）
#   返すもの    ：{'name': 地点の名前, 'latitude': 緯度, 'longitude': 経度,
#                  'elevation': 標高（m）, 'is_capital': 県庁所在地で代用したか} の辞書
# --------------------------------------------------------
def get_location(address):
    # 名前の候補を１つずつ試す
    for name in make_place_names(address):
        params = {
            'name': name,
            'count': 10,
            'language':'ja',
            'countryCode':'JP',
        }
        data = call_api(current_app.config['GEOCODING_URL'], params)

        # 見つからないときは results がない。get で空のリストにしておく
        for place in data.get('results',[]):
            if place.get('admin1') == address['pref']:
                return{
                    'name': place['name'],
                    'latitude': place['latitude'],
                    'longitude': place['longitude'],
                    'elevation': place.get('elevation'),
                    'is_capital':False,
                }
    # どの名前でも見つからなかったときは、都道府県庁所在地の緯度・経度を使う
    capital, latitude, longitude = PREF_CAPITALS[address['pref']]
    return {
        'name': capital,
        'latitude': latitude,
        'longitude': longitude,
        'elevation': None,
        'is_capital': True,
    }


# --------------------------------------------------------
# 日付の文字列（'2026-12-07'）を、画面用の形（'12/7（月）'）にする
# --------------------------------------------------------
def to_display_date(text):
    d = date.fromisoformat(text)
    return f'{d.month}/{d.day}（{"月火水木金土日"[d.weekday()]}）'


# --------------------------------------------------------
# ③ 緯度・経度 → 1週間の天気予報（Open-Meteo Forecast API）
#   受け取るもの：latitude（緯度）、longitude（経度）
#   返すもの    ：1日分ずつの辞書のリスト（7日分）
#                 [{'date': '12/7（月）', 'weather': '雨', 'max': 12.2, 'min': 11.0, 'rain': 95}, …]
# --------------------------------------------------------
def get_forecast(latitude, longitude):
    params = {
        'latitude': latitude,
        'longitude': longitude,
        # 1日ごとに欲しい値を、カンマでつないで指定する
        'daily': 'weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max',
        # 日付を日本時間で区切る（付けないと世界標準時の日付になる）
        'timezone': 'Asia/Tokyo',
    }
    data = call_api(current_app.config['FORECAST_URL'], params)
    daily = data['daily']
    days = []
    for i in range(len(daily['time'])):
        days.append({
            'date': to_display_date(daily['time'][i]),
            'weather': weather_text(daily['weather_code'][i]),
            'max':daily['temperature_2m_max'][i],
            'min':daily['temperature_2m_min'][i],
            'rain':daily['precipitation_probability_max'][i],
        })
    return days

# --------------------------------------------------------
# ④ 緯度・経度 → PM2.5・紫外線（Open-Meteo Air Quality API）
#   資料の最後の項（任意）で作る。作るまでは None を返す（結果画面に表示しない）
# --------------------------------------------------------
def get_air_quality(latitude, longitude):
    params = {
        'latitude':latitude,
        'longitude':longitude,
        'hourly':'pm2_5,uv_index',
        'timezone':'Asia/Tokyo',
        'forecast_days': 5,
    }
    data = call_api(current_app.config['AIR_QUALITY_URL'],params)
    hourly = data['hourly']
    per_day ={}
    for i in range(len(hourly['time'])):
        day = hourly['time'][i][:10]
        if day not in per_day:
            per_day[day] = {'pm2_5':[], 'uv_index': []}
        if hourly['pm2_5'][i] is not None:
            per_day[day]['pm2_5'].append(hourly['pm2_5'][i])
        if hourly['uv_index'][i] is not None:
            per_day[day]['uv_index'].append(hourly['uv_index'][i])

    # 1日ごとの最大値を求める。値が１つもない日は　None
    days = []
    for day, values in per_day.items():
        days.append({
            'date': to_display_date(day),
            'pm2_5':max(values['pm2_5']) if values['pm2_5'] else None,
            'uv_index': max(values['uv_index']) if values['uv_index'] else None,
        })
    return days
