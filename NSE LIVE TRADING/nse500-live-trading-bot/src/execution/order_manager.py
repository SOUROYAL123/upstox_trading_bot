class OrderManager:
    def __init__(self, api_client):
        self.api_client = api_client
        self.open_orders = {}

    def place_order(self, signal):
        order_response = self.api_client.place_order(signal)
        if order_response['success']:
            self.open_orders[order_response['order_id']] = signal
            return order_response['order_id']
        else:
            raise Exception(f"Order placement failed: {order_response.get('error', 'Unknown error')}")

    def cancel_order(self, order_id):
        if order_id in self.open_orders:
            cancel_response = self.api_client.cancel_order(order_id)
            if cancel_response['success']:
                del self.open_orders[order_id]
                return True
            else:
                raise Exception(f"Order cancellation failed: {cancel_response.get('error', 'Unknown error')}")
        else:
            raise Exception("Order ID not found.")

    def get_open_orders(self):
        return self.open_orders

    def check_order_status(self, order_id):
        if order_id in self.open_orders:
            status_response = self.api_client.get_order_status(order_id)
            return status_response
        else:
            raise Exception("Order ID not found.")