import chromadb
import os
from pathlib import Path
from dotenv import load_dotenv
from models import RecipeContent

load_dotenv(Path(__file__).parent / '.env')

client = chromadb.CloudClient(
    api_key=os.getenv('API_KEY'),
    tenant=os.getenv('TENANT'),
    database=os.getenv('DATABASE')
)


collection = client.get_or_create_collection(name='recipes')

def save_recipe(recipe: RecipeContent):
    # create a multiline string of the recipe as a new "document"
    content = f"""
        Name: {recipe.name}
        Ingredients: {recipe.ingredients}
        Instructions: {recipe.instructions}
        Prep Time: {recipe.details.prep_time}
        Cook Time: {recipe.details.cook_time}
        Servings: {recipe.details.servings}
        Dietary Info: {recipe.details.dietary_info}
    """
    # If you add a record with an ID that already exists in the collection, it will be ignored without throwing an error.
    collection.add(
        documents=[content],
        metadatas=[{'source': recipe.source, 'url': recipe.url}],
        ids=[str(recipe.id)]
    )