import requests
from bs4 import BeautifulSoup
import uuid
import hashlib
from db.chroma import save_recipe
from models import RecipeContent, RecipeMetadata

"""
This script scrapes the BBC Budget Recipes page and saves the recipes to a database.
"""

PARENT_URL = "https://www.bbc.co.uk"
BUDGET_RECIPES_SUBPATH = "/food/budget"
FEATURED_RECIPES_SUBPATH = "/food/recipes"

def scrape_recipe(recipe_url: str, recipe_id: uuid.UUID):
    print('Scraping recipe: ', recipe_url)
    res = requests.get(recipe_url)
    soup = BeautifulSoup(res.text, 'html.parser')
    recipe_name = soup.find('h1').text
    recipe_ingredients_container = soup.find('div', attrs={'data-testid': 'recipe-ingredients'})
    recipe_ingredients = [li.get_text() for li in recipe_ingredients_container.find_all('li')]

    recipe_instructions_container = soup.find('div', attrs={'data-testid': 'recipe-method'})
    recipe_instructions = [ol.get_text() for ol in recipe_instructions_container.find_all('ol')]

    dt_tags = soup.find_all('dt')

    prep_time = ''
    cook_time = ''
    servings = ''
    dietary_info = []
    for dt in dt_tags:
        if 'Prepare' in dt.text:
            prep_time = dt.next_sibling.text
        if 'Cook' in dt.text:
            cook_time = dt.next_sibling.text
        if 'Serve' in dt.text:
            servings = dt.next_sibling.text
        if 'Dietary' in dt.text:
            dietary_info = [a.get_text() for a in dt.next_sibling.find_all('a')]
            
    metadata = RecipeMetadata(prep_time=prep_time, cook_time=cook_time, servings=servings, dietary_info=dietary_info)

    recipe = RecipeContent(
        name=recipe_name, 
        ingredients=recipe_ingredients, 
        instructions=recipe_instructions, 
        url=recipe_url, 
        id=recipe_id, 
        details=metadata,
        source=PARENT_URL)

    return recipe


def create_uuid_from_url(recipe_url: str):
    hex_string = hashlib.md5(recipe_url.encode("UTF-8")).hexdigest()
    return uuid.UUID(hex=hex_string)

def main():
    res = requests.get(PARENT_URL + BUDGET_RECIPES_SUBPATH)
    soup = BeautifulSoup(res.text, 'html.parser')
    import re

    # get all links
    # work out which links are recipes, by removing links that do nor contain the word "recipes"
    links = soup.find_all('a', href=re.compile('recipes/'))[:100]

    print(f'Found {len(links)} recipe links')

    for link in links:
        # Scrape it and save the recipe to the database
        # If there is already a recipe in the database with the same id, chroma will silently skip it
        recipe_id = create_uuid_from_url(PARENT_URL + link.get('href'))
        url_subpath = link.get('href')

        try:
            recipe = scrape_recipe(PARENT_URL + url_subpath, recipe_id)
            save_recipe(recipe)
            print(f'Saved recipe {recipe.name}')
        except Exception as e:
            print(f'Error saving recipe {recipe.name}: {e}')

if __name__ == "__main__":
    main()