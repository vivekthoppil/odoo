# Settings added while testing the scenarios. Safe to run more than once.
# Run after seed1, seed2 and seed3.
env = env(context=dict(env.context, tracking_disable=True, mail_notrack=True))
P = env['product.product']
company = env.company

# --- HSN / SAC codes: a session cannot be closed without them on every sold product
HSN = {
    'Discount': '9963', 'Tips': '9963', 'Basmati Rice': '1006', 'Butter': '0405',
    'Butter Chicken': '9963', 'Chicken': '0207', 'Chicken 65': '9963',
    'Chicken Biryani': '9963', 'Cold Coffee': '9963', 'Cooking Oil': '1511',
    'Delivery Charge': '9968', 'Gulab Jamun': '9963', 'Masala Chai': '9963',
    'Milk': '0401', 'Mixed Vegetables': '0709', 'Packing Charge': '9985',
    'Paneer': '0406', 'Paneer Butter Masala': '9963', 'Paneer Tikka': '9963',
    'Platform Charge (No GST)': '9968', 'Spice Mix': '0910', 'Sugar': '1701',
    'Tea Powder': '0902', 'Tomato': '0702', 'Veg Biryani': '9963',
}

# --- No-GST platform charge and the discount product
services = env['product.category'].search([('name', '=', 'Services')], limit=1)
if not P.search([('name', '=', 'Platform Charge (No GST)')]):
    P.create({'name': 'Platform Charge (No GST)', 'type': 'service', 'list_price': 30.0,
              'taxes_id': [(5, 0, 0)], 'available_in_pos': True, 'categ_id': services.id})
discount = P.search([('name', '=', 'Discount')], limit=1) or P.create({
    'name': 'Discount', 'type': 'consu', 'list_price': 0.0, 'taxes_id': [(5, 0, 0)],
    'categ_id': services.id})
for name, code in HSN.items():
    P.search([('name', '=', name)]).write({'l10n_in_hsn_code': code})

# --- Stock valuation: every automatic category needs a Stock Account
inventories = env['account.account'].search([('name', '=', 'Inventories')], limit=1)
for categ in env['product.category'].search([]):
    if not categ.property_stock_valuation_account_id:
        categ.property_stock_valuation_account_id = inventories

# --- Expense account for the commission an aggregator deducts from its payment
if not env['account.account'].search([('name', '=', 'Aggregator Commission')]):
    env['account.account'].create({'name': 'Aggregator Commission', 'code': '6100',
                                   'account_type': 'expense'})

# --- Aggregators as customers: GSTIN is required, Delivery needs a street address
partners = {
    'Swiggy': {'vat': '29PQRST5678L1Z2', 'street': 'Bundl Technologies, Koramangala',
               'city': 'Bengaluru', 'zip': '560095'},
    'Zomato': {'vat': '29UVWXY9012M1Z9', 'street': 'Zomato Office, Gurugram',
               'city': 'Gurugram', 'zip': '122002'},
}
for name, vals in partners.items():
    p = env['res.partner'].search([('name', '=', name)], limit=1)
    if p:
        p.write(dict(vals, l10n_in_gst_treatment='regular'))

# --- POS: discounts and cash difference limit
cfg = env['pos.config'].search([('name', '=', 'Restaurant')], limit=1)
cfg.write({
    'discount_product_id': discount.id, 'discount_pc': 10.0, 'manual_discount': True,
    'set_maximum_difference': True, 'amount_authorized_diff': 20.0,
})

# --- Kitchen and bar printers: point them at the fake printer server (fake_epos.py)
for name, ip in (('Kitchen', '127.0.0.1:9100'), ('Bar', '127.0.0.1:9101')):
    printer = env['pos.printer'].search([('name', '=', name)], limit=1)
    printer.write({'printer_ip': ip, 'use_lna': True})
cfg.write({'use_order_printer': True,
           'preparation_printer_ids': [(6, 0, env['pos.printer'].search([('name', 'in', ['Kitchen', 'Bar'])]).ids)]})

# --- Order types with packing and delivery fees (POS 13)
Preset = env['pos.preset']
Takeout = Preset.search([('name', '=', 'Takeout')], limit=1)
Delivery = Preset.search([('name', '=', 'Delivery')], limit=1)
DineIn = Preset.search([('name', '=', 'Dine In')], limit=1)
Takeout.write({'service_fee': True, 'service_fee_type': 'fixed', 'service_fee_amount': 20.0,
               'service_fee_product_id': P.search([('name', '=', 'Packing Charge')], limit=1).id})
Delivery.write({'service_fee': True, 'service_fee_type': 'fixed', 'service_fee_amount': 40.0,
                'service_fee_product_id': P.search([('name', '=', 'Delivery Charge')], limit=1).id})
cfg.write({'use_presets': True, 'default_preset_id': DineIn.id,
           'available_preset_ids': [(6, 0, (DineIn | Takeout | Delivery).ids)]})

# --- Staff access levels (POS 11): employee login with PINs
Emp = env['hr.employee']
def employee(name, login, pin):
    user = env['res.users'].search([('login', '=', login)], limit=1) if login else env['res.users']
    emp = Emp.search([('name', '=', name)], limit=1) or Emp.create({'name': name})
    emp.write({'pin': pin, 'user_id': user.id})
    return emp
waiter = employee('Waiter Ravi', 'waiter', '1111')
cashier = employee('Cashier Anita', 'cashier', '2222')
trainee = employee('Trainee Kiran', None, '3333')
manager = employee('Manager Suresh', 'manager', '4444')
cfg.write({
    'module_pos_hr': True,
    'restrictive_employee_ids': [(6, 0, waiter.ids)],
    'cashier_employee_ids': [(6, 0, cashier.ids)],
    'supervised_employee_ids': [(6, 0, trainee.ids)],
    'manager_employee_ids': [(6, 0, manager.ids)],
})

# The Settings menu needs full Administrator rights
env['res.users'].search([('login', '=', 'admin')]).password = 'Test@1234'
env.cr.commit()
print("SEED4 done")
