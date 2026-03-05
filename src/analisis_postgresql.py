import datetime
import time
import re
import json
from typing import List
from urllib.parse import urlparse
import sys
from pathlib import Path

import requests
from sqlalchemy import create_engine
from bs4 import BeautifulSoup

from classifier import SentimentClassifier

# Add parent directory to path for config import
sys.path.insert(0, str(Path(__file__).parent.parent))
from config.config import Config

# Initialize database engine
engine = create_engine(Config.DATABASE_URL, **Config.SQLALCHEMY_ENGINE_OPTIONS)

def startTwitterAnalysis(keywords: List[str], lang: str, atmsc_proj_id: int,
                        atmsc_ss_id: int, atmsc_rct_id: int) -> int:
    query = ""
    for index, keyword in enumerate(keywords):
        if index < len(keywords)-1:
            query = query + keyword + " OR "
        else:
            query = query + keyword
    query = "("+query+")"

    max_results = 100
    max_requests = 3

    headers = {
        'Authorization': f'Bearer {Config.TWITTER_BEARER_TOKEN}',
        'Cookie': f'guest_id={Config.TWITTER_COOKIE_GUEST_ID}; personalization_id="{Config.TWITTER_COOKIE_PERSONALIZATION_ID}"'
    }

    print('----------- Twitter 1 -----------')
    start_time = time.time()
    i = 0
    j = 0
    next_token = ''
    clf = SentimentClassifier()
    while j <= max_requests:
        if j == 0:
            URL = 'https://api.twitter.com/2/tweets/search/recent?max_results=' + \
                str(max_results)+'&query='+query+' lang:'+lang + \
                '&tweet.fields=created_at,public_metrics&user.fields=username,profile_image_url,description,url&expansions=author_id'
        else:
            URL = 'https://api.twitter.com/2/tweets/search/recent?max_results=' + \
                str(max_results)+'&query='+query+' lang:'+lang + \
                '&tweet.fields=created_at,public_metrics&user.fields=username,profile_image_url,description,url&expansions=author_id&next_token='+next_token

        response = requests.request("GET", URL, headers=headers, data=payload)

        data = response.json()
        # response = []
        if not ("data" in data):
            return i
        for tweet in data['data']:
            i += 1
            # comment = {}
            predicted = clf.predict(tweet['text'])
            print(tweet['text'] + ' \x1b[6;30;42m==> %.5f' %
                  predicted + '\x1b[0m\n')
            print('\x1b[0;33;40m' +
                  '-----------------------------------------' + '\x1b[0m')
            # comment['comment'] = tweet['text']
            # comment['result'] = predicted
            # response.append(comment)
            sentiment = assignSentiment(predicted)
            engine.execute(
                "INSERT INTO SA_AUTOMATIC_SEARCH(atmsc_search_content, atmsc_content_url, atmsc_author_title, atmsc_analysis_result, atmsc_sentiment, atmsc_date, "
                + "atmsc_proj_id, atmsc_ss_id, atmsc_rct_id, atmsc_reaction_value, pldv_id, pldv_type) "
                + "VALUES ($dba$"+tweet['text']+"$dba$, 'https://twitter.com/i/web/status/"+tweet['id']+"','"+tweet['author_id']+"', "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+tweet['created_at']+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 1, "+atmsc_rct_id+", "+str(tweet['public_metrics']['retweet_count'])+", 1, 1)")
        j = j+1
        if "next_token" in data['meta']:
            next_token = data['meta']['next_token']
        else:
            break
    print('--- %s seconds ---' % (time.time() - start_time))
    return i


