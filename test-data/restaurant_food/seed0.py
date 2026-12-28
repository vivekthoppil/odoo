# Company, currency and Indian chart of accounts. Run first, on a database where the
# modules listed in README.md are already installed.
env = env(context=dict(env.context, tracking_disable=True, mail_notrack=True))
inr = env.ref('base.INR')
inr.active = True
company = env.company
company.write({
    'name': 'Spice Route Foods Pvt Ltd',
    'country_id': env.ref('base.in').id,
    'state_id': env.ref('base.state_in_ka').id,
    'currency_id': inr.id,
    'city': 'Bengaluru', 'zip': '560001', 'street': '12 MG Road',
    'vat': '29ABCDE1234F1Z5',
})
# A fresh database loads the generic chart at install. Replace it with the Indian one.
if company.chart_template != 'in':
    env['account.chart.template'].try_loading('in', company, install_demo=False)
# The Indian chart ships its taxes switched off. Switch on everything except TDS and TCS.
taxes = env['account.tax'].with_context(active_test=False).search([
    ('company_id', '=', company.id), ('active', '=', False),
    ('tax_group_id.name', 'not in', ['TDS', 'TCS']),
])
taxes.active = True
env.cr.commit()
print("SEED0 done", company.name, company.currency_id.name, company.chart_template)
