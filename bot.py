""""
Code implementation of the main bot for the program
"""

import discord
from discord.ext import commands, tasks
from discord import app_commands
from dotenv import load_dotenv
import os
import csv
import io
from datetime import datetime, timedelta
 
import database


load_dotenv()

#only stages
VALID_STAGES = ["Submitted","OA","HR-Call","On-Site","Offer", "Rejected"]

# setting up the bot
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Bot is online as {bot.user}")
    database.setup_database()

    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} commands")
    except Exception as e:
        print(f"Failed to sysnc commands: {e}")
    
    check_reminders.start()

@bot.tree.command(name="add", description="Add a new job application")
async def add(interaction: discord.Interaction, company: str, role: str):
    user_id = str(interaction.user.id)

    result = database.add_application(user_id,company, role)

    if result is None:
        await interaction.response.send_message(
            f"You already have **{company}** in your list!", ephemeral=True
        )
        return 

    await interaction.response.send_message(f"Added **{company}** - {role}", ephemeral=True)


@bot.tree.command(name="update", description="Update the stage of an application")
async def update(interaction: discord.Interaction, company: str, stage: str):
    user_id = str(interaction.user.id)

    if stage not in VALID_STAGES:
        await interaction.response.send_message(
            f"Invalid stage. Choose from: {', '.join(VALID_STAGES)}", ephemeral=True
        )
        return
 
    result = database.update_stage(user_id, company, stage)
 
    if result is None:
        await interaction.response.send_message(f"Couldnt find {company}", ephemeral=True)
        return
 
    await interaction.response.send_message(f"Updated **{company}** to {stage}", ephemeral=True)


@bot.tree.command(name="list", description="List all your applications")
async def list_apps(interaction: discord.Interaction, stage: str):
    user_id = str(interaction.user.id)
    apps = database.get_all_applications(user_id, stage_filter=stage)
 
    if not apps:
        await interaction.response.send_message("No applications found.", ephemeral=True)
        return
 
    lines = []
    for app in apps:
        lines.append(f"**{app['company']}** | {app['role']} | {app['stage']} | {app['date_added']}")
 
    await interaction.response.send_message("\n".join(lines), ephemeral=True)

@bot.tree.command(name="stats", description="See your application stats")
async def stats(interaction: discord.Interaction):
    user_id = str(interaction.user.id)
    rows = database.get_stats(user_id)
 
    if not rows:
        await interaction.response.send_message("No applications yet.", ephemeral=True)
        return
 
    counts = {}
    total = 0
    for row in rows:
        counts[row["stage"]] = row["count"]
        total += row["count"]
 
    lines = [f"Total: {total}\n"]
    for stage in VALID_STAGES:
        count = counts.get(stage, 0)
        lines.append(f"{stage}: {count}")
 
    await interaction.response.send_message("\n".join(lines), ephemeral=True)

@bot.tree.command(name="remind", description="Set a reminder for an application")
async def remind(interaction: discord.Interaction, company: str, days: int):
    user_id = str(interaction.user.id)
    apps = database.get_all_applications(user_id)
 
    found = None
    for app in apps:
        if app["company"].lower() == company.lower():
            found = app
            break
 
    if not found:
        await interaction.response.send_message(f"Couldnt find {company}", ephemeral=True)
        return
 
    remind_date = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")
    database.add_reminder(user_id, found["id"], remind_date)
 
    await interaction.response.send_message(f"Reminder set for {company} on {remind_date}", ephemeral=True)


@bot.tree.command(name="todo", description="Applications not updated in 7+ days")
async def todo(interaction: discord.Interaction):
    user_id = str(interaction.user.id)
    apps = database.get_stale_applications(user_id)
 
    if not apps:
        await interaction.response.send_message("Nothing stale!", ephemeral=True)
        return
 
    lines = []
    for app in apps:
        lines.append(f"**{app['company']}** | {app['role']} | last updated {app['last_updated']}")
 
    await interaction.response.send_message("\n".join(lines), ephemeral=True)


@bot.tree.command(name="export", description="Export applications as CSV")
async def export(interaction: discord.Interaction):
    user_id = str(interaction.user.id)
    apps = database.get_all_applications(user_id)
 
    if not apps:
        await interaction.response.send_message("Nothing to export.", ephemeral=True)
        return
 
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Company", "Role", "Stage", "Date Added", "Last Updated"])
    for app in apps:
        writer.writerow([app["company"], app["role"], app["stage"], app["date_added"], app["last_updated"]])
 
    output.seek(0)
    file = discord.File(fp=io.BytesIO(output.getvalue().encode()), filename="applications.csv")
    await interaction.response.send_message(file=file, ephemeral=True)

@tasks.loop(seconds=60)
async def check_reminders():
    reminders = database.get_due_reminders()
    for reminder in reminders:
        try:
            user = await bot.fetch_user(int(reminder["user_id"]))
            await user.send(f"Reminder: follow up with **{reminder['company']}** for {reminder['role']}!")
            database.mark_reminder_sent(reminder["id"])
        except:
            pass
 
 
bot.run(os.getenv("DISCORD_TOKEN"))



