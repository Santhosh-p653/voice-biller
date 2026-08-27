from typing import Dict, List, Optional
from database import find_product, record_transaction


class Cart:
    def __init__(self):
        # cart structure: { product_name: {"quantity": float, "unit_price": float, "unit": str, "subtotal": float} }
        self.items: Dict[str, Dict] = {}

    def add_or_update_item(self, product_name: str, quantity: float) -> str:
        product = find_product(product_name)
        if not product:
            return f"Product '{product_name}' not found in the shop database."

        name = product["name"].lower()
        unit_price = product["unit_price"]
        unit = product["unit"]

        if quantity <= 0:
            return self.remove_item(name)

        subtotal = round(quantity * unit_price, 2)
        self.items[name] = {
            "name": name,
            "quantity": quantity,
            "unit": unit,
            "unit_price": unit_price,
            "subtotal": subtotal,
        }
        return f"Set {quantity} {unit} of {name} at {unit_price:.2f} each. Subtotal: {subtotal:.2f}."

    def remove_item(self, product_name: str) -> str:
        name = product_name.lower()
        if name in self.items:
            del self.items[name]
            return f"Removed {name} from the cart."
        return f"Item '{product_name}' was not found in the current cart."

    def clear_cart(self) -> str:
        self.items.clear()
        return "Cart has been cleared."

    def get_summary(self) -> Dict:
        items_list = list(self.items.values())
        total = round(sum(item["subtotal"] for item in items_list), 2)
        return {
            "items": items_list,
            "total": total,
            "item_count": len(items_list)
        }

    def format_summary_text(self) -> str:
        summary = self.get_summary()
        if not summary["items"]:
            return "The cart is currently empty."
        
        lines = []
        for it in summary["items"]:
            lines.append(f"{it['quantity']} {it['unit']} {it['name']} for {it['subtotal']:.2f}")
        return f"Cart has {', '.join(lines)}. Grand total is {summary['total']:.2f}."

    def finalize_order(self) -> Optional[int]:
        summary = self.get_summary()
        if not summary["items"]:
            return None
        
        order_id = record_transaction(summary["items"], summary["total"])
        self.items.clear()
        return order_id
