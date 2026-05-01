from typing import Optional

from pydantic import BaseModel, Field


class WebScrapingState(BaseModel):
    query: str
    action: str
    urls: Optional[list[str]] = None
    extracted_content: list[str] = Field(default_factory=list)
    depth_level: int = 0
    useful_links: list[str] = Field(default_factory=list)
    summary: Optional[str] = None
    visited_urls: list[str] = Field(default_factory=list)
