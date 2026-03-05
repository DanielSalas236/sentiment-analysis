"""
Google Trends analysis module.
Fetches and processes trending data from Google Trends.
"""

import json
from typing import List

from pytrends.request import TrendReq


def getTrendingSearches(location):
    pytrends = TrendReq(hl='es-CO', tz=0)
    data = pytrends.trending_searches(pn=location)
    dataJson = data.to_json(orient='columns', date_format='iso')
    d = json.loads(dataJson)
    res = []
    res.append(d['0']['0'])
    res.append(d['0']['1'])
    res.append(d['0']['2'])
    res.append(d['0']['3'])
    return res


def getTrendsData(keywords: List[str], location: str, from_date: str, to_date: str, date_range: int) -> list:
    pytrends = TrendReq(hl='es-CO', tz=0)

    date_interval = "today 12-m"
    if from_date != "" and to_date != "":
        date_interval = ""
    else:
        if date_range == 1:
            date_interval = "today 12-m"
        elif date_range == 2:
            date_interval = "now 1-H"
        elif date_range == 3:
            date_interval = "now 4-H"
        elif date_range == 4:
            date_interval = "now 1-d"
        elif date_range == 5:
            date_interval = "now 7-d"
        elif date_range == 6:
            date_interval = "today 1-m"
        elif date_range == 7:
            date_interval = "today 3-m"
        elif date_range == 8:
            date_interval = "today 5-y"
        elif date_range == 9:
            date_interval = "all"

    pytrends.build_payload(
        keywords, cat=0, timeframe=date_interval, geo=location, gprop='')
    # print(pytrends.interest_by_region(resolution='COUNTRY', inc_low_vol=True, inc_geo_code=False))
    data = pytrends.interest_over_time()
    # print(data[0][0])
    dataJson = data.to_json(orient='split', date_format='iso')
    d = json.loads(dataJson)
    chartData = []
    d['columns'].pop()
    for i, kyw in enumerate(d['columns']):
        obj = {}
        obj['name'] = kyw
        series = []
        # print(str(i) + " " + kyw)
        for j, index in enumerate(d['index']):
            seriesObj = {}
            seriesObj['name'] = index.replace("T", " ").replace("00Z", "")
            seriesObj['value'] = d['data'][j][i]
            series.append(seriesObj)
        obj['series'] = series
        chartData.append(obj)
    return chartData


def getTrendsDataByRegion(keywords: List[str], location: str, from_date: str, to_date: str, date_range: int) -> list:
    pytrends = TrendReq(hl='es-CO', tz=0)

    date_interval = "today 12-m"
    if from_date != "" and to_date != "":
        date_interval = ""
    else:
        if date_range == 1:
            date_interval = "today 12-m"
        elif date_range == 2:
            date_interval = "now 1-H"
        elif date_range == 3:
            date_interval = "now 4-H"
        elif date_range == 4:
            date_interval = "now 1-d"
        elif date_range == 5:
            date_interval = "now 7-d"
        elif date_range == 6:
            date_interval = "today 1-m"
        elif date_range == 7:
            date_interval = "today 3-m"
        elif date_range == 8:
            date_interval = "today 5-y"
        elif date_range == 9:
            date_interval = "all"

    pytrends.build_payload(
        keywords, cat=0, timeframe=date_interval, geo=location, gprop='')
    data = pytrends.interest_by_region(
        resolution='COUNTRY', inc_low_vol=True, inc_geo_code=False)
    dataJson = data.to_json(orient='split', date_format='iso')
    d = json.loads(dataJson)
    chartData = []
    d['index']
    for i, kyw in enumerate(d['index']):
        obj = {}
        obj['name'] = kyw
        series = []
        append = False
        for j, index in enumerate(d['columns']):
            if d['data'][i][j] > 0:
                append = True
            seriesObj = {}
            seriesObj['name'] = index
            seriesObj['value'] = d['data'][i][j]
            series.append(seriesObj)
        if append:
            obj['series'] = series
            chartData.append(obj)
    return chartData

