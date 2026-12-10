import requests

# 郵便番号検索API（zipcloud）のURL
url = 'https://zipcloud.ibsnet.co.jp/api/search'

# URLの後ろに付ける値
params = {'zipcode': '1500002'}

# GETで問い合わせる
response = requests.get(url, params=params, timeout=5)
print(response.status_code)

# JSONを辞書に変換する
data = response.json()
print(data)

# 最初の結果から住所を取り出す
result = data['results'][0]
print(result['address1'], result['address2'], result['address3'])
