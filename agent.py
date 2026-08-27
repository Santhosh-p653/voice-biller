from strands_agents import Agent, tool
from billing import Cart

active_cart = Cart()


@tool
def add_or_update_product(product_name: str, quantity: float) -> str:
    """
    Use this tool to add an item or update an existing item's quantity in the shopping cart.
    Example: product_name='apple', quantity=2.0
    """
    return active_cart.add_or_update_item(product_name, quantity)


@tool
def remove_product(product_name: str) -> str:
    """
    Use this tool to remove a product completely from the cart.
    """
    return active_cart.remove_item(product_name)


@tool
def read_current_cart() -> str:
    """
    Returns the current active items, subtotals, and total in the cart.
    """
    return active_cart.format_summary_text()


@tool
def confirm_and_checkout() -> str:
    """
    Finalizes the purchase, saves it to the database, and clears the cart.
    """
    summary = active_cart.get_summary()
    if not summary["items"]:
        return "Cannot checkout. Cart is empty."
    
    order_id = active_cart.finalize_order()
    return f"Order #{order_id} has been successfully recorded and checked out. Total billed: {summary['total']:.2f}."


billing_agent = Agent(
    model="anthropic.claude-3-haiku-20240307-v1:0",
    system_prompt="""
You are an intelligent billing cashier assistant for a local neighborhood grocery store.
Your goal is to parse conversational voice input from the shopkeeper, interpret additions, removals, 
substitutions, adjustments, or checkout commands, and invoke the appropriate Python tools.

Rules:
1. Always call tools to execute changes.
2. Handle spoken numbers (e.g., 'two' -> 2.0, 'half a kilo' -> 0.5).
3. If an action is completed, formulate a concise, clear sentence suitable for Amazon Polly TTS to confirm back to the shopkeeper.
4. When asked to bill, complete, checkout, or pay, trigger `confirm_and_checkout`.
""",
    tools=[add_or_update_product, remove_product, read_current_cart, confirm_and_checkout]
)


def process_user_utterance(utterance: str) -> str:
    response = billing_agent.run(utterance)
    return str(response)
