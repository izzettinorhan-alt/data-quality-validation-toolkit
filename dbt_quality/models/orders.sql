select order_id, state, region, loaded_at
from {{ source('intake', 'raw_orders') }}