def startYoutubeAnalysis(keywords: List[str], lang: str, atmsc_proj_id: int,
                        atmsc_ss_id: int, atmsc_rct_id: int) -> int:
    query = ""
    for index, keyword in enumerate(keywords):
        if index < len(keywords)-1:
            query = query + keyword + "|"
        else:
            query = query + keyword

    max_results = 50

    headers = {}

    URL = f'https://www.googleapis.com/youtube/v3/search?key={Config.YOUTUBE_API_KEY}&q=' + \
        query+'&part=snippet&order=date&regionCode=co&type=video&maxResults=' + \
        str(max_results)

    response = requests.request("GET", URL, headers=headers, data=payload)

    data = response.json()
    clf = SentimentClassifier()
    # response = []
    print('----------- Youtube 1 -----------')
    start_time = time.time()
    i = 0
    if not ("items" in data):
        return i
    for video in data['items']:
        # comment = {}
        if video['snippet']['description'] == "":
            continue
        i += 1
        predicted = clf.predict(video['snippet']['description'])
        print(video['snippet']['description'] + ' \x1b[6;30;42m==> %.5f' %
              predicted + '\x1b[0m\n')
        print('\x1b[0;33;40m' +
              '-----------------------------------------' + '\x1b[0m')
        # comment['comment'] = video['snippet']['description']
        # comment['result'] = predicted
        # response.append(comment)
        sentiment = assignSentiment(predicted)
        engine.execute(
            "INSERT INTO SA_AUTOMATIC_SEARCH(atmsc_search_content, atmsc_content_url, atmsc_author_title, atmsc_analysis_result, atmsc_sentiment, atmsc_date, "
            + "atmsc_proj_id, atmsc_ss_id, atmsc_rct_id, atmsc_reaction_value, pldv_id, pldv_type) "
            + "VALUES ($dba$"+video['snippet']['description']+"$dba$, 'https://youtu.be/"+video['id']['videoId']+"', $dba$"+video['snippet']['channelTitle']+"$dba$, "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+video['snippet']['publishedAt']+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 2, "+atmsc_rct_id+", -1, 1, 1)")
    print('--- %s seconds ---' % (time.time() - start_time))
    return i


def startFacebookAnalysis(keywords: List[str], lang: str, atmsc_proj_id: int,
                         atmsc_ss_id: int, atmsc_rct_id: int, extra_value: str) -> int:
    # query = ""
    # for index, keyword in enumerate(keywords):
    #     if index < len(keywords)-1:
    #         query = query + keyword + "|"
    #     else:
    #         query = query + keyword

    max_results = 50

    payload = {}
    headers = {}

    params = extra_value.split('|')

    URL = 'https://graph.facebook.com/v13.0/' + \
        params[1]+'/feed?fields=message,id,created_time,permalink_url,full_picture&access_token='+params[0]

    response = requests.request("GET", URL, headers=headers, data=payload)

    data = response.json()
    # print(data)
    clf = SentimentClassifier()
    # response = []
    print('----------- Facebook 1 -----------')
    start_time = time.time()
    i = 0
    if not ("data" in data):
        return i
    for post in data['data']:
        # comment = {}
        if not ("message" in post):
            continue
        i += 1
        predicted = clf.predict(post['message'])
        print(post['message'] + ' \x1b[6;30;42m==> %.5f' %
              predicted + '\x1b[0m\n')
        print('\x1b[0;33;40m' +
              '-----------------------------------------' + '\x1b[0m')
        # comment['comment'] = video['snippet']['description']
        # comment['result'] = predicted
        # response.append(comment)
        sentiment = assignSentiment(predicted)
        media_url = "none"
        if "full_picture" in post:
            media_url = post['full_picture']
        date_len = len(post['created_time'])
        engine.execute(
            "INSERT INTO SA_AUTOMATIC_SEARCH(atmsc_search_content, atmsc_content_url, atmsc_author_title, atmsc_analysis_result, atmsc_sentiment, atmsc_date, "
            + "atmsc_proj_id, atmsc_ss_id, atmsc_rct_id, atmsc_reaction_value, atmsc_reaction_value_2, atmsc_reaction_value_3, atmsc_media_url, pldv_id, pldv_type) "
            + "VALUES ($dba$"+post['message']+"$dba$, '"+post['permalink_url']+"', $dba$"+post['message']+"$dba$, "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+str(post['created_time'])[:date_len - 1].replace('+', '.')+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 3, "+atmsc_rct_id+", -1, -1, -1, '"+media_url+"', 1, 1)")
    print('--- %s seconds ---' % (time.time() - start_time))
    return i


