Setup
1. Install Python from python.org if you haven't already
2. Install the required packages
pip install -r requirements.txt
3. Create a .env file in the project folder and add your bot token
DISCORD_TOKEN=your_token_goes_here
Get your token from discord.com/developers/applications
4. Run the bot
python bot.py
Commands
CommandWhat it doesExample/addAdd a new application/add company:Google role:SWE/updateUpdate the stage/update company:Google stage:OA/listList all your applications/list/statsSee a count of each stage/stats/remindGet a DM reminder in X days/remind company:Google days:3/todoSee applications not updated in 7+ days/todo/exportDownload your applications as a CSV/export