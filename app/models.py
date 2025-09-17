from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime, date
from decimal import Decimal
from typing import Optional, List, Dict, Any
from enum import Enum


# Enums for type safety
class UserRole(str, Enum):
    SUPER_ADMIN = "super_admin"
    ORDER_MANAGER = "order_manager"
    DELIVERY_MANAGER = "delivery_manager"
    SUPPORT_EXECUTIVE = "support_executive"


class LoginProvider(str, Enum):
    EMAIL = "email"
    MOBILE = "mobile"
    GOOGLE = "google"
    APPLE = "apple"


class OrderStatus(str, Enum):
    PENDING = "pending"
    PREPARING = "preparing"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class PaymentStatus(str, Enum):
    PAID = "paid"
    FAILED = "failed"
    PENDING = "pending"
    REFUNDED = "refunded"


class PaymentMethodType(str, Enum):
    CARD = "card"
    UPI = "upi"
    WALLET = "wallet"


class SubscriptionPlan(str, Enum):
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    SEMI_ANNUAL = "semi_annual"
    ANNUAL = "annual"


class SubscriptionStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class FoodCategory(str, Enum):
    VEG = "veg"
    NON_VEG = "non_veg"


class TicketStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class NotificationType(str, Enum):
    ORDER_UPDATE = "order_update"
    PROMOTIONAL = "promotional"
    SUBSCRIPTION_RENEWAL = "subscription_renewal"
    SYSTEM_MAINTENANCE = "system_maintenance"


class BannerType(str, Enum):
    PROMOTION = "promotion"
    FEATURED_ITEM = "featured_item"
    ANNOUNCEMENT = "announcement"


# Persistent models (stored in database)
class User(SQLModel, table=True):
    __tablename__ = "users"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    email: Optional[str] = Field(default=None, max_length=255, unique=True)
    mobile: Optional[str] = Field(default=None, max_length=20, unique=True)
    password_hash: Optional[str] = Field(default=None, max_length=255)
    login_provider: LoginProvider = Field(default=LoginProvider.EMAIL)
    provider_id: Optional[str] = Field(default=None, max_length=255)
    is_active: bool = Field(default=True)
    is_veg_mode: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    addresses: List["Address"] = Relationship(back_populates="user")
    orders: List["Order"] = Relationship(back_populates="user")
    subscriptions: List["Subscription"] = Relationship(back_populates="user")
    reviews: List["Review"] = Relationship(back_populates="user")
    support_tickets: List["SupportTicket"] = Relationship(back_populates="user")
    payment_methods: List["PaymentMethod"] = Relationship(back_populates="user")


class Admin(SQLModel, table=True):
    __tablename__ = "admins"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    email: str = Field(max_length=255, unique=True)
    password_hash: str = Field(max_length=255)
    role: UserRole = Field(default=UserRole.SUPPORT_EXECUTIVE)
    is_active: bool = Field(default=True)
    two_factor_enabled: bool = Field(default=False)
    last_login: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    created_notifications: List["Notification"] = Relationship(back_populates="admin")
    assigned_tickets: List["SupportTicket"] = Relationship(back_populates="assigned_admin")


class Address(SQLModel, table=True):
    __tablename__ = "addresses"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    label: str = Field(max_length=50)  # Home, Office, etc.
    address_line1: str = Field(max_length=255)
    address_line2: Optional[str] = Field(default=None, max_length=255)
    city: str = Field(max_length=100)
    state: str = Field(max_length=100)
    pincode: str = Field(max_length=10)
    landmark: Optional[str] = Field(default=None, max_length=255)
    latitude: Optional[Decimal] = Field(default=None, decimal_places=8)
    longitude: Optional[Decimal] = Field(default=None, decimal_places=8)
    is_default: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="addresses")
    orders: List["Order"] = Relationship(back_populates="delivery_address")


class FoodItem(SQLModel, table=True):
    __tablename__ = "food_items"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=200)
    description: str = Field(default="", max_length=1000)
    category: FoodCategory = Field(default=FoodCategory.VEG)
    base_price: Decimal = Field(decimal_places=2)
    images: List[str] = Field(default=[], sa_column=Column(JSON))
    ingredients: List[str] = Field(default=[], sa_column=Column(JSON))
    nutritional_info: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))  # calories, protein, carbs, etc.
    tags: List[str] = Field(default=[], sa_column=Column(JSON))  # Spicy, Healthy, Recommended
    is_available: bool = Field(default=True)
    preparation_time: int = Field(default=30)  # minutes
    average_rating: Decimal = Field(default=Decimal("0"), decimal_places=2)
    total_reviews: int = Field(default=0)
    total_orders: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    subscription_prices: List["FoodSubscriptionPrice"] = Relationship(back_populates="food_item")
    order_items: List["OrderItem"] = Relationship(back_populates="food_item")
    reviews: List["Review"] = Relationship(back_populates="food_item")
    add_ons: List["AddOn"] = Relationship(back_populates="food_item")


