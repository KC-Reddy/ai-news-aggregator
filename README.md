# AI News Aggregator

An AI-powered news aggregator that collects articles from RSS feeds and web sources, then uses Claude (Anthropic) to summarize, categorize, and surface the most relevant stories.

## Features

- Fetches news from RSS feeds and web sources
- Stores articles in a PostgreSQL database via SQLAlchemy
- Uses the Anthropic Claude API to summarize and analyze articles
- Configurable via environment variables

## Setup

1. Clone the repository
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your credentials:
   - `DATABASE_URL` — PostgreSQL connection string
   - `ANTHROPIC_API_KEY` — Your Anthropic API key

## Usage

Coming soon.
