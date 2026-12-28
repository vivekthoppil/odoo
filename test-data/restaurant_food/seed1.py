import logging
env = env(context=dict(env.context, tracking_disable=True, mail_notrack=True))
co = env.company
# ---- settings
cs = env['res.config.settings'].create({
 'group_stock_multi_locations': True, 'group_stock_production_lot': True,
 'group_lot_on_delivery_slip': True, 'group_uom': True,
 'module_product_expiry': True, 'group_stock_landed_costs' if 'group_stock_landed_costs' in env['res.config.settings']._fields else 'module_stock_landed_costs': True,
 'group_mrp_routings': True, 'group_mrp_byproducts': True,
 'group_multi_currency': False,
})
cs.execute()
print("SETTINGS OK")
# ---- locations
WH = env['stock.warehouse'].search([], limit=1)
WH.write({'name':'Central Kitchen','code':'CK'})
stock = WH.lot_stock_id
Loc = env['stock.location']
def loc(name, parent):
    return Loc.search([('name','=',name),('location_id','=',parent.id)]) or Loc.create({'name':name,'location_id':parent.id,'usage':'internal'})
dry = loc('Dry Store', stock); cold = loc('Cold Room', stock); kit = loc('Kitchen', stock)
# branch warehouse
BR = env['stock.warehouse'].search([('code','=','IND')]) or env['stock.warehouse'].create({'name':'Indiranagar Branch','code':'IND'})
print("LOCS", dry.complete_name, cold.complete_name, kit.complete_name, BR.lot_stock_id.complete_name)
# ---- payment methods
PM = env['pos.payment.method']
cash_j = env['account.journal'].search([('type','=','cash')], limit=1) or env['account.journal'].create({'name':'Cash','type':'cash','code':'CSH1'})
bank_j = env['account.journal'].search([('type','=','bank')], limit=1)
def pm(name, **kw):
    return PM.search([('name','=',name)], limit=1) or PM.create(dict(name=name, **kw))
pm_cash = pm('Cash', journal_id=cash_j.id, type='cash')
pm_upi  = pm('UPI', journal_id=bank_j.id, type='bank')
pm_card = pm('Card', journal_id=bank_j.id, type='bank')
pm_aggr = pm('Aggregator Receivable', type='pay_later')
print("PM", PM.search([]).mapped('name'))
env.cr.commit()
