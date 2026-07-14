#coding: utf-8
#fitbit_daily-resting-heart-rate.py
#Copyright (c) 2026 gokabo (Yoichi Hamashima).
#Licensed under the MIT license.

import google.auth
from google.auth.transport.grpc import secure_authorized_channel
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from datetime import datetime, timedelta
import argparse
import os
import json

import logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

st_handler = logging.StreamHandler()
st_handler.setLevel(logging.INFO)    #ログレベル(デフォルト)
#st_handler.setLevel(logging.DEBUG)
format = '%(levelname)-7s %(asctime)s [%(filename)s:%(lineno)d] %(message)s'
st_handler.setFormatter(logging.Formatter(format))
logger.addHandler(st_handler)


#クライアントパラメータ
CLIENT_SECRETS_FILE = 'client_secret.json'
SCOPES = [  #スコープ設定
    'https://www.googleapis.com/auth/googlehealth.health_metrics_and_measurements.readonly',  #heart-rate, daily-resting-heart-rate
    'https://www.googleapis.com/auth/googlehealth.activity_and_fitness.readonly',             #steps
]
TOKEN_FILE = 'token.json'


def get_credentials():
    """Gets or creates OAuth 2.0 credentials."""
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, 'r') as token:
            creds = Credentials.from_authorized_user_info(json.load(token), SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception as e:
            creds = None  # Force re-auth if refresh fails
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            CLIENT_SECRETS_FILE, SCOPES
        )
        creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
    return creds


filterfield = {
    #datatype毎のCivil日付
    'steps': 'steps.interval.civil_start_time',
    'heart-rate': 'heart_rate.sample_time.civil_time',
    'daily-resting-heart-rate': 'daily_resting_heart_rate.date',
#    #datatype毎のUTC日時
#    'steps': 'steps.interval.start_time',
#    'heart-rate': 'heart_rate.sample_time.physical_time',
}

test_flg = False
debug_flg = False

def fetch_health_data(creds, datatype, date):
    logger.info(f'health date={date} datatype={datatype}')
    service = build('health', 'v4', credentials=creds)

    parent = f'users/me/dataTypes/{datatype}'
    logger.debug(f'#parent={parent}')

    ##フィルタリングデータ作成(Civil日付を使用)
    #date1 = datetime.strptime(date, '%Y%m%d').strftime('%Y-%m-%d')  #Civil time (JST)
    #date2 = (datetime.strptime(date, '%Y%m%d') + timedelta(days=1)).strftime('%Y-%m-%d')
    #filter = f'{filterfield[datatype]} >= "{date1}" AND {filterfield[datatype]} < "{date2}"' if not test_flg else ''
    #logger.debug(f'#filter={filter}')

#    #フィルタリングデータ作成(UTC日時を使用)
#    date1 = (datetime.strptime(date, '%Y%m%d') + timedelta(days=-1)).strftime('%Y-%m-%dT15:00:00Z')  #JST->UTC
#    date2 = datetime.strptime(date, '%Y%m%d').strftime('%Y-%m-%dT15:00:00Z')
#    filter = f'{filterfield[datatype]} >= "{date1}" AND {filterfield[datatype]} < "{date2}"' if not test_flg else ''
#    logger.debug(f'#filter={filter}')

    pageToken = None
    pageSize = 10000   if not test_flg else None
    alldata = []

    print('#begin', end='')
    while True:
        response = service.users().dataTypes().dataPoints().list(
                       parent=parent,        #読み出すデータ
                       #filter=filter,        #日付でフィルタリング
                       pageToken=pageToken,  #ページネーション
                       pageSize=pageSize     #pageSize
                   ).execute()

        with open(f'data.json', 'w') as fdout:    #デバッグ用のデータ保存
            json.dump(response, fdout, indent=2)

        data = response.get('dataPoints', [])
        alldata.extend(data)
        print('.', end='', flush=True)

        pageToken = response.get('nextPageToken', '')
        if not pageToken:  #nextPageTokenが無ければループを抜ける
            break

        if test_flg:
            break

    print('end')

    return alldata if not test_flg else []


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Fetch daily-resting-heart-rate data')
    #parser = argparse.ArgumentParser(description='Fetch health data')
    #parser.add_argument('datatype', metavar='datatype', choices=['steps', 'heart-rate', 'daily-resting-heart-rate'], help='Health data type (steps, heart-rate, daily-resting-heart-rate)')
    #parser.add_argument('date', metavar='date', type=str, help='Date to fetch (yyyymmdd)')
    parser.add_argument('-t', '--test', action='store_true', help='Execute once without pagination or filters')
    parser.add_argument('-d', '--debug', action='store_true', help='Logger DEBUG Level')

    args = parser.parse_args()
    #datatype = args.datatype  #データタイプ(steps or heart-rate or daily-resting-heart-rate)
    #date = args.date          #日付指定(yyyymmdd, e.g. 20260621)
    test_flg = args.test      #ページネーション・フィルタ無しで1回だけ実行する
    debug_flg = args.debug
    if debug_flg:
        st_handler.setLevel(logging.DEBUG)  #ロガーをDEBUGレベルに設定する

    datatype = 'daily-resting-heart-rate'
    date = 'all'

    try:
        logger.info('start')
        #date = datetime.strptime(date, '%Y%m%d').strftime('%Y%m%d')  #日付が正しいか確認する
        #logger.info(f'date={date}')

        creds = get_credentials()
        data = fetch_health_data(creds, datatype, date)

        if data:
            outfile = f'data_{datatype}_{date}.json'
            with open(outfile, 'w') as fdout:
                json.dump(data, fdout, indent=2)
            logger.info(f'outfile={outfile}')
        else:
            logger.info(f'no data')

    except Exception as e:
        logger.exception(e)

    finally:
        logger.info('complete')

