env = env(context=dict(env.context, tracking_disable=True, mail_notrack=True))
PC = env['pos.config']
pm = {p.name:p for p in env['pos.payment.method'].search([])}
cfg = PC.search([('name','=','Restaurant')], limit=1)
if not cfg:
    cfg = PC.create({'name':'Restaurant','module_pos_restaurant':True,
      'payment_method_ids':[(6,0,[pm['Cash'].id,pm['UPI'].id,pm['Card'].id,pm['Aggregator Receivable'].id])],
      'iface_tipproduct':True,'iface_printbill':True,'module_pos_discount':True})
cfg.write({'iface_tipproduct':True,'iface_printbill':True,'set_tip_after_payment':False})
print("CFG", cfg.name, cfg.module_pos_restaurant, cfg.floor_ids.mapped('name'))
# floors & tables
Floor, Table = env['restaurant.floor'], env['restaurant.table']
def floor(name, n, start_left=60):
    f = Floor.search([('name','=',name)], limit=1) or Floor.create({'name':name,'pos_config_ids':[(4,cfg.id)]})
    if not f.table_ids:
        for i in range(n):
            Table.create({'table_number':(len(cfg.floor_ids.table_ids)+1) if False else i+1+(0 if name=='Ground Floor' else 20),'floor_id':f.id,'seats':4,
                'floor_plan_layout':{'top':80+(i//4)*170,'left':start_left+(i%4)*170,'width':130,'height':130,'color':'green','shape':'square'}})
    return f
gf = floor('Ground Floor', 8); ter = floor('Terrace', 4)
# remove the auto-created default floor if empty duplicate
for f in cfg.floor_ids:
    if f not in (gf, ter): f.pos_config_ids=[(3,cfg.id)]
cfg.floor_ids = [(6,0,[gf.id, ter.id])]
print("FLOORS", [(f.name, len(f.table_ids)) for f in cfg.floor_ids])
# kitchen / bar printers
pcat = {c.name:c for c in env['pos.category'].search([])}
Pr = env['pos.printer']
def printer(name, ip, cats):
    p = Pr.search([('name','=',name)], limit=1) or Pr.create({'name':name,'printer_type':'epson_epos','use_type':'preparation','printer_ip':ip,
        'product_categories_ids':[(6,0,[pcat[c].id for c in cats])]})
    p.pos_config_ids = [(4,cfg.id)]
    return p
k = printer('Kitchen','192.168.1.50',['Starters','Mains','Biryani & Rice','Desserts'])
b = printer('Bar','192.168.1.51',['Beverages'])
print("PRINTERS", cfg.preparation_printer_ids.mapped('name') if 'preparation_printer_ids' in PC._fields else Pr.search([]).mapped('name'))
# notes
for n in ['No onion','Extra spicy','Less oil','Jain (no root veg)','Pack separately']:
    env['pos.note'].search([('name','=',n)]) or env['pos.note'].create({'name':n})
env.cr.commit()
print("POS_DONE")