def startInstagramAnalysis(keywords: List[str], lang: str, atmsc_proj_id: int,
                          atmsc_ss_id: int, atmsc_rct_id: int, extra_value: str) -> int:
    payload = {}
    headers = {}

    params = extra_value.split('|')

    BASE_URL = 'https://graph.facebook.com/v13.0/'

    # Get Instagram account
    URL_IG_ACCOUNT = BASE_URL + \
        params[1]+'?fields=instagram_business_account&access_token='+params[0]
    IG_ACCOUNT = requests.request("GET", URL_IG_ACCOUNT, headers=headers, data=payload).json()[
        'instagram_business_account']['id']

    hashtags = []
    i = 0
    for index, keyword in enumerate(keywords):
        # keywords[index] = keyword.replace(' ', '')
        URL_HASHTAG = BASE_URL + \
            '/ig_hashtag_search?user_id='+IG_ACCOUNT+'&access_token=' + \
            params[0]+'&q='+keyword.replace(' ', '')
        response_hashtag = requests.request(
            "GET", URL_HASHTAG, headers=headers, data=payload).json()
        if not ("data" in response_hashtag):
            continue
        HASHTAG_ID = response_hashtag['data'][0]['id']

        URL_FIND_MEDIA = BASE_URL + \
            HASHTAG_ID + '/recent_media?user_id='+IG_ACCOUNT+'&fields=id,media_type,caption,permalink,timestamp,media_url,comments_count,like_count&access_token=' + \
            params[0]
        response = requests.request(
            "GET", URL_FIND_MEDIA, headers=headers, data=payload)
        data = response.json()
        # print(data)
        clf = SentimentClassifier()
        # response = []
        print('----------- Instagram 1 -----------')
        start_time = time.time()
        if not ("data" in data):
            continue
        for post in data['data']:
            # comment = {}
            if not ("caption" in post):
                continue
            i += 1
            predicted = clf.predict(post['caption'])
            print(post['caption'] + ' \x1b[6;30;42m==> %.5f' %
                  predicted + '\x1b[0m\n')
            print('\x1b[0;33;40m' +
                  '-----------------------------------------' + '\x1b[0m')
            # comment['comment'] = video['snippet']['description']
            # comment['result'] = predicted
            # response.append(comment)
            sentiment = assignSentiment(predicted)
            media_url = "none"
            if "media_url" in post:
                media_url = post['media_url']
            like_count = 0
            if "like_count" in post:
                like_count = post['like_count']
            date_len = len(post['timestamp'])
            engine.execute(
                "INSERT INTO SA_AUTOMATIC_SEARCH(atmsc_search_content, atmsc_content_url, atmsc_author_title, atmsc_analysis_result, atmsc_sentiment, atmsc_date, "
                + "atmsc_proj_id, atmsc_ss_id, atmsc_rct_id, atmsc_reaction_value, atmsc_reaction_value_2, atmsc_reaction_value_3, atmsc_media_url, pldv_id, pldv_type) "
                + "VALUES ($dba$"+post['caption']+"$dba$, '"+post['permalink']+"', 'none', "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+str(post['timestamp'])[:date_len - 1].replace('+', '.')+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 4, "+atmsc_rct_id+", "+str(post['comments_count'])+", "+str(like_count)+", -1, '"+media_url+"', 1, 1)")
        print('--- %s seconds ---' % (time.time() - start_time))
    return i


