from datetime import datetime

import narwhals as nw
from narwhals.typing import FrameT


@nw.narwhalify
def query(customer_ds: FrameT, nation_ds: FrameT, lineitem_ds: FrameT,
    orders_ds: FrameT) ->FrameT:
    """TODO: Implement this function"""
    # Join customer with nation
    cust_nation = customer_ds.join(nation_ds, left_on='c_nationkey', right_on='n_nationkey')
    
    # Join orders with lineitems
    orders_lineitems = orders_ds.join(lineitem_ds, left_on='o_orderkey', right_on='l_orderkey')
    
    # Join the results to get final output
    result = cust_nation.join(
        orders_lineitems,
        left_on='c_custkey',
        right_on='o_custkey'
    )
    
    return result