class FoodSubscriptionPrice(SQLModel, table=True):
    __tablename__ = "food_subscription_prices"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    food_item_id: int = Field(foreign_key="food_items.id")
    plan: SubscriptionPlan
    price: Decimal = Field(decimal_places=2)
    discount_percentage: Decimal = Field(default=Decimal("0"), decimal_places=2)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    food_item: FoodItem = Relationship(back_populates="subscription_prices")


class AddOn(SQLModel, table=True):
    __tablename__ = "add_ons"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    food_item_id: int = Field(foreign_key="food_items.id")
    name: str = Field(max_length=100)
    price: Decimal = Field(decimal_places=2)
    is_available: bool = Field(default=True)

    # Relationships
    food_item: FoodItem = Relationship(back_populates="add_ons")
    order_item_add_ons: List["OrderItemAddOn"] = Relationship(back_populates="add_on")


class Order(SQLModel, table=True):
    __tablename__ = "orders"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    order_number: str = Field(max_length=50, unique=True)
    user_id: int = Field(foreign_key="users.id")
    delivery_address_id: int = Field(foreign_key="addresses.id")
    status: OrderStatus = Field(default=OrderStatus.PENDING)
    payment_status: PaymentStatus = Field(default=PaymentStatus.PENDING)
    payment_method: PaymentMethodType
    subtotal: Decimal = Field(decimal_places=2)
    discount_amount: Decimal = Field(default=Decimal("0"), decimal_places=2)
    tax_amount: Decimal = Field(decimal_places=2)
    delivery_fee: Decimal = Field(decimal_places=2)
    total_amount: Decimal = Field(decimal_places=2)
    promo_code: Optional[str] = Field(default=None, max_length=50)
    special_instructions: Optional[str] = Field(default=None, max_length=500)
    scheduled_delivery_time: Optional[datetime] = Field(default=None)
    estimated_delivery_time: Optional[datetime] = Field(default=None)
    actual_delivery_time: Optional[datetime] = Field(default=None)
    delivery_partner_id: Optional[int] = Field(default=None, foreign_key="delivery_partners.id")
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    review_comment: Optional[str] = Field(default=None, max_length=500)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="orders")
    delivery_address: Address = Relationship(back_populates="orders")
    order_items: List["OrderItem"] = Relationship(back_populates="order")
    delivery_partner: Optional["DeliveryPartner"] = Relationship(back_populates="orders")


class OrderItem(SQLModel, table=True):
    __tablename__ = "order_items"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="orders.id")
    food_item_id: int = Field(foreign_key="food_items.id")
    quantity: int = Field(ge=1)
    unit_price: Decimal = Field(decimal_places=2)
    total_price: Decimal = Field(decimal_places=2)
    customizations: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))  # spice level, etc.

    # Relationships
    order: Order = Relationship(back_populates="order_items")
    food_item: FoodItem = Relationship(back_populates="order_items")
    add_ons: List["OrderItemAddOn"] = Relationship(back_populates="order_item")


class OrderItemAddOn(SQLModel, table=True):
    __tablename__ = "order_item_add_ons"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    order_item_id: int = Field(foreign_key="order_items.id")
    add_on_id: int = Field(foreign_key="add_ons.id")
    quantity: int = Field(ge=1)
    unit_price: Decimal = Field(decimal_places=2)
    total_price: Decimal = Field(decimal_places=2)

    # Relationships
    order_item: OrderItem = Relationship(back_populates="add_ons")
    add_on: AddOn = Relationship(back_populates="order_item_add_ons")


class Subscription(SQLModel, table=True):
    __tablename__ = "subscriptions"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    food_item_id: int = Field(foreign_key="food_items.id")
    plan: SubscriptionPlan
    status: SubscriptionStatus = Field(default=SubscriptionStatus.ACTIVE)
    start_date: date = Field(default_factory=date.today)
    end_date: date
    next_billing_date: date
    price: Decimal = Field(decimal_places=2)
    delivery_days: List[int] = Field(default=[], sa_column=Column(JSON))  # 0-6 for Mon-Sun
    delivery_time: str = Field(max_length=20, default="12:00")  # HH:MM format
    quantity: int = Field(default=1, ge=1)
    is_paused: bool = Field(default=False)
    pause_start_date: Optional[date] = Field(default=None)
    pause_end_date: Optional[date] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="subscriptions")
    food_item: FoodItem = Relationship()


