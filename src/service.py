"""
Flask service for Sentiment Analysis API.
Provides REST endpoints for social media sentiment analysis.
"""

import datetime
import sys
from pathlib import Path

from flask import Flask, request, jsonify

# Add parent directory to path for config import
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.config import Config
from src.analisis_postgresql import *
from src.trends import *

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False


@app.route('/')
def index():
    return "halales"


@app.route('/startFirstSearch', methods=({'POST'}))
def startFirstSearch():
    content = request.json
    keywords = content['keywords']
    lang = content['lang']
    atmsc_proj_id = content['atmsc_proj_id']
    atmsc_ss_id = content['atmsc_ss_id']
    atmsc_rct_id = content['atmsc_rct_id']
    # extra_value = content['extra_value']
    new_mentions = startTwitterAnalysis(keywords, lang, atmsc_proj_id,
                                        atmsc_ss_id, atmsc_rct_id)
    new_mentions += startYoutubeAnalysis(keywords, lang, atmsc_proj_id,
                                         atmsc_ss_id, atmsc_rct_id)
    new_mentions += startGoogleNewsAnalysis(keywords, lang, atmsc_proj_id,
                                            atmsc_ss_id, atmsc_rct_id)
    saveLog(atmsc_proj_id, new_mentions)
    return jsonify({"status": "ok", "new_mentions": new_mentions})


@app.route('/startFirstFbIgSearch', methods=({'POST'}))
def startFirstFbIgSearch():
    content = request.json
    keywords = content['keywords']
    lang = content['lang']
    atmsc_proj_id = content['atmsc_proj_id']
    atmsc_ss_id = content['atmsc_ss_id']
    atmsc_rct_id = content['atmsc_rct_id']
    extra_value = content['extra_value']
    new_mentions = startFacebookAnalysis(keywords, lang, atmsc_proj_id,
                                         atmsc_ss_id, atmsc_rct_id, extra_value)
    try:
        new_mentions += startInstagramAnalysis(keywords, lang, atmsc_proj_id,
                                               atmsc_ss_id, atmsc_rct_id, extra_value)
    except Exception as e:
        print("Instagram error: " + str(e))
    saveLog(atmsc_proj_id, new_mentions)
    return jsonify({"status": "ok", "new_mentions": new_mentions})


@app.route('/startAutomaticSearch', methods=({'POST'}))
def startSearch():
    content = request.json
    keywords = content['keywords']
    lang = content['lang']
    atmsc_proj_id = content['atmsc_proj_id']
    atmsc_ss_id = content['atmsc_ss_id']
    atmsc_rct_id = content['atmsc_rct_id']
    from_date = content['from_date']
    extra_value = content['extra_value']
    new_mentions = startTwitterAnalysisFromDate(keywords, lang, atmsc_proj_id,
                                                atmsc_ss_id, atmsc_rct_id, from_date)
    new_mentions += startYoutubeAnalysisFromDate(keywords, lang, atmsc_proj_id,
                                                 atmsc_ss_id, atmsc_rct_id, from_date)
    new_mentions += startGoogleNewsAnalysisFromDate(keywords, lang, atmsc_proj_id,
                                                    atmsc_ss_id, atmsc_rct_id)
    if extra_value is not None:
        new_mentions += startFacebookAnalysisFromDate(keywords, lang, atmsc_proj_id,
                                                      atmsc_ss_id, atmsc_rct_id, from_date, extra_value)
        try:
            new_mentions += startInstagramAnalysis(keywords, lang, atmsc_proj_id,
                                                   atmsc_ss_id, atmsc_rct_id, extra_value)
        except Exception as e:
            print("Instagram error: " + str(e))
    saveLog(atmsc_proj_id, new_mentions)
    return jsonify({"status": "ok", "new_mentions": new_mentions})


@app.route('/trendingSearches', methods=({'POST'}))
def trendingSearches():
    content = request.json
    location = content['location']
    return jsonify(getTrendingSearches(location))


@app.route('/trends', methods=({'POST'}))
def trends():
    content = request.json
    keywords = content['keywords']
    location = content['location']
    from_date = content['from_date']
    to_date = content['from_date']
    date_range = content['date_range']
    return jsonify(getTrendsData(keywords, location, from_date, to_date, date_range))


@app.route('/trendsByRegion', methods=({'POST'}))
def trendsByRegion():
    content = request.json
    keywords = content['keywords']
    location = content['location']
    from_date = content['from_date']
    to_date = content['from_date']
    date_range = content['date_range']
    return jsonify(getTrendsDataByRegion(keywords, location, from_date, to_date, date_range))


@app.route('/test', methods=({'POST'}))
def test():
    """Test endpoint for debugging"""
    content = request.json
    keywords = content['keywords']
    lang = content['lang']
    atmsc_proj_id = content['atmsc_proj_id']
    atmsc_ss_id = content['atmsc_ss_id']
    atmsc_rct_id = content['atmsc_rct_id']
    extra_value = content['extra_value']
    return googleNewsScraperToJson('disney', 'w')


@app.route('/historicalSearch', methods=({'POST'}))
def historicalSearch():
    """Endpoint for historical search - not yet implemented"""
    return jsonify({"status": "not_implemented", "message": "Historical search is not yet implemented"})


if __name__ == "__main__":
    app.run(debug=True)
