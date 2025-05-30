from django.core.management.base import BaseCommand
from store.telegram_bot import send_order_notification
from store.models import Order

class Command(BaseCommand):
    help = 'Test Telegram bot integration by sending a test message'

    def add_arguments(self, parser):
        parser.add_argument('order_id', type=int, help='ID of the order to send as a test')

    def handle(self, *args, **options):
        try:
            order_id = options['order_id']
            order = Order.objects.get(id=order_id)
            
            self.stdout.write(self.style.SUCCESS(f'Sending test notification for order #{order_id}'))
            
            result = send_order_notification(order)
            
            if result and result.get('ok'):
                self.stdout.write(self.style.SUCCESS('Telegram notification sent successfully!'))
            else:
                self.stdout.write(self.style.ERROR(f'Failed to send Telegram notification: {result}'))
                
        except Order.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'Order with ID {order_id} does not exist'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {e}'))