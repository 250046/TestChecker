# Mr Qilichbek Test Tekshiruvchi Bot

Telegram bot for checking test answers.

## Setup

1. Create tables in Supabase using `setup_tables.sql`
2. Set environment variables:
   - `BOT_TOKEN` - Telegram bot token
   - `SUPABASE_URL` - Supabase project URL
   - `SUPABASE_KEY` - Supabase service role key
   - `ADMIN_IDS` - Comma-separated admin Telegram IDs

## Run locally

```bash
pip install -r requirements.txt
python main.py
```

## Deploy to Railway

1. Connect GitHub repo to Railway
2. Add environment variables in Railway dashboard
3. Deploy
