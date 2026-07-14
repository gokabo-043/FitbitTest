#coding: utf-8
#fitbit_drhr_json_csv.py
#Copyright (c) 2026 gokabo (Yoichi Hamashima).
#Licensed under the MIT license.

import sys
import json


#(data_daily-resting-heart-rate_all.json)
#dailyRestingHeartRate
#  date
#    year   2026
#    month  7
#    day    9
#  beatsPerMinute :  52 ,
#  dailyRestingHeartRateMetadata
#    calculationMethod :  WITH_SLEEP 


file = 'data_daily-resting-heart-rate_all.json'

with open(file) as fd:
    items = json.load(fd)

with open('data_daily-resting-heart-rate_all.tsv', 'w') as fdout:
    for item in reversed(items):
        drhr = item['dailyRestingHeartRate']
        sdt = drhr['date']
        dt = '%04d' % sdt['year']
        dt += '/'
        dt += '%02d' % sdt['month']
        dt += '/'
        dt += '%02d' % sdt['day']
        val = drhr['beatsPerMinute'] 
        print(f"{dt}\t{val}", file=fdout)

