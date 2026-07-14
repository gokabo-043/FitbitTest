# FitbitTest

## サンプルコード

|ファイル名            |内容                                                                   |
|:---------------------|:----------------------------------------------------------------------|
|fitbit_daily-resting-heart-rate.py         |安静時心拍数データを一括読み込みサンプルコード    |
|fitbit_daily-resting-heart-rate_json_csv.py|安静時心拍数データjson→tsv変換                   |
|fitbit_health.py      |FitbitクラウドデータをGoogle Health APIを使用して読み込むサンプルコード|
|fitbit_grpc_restapi.py|Google Health API - REST APIテストサンプルコード                       |
|fitbit_discovery.py   |Google Health API - Discovery APIテストサンプルコード                  |
|fitbit_grpc.py        |Google Health API - gRPCテストサンプルコード                           |

- 必要なpythonライブラリ
  - pip install google-api-python-client
  - pip install grpcio grpcio-tools google-auth-oauthlib

- クライアントシークレットはclient_secret.jsonとしてダウンロード


## データタイプ

|欲しいデータ|データタイプ            |データスコープ                                       |
|:-----------|:-----------------------|:----------------------------------------------------|
|歩数        |steps                   |googlehealth.activity_and_fitness.readonly           |
|心拍数      |heart-rate              |googlehealth.health_metrics_and_measurements.readonly|
|安静時心拍数|daily-resting-heart-rate|googlehealth.health_metrics_and_measurements.readonly|

- データタイプ：欲しいデータの種類
- データスコープ：Googleコンソールでデータアクセスに必要なスコープ


## サンプルコード実行例

![fitbit_health実行例.png](fitbit_health実行例.png)
