from typing import Literal, Optional

from pydantic import BaseModel, Field

class RestaurantOut(BaseModel):
    id: str
    name: str
    city: str
    cuisine: str
    rating: float
    is_open: bool = Field(description="False means the restaurant cannot take orders.")
    price_band: int = Field(description="1 (cheap) to 4 (expensive)")
    open_now: bool = Field(description="Open right now, based on its opening hours.")
    eta_minutes: Optional[int] = Field(default=None, description="Prep time plus travel time.")

class SearchResults(BaseModel):
     count: int
     restaurants: list[RestaurantOut]


class DishOut(BaseModel):
    id: str
    name: str
    veg_type: Literal["veg", "egg", "nonveg"]
    jain_friendly: bool
    spice_level: int = Field(description="0 (mild) to 5 (very spicy)")
    allergens: list[str]
    price: int = Field(description="Rupees")
    prep_minutes: int
    rating: float
    allowed: bool = Field(description="False if this dish breaks the user's diet or allergens.")
    blocked_reason: Optional[str] = None

class MenuOut(BaseModel):
    restaurant: RestaurantOut
    dishes: list[DishOut]


class LineOut(BaseModel):
    dish_id: str
    name: str
    quantity: int
    unit_price: int
    line_total: int


class CartOut(BaseModel):
    restaurant_id: Optional[str]
    items: list[LineOut]
    total: int = Field(description="Rupees, computed by the server.")


class RestaurantRef(BaseModel):
    id: str
    name: str


class PreviewOut(BaseModel):
    confirmation_id: str = Field(description="Pass this to place_order after the user says yes.")
    expires_at: str
    expires_in_seconds: int
    restaurant: RestaurantRef
    items: list[LineOut]
    total: int
    eta_minutes: Optional[int]
    delivery_address: str
    over_budget: bool
    needs_extra_confirmation: bool = Field(description="True above 2000 rupees.")
    message: str


class OrderOut(BaseModel):
    order_id: int
    status: Literal["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED", "CANCELLED"]
    restaurant: RestaurantRef
    items: list[LineOut]
    total: int
    delivery_address: str
    eta_minutes: Optional[int]
    placed_at: str        