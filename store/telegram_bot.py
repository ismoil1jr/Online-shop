import requests
from django.conf import settings

def send_order_notification(order):
    """
    Send order details to Telegram admin group
    """
    print("Attempting to send Telegram notification for order #", order.id)
    
    # Check if Telegram settings are configured
    if not hasattr(settings, 'TELEGRAM_BOT_TOKEN') or not hasattr(settings, 'TELEGRAM_CHAT_ID'):
        print("Telegram settings not configured. Please add TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID to settings.py")
        return None
    shipping_cost = 0 if float(order.total_price) > 50 else 0.99
    shipping_text = "Free" if shipping_cost == 0 else f"${shipping_cost:.2f}"

    message = f"""
    ...
    💰 Subtotal: ${float(order.total_price) - shipping_cost:.2f}
    🚚 Shipping: {shipping_text}
    💵 Total: ${order.total_price:.2f}
    """
    # Rest of the function...
    
    bot_token = settings.TELEGRAM_BOT_TOKEN
    chat_id = settings.TELEGRAM_CHAT_ID
    
    # Format order items
    items_text = ""
    for item in order.items.all():
        items_text += f"• {item.quantity}x {item.product.name} - ${item.price * item.quantity:.2f}\n"
    
    # Format delivery date (2 days from order date)
    from datetime import timedelta
    delivery_date = order.created + timedelta(days=2)
    delivery_date_str = delivery_date.strftime("%B %d, %Y")
    
    # Create message with all order details
    message = f"""
🛒 *NEW ORDER #{order.id}*

*Customer Information:*
👤 Name: {order.full_name}
📧 Email: {order.email}
📱 Phone: {order.phone}

*Delivery Address:*
🏠 {order.address}
🏙️ {order.city}

*Order Details:*
📅 Order Date: {order.created.strftime("%B %d, %Y %H:%M")}
🚚 Expected Delivery: {delivery_date_str}
💰 Total Amount: ${order.total_price:.2f}

*Products Ordered:*
{items_text}

*Order Status:* {order.get_status_display()}
"""
    
    # Send message to Telegram
    api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    params = {
        'chat_id': chat_id,
        'text': message,
        'parse_mode': 'Markdown'
    }
    
    try:
        response = requests.post(api_url, params=params)
        return response.json()
    except Exception as e:
        print(f"Error sending Telegram notification: {e}")
        return None