def startGoogleNewsAnalysis(keywords: List[str], lang: str, atmsc_proj_id: int,
                           atmsc_ss_id: int, atmsc_rct_id: int) -> int:
    clf = SentimentClassifier()
    print('----------- Google news 1 -----------')
    start_time = time.time()
    i = 0
    for index, keyword in enumerate(keywords):
        data = googleNewsScraperToJson(keyword, 'w')
        if not ("data" in data):
            return i
        for post in data['data']:
            # comment = {}
            if not ("message" in post):
                continue
            i += 1
            predicted = clf.predict(post['message'])
            print(post['message'] + ' \x1b[6;30;42m==> %.5f' %
                  predicted + '\x1b[0m\n')
            print('\x1b[0;33;40m' +
                  '-----------------------------------------' + '\x1b[0m')
            # comment['comment'] = video['snippet']['description']
            # comment['result'] = predicted
            # response.append(comment)
            sentiment = assignSentiment(predicted)
            media_url = "none"
            if "image" in post:
                media_url = post['image']
            date_len = len(post['created_time'])
            engine.execute(
                "INSERT INTO SA_AUTOMATIC_SEARCH(atmsc_search_content, atmsc_content_url, atmsc_author_title, atmsc_analysis_result, atmsc_sentiment, atmsc_date, "
                + "atmsc_proj_id, atmsc_ss_id, atmsc_rct_id, atmsc_reaction_value, atmsc_reaction_value_2, atmsc_reaction_value_3, atmsc_media_url, pldv_id, pldv_type, atmsc_content_title) "
                + "VALUES ($dba$"+post['message']+"$dba$, '"+post['url']+"', $dba$"+post['author']+"$dba$, "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+str(post['created_time'])[:date_len - 1].replace('+', '.')+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 5, "+atmsc_rct_id+", -1, -1, -1, '"+media_url+"', 1, 1, $dba$"+post['title']+"$dba$)")
    print('--- %s seconds ---' % (time.time() - start_time))
    return i


def startTwitterAnalysisFromDate(keywords: List[str], lang: str, atmsc_proj_id: int,
                                atmsc_ss_id: int, atmsc_rct_id: int, from_date: str) -> int:
    query = ""
    for index, keyword in enumerate(keywords):
        if index < len(keywords)-1:
            query = query + keyword + " OR "
        else:
            query = query + keyword
    query = "("+query+")"

    max_results = 100
    max_requests = 3

    headers = {
        'Authorization': f'Bearer {Config.TWITTER_BEARER_TOKEN}',
        'Cookie': f'guest_id={Config.TWITTER_COOKIE_GUEST_ID}; personalization_id="{Config.TWITTER_COOKIE_PERSONALIZATION_ID}"'
    }

    print('----------- Twitter 1 -----------')
    start_time = time.time()
    i = 0
    j = 0
    next_token = ''
    clf = SentimentClassifier()
    while j <= max_requests:
        if j == 0:
            URL = 'https://api.twitter.com/2/tweets/search/recent?max_results=' + \
                str(max_results)+'&query='+query+' lang:'+lang + \
                '&tweet.fields=created_at,public_metrics&user.fields=username,profile_image_url,description,url&expansions=author_id&start_time='+from_date
        else:
            URL = 'https://api.twitter.com/2/tweets/search/recent?max_results=' + \
                str(max_results)+'&query='+query+' lang:'+lang + \
                '&tweet.fields=created_at,public_metrics&user.fields=username,profile_image_url,description,url&expansions=author_id&start_time=' + \
                from_date+'&next_token='+next_token

        response = requests.request("GET", URL, headers=headers, data={})

        data = response.json()
        if not ("data" in data):
            return i
        for tweet in data['data']:
            i += 1
            # comment = {}
            predicted = clf.predict(tweet['text'])
            print(tweet['text'] + ' \x1b[6;30;42m==> %.5f' %
                  predicted + '\x1b[0m\n')
            print('\x1b[0;33;40m' +
                  '-----------------------------------------' + '\x1b[0m')
            # comment['comment'] = tweet['text']
            # comment['result'] = predicted
            # response.append(comment)
            sentiment = assignSentiment(predicted)
            engine.execute(
                "INSERT INTO SA_AUTOMATIC_SEARCH(atmsc_search_content, atmsc_content_url, atmsc_author_title, atmsc_analysis_result, atmsc_sentiment, atmsc_date, "
                + "atmsc_proj_id, atmsc_ss_id, atmsc_rct_id, atmsc_reaction_value, pldv_id, pldv_type) "
                + "VALUES ($dba$"+tweet['text']+"$dba$, 'https://twitter.com/i/web/status/"+tweet['id']+"','"+tweet['author_id']+"', "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+tweet['created_at']+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 1, "+atmsc_rct_id+", "+str(tweet['public_metrics']['retweet_count'])+", 1, 1)")
        j = j+1
        if "next_token" in data['meta']:
            next_token = data['meta']['next_token']
        else:
            break
    print('--- %s seconds ---' % (time.time() - start_time))
    return i


