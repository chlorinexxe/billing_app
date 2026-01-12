def calculate_subtotal(price, quantity):
    return price * quantity


def calculate_gst_amount(subtotal, gst_percent):
    return subtotal * (gst_percent / 100)


def calculate_total(subtotal, gst_amount):
    return subtotal + gst_amount
