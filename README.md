# MyAstro Telegram Bot

Telegram bot interface for MyAstro AI horoscope service.

## Features

- User registration via conversational flow
- Daily personalized horoscope generation
- Feedback system (like/dislike)
- Horoscope history
- Profile viewing

## Setup

```bash
cp .env.example .env
# Edit .env with your bot token and API URL
```

## Run

```bash
pip install -r requirements.txt
python -m bot.main
```

## Commands

- `/start` - Register or show main menu
- `/horoscope` - Generate daily horoscope
- `/cancel` - Cancel registration

## Architecture

The bot communicates with the MyAstro backend API via HTTP.
All business logic (AI generation, storage, auth) is handled by the backend.
