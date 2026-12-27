from dotenv import load_dotenv
load_dotenv()
from claude_client import get_meal_options

print(get_meal_options("something warm", "lunch"))