"""
Sentiment analysis module for Oracle database.
Performs sentiment analysis on data from multiple social media sources.
"""

import datetime
import time
from typing import List
import sys
from pathlib import Path

import requests
from sqlalchemy import create_engine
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

    headers = {
        'Authorization': f'Bearer {Config.TWITTER_BEARER_TOKEN}',
        'Cookie': f'guest_id={Config.TWITTER_COOKIE_GUEST_ID}; personalization_id="{Config.TWITTER_COOKIE_PERSONALIZATION_ID}"'
    }

    URL = 'https://api.twitter.com/2/tweets/search/recent?max_results=' + \
        str(max_results)+'&query='+query+' lang:'+lang + \
        '&tweet.fields=created_at,public_metrics&user.fields=username,profile_image_url,description,url&expansions=author_id'

    response = requests.request("GET", URL, headers=headers, data={})

    data = response.json()
    clf = SentimentClassifier()
    # response = []
    print('----------- Twitter 1 -----------')
    start_time = time.time()
    i = 0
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
            + "VALUES (q'["+tweet['text']+"]', 'https://twitter.com/i/web/status/"+tweet['id']+"','"+tweet['author_id']+"', "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+tweet['created_at']+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 1, "+atmsc_rct_id+", "+str(tweet['public_metrics']['retweet_count'])+", 1, 1)")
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

    response = requests.request("GET", URL, headers=headers, data={})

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
            + "VALUES (q'["+video['snippet']['description']+"]', 'https://youtu.be/"+video['id']['videoId']+"', q'["+video['snippet']['channelTitle']+"]', "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+video['snippet']['publishedAt']+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 2, "+atmsc_rct_id+", -1, 1, 1)")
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

    headers = {}

    params = extra_value.split('|')

    URL = 'https://graph.facebook.com/v13.0/' + \
        params[1]+'/feed?fields=message,id,created_time,permalink_url,full_picture&access_token='+params[0]

    response = requests.request("GET", URL, headers=headers, data={})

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
            + "VALUES (q'["+post['message']+"]', '"+post['permalink_url']+"', q'["+post['message']+"]', "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+str(post['created_time'])[:date_len - 1].replace('+', '.')+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 3, "+atmsc_rct_id+", -1, -1, -1, '"+media_url+"', 1, 1)")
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
            # if not ("message" in post):
            #     continue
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
                + "VALUES (q'["+post['caption']+"]', '"+post['permalink']+"', 'none', "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+str(post['timestamp'])[:date_len - 1].replace('+', '.')+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 4, "+atmsc_rct_id+", "+str(post['comments_count'])+", "+str(like_count)+", -1, '"+media_url+"', 1, 1)")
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

    headers = {
        'Authorization': f'Bearer {Config.TWITTER_BEARER_TOKEN}',
        'Cookie': f'guest_id={Config.TWITTER_COOKIE_GUEST_ID}; personalization_id="{Config.TWITTER_COOKIE_PERSONALIZATION_ID}"'
    }

    URL = 'https://api.twitter.com/2/tweets/search/recent?max_results=' + \
        str(max_results)+'&query='+query+' lang:'+lang + \
        '&tweet.fields=created_at,public_metrics&user.fields=username,profile_image_url,description,url&expansions=author_id&start_time='+from_date

    response = requests.request("GET", URL, headers=headers, data={})

    data = response.json()
    clf = SentimentClassifier()
    # response = []
    print('----------- Twitter 1 -----------')
    start_time = time.time()
    i = 0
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
            + "VALUES (q'["+tweet['text']+"]', 'https://twitter.com/i/web/status/"+tweet['id']+"','"+tweet['author_id']+"', "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+tweet['created_at']+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 1, "+atmsc_rct_id+", "+str(tweet['public_metrics']['retweet_count'])+", 1, 1)")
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

    response = requests.request("GET", URL, headers=headers, data={})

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
            + "VALUES (q'["+video['snippet']['description']+"]', 'https://youtu.be/"+video['id']['videoId']+"', q'["+video['snippet']['channelTitle']+"]', "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+video['snippet']['publishedAt']+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 2, "+atmsc_rct_id+", -1, 1, 1)")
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

    headers = {}

    params = extra_value.split('|')

    URL = 'https://graph.facebook.com/v13.0/' + \
        params[1]+'/feed?fields=message,id,created_time,permalink_url,full_picture&access_token=' + \
        params[0]+'&since='+str(from_date).split('.')[0].replace('T', ' ')

    response = requests.request("GET", URL, headers=headers, data={})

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
            + "VALUES (q'["+post['message']+"]', '"+post['permalink_url']+"', q'["+post['message']+"]', "+str(predicted)+", '"+sentiment+"', TO_TIMESTAMP('"+str(post['created_time'])[:date_len - 1].replace('+', '.')+"', 'YYYY-MM-DD\"T\"HH24:MI:SS.ff3\"Z\"'), "+atmsc_proj_id+", 3, "+atmsc_rct_id+", -1, -1, -1, '"+media_url+"', 1, 1)")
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

