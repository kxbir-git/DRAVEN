"""Idempotent database seed script for Nexora Admin."""
from datetime import datetime, timedelta, timezone

from app.core.security import hash_password
from app.db.models import (
    ActivityLog,
    Category,
    Customer,
    Message,
    MetricSnapshot,
    Order,
    OrderItem,
    Product,
    ScheduleEvent,
    StoreSetting,
    Task,
    TrafficSource,
    User,
)
from app.db.session import Base, SessionLocal, engine


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(User).first():
            print("Database already seeded. Skipping.")
            return

        # 1. Users (Admin, Manager, Support)
        users = [
            User(
                name="John Doe",
                email="admin@nexora.io",
                password_hash=hash_password("Admin@1234"),
                role="Admin",
                avatar="https://api.dicebear.com/9.x/avataaars/svg?seed=JohnDoe",
            ),
            User(
                name="Elena Vance",
                email="manager@nexora.io",
                password_hash=hash_password("Manager@1234"),
                role="Manager",
                avatar="https://api.dicebear.com/9.x/avataaars/svg?seed=ElenaVance",
            ),
            User(
                name="Marcus Chen",
                email="support@nexora.io",
                password_hash=hash_password("Support@1234"),
                role="Support",
                avatar="https://api.dicebear.com/9.x/avataaars/svg?seed=MarcusChen",
            ),
        ]
        db.add_all(users)
        db.flush()

        # 2. Categories
        categories = [
            Category(name="Electronics", revenue=48920.0, percentage=38.0, color="#3B82F6"),
            Category(name="Fashion", revenue=32480.0, percentage=25.0, color="#8B5CF6"),
            Category(name="Home & Kitchen", revenue=18760.0, percentage=14.0, color="#10B981"),
            Category(name="Beauty & Health", revenue=15240.0, percentage=12.0, color="#EC4899"),
            Category(name="Sports & Outdoors", revenue=9030.0, percentage=7.0, color="#F59E0B"),
        ]
        db.add_all(categories)
        db.flush()

        # 3. Products
        products = [
            Product(name="Nexora Studio ANC Headphones", category_id=categories[0].id, price=299.00, stock=84, status="Active", image_url="https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=200"),
            Product(name="Lumix 4K OLED Monitor", category_id=categories[0].id, price=749.00, stock=22, status="Active", image_url="https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=200"),
            Product(name="Obsidian Cashmere Trench", category_id=categories[1].id, price=420.00, stock=35, status="Active", image_url="https://images.unsplash.com/photo-1539533018447-63fcce2678e3?w=200"),
            Product(name="AeroKnit Runner Sneakers", category_id=categories[1].id, price=165.00, stock=112, status="Active", image_url="https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=200"),
            Product(name="Barista Pro Espresso Machine", category_id=categories[2].id, price=589.00, stock=14, status="Active", image_url="https://images.unsplash.com/photo-1517668808822-9ebb02f2a0e6?w=200"),
            Product(name="Botanical Glow Serum Set", category_id=categories[3].id, price=98.00, stock=67, status="Active", image_url="https://images.unsplash.com/photo-1620916566398-39f1143ab7be?w=200"),
            Product(name="Carbon Trail Hydration Pack", category_id=categories[4].id, price=135.00, stock=49, status="Active", image_url="https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=200"),
            Product(name="Smart Mechanical Keyboard", category_id=categories[0].id, price=189.00, stock=0, status="Out of Stock", image_url="https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=200"),
        ]
        db.add_all(products)
        db.flush()

        # 4. Customers
        customers = [
            Customer(name="Sophia Martinez", email="sophia.m@example.com", avatar="https://api.dicebear.com/9.x/avataaars/svg?seed=Sophia"),
            Customer(name="Liam O'Connor", email="liam.oc@example.com", avatar="https://api.dicebear.com/9.x/avataaars/svg?seed=Liam"),
            Customer(name="Aria Patel", email="aria.patel@example.com", avatar="https://api.dicebear.com/9.x/avataaars/svg?seed=Aria"),
            Customer(name="Noah Kim", email="noah.kim@example.com", avatar="https://api.dicebear.com/9.x/avataaars/svg?seed=Noah"),
            Customer(name="Chloe Dubois", email="chloe.d@example.com", avatar="https://api.dicebear.com/9.x/avataaars/svg?seed=Chloe"),
            Customer(name="Ethan Brooks", email="ethan.b@example.com", avatar="https://api.dicebear.com/9.x/avataaars/svg?seed=Ethan"),
            Customer(name="Mia Tanaka", email="mia.t@example.com", avatar="https://api.dicebear.com/9.x/avataaars/svg?seed=Mia"),
            Customer(name="Lucas Silva", email="lucas.s@example.com", avatar="https://api.dicebear.com/9.x/avataaars/svg?seed=Lucas"),
        ]
        db.add_all(customers)
        db.flush()

        # 5. Orders + OrderItems
        base_date = datetime(2024, 6, 10, 14, 30, tzinfo=timezone.utc)
        order_specs = [
            ("#ORD-7842", customers[0], 1249.00, "Completed", 0, products[1]),
            ("#ORD-7841", customers[1], 420.00, "Processing", 1, products[2]),
            ("#ORD-7840", customers[2], 299.00, "Shipped", 2, products[0]),
            ("#ORD-7839", customers[3], 589.00, "Completed", 3, products[4]),
            ("#ORD-7838", customers[4], 165.00, "Cancelled", 4, products[3]),
            ("#ORD-7837", customers[5], 330.00, "Completed", 5, products[3]),
            ("#ORD-7836", customers[6], 98.00, "Processing", 6, products[5]),
            ("#ORD-7835", customers[7], 135.00, "Shipped", 7, products[6]),
            ("#ORD-7834", customers[0], 299.00, "Refunded", 8, products[0]),
            ("#ORD-7833", customers[2], 749.00, "Completed", 9, products[1]),
            ("#ORD-7832", customers[4], 420.00, "Completed", 10, products[2]),
            ("#ORD-7831", customers[1], 196.00, "Processing", 11, products[5]),
        ]
        for num, cust, amt, st, days_ago, prod in order_specs:
            order = Order(
                order_number=num,
                customer_id=cust.id,
                amount=amt,
                status=st,
                created_at=base_date - timedelta(days=days_ago, hours=days_ago),
            )
            db.add(order)
            db.flush()
            db.add(OrderItem(order_id=order.id, product_id=prod.id, quantity=1, price=amt))

        # 6. Traffic Sources (12,458 Total Visits)
        traffic_sources = [
            TrafficSource(source="Direct", percentage=32.6, visits=4061, color="#3B82F6"),
            TrafficSource(source="Organic Search", percentage=28.4, visits=3538, color="#8B5CF6"),
            TrafficSource(source="Social Media", percentage=18.7, visits=2330, color="#EC4899"),
            TrafficSource(source="Referral", percentage=12.3, visits=1532, color="#10B981"),
            TrafficSource(source="Email", percentage=8.0, visits=997, color="#F59E0B"),
        ]
        db.add_all(traffic_sources)

        # 7. Metric Snapshots (KPI sparklines, 30-day revenue May 12 – Jun 10, 2024, Order Status counts)
        kpi_series = {
            "revenue": [94200, 98400, 102100, 107500, 111200, 116800, 121400, 124900, 126100, 128430.50],
            "orders": [1180, 1225, 1270, 1310, 1365, 1410, 1455, 1490, 1518, 1542],
            "users": [6920, 7140, 7350, 7580, 7790, 7950, 8110, 8240, 8360, 8458],
            "conversion_rate": [2.72, 2.79, 2.85, 2.91, 2.98, 3.04, 3.11, 3.18, 3.22, 3.27],
        }
        for name, values in kpi_series.items():
            for idx, val in enumerate(values):
                db.add(
                    MetricSnapshot(
                        metric_name=name,
                        value=float(val),
                        recorded_at=base_date - timedelta(days=len(values) - 1 - idx),
                    )
                )

        # 30-day revenue series (May 12 - Jun 10, 2024; May 27 = $24,560.00)
        start_may = datetime(2024, 5, 12, tzinfo=timezone.utc)
        daily_revs = [
            11400, 12850, 13200, 14900, 13800, 15600, 16900, 15400, 17800, 19200,
            18400, 20100, 21500, 20800, 22400, 24560, 21900, 23100, 22450, 23900,
            21200, 22800, 24100, 23400, 25200, 24800, 26100, 25400, 27200, 26850,
        ]
        for idx, val in enumerate(daily_revs):
            db.add(
                MetricSnapshot(
                    metric_name="daily_revenue",
                    value=float(val),
                    recorded_at=start_may + timedelta(days=idx),
                )
            )

        status_counts = {
            "status_Completed": 820,
            "status_Processing": 420,
            "status_Shipped": 180,
            "status_Cancelled": 90,
            "status_Refunded": 32,
        }
        for k, v in status_counts.items():
            db.add(MetricSnapshot(metric_name=k, value=float(v), recorded_at=base_date))

        # 8. Activity Feed
        activities = [
            ActivityLog(type="new_order", message="New order #ORD-7842 placed by Sophia Martinez ($1,249.00)", created_at=base_date - timedelta(minutes=12)),
            ActivityLog(type="new_account", message="New customer account registered: Lucas Silva", created_at=base_date - timedelta(minutes=38)),
            ActivityLog(type="order_shipped", message="Order #ORD-7840 shipped via Nexora Express", created_at=base_date - timedelta(hours=2)),
            ActivityLog(type="refund_issued", message="Refund issued for order #ORD-7834 ($299.00)", created_at=base_date - timedelta(hours=4)),
            ActivityLog(type="new_review", message="New 5-star review on Nexora Studio ANC Headphones", created_at=base_date - timedelta(hours=6)),
            ActivityLog(type="new_order", message="New order #ORD-7841 placed by Liam O'Connor ($420.00)", created_at=base_date - timedelta(hours=9)),
        ]
        db.add_all(activities)

        # 9. Tasks
        tasks = [
            Task(title="Update product listings", progress=75, status="In Progress"),
            Task(title="Review customer feedback", progress=60, status="In Progress"),
            Task(title="Prepare monthly report", progress=40, status="In Progress"),
            Task(title="Optimize website performance", progress=20, status="In Progress"),
        ]
        db.add_all(tasks)

        # 10. Schedule Events (June 2024)
        events = [
            ScheduleEvent(
                title="Team Stand-up",
                start_time=datetime(2024, 6, 10, 9, 30, tzinfo=timezone.utc),
                end_time=datetime(2024, 6, 10, 10, 0, tzinfo=timezone.utc),
                color="#3B82F6",
                category="Internal",
            ),
            ScheduleEvent(
                title="Marketing Review",
                start_time=datetime(2024, 6, 12, 13, 0, tzinfo=timezone.utc),
                end_time=datetime(2024, 6, 12, 14, 0, tzinfo=timezone.utc),
                color="#8B5CF6",
                category="Marketing",
            ),
            ScheduleEvent(
                title="Product Meeting",
                start_time=datetime(2024, 6, 15, 11, 0, tzinfo=timezone.utc),
                end_time=datetime(2024, 6, 15, 12, 30, tzinfo=timezone.utc),
                color="#10B981",
                category="Product",
            ),
            ScheduleEvent(
                title="Client Call",
                start_time=datetime(2024, 6, 20, 15, 30, tzinfo=timezone.utc),
                end_time=datetime(2024, 6, 20, 16, 15, tzinfo=timezone.utc),
                color="#EC4899",
                category="Client",
            ),
        ]
        db.add_all(events)

        # 11. Messages (8 unread)
        for i in range(1, 10):
            db.add(
                Message(
                    sender_name=customers[(i - 1) % len(customers)].name,
                    sender_email=customers[(i - 1) % len(customers)].email,
                    subject=f"Order inquiry #ORD-784{i % 5}",
                    body="Hi team, could you confirm the estimated delivery window for my recent order?",
                    is_read=(i == 9),
                    created_at=base_date - timedelta(hours=i * 2),
                )
            )

        # 12. Store Settings
        db.add(
            StoreSetting(
                store_name="Nexora Commerce",
                support_email="support@nexora.io",
                currency="USD",
                timezone="UTC",
                maintenance_mode=False,
                email_notifications=True,
            )
        )

        db.commit()
        print("Seed completed successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
