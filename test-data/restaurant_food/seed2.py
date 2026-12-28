env = env(context=dict(env.context, tracking_disable=True, mail_notrack=True))
co = env.company
def one(model, dom, vals):
    r = env[model].search(dom, limit=1)
    return r or env[model].create(vals)
tax_s = env['account.tax'].search([('name','=','5% GST S')], limit=1)
tax_p = env['account.tax'].search([('name','=','5% GST P')], limit=1)
tax18 = env['account.tax'].search([('name','=','18% GST S')], limit=1)
print("TAXES", tax_s.name, tax_p.name, tax18.name)
# ---- POS categories
pc = {n: one('pos.category',[('name','=',n)],{'name':n}) for n in ['Starters','Mains','Biryani & Rice','Beverages','Desserts','Combos']}
# ---- product categories (FIFO, automated valuation)
pcat_f = {'property_cost_method':'fifo','property_valuation':'real_time'}
raw_cat = one('product.category',[('name','=','Raw Materials')],dict(name='Raw Materials', **pcat_f))
menu_cat = one('product.category',[('name','=','Menu Items')],dict(name='Menu Items', **pcat_f))
semi_cat = one('product.category',[('name','=','Semi-finished')],dict(name='Semi-finished', **pcat_f))
uom = lambda n: env['uom.uom'].search([('name','=',n)],limit=1)
kg, g, L, ml, unit = uom('kg'), uom('g'), uom('L'), uom('ml'), uom('Units')
def prod(name, price=0, cost=0, categ=None, uom_id=None, storable=False, pos=None, sale=True, purchase=False, taxes_s=None, taxes_p=None, tracking=False, expiry=False, ptype='consu', code=None):
    vals = dict(name=name, type=ptype, list_price=price, standard_price=cost, categ_id=(categ or menu_cat).id,
        uom_id=(uom_id or unit).id, sale_ok=sale, purchase_ok=purchase, available_in_pos=bool(pos),
        pos_categ_ids=[(6,0,[pc[pos].id])] if pos else False,
        taxes_id=[(6,0,(taxes_s or [] ).ids if taxes_s else [])], supplier_taxes_id=[(6,0,taxes_p.ids if taxes_p else [])],
        default_code=code)
    if ptype=='consu':
        vals.update(is_storable=storable, tracking=tracking, use_expiration_date=expiry)
    return one('product.template',[('name','=',name)], vals)
# ---- raw materials
R = {}
for n,u,c,t,exp in [('Paneer',kg,320,'lot',True),('Chicken',kg,210,'lot',True),('Milk',L,56,'lot',True),('Butter',kg,520,'lot',True),
                    ('Basmati Rice',kg,110,False,False),('Tomato',kg,40,False,False),('Tea Powder',kg,420,False,False),
                    ('Sugar',kg,45,False,False),('Mixed Vegetables',kg,60,False,False),('Cooking Oil',L,140,False,False),('Spice Mix',kg,600,False,False)]:
    R[n] = prod(n, 0, c, raw_cat, u, True, None, False, True, None, tax_p, t, exp)
print("RAW", list(R))
# ---- menu items
M = {}
for n,pr,cat in [('Paneer Tikka',280,'Starters'),('Chicken 65',300,'Starters'),('Butter Chicken',380,'Mains'),('Paneer Butter Masala',340,'Mains'),
                 ('Veg Biryani',260,'Biryani & Rice'),('Chicken Biryani',320,'Biryani & Rice'),('Masala Chai',60,'Beverages'),('Cold Coffee',120,'Beverages'),
                 ('Gulab Jamun',90,'Desserts')]:
    M[n] = prod(n, pr, 0, menu_cat, unit, True, cat, True, False, tax_s, None)
# service charges
pack = prod('Packing Charge', 20, 0, menu_cat, unit, False, None, True, False, tax18, None, ptype='service')
pack.write({'available_in_pos':True,'pos_categ_ids':[(6,0,[pc['Mains'].id])]})
deliv = prod('Delivery Charge', 40, 0, menu_cat, unit, False, None, True, False, tax18, None, ptype='service')
deliv.write({'available_in_pos':True,'pos_categ_ids':[(6,0,[pc['Mains'].id])]})
print("MENU", len(M))
# ---- partners
for n,sup,cus in [('Fresh Farms Dairy',1,0),('Metro Meats',1,0),('Agro Veg Traders',1,0),('Spice Wholesale Co',1,0),('Swiggy',0,1),('Zomato',0,1),('Corporate Client - TechPark',0,1)]:
    one('res.partner',[('name','=',n)],{'name':n,'is_company':True,'country_id':env.ref('base.in').id,'state_id':env.ref('base.state_in_ka').id,'l10n_in_gst_treatment':'regular','vat':False})
# ---- users
grp = lambda x: env.ref(x).id
for login,name,groups in [('waiter','Ravi Waiter',['point_of_sale.group_pos_user']),('cashier','Meena Cashier',['point_of_sale.group_pos_user']),('manager','Arjun Manager',['point_of_sale.group_pos_manager','stock.group_stock_manager','purchase.group_purchase_manager','mrp.group_mrp_manager','account.group_account_manager'])]:
    one('res.users',[('login','=',login)],{'login':login,'name':name,'password':'Test@1234','group_ids':[(4,grp(x)) for x in groups]})
print("USERS", env['res.users'].search([]).mapped('login'))
env.cr.commit()