class DeliveryPartner(SQLModel, table=True):
    __tablename__ = "delivery_partners"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    mobile: str = Field(max_length=20, unique=True)
    email: Optional[str] = Field(default=None, max_length=255)
    vehicle_type: str = Field(max_length=50)  # Bike, Car, etc.
    vehicle_number: str = Field(max_length=20)
    license_number: str = Field(max_length=50)
    is_available: bool = Field(default=True)
    is_active: bool = Field(default=True)
    average_rating: Decimal = Field(default=Decimal("0"), decimal_places=2)
    total_deliveries: int = Field(default=0)
    current_latitude: Optional[Decimal] = Field(default=None, decimal_places=8)
    current_longitude: Optional[Decimal] = Field(default=None, decimal_places=8)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    orders: List[Order] = Relationship(back_populates="delivery_partner")


class Review(SQLModel, table=True):
    __tablename__ = "reviews"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    food_item_id: int = Field(foreign_key="food_items.id")
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = Field(default=None, max_length=1000)
    is_flagged: bool = Field(default=False)
    is_approved: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="reviews")
    food_item: FoodItem = Relationship(back_populates="reviews")


class PaymentMethod(SQLModel, table=True):
    __tablename__ = "payment_methods"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    method_type: PaymentMethodType
    provider: str = Field(max_length=50)  # Visa, MasterCard, PayPal, etc.
    masked_details: str = Field(max_length=100)  # Last 4 digits, UPI ID, etc.
    is_default: bool = Field(default=False)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="payment_methods")


class PromoCode(SQLModel, table=True):
    __tablename__ = "promo_codes"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    code: str = Field(max_length=50, unique=True)
    description: str = Field(max_length=255)
    discount_type: str = Field(max_length=20)  # percentage, fixed
    discount_value: Decimal = Field(decimal_places=2)
    minimum_order_amount: Decimal = Field(default=Decimal("0"), decimal_places=2)
    maximum_discount: Optional[Decimal] = Field(default=None, decimal_places=2)
    usage_limit: Optional[int] = Field(default=None)
    used_count: int = Field(default=0)
    is_active: bool = Field(default=True)
    valid_from: datetime = Field(default_factory=datetime.utcnow)
    valid_until: datetime
    applicable_categories: List[str] = Field(default=[], sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Banner(SQLModel, table=True):
    __tablename__ = "banners"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=500)
    image_url: str = Field(max_length=500)
    banner_type: BannerType = Field(default=BannerType.PROMOTION)
    link_url: Optional[str] = Field(default=None, max_length=500)
    target_food_item_id: Optional[int] = Field(default=None, foreign_key="food_items.id")
    is_active: bool = Field(default=True)
    display_order: int = Field(default=0)
    valid_from: datetime = Field(default_factory=datetime.utcnow)
    valid_until: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class SupportTicket(SQLModel, table=True):
    __tablename__ = "support_tickets"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    ticket_number: str = Field(max_length=50, unique=True)
    user_id: int = Field(foreign_key="users.id")
    subject: str = Field(max_length=200)
    description: str = Field(max_length=2000)
    status: TicketStatus = Field(default=TicketStatus.OPEN)
    priority: str = Field(max_length=20, default="medium")  # low, medium, high, urgent
    category: str = Field(max_length=100)  # Order Issue, Payment, Delivery, etc.
    assigned_admin_id: Optional[int] = Field(default=None, foreign_key="admins.id")
    resolution_comment: Optional[str] = Field(default=None, max_length=1000)
    satisfaction_score: Optional[int] = Field(default=None, ge=1, le=5)
    resolved_at: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="support_tickets")
    assigned_admin: Optional[Admin] = Relationship(back_populates="assigned_tickets")


