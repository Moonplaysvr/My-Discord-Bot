import os
import threading
import time
import sys

def run_flask():
    from app import app
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

def run_discord_bot():
    from app import set_bot_status
    import discord
    from discord import app_commands
    from discord.ext import commands
    from ai_engine import local_ai
    from content_filter import content_filter
    
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        print("Warning: DISCORD_TOKEN not found. Bot will not start.")
        print("Please add your Discord bot token to the secrets.")
        return
    
    intents = discord.Intents.default()
    intents.message_content = True
    intents.guilds = True
    
    bot = commands.Bot(command_prefix="!", intents=intents)
    
    @bot.event
    async def on_ready():
        print(f'{bot.user} has connected to Discord!')
        set_bot_status(True)
        try:
            synced = await bot.tree.sync()
            print(f"Synced {len(synced)} command(s)")
        except Exception as e:
            print(f"Failed to sync commands: {e}")
    
    @bot.tree.command(name="chat", description="Chat with the AI roleplay bot")
    @app_commands.describe(message="Your message to the AI")
    async def chat(interaction: discord.Interaction, message: str):
        await interaction.response.defer()
        user_id = str(interaction.user.id)
        response = local_ai.generate_response(user_id, message)
        model = local_ai.get_active_model()
        embed = discord.Embed(
            title=f"{model['name']}",
            description=response,
            color=discord.Color.blue()
        )
        embed.set_footer(text=f"Requested by {interaction.user.display_name}")
        await interaction.followup.send(embed=embed)
    
    @bot.tree.command(name="roleplay", description="Start a roleplay scenario")
    @app_commands.describe(scenario="Describe the roleplay scenario you want")
    async def roleplay(interaction: discord.Interaction, scenario: str):
        await interaction.response.defer()
        user_id = str(interaction.user.id)
        prompt = f"Let's roleplay: {scenario}"
        response = local_ai.generate_response(user_id, prompt, context="roleplay")
        embed = discord.Embed(
            title="Roleplay",
            description=response,
            color=discord.Color.purple()
        )
        embed.add_field(name="Scenario", value=scenario, inline=False)
        embed.set_footer(text=f"Started by {interaction.user.display_name}")
        await interaction.followup.send(embed=embed)
    
    @bot.tree.command(name="roast", description="Get a playful roast (keep it fun!)")
    @app_commands.describe(target="Optional: Who to roast (leave empty for self-roast)")
    async def roast(interaction: discord.Interaction, target: str = None):
        roast_text = local_ai.generate_roast(target)
        embed = discord.Embed(
            title="Roast Time!",
            description=roast_text,
            color=discord.Color.orange()
        )
        embed.set_footer(text="Remember, it's all in good fun!")
        await interaction.response.send_message(embed=embed)
    
    @bot.tree.command(name="filter", description="Manage content filter settings")
    @app_commands.describe(
        action="Action to perform",
        value="Value for the action (on/off for toggle, low/medium/high for strictness)"
    )
    @app_commands.choices(action=[
        app_commands.Choice(name="status", value="status"),
        app_commands.Choice(name="toggle", value="toggle"),
        app_commands.Choice(name="strictness", value="strictness"),
    ])
    async def filter_cmd(interaction: discord.Interaction, action: str, value: str = None):
        if action == "status":
            status = content_filter.get_status()
            embed = discord.Embed(
                title="Filter Status",
                color=discord.Color.green() if status["enabled"] else discord.Color.red()
            )
            embed.add_field(name="Enabled", value="Yes" if status["enabled"] else "No", inline=True)
            embed.add_field(name="Strictness", value=status["strictness"].capitalize(), inline=True)
            await interaction.response.send_message(embed=embed)
        elif action == "toggle":
            if value and value.lower() in ["on", "off"]:
                content_filter.set_enabled(value.lower() == "on")
                status = "enabled" if value.lower() == "on" else "disabled"
                await interaction.response.send_message(f"Content filter has been {status}.")
            else:
                await interaction.response.send_message("Please specify 'on' or 'off'.")
        elif action == "strictness":
            if value and value.lower() in ["low", "medium", "high"]:
                content_filter.set_strictness(value.lower())
                await interaction.response.send_message(f"Filter strictness set to {value.lower()}.")
            else:
                await interaction.response.send_message("Please specify 'low', 'medium', or 'high'.")
    
    @bot.tree.command(name="model", description="View or switch the active AI model")
    @app_commands.describe(model_id="The model ID to switch to (leave empty to view current)")
    async def model_cmd(interaction: discord.Interaction, model_id: str = None):
        if model_id:
            if local_ai.set_active_model(model_id):
                model = local_ai.get_active_model()
                embed = discord.Embed(
                    title="Model Switched",
                    description=f"Now using: **{model['name']}**",
                    color=discord.Color.green()
                )
                embed.add_field(name="Personality", value=model['personality'][:100] + "...", inline=False)
                await interaction.response.send_message(embed=embed)
            else:
                await interaction.response.send_message("Model not found. Use `/models` to see available models.")
        else:
            model = local_ai.get_active_model()
            embed = discord.Embed(
                title="Current Model",
                description=f"**{model['name']}** (`{model['id']}`)",
                color=discord.Color.blue()
            )
            embed.add_field(name="Personality", value=model['personality'], inline=False)
            embed.add_field(name="Temperature", value=model.get('temperature', 0.7), inline=True)
            await interaction.response.send_message(embed=embed)
    
    @bot.tree.command(name="models", description="List all available AI models")
    async def models_cmd(interaction: discord.Interaction):
        models = local_ai.get_all_models()
        active_id = local_ai.active_model_id
        embed = discord.Embed(
            title="Available Models",
            description="Use `/model <id>` to switch models",
            color=discord.Color.blue()
        )
        for model in models:
            status = " (Active)" if model['id'] == active_id else ""
            embed.add_field(
                name=f"{model['name']} (`{model['id']}`){status}",
                value=model['personality'][:80] + "...",
                inline=False
            )
        await interaction.response.send_message(embed=embed)
    
    @bot.tree.command(name="clear", description="Clear your conversation history")
    async def clear_cmd(interaction: discord.Interaction):
        user_id = str(interaction.user.id)
        local_ai.clear_history(user_id)
        await interaction.response.send_message("Your conversation history has been cleared!")
    
    @bot.tree.command(name="help_ai", description="Get help with the AI bot commands")
    async def help_ai(interaction: discord.Interaction):
        embed = discord.Embed(
            title="AI Roleplay Bot Help",
            description="Here are all the available commands:",
            color=discord.Color.blue()
        )
        commands_list = [
            ("`/chat <message>`", "Chat with the AI"),
            ("`/roleplay <scenario>`", "Start a roleplay scenario"),
            ("`/roast [target]`", "Get a playful roast"),
            ("`/filter <action> [value]`", "Manage content filter (status/toggle/strictness)"),
            ("`/model [id]`", "View or switch AI model"),
            ("`/models`", "List all available models"),
            ("`/clear`", "Clear your conversation history"),
        ]
        for cmd, desc in commands_list:
            embed.add_field(name=cmd, value=desc, inline=False)
        embed.add_field(
            name="Web Dashboard",
            value="Visit the web interface to add, delete, and customize AI models!",
            inline=False
        )
        embed.set_footer(text="Content is filtered to comply with Discord guidelines")
        await interaction.response.send_message(embed=embed)
    
    try:
        bot.run(token)
    except Exception as e:
        print(f"Discord bot error: {e}")
        set_bot_status(False)

def main():
    print("Starting AI Roleplay Bot...")
    print("=" * 50)
    
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    print("Web dashboard started on port 5000")
    
    time.sleep(2)
    
    run_discord_bot()

if __name__ == "__main__":
    main()
