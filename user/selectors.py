from django.db.models import Sum, F, ExpressionWrapper, DecimalField
from order.models import Order

def get_user_orders(*, user):
    orders = Order.objects.filter(user=user).annotate(
        total_quantity=Sum('orderitem__quantity'),
        total_price=Sum(
            ExpressionWrapper(
                F('orderitem__price') * F('orderitem__quantity'), 
                output_field=DecimalField()
            )
        )
    ).order_by('-created_timestamp').values(
        'id', 'created_timestamp', 'total_quantity', 'total_price', 'status'
    )
    
    return [
        {
            'id': order['id'],
            'created_timestamp': order['created_timestamp'],
            'total_quantity': order['total_quantity'] or 0,
            'total_price': order['total_price'] or 0,
            'status': order['status'],
        }
        for order in orders
    ]