class Notification(SQLModel, table=True):
    __tablename__ = "notifications"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)
    message: str = Field(max_length=1000)
    notification_type: NotificationType
    target_users: List[int] = Field(default=[], sa_column=Column(JSON))  # Empty means all users
    is_sent: bool = Field(default=False)
    send_push: bool = Field(default=True)
    send_sms: bool = Field(default=False)
    send_email: bool = Field(default=False)
    scheduled_time: Optional[datetime] = Field(default=None)
    sent_at: Optional[datetime] = Field(default=None)
    admin_id: int = Field(foreign_key="admins.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    admin: Admin = Relationship(back_populates="created_notifications")


class SystemSettings(SQLModel, table=True):
    __tablename__ = "system_settings"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    setting_key: str = Field(max_length=100, unique=True)
    setting_value: str = Field(max_length=500)
    setting_type: str = Field(max_length=20)  # string, number, boolean, json
    description: Optional[str] = Field(default=None, max_length=255)
    is_editable: bool = Field(default=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class OrderStatusHistory(SQLModel, table=True):
    __tablename__ = "order_status_history"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="orders.id")
    status: OrderStatus
    notes: Optional[str] = Field(default=None, max_length=500)
    updated_by: Optional[str] = Field(default=None, max_length=100)  # Admin name or system
    created_at: datetime = Field(default_factory=datetime.utcnow)


# Non-persistent schemas (for validation, forms, API requests/responses)
class UserCreate(SQLModel, table=False):
    name: str = Field(max_length=100)
    email: Optional[str] = Field(default=None, max_length=255)
    mobile: Optional[str] = Field(default=None, max_length=20)
    password: Optional[str] = Field(default=None, max_length=255)
    login_provider: LoginProvider = Field(default=LoginProvider.EMAIL)
    provider_id: Optional[str] = Field(default=None, max_length=255)


class UserUpdate(SQLModel, table=False):
    name: Optional[str] = Field(default=None, max_length=100)
    email: Optional[str] = Field(default=None, max_length=255)
    mobile: Optional[str] = Field(default=None, max_length=20)
    is_veg_mode: Optional[bool] = Field(default=None)


class AdminCreate(SQLModel, table=False):
    name: str = Field(max_length=100)
    email: str = Field(max_length=255)
    password: str = Field(max_length=255)
    role: UserRole = Field(default=UserRole.SUPPORT_EXECUTIVE)


class FoodItemCreate(SQLModel, table=False):
    name: str = Field(max_length=200)
    description: str = Field(default="", max_length=1000)
    category: FoodCategory = Field(default=FoodCategory.VEG)
    base_price: Decimal = Field(decimal_places=2)
    images: List[str] = Field(default=[])
    ingredients: List[str] = Field(default=[])
    nutritional_info: Dict[str, Any] = Field(default={})
    tags: List[str] = Field(default=[])
    preparation_time: int = Field(default=30)


class FoodItemUpdate(SQLModel, table=False):
    name: Optional[str] = Field(default=None, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    category: Optional[FoodCategory] = Field(default=None)
    base_price: Optional[Decimal] = Field(default=None, decimal_places=2)
    images: Optional[List[str]] = Field(default=None)
    ingredients: Optional[List[str]] = Field(default=None)
    nutritional_info: Optional[Dict[str, Any]] = Field(default=None)
    tags: Optional[List[str]] = Field(default=None)
    is_available: Optional[bool] = Field(default=None)
    preparation_time: Optional[int] = Field(default=None)


class OrderCreate(SQLModel, table=False):
    user_id: int
    delivery_address_id: int
    payment_method: PaymentMethodType
    items: List[Dict[str, Any]]  # food_item_id, quantity, customizations, add_ons
    promo_code: Optional[str] = Field(default=None, max_length=50)
    special_instructions: Optional[str] = Field(default=None, max_length=500)
    scheduled_delivery_time: Optional[datetime] = Field(default=None)


class SubscriptionCreate(SQLModel, table=False):
    user_id: int
    food_item_id: int
    plan: SubscriptionPlan
    delivery_days: List[int] = Field(default=[])
    delivery_time: str = Field(max_length=20, default="12:00")
    quantity: int = Field(default=1, ge=1)


class ReviewCreate(SQLModel, table=False):
    user_id: int
    food_item_id: int
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = Field(default=None, max_length=1000)


class SupportTicketCreate(SQLModel, table=False):
    user_id: int
    subject: str = Field(max_length=200)
    description: str = Field(max_length=2000)
    category: str = Field(max_length=100)
    priority: str = Field(max_length=20, default="medium")


class NotificationCreate(SQLModel, table=False):
    title: str = Field(max_length=200)
    message: str = Field(max_length=1000)
    notification_type: NotificationType
    target_users: List[int] = Field(default=[])
    send_push: bool = Field(default=True)
    send_sms: bool = Field(default=False)
    send_email: bool = Field(default=False)
    scheduled_time: Optional[datetime] = Field(default=None)


class PromoCodeCreate(SQLModel, table=False):
    code: str = Field(max_length=50)
    description: str = Field(max_length=255)
    discount_type: str = Field(max_length=20)
    discount_value: Decimal = Field(decimal_places=2)
    minimum_order_amount: Decimal = Field(default=Decimal("0"), decimal_places=2)
    maximum_discount: Optional[Decimal] = Field(default=None, decimal_places=2)
    usage_limit: Optional[int] = Field(default=None)
    valid_until: datetime
    applicable_categories: List[str] = Field(default=[])


class BannerCreate(SQLModel, table=False):
    title: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=500)
    image_url: str = Field(max_length=500)
    banner_type: BannerType = Field(default=BannerType.PROMOTION)
    link_url: Optional[str] = Field(default=None, max_length=500)
    target_food_item_id: Optional[int] = Field(default=None)
    display_order: int = Field(default=0)
    valid_until: Optional[datetime] = Field(default=None)
