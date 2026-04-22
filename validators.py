class ValidationError(Exception):
    """Custom exception raised for invalid inputs before network execution."""
    pass

def validate_order_inputs(symbol: str, side: str, order_type: str, quantity: float, price: float = None, stop_price: float = None):
    """
    Validates structural integrity of user parameters before they hit building logic.
    """
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("Invalid symbol format: Must be a non-empty string (e.g., BTCUSDT).")
    
    side = side.upper()
    if side not in ["BUY", "SELL"]:
        raise ValidationError(f"Invalid side '{side}': Must be strongly typed as BUY or SELL.")
        
    order_type = order_type.upper()
    valid_types = ["MARKET", "LIMIT", "STOP", "STOP_MARKET"]
    if order_type not in valid_types:
        raise ValidationError(f"Invalid order type '{order_type}': Supported operations are MARKET, LIMIT, STOP.")
        
    if quantity is None or quantity <= 0:
        raise ValidationError(f"Invalid execution quantity '{quantity}': Must be greater than 0.")
        
    if order_type == "LIMIT":
        if price is None or price <= 0:
            raise ValidationError("A Limit Price is strictly mandatory and must be > 0 for LIMIT orders.")
            
    # As per Option A (Recommended Bonus), STOP orders strictly expect both limit trigger constraints
    if order_type in ["STOP", "STOP_MARKET"]:
        if stop_price is None or stop_price <= 0:
            raise ValidationError("Stop trigger price (--stop-price) is strictly required for STOP bounds.")
        if order_type == "STOP" and (price is None or price <= 0):
            raise ValidationError("Execution limit price (--price) is required to constrain STOP-LIMIT bounds.")
