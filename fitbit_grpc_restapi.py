#coding: utf-8
#fitbit_grpc_restapi.py
#Copyright (c) 2026 gokabo (Yoichi Hamashima).
#Licensed under the MIT license.

import google.auth
from google.auth.transport.grpc import secure_authorized_channel
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
import os
import json
import grpc

import sys
sys.path.append('google\\devicesandservices\\health\\v4')  #pb2ファイルをimportするため
#import pprint
#pprint.pprint(sys.path)

# Generated gRPC code from data_points.proto
# These imports depend on the output of grpc_tools
try:
    import data_points_pb2
    import data_points_pb2_grpc
except Exception as e:  #エラーメッセージを表示するため
#except ImportError:
    print("Please generate gRPC code from data_points.proto")
    print(e)  #エラーメッセージを表示
    data_points_pb2 = None
    data_points_pb2_grpc = None

# --- REPLACE WITH YOUR VALUES ---
CLIENT_SECRETS_FILE = 'client_secret.json'
SCOPES = ['https://www.googleapis.com/auth/googlehealth.activity_and_fitness.readonly']  #スコープ設定
#SCOPES = ['https://www.googleapis.com/auth/health']  # Add other scopes as needed
TOKEN_FILE = 'token.json'
GRPC_ENDPOINT = 'health.googleapis.com' # Google Health API gRPC endpoint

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

import requests

def fetch_health_data_direct(creds):
    """Fetches health data by directly using Google API."""
    try:
        uri = "https://health.googleapis.com/v4/users/me/dataTypes/steps/dataPoints"
        headers = {'Authorization' : "Bearer " + creds.token}
        rsp = requests.get(uri, headers=headers)
        if rsp.status_code != 200:
            raise Exception(f'status_code={rsp.status_code}')

        content = json.loads(rsp.content)
        print('Health data via Google API:', json.dumps(content, indent=2))
        return content

    except Exception as e:
        print(f'An error occurred using Google API: {e}')

from googleapiclient.discovery import build

#Google Health API
#https://developers.google.com/health/reference/rest
#Method: users.dataTypes.dataPoints.list
#https://developers.google.com/health/reference/rest/v4/users.dataTypes.dataPoints/list

def fetch_health_data_discovery(creds):
    """Fetches health data using Google API Client Library (Discovery API)."""
    try:
        service = build('health', 'v4', credentials=creds)
        print('service')

        # gRPCの parent='users/me/dataTypes/steps' に対応する呼び出し
        # RESTの URL path 'users/me/dataTypes/steps:listDataPoints' に対応
        parent = 'users/me/dataTypes/steps'
        response = service.users().dataTypes().dataPoints().list(parent=parent).execute()

        print('Health data via Discovery API:', json.dumps(response, indent=2))
        return response

    except Exception as e:
        print(f'An error occurred using Discovery API: {e}')

def fetch_health_data_grpc(creds):
    """Fetches health data using gRPC."""
    if not data_points_pb2_grpc:
        return
    try:
        # Create an authenticated gRPC channel
        channel = secure_authorized_channel(creds, Request(), f'{GRPC_ENDPOINT}:443')
        # Create a stub for the DataPointsService
        stub = data_points_pb2_grpc.DataPointsServiceStub(channel)

        # Example: list steps data points for the authenticated user 'me'
        request = data_points_pb2.ListDataPointsRequest(parent='users/me/dataTypes/steps')
        response = stub.ListDataPoints(request)
        print('Health data via gRPC:', response)
    except grpc.RpcError as e:
        print(f'Error fetching data via gRPC: {e.code()} - {e.details()}')
    except Exception as e:
        print(f'An error occurred during gRPC call: {e}')

if __name__ == '__main__':
    try:
        creds = get_credentials()
        print("Fetching data using Google API...")
        fetch_health_data_direct(creds)

#        print("Fetching data using Discovery API...")
#        fetch_health_data_discovery(creds)

#        print("Fetching data using gRPC...")
#        fetch_health_data_grpc(creds)
    except Exception as e:
        print(f"An error occurred: {e}")