def startYoutubeAnalysisFromDate(keywords: List[str], lang: str, atmsc_proj_id: int,
                                atmsc_ss_id: int, atmsc_rct_id: int, from_date: str) -> int:
    query = ""
    for index, keyword in enumerate(keywords):
        if index < len(keywords)-1:
            query = query + keyword + "|"
        else:
            query = query + keyword

    max_results = 100

    headers = {}

    URL = f'https://www.googleapis.com/youtube/v3/search?key={Config.YOUTUBE_API_KEY}&q=' + \
        query+'&part=snippet&order=date&regionCode=co&type=video&maxResults=' + \
        str(max_results)+'&publishedAfter='+from_date

    response = requests.request("GET", URL, headers=headers, data=payload)

    data = response.json()
    clf = SentimentClassifier()
    # response = []
    print('----------- Youtube 1 -----------')
    start_time = time.time()
    i = 0
    if not ("items" in data):
        return i
    for video in data['items']:
        # comment = {}
        if video['snippet']['description'] == "":
            continue
        i += 1
        predicted = clf.predict(video['snippet']['description'])
        print(video['snippet']['description'] + ' \x1b[6;30;42m==> %.5f' %
              predicted + '\x1b[0m\n')
        print('\x1b[0;33;40m' +
              '-----------------------------------------' + '\x1b[0m')
        # comment['comment'] = video['snippet']['description']
        # comment['result'] = predicted
        # response.append(comment)
        sentiment = assignSentiment(predicted)
        engine.execute(
            "INSERT INTO SA_AUTOMATIC_SEARCH(atmsc_search_content, atmsc_content_url, atmsc_author_title, atmsc_analysis_result, atmsc_sentiment, atmsc_date, "
            + "atmsc_proj_id, atmsc_ss_id, atmsc_rct_id, atmsc_reaction_value, pldv_id, pldv_type) "
            + "VALUES ($dba$"+video['snippet']['description']+"$dba$, 'https://youtu.be/"+video['id']['videoId']+"', $dba$"+video['snippet']['channelTitle']+"$dba$, "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+video['snippet']['publishedAt']+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 2, "+atmsc_rct_id+", -1, 1, 1)")
    print('--- %s seconds ---' % (time.time() - start_time))
    return i


def startFacebookAnalysisFromDate(keywords: List[str], lang: str, atmsc_proj_id: int,
                                 atmsc_ss_id: int, atmsc_rct_id: int, from_date: str,
                                 extra_value: str) -> int:
    # query = ""
    # for index, keyword in enumerate(keywords):
    #     if index < len(keywords)-1:
    #         query = query + keyword + "|"
    #     else:
    #         query = query + keyword

    max_results = 50

    payload = {}
    headers = {}

    params = extra_value.split('|')

    URL = 'https://graph.facebook.com/v13.0/' + \
        params[1]+'/feed?fields=message,id,created_time,permalink_url,full_picture&access_token=' + \
        params[0]+'&since='+str(from_date).split('.')[0].replace('T', ' ')

    response = requests.request("GET", URL, headers=headers, data=payload)

    data = response.json()
    # print(data)
    clf = SentimentClassifier()
    # response = []
    print('----------- Facebook 1 -----------')
    start_time = time.time()
    i = 0
    if not ("data" in data):
        return i
    for post in data['data']:
        # comment = {}
        if not ("message" in post):
            continue
        i += 1
        predicted = clf.predict(post['message'])
        print(post['message'] + ' \x1b[6;30;42m==> %.5f' %
              predicted + '\x1b[0m\n')
        print('\x1b[0;33;40m' +
              '-----------------------------------------' + '\x1b[0m')
        # comment['comment'] = video['snippet']['description']
        # comment['result'] = predicted
        # response.append(comment)
        sentiment = assignSentiment(predicted)
        media_url = "none"
        if "full_picture" in post:
            media_url = post['full_picture']
        date_len = len(post['created_time'])
        engine.execute(
            "INSERT INTO SA_AUTOMATIC_SEARCH(atmsc_search_content, atmsc_content_url, atmsc_author_title, atmsc_analysis_result, atmsc_sentiment, atmsc_date, "
            + "atmsc_proj_id, atmsc_ss_id, atmsc_rct_id, atmsc_reaction_value, atmsc_reaction_value_2, atmsc_reaction_value_3, atmsc_media_url, pldv_id, pldv_type) "
            + "VALUES ($dba$"+post['message']+"$dba$, '"+post['permalink_url']+"', $dba$"+post['message']+"$dba$, "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+str(post['created_time'])[:date_len - 1].replace('+', '.')+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 3, "+atmsc_rct_id+", -1, -1, -1, '"+media_url+"', 1, 1)")
    print('--- %s seconds ---' % (time.time() - start_time))
    return i


