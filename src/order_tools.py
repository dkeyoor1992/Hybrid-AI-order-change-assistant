from datetime import date, datetime
from db_client import DBClient


class OrderTools:
    def __init__(self):
        self.db_client = DBClient()

    def get_order_by_id(self, order_id):
        query = """
            SELECT
                order_id,
                distributor_name,
                current_delivery_date,
                requested_delivery_date,
                order_status,
                is_locked
            FROM orders
            WHERE order_id = ?
        """
        rows = self.db_client.fetch_all(query, (order_id,))
        return rows[0] if rows else None

    def insert_audit_log(self, order_id, action_taken, action_status, reason):
        query = """
            INSERT INTO audit_log (
                order_id,
                action_taken,
                action_status,
                reason
            )
            VALUES (?, ?, ?, ?)
        """
        self.db_client.execute(query, (order_id, action_taken, action_status, reason))

    def update_requested_delivery_date(self, order_id, requested_date):
        query = """
            UPDATE orders
            SET requested_delivery_date = ?
            WHERE order_id = ?
        """
        self.db_client.execute(query, (requested_date, order_id))

    def is_order_editable(self, order):
        if order is None:
            return False, "Order not found"

        status = str(order["order_status"]).strip()
        is_locked = bool(order["is_locked"])

        if status in ["In Transit", "Delivered", "Cancelled"]:
            return False, "Order is not editable"

        if status != "Scheduled":
            return False, "Order is not editable"

        if is_locked:
            return False, "Order is locked"

        return True, "Order is editable"

    def validate_requested_date(self, order, requested_date_str):
        if order is None:
            return False, "Order not found", None

        if requested_date_str is None or str(requested_date_str).strip() == "":
            return False, "Requested date is invalid", None

        try:
            requested_date = datetime.strptime(requested_date_str, "%Y-%m-%d").date()
        except ValueError:
            return False, "Requested date is invalid", None

        current_delivery_date = order["current_delivery_date"]

        if isinstance(current_delivery_date, datetime):
            current_delivery_date = current_delivery_date.date()

        if requested_date == current_delivery_date:
            return False, "Requested date cannot be same as current delivery date", None

        if requested_date < date.today():
            return False, "Requested date cannot be in the past", None

        return True, "Requested date is valid", requested_date

    def validate_delivery_change_request(self, order_id, requested_date_str):
        order = self.get_order_by_id(order_id)

        if order is None:
            return {
                "allowed": False,
                "reason": "Order not found",
                "order": None,
                "requested_date": None
            }

        editable, editable_reason = self.is_order_editable(order)
        if not editable:
            return {
                "allowed": False,
                "reason": editable_reason,
                "order": order,
                "requested_date": None
            }

        valid_date, date_reason, requested_date = self.validate_requested_date(
            order,
            requested_date_str
        )

        if not valid_date:
            return {
                "allowed": False,
                "reason": date_reason,
                "order": order,
                "requested_date": None
            }

        return {
            "allowed": True,
            "reason": "Ready for confirmation",
            "order": order,
            "requested_date": requested_date
        }

    def confirm_delivery_change_request(self, order_id, requested_date_str):
        validation_result = self.validate_delivery_change_request(order_id, requested_date_str)

        if not validation_result["allowed"]:
            self.insert_audit_log(
                order_id,
                "Delivery Change Request",
                "Rejected",
                validation_result["reason"]
            )
            return validation_result

        requested_date = validation_result["requested_date"]

        self.update_requested_delivery_date(order_id, requested_date)
        self.insert_audit_log(
            order_id,
            "Delivery Change Request",
            "Accepted",
            f"Requested delivery date updated to {requested_date}"
        )

        updated_order = self.get_order_by_id(order_id)

        return {
            "allowed": True,
            "reason": "Requested delivery date recorded successfully",
            "order": updated_order,
            "requested_date": requested_date
        }