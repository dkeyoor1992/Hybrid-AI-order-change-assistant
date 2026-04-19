import re
from order_tools import OrderTools
from rag_pipeline import RAGPipeline


class AgentFlow:
    def __init__(self):
        self.order_tools = OrderTools()
        self.rag_pipeline = RAGPipeline()
        self.rag_pipeline.load_vectorstore()

    def extract_order_id(self, user_query):
        match = re.search(r"\b\d{4,}\b", user_query)
        if match:
            return int(match.group())
        return None

    def extract_requested_date(self, user_query):
        match = re.search(r"\b\d{4}-\d{2}-\d{2}\b", user_query)
        if match:
            return match.group()
        return None

    def is_delivery_change_request(self, user_query):
        query_lower = user_query.lower()

        delivery_keywords = [
            "move order",
            "change delivery",
            "reschedule delivery",
            "update delivery date",
            "move delivery",
            "change order date",
            "delivery date"
        ]

        return any(keyword in query_lower for keyword in delivery_keywords)

    def is_policy_question(self, user_query):
        query_lower = user_query.lower()

        policy_keywords = [
            "policy",
            "rule",
            "locked order",
            "editable",
            "delivered order",
            "cancelled order",
            "audit log",
            "confirmation",
            "eligibility"
        ]

        return any(keyword in query_lower for keyword in policy_keywords)

    def is_confirmation(self, user_query):
        query_lower = user_query.lower().strip()
        return query_lower in ["yes", "yes confirm", "confirm", "proceed", "okay", "ok"]

    def is_cancellation(self, user_query):
        query_lower = user_query.lower().strip()
        return query_lower in ["no", "cancel", "do not proceed", "don't proceed", "stop"]

    def handle_delivery_change_request(self, user_query):
        order_id = self.extract_order_id(user_query)
        requested_date = self.extract_requested_date(user_query)

        if order_id is None:
            return {
                "message": "I could not identify the order ID in your request.",
                "pending_action": None
            }

        if requested_date is None:
            return {
                "message": "I could not identify the requested delivery date. Please use YYYY-MM-DD format.",
                "pending_action": None
            }

        result = self.order_tools.validate_delivery_change_request(
            order_id=order_id,
            requested_date_str=requested_date
        )

        if result["allowed"]:
            order = result["order"]
            return {
                "message": (
                    f"Order {order['order_id']} for {order['distributor_name']} can be moved to {requested_date}. "
                    f"Please confirm if you want me to record this change."
                ),
                "pending_action": {
                    "action_type": "delivery_change",
                    "order_id": order_id,
                    "requested_date": requested_date
                }
            }

        return {
            "message": f"Order {order_id} cannot be changed. Reason: {result['reason']}.",
            "pending_action": None
        }

    def handle_confirmation(self, pending_action):
        if pending_action is None:
            return {
                "message": "There is no pending action to confirm.",
                "pending_action": None
            }

        if pending_action["action_type"] == "delivery_change":
            result = self.order_tools.confirm_delivery_change_request(
                order_id=pending_action["order_id"],
                requested_date_str=pending_action["requested_date"]
            )

            if result["allowed"]:
                order = result["order"]
                return {
                    "message": (
                        f"Confirmed. Order {order['order_id']} for {order['distributor_name']} "
                        f"has been updated with requested delivery date {pending_action['requested_date']}."
                    ),
                    "pending_action": None
                }

            return {
                "message": f"Request could not be completed. Reason: {result['reason']}.",
                "pending_action": None
            }

        return {
            "message": "Unsupported pending action.",
            "pending_action": None
        }

    def handle_policy_question(self, user_query):
        answer, _ = self.rag_pipeline.ask(user_query)
        return {
            "message": answer,
            "pending_action": None
        }

    def route(self, user_query, pending_action=None):
        if self.is_confirmation(user_query):
            return self.handle_confirmation(pending_action)

        if self.is_cancellation(user_query):
            return {
                "message": "Okay. I did not make any changes.",
                "pending_action": None
            }

        if self.is_delivery_change_request(user_query):
            return self.handle_delivery_change_request(user_query)

        if self.is_policy_question(user_query):
            return self.handle_policy_question(user_query)

        return {
            "message": (
                "I can help with delivery change requests and policy-related questions. "
                "Please ask about an order change or a policy rule."
            ),
            "pending_action": None
        }