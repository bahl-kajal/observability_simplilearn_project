from pydantic import BaseModel, ConfigDict, Field


class ProductRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    product_name: str = Field(..., min_length=2, max_length=200, examples=["Smart Water Bottle"])


class ProductResponse(BaseModel):
    product_name: str
    basic_description: str
    features_benefits: str
    target_audience: str
    seo_keywords: str
    marketing_message: str
    final_description: str
    quality_score: int
    improvement_count: int
