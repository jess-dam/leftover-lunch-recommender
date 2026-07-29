import requests
from bs4 import BeautifulSoup
from pydantic import BaseModel
import uuid
import hashlib

"""
This script scrapes the BBC Budget Recipes page and saves the recipes to a database.
"""

PARENT_URL = "https://www.bbc.co.uk"
BUDGET_RECIPES_SUBPATH = "/food/budget"
FEATURED_RECIPES_SUBPATH = "/food/recipes"

class RecipeMetadata(BaseModel):
    prep_time: str;
    cook_time: str;
    servings: str;
    dietary_info: list[str];


class RecipeContent(BaseModel):
    name: str;
    ingredients: list[str];
    instructions: list[str];
    recipe_url: str;
    recipe_id: uuid.UUID;
    details: RecipeMetadata | None;
    source: str;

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
        recipe_url=recipe_url, 
        recipe_id=recipe_id, 
        details=metadata,
        source=PARENT_URL)

    print(recipe)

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

    for link in links:
        recipe_id = create_uuid_from_url(PARENT_URL + link.get('href'))

        # TODO: Check if the recipe has already been scraped for the given recipe_id

        # TODO: if the recipe has already been scraped, skip it

        # Scrape it and save the recipe to the database
        url_subpath = link.get('href')
        print(url_subpath)

        scrape_recipe(PARENT_URL + url_subpath, recipe_id)

if __name__ == "__main__":
    main()