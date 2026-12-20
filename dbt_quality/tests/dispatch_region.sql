select order_id
from {{ ref('orders') }}
where state = 'dispatched'
  and (region is null or region not in ('NORTH', 'SOUTH'))