def startGoogleNewsAnalysisFromDate(keywords: List[str], lang: str, atmsc_proj_id: int,
                                   atmsc_ss_id: int, atmsc_rct_id: int) -> int:
    clf = SentimentClassifier()
    print('----------- Google news 1 -----------')
    start_time = time.time()
    i = 0
    for index, keyword in enumerate(keywords):
        data = googleNewsScraperToJson(keyword, 'h')
        if not ("data" in data):
            return i
        for post in data['data']:
            # comment = {}
            if not ("message" in post):
                continue
            i += 1
            predicted = clf.predict(post['message'])
            print(post['message'] + ' \x1b[6;30;42m==> %.5f' %
                  predicted + '\x1b[0m\n')
            print('\x1b[0;33;40m' +
                  '-----------------------------------------' + '\x1b[0m')
            # comment['comment'] = video['snippet']['description']
            # comment['result'] = predicted
            # response.append(comment)
            sentiment = assignSentiment(predicted)
            media_url = "none"
            if "image" in post:
                media_url = post['image']
            date_len = len(post['created_time'])
            engine.execute(
                "INSERT INTO SA_AUTOMATIC_SEARCH(atmsc_search_content, atmsc_content_url, atmsc_author_title, atmsc_analysis_result, atmsc_sentiment, atmsc_date, "
                + "atmsc_proj_id, atmsc_ss_id, atmsc_rct_id, atmsc_reaction_value, atmsc_reaction_value_2, atmsc_reaction_value_3, atmsc_media_url, pldv_id, pldv_type, atmsc_content_title) "
                + "VALUES ($dba$"+post['message']+"$dba$, '"+post['url']+"', $dba$"+post['author']+"$dba$, "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+str(post['created_time'])[:date_len - 1].replace('+', '.')+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 5, "+atmsc_rct_id+", -1, -1, -1, '"+media_url+"', 1, 1, $dba$"+post['title']+"$dba$)")
    print('--- %s seconds ---' % (time.time() - start_time))
    return i


def saveLog(atmsc_proj_id: int, new_mentions: int) -> None:
    """Save search log to database"""
    date = datetime.datetime.now(
        datetime.timezone.utc).isoformat().split("+")[0].split(".")[0] + ".000Z"
    engine.execute("INSERT INTO SA_SEARCH_LOG(schl_date, schl_prj_id, schl_new_mentions) VALUES(TO_TIMESTAMP('" +
                   date+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+str(atmsc_proj_id)+", "+str(new_mentions)+")")


def assignSentiment(predicted: float) -> str:
    if predicted <= 0.1:
        return str("NEGATIVO")
    elif predicted > 0.1 and predicted <= 0.6:
        return str("NEUTRAL")
    elif predicted > 0.6:
        return str("POSITIVO")


