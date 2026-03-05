"""
Configuration module for Sentiment Analysis Service.
Loads configuration from environment variables.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration"""

    # Flask
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')

    # Database - PostgreSQL
    DATABASE_URL = os.getenv(
        'DATABASE_URL',
        'postgresql+pg8000://sa_user:password@localhost:5432/sentiment_analysis'
    )

    # API Keys
    TWITTER_BEARER_TOKEN = os.getenv('TWITTER_BEARER_TOKEN', '')
    TWITTER_COOKIE_GUEST_ID = os.getenv('TWITTER_COOKIE_GUEST_ID', '')
    TWITTER_COOKIE_PERSONALIZATION_ID = os.getenv('TWITTER_COOKIE_PERSONALIZATION_ID', '')
    YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY', '')

    # Facebook/Instagram
    FACEBOOK_ACCESS_TOKEN = os.getenv('FACEBOOK_ACCESS_TOKEN', '')
    FACEBOOK_PAGE_ID = os.getenv('FACEBOOK_PAGE_ID', '')

    # SQLAlchemy
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 20,
        'pool_pre_ping': True,
        'pool_recycle': 50,
    }


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig,
}

