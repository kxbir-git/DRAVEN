export type UserRole = "Admin" | "Manager" | "Support";

export interface User {
  id: number;
  name: string;
  email: string;
  role: UserRole;
  avatar?: string | null;
  is_active: boolean;
  totp_enabled: boolean;
  created_at: string;
}

export interface KpiCardData {
  key: string;
  label: string;
  value: number;
  formatted_value: string;
  change_percent: number;
  sparkline: number[];
}

export interface DashboardSummary {
  kpis: KpiCardData[];
  unread_messages: number;
  notifications_count: number;
}

export interface RevenuePoint {
  date: string;
  label: string;
  revenue: number;
}

export interface RevenueSeries {
  range: string;
  total: number;
  points: RevenuePoint[];
}

export interface OrderStatusCount {
  status: string;
  count: number;
  color: string;
}

export interface TrafficSource {
  id: number;
  source: string;
  percentage: number;
  visits: number;
  color: string;
}

export interface TrafficResponse {
  total_visits: number;
  sources: TrafficSource[];
}

export interface Order {
  id: number;
  order_number: string;
  customer_id: number;
  customer_name: string;
  customer_email: string;
  customer_avatar?: string | null;
  amount: number;
  status: "Completed" | "Processing" | "Shipped" | "Cancelled" | "Refunded";
  created_at: string;
}

export interface OrderItem {
  id: number;
  product_id?: number | null;
  product_name: string;
  quantity: number;
  price: number;
}

export interface OrderDetail extends Order {
  items: OrderItem[];
}

export interface PaginatedOrders {
  items: Order[];
  total: number;
  page: number;
  page_size: number;
}

export interface Customer {
  id: number;
  name: string;
  email: string;
  avatar?: string | null;
  created_at: string;
  orders_count: number;
  total_spent: number;
}

export interface CustomerDetail extends Customer {
  orders: Order[];
}

export interface Category {
  id: number;
  name: string;
  revenue: number;
  percentage: number;
  color: string;
}

export interface Product {
  id: number;
  name: string;
  category_id?: number | null;
  category_name?: string | null;
  price: number;
  stock: number;
  status: string;
  image_url?: string | null;
}

export interface ActivityItem {
  id: number;
  type: string;
  message: string;
  created_at: string;
}

export interface TaskItem {
  id: number;
  title: string;
  progress: number;
  status: string;
}

export interface ScheduleEvent {
  id: number;
  title: string;
  start_time: string;
  end_time: string;
  color: string;
  category: string;
}

export interface MessageItem {
  id: number;
  sender_name: string;
  sender_email: string;
  subject: string;
  body: string;
  is_read: boolean;
  created_at: string;
}

export interface StoreSetting {
  id: number;
  store_name: string;
  support_email: string;
  currency: string;
  timezone: string;
  maintenance_mode: boolean;
  email_notifications: boolean;
}

export interface AuditLogItem {
  id: number;
  actor_email: string;
  action: string;
  target: string;
  details?: string | null;
  created_at: string;
}
