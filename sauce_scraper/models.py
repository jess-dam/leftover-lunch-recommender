from pydantic import BaseModel
import uuid

class RecipeMetadata(BaseModel):
    prep_time: str;
    cook_time: str;
    servings: str;
    dietary_info: list[str];


class RecipeContent(BaseModel):
    name: str;
    ingredients: list[str];
    instructions: list[str];
    url: str;
    id: uuid.UUID;
    details: RecipeMetadata | None;
    source: str;