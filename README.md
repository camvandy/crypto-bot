# Crypto Daily Analysis Bot

A professional-grade Telegram bot that sends daily technical analysis of Bitcoin.

## Features
- **Confluence Analysis**: Uses 4 pillars (Trend, Momentum, Volatility, Sentiment) to generate a Buy/Sell signal.
- **Position Sizing**: Suggests aggressive or conservative allocation based on signal strength.
- **Automated**: Runs daily via GitHub Actions (Free).

## Setup

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Environment Variables**:
    Create a `.env` file with:
    ```
    TELEGRAM_BOT_TOKEN=...
    TELEGRAM_CHAT_ID=...
    ```

3.  **Run Locally**:
    ```bash
    python run.py
    ```

## 🔑 How to Get Your Keys

### 1. Get the Bot Token (`TELEGRAM_BOT_TOKEN`)
1.  Open Telegram and search for **`@BotFather`**.
2.  Click **Start** (or type `/start`).
3.  Send the command **/newbot**.
4.  Follow the prompts:
    -   Name your bot (e.g., "My Crypto Bot").
    -   Give it a username (must end in `bot`, e.g., `CamCrypto_bot`).
5.  BotFather will send you a message with your **HTTP API Token**. Copy this string.

### 2. Get Your Chat ID (`TELEGRAM_CHAT_ID`)
1.  **IMPORTANT:** Search for **your new bot** in Telegram and click **Start**. (The bot cannot message you until you do this).
2.  Search for **`@userinfobot`** (or `@get_id_bot`).
3.  Click **Start**.
4.  It will reply with your "Id" or "User ID" (a number like `123456789`). Copy this number.

### 3. Save to .env
Open the `.env` file in this folder and paste them:
```
TELEGRAM_BOT_TOKEN=paste_your_token_here
TELEGRAM_CHAT_ID=paste_your_chat_id_here
```

## Automation
The bot is configured to run automatically every day at 8:00 AM UTC via GitHub Actions.
To enable this:
1.  Go to your GitHub Repo and navigate to **Settings > Secrets and variables > Actions**.
2.  Add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` as repository secrets.
