# AI Roleplay Discord Bot

## Overview
A Discord bot with AI-powered roleplay capabilities, featuring a web dashboard for managing AI models and settings.

## Features
- **AI Chat**: Conversational AI with customizable personalities
- **Roleplay**: Start roleplay scenarios with the bot
- **Roast Command**: Playful roasts with content filtering
- **Content Filter**: Discord-compliant content moderation (low/medium/high strictness)
- **Model Management**: Add, edit, delete, and switch AI models via web GUI
- **Slash Commands**: Modern Discord slash command interface

## Project Structure
- `main.py` - Entry point, runs Flask and Discord bot
- `app.py` - Flask web server for the dashboard
- `bot.py` - Standalone Discord bot (alternative to main.py)
- `ai_engine.py` - Local AI text generation engine
- `content_filter.py` - Content moderation system
- `models.json` - AI model configurations
- `templates/` - HTML templates for web dashboard
- `static/` - CSS and JavaScript for web dashboard

## Discord Commands
- `/chat <message>` - Chat with the AI
- `/roleplay <scenario>` - Start a roleplay
- `/roast [target]` - Get a playful roast
- `/filter <action> [value]` - Manage content filter
- `/model [id]` - View or switch AI model
- `/models` - List all models
- `/clear` - Clear conversation history
- `/help_ai` - Show help

## Setup Requirements
- **DISCORD_TOKEN**: Your Discord bot token (add to Secrets)

## How to Create a Discord Bot Token
1. Go to https://discord.com/developers/applications
2. Click "New Application" and give it a name
3. Go to "Bot" section and click "Add Bot"
4. Copy the token and add it as DISCORD_TOKEN secret
5. Enable "Message Content Intent" in Bot settings
6. Go to OAuth2 > URL Generator
7. Select "bot" and "applications.commands" scopes
8. Select permissions: Send Messages, Embed Links, Read Messages
9. Use the generated URL to invite the bot to your server

## Recent Changes
- Initial setup with full Discord bot and web dashboard
- Added model management GUI
- Implemented content filtering for Discord compliance
