Setup
1. pip install -r requirements.txt
2. Create a .env file in the project folder and add your bot token
DISCORD_TOKEN=your_token_goes_here
Get your token from discord.com/developers/applications
3. Run the bot
python bot.py

Commands Example:

/add - Add a new application
/add company:Google role:SWE

/update - Update the stage
/update company:Google stage:OA

/list - List all your applications
/list

/stats - See a count of each stage
/stats

/remind - Get a DM reminder in n days
/remind company:Google days:3

/todo - See applications not updated in 7+ days
/todo

/export - Download your applications as a CSV
/export