# since:
#   w = last week
#   h = last hour
def googleNewsScraperToJson(keyword: str, since: str):
    payload = {}
    headers = {}

    # google's pagination, 0 = first page, 10 = second page, 20 = third page...
    start = 0

    res = {}
    data = []
    keep = True
    while keep:
        URL = 'https://www.google.com/search?q=' + \
            keyword.replace(' ', '+')+'&tbs=qdr:'+since + \
            ',sbd:1&tbm=nws&source=lnt&start='+str(start)

        response = requests.request("GET", URL, headers=headers, data=payload)
        soup = BeautifulSoup(response.content, "html.parser")
        results = soup.find_all("div", class_="ZINbbc luh4tb xpd O9g5cc uUPGi")
        for post in results:
            item = {}

            title = post.find(
                "div", class_="BNeawe vvjwJb AP7Wnd").text.strip()
            date = post.find("span", class_="xUrNXd UMOHqf")
            date_text = date.text.strip()
            date.decompose()
            message = post.find(
                "div", class_="BNeawe s3v9rd AP7Wnd").text.strip()
            author = post.find(
                "div", class_="BNeawe UPmit AP7Wnd").text.strip()
            link = post.find_all("a")[0]['href'].replace(
                "/url?q=", "").split("&sa=U&ved=")[0]

            if re.search('(hace )\d (día|días)', date_text):
                time = re.findall(r'\d+', date_text)
                date_time = (datetime.datetime.now(
                    datetime.timezone.utc) - timedelta(days=int(time[0]))).isoformat().split("+")[0].split(".")[0] + ".000Z"
            elif re.search('(hace )\d (hora|horas)', date_text):
                time = re.findall(r'\d+', date_text)
                date_time = (datetime.datetime.now(
                    datetime.timezone.utc) - timedelta(hours=int(time[0]))).isoformat().split("+")[0].split(".")[0] + ".000Z"
            elif re.search('(hace )\d (minuto|minutos)', date_text):
                time = re.findall(r'\d+', date_text)
                date_time = (datetime.datetime.now(
                    datetime.timezone.utc) - timedelta(minutes=int(time[0]))).isoformat().split("+")[0].split(".")[0] + ".000Z"
            else:
                date_time = (datetime.datetime.now(
                    datetime.timezone.utc)).isoformat().split("+")[0].split(".")[0] + ".000Z"

            item['title'] = title
            item['message'] = message
            item['created_time'] = date_time
            item['author'] = author
            item['url'] = link
            data.append(item)

            try:
                response_meta = requests.request(
                    "GET", link, headers=headers, data=payload, verify=False, timeout=30)
                soup_meta = BeautifulSoup(response_meta.content, "html.parser")
                meta = soup_meta.find('meta', property='og:image',
                                      content=True)  # Get Meta Image
                if meta:
                    url_parsed = urlparse(meta.get('content')).netloc
                    if url_parsed:
                        item['image'] = meta.get('content')
                    else:
                        item['image'] = (str(urlparse(link).netloc) + '/' +
                                         str(urlparse(meta.get('content')).netloc))
            except Exception as e:
                print("Google news - Extract image exception: " + str(e))
        res['data'] = data
        if results.__len__() == 10:
            start = start + 10
        else:
            keep = False
    return res


def testTransform(keywords: Array, lang, atmsc_proj_id, atmsc_ss_id, atmsc_rct_id):
    print(keywords)
    query = ""
    for index, keyword in enumerate(keywords):
        print(index)
        if index < len(keywords)-1:
            query = query + keyword + " OR "
        else:
            query = query + keyword
    query = "("+query+")"
    # first_query = pd.read_sql(
    #     "select * from sa_facebook_instagram_settings where fbigs_id = (select prjfip_fbigs_id from sa_project_fbig_pages where prjfip_prj_id = "+str(atmsc_proj_id)+" AND prjfip_status = 1)", engine)
    # first_query = engine.execute(
    #     "select * from sa_facebook_instagram_settings")
    # for row in first_query:
    #     print(row)
    print(query)
