# Restaurant & food test data (Odoo 20 Community)

Scripts that build a test database for the restaurant and food scenarios in the
verification report (POS 1 to POS 13). They are not an addon. Nothing here is
loaded by Odoo.

The company is a made-up Indian restaurant group, "Spice Route Foods Pvt Ltd",
with Indian GST taxes. Everything is test data. The GSTINs are made up and the
passwords are test passwords.

## Files

| File | What it does |
| --- | --- |
| `seed0.py` | Company, INR currency, Indian chart of accounts |
| `seed1.py` | Inventory settings, locations, branch warehouse, journals, payment methods |
| `seed2.py` | Product categories, raw materials, menu items, partners, users |
| `seed3.py` | Restaurant register, floors and tables, kitchen and bar printers, order notes |
| `seed4.py` | Settings added while testing: HSN codes, stock accounts, aggregator partners, cash difference limit, order types with fees, staff roles and PINs |
| `fake_epos.py` | Fake Epson network printer for the kitchen (port 9100) and the bar (port 9101). Saves each ticket as a picture |
| `test.conf.example` | Template for a private Odoo configuration file |

## Build a database from scratch

Run from the repository root. Use your own configuration file based on
`test.conf.example`, with `db_name` set to a new database name.

1. Create the database and install the modules:

   ```
   python odoo-bin -c <your.conf> -d odoo20_food_test --without-demo=all --stop-after-init -i point_of_sale,pos_restaurant,pos_hr,pos_discount,pos_loyalty,stock_landed_costs,product_expiry,purchase,sale_management,mrp,mrp_account,pos_mrp,pos_stock,l10n_in,l10n_in_pos
   ```

2. Run each seed script in this order, with the Odoo shell:

   ```
   python odoo-bin shell -c <your.conf> -d odoo20_food_test --no-http < test-data/restaurant_food/seed0.py
   ```

   Then `seed1.py`, `seed2.py`, `seed3.py` and `seed4.py`.

3. Start the fake printers and keep them running while you test:

   ```
   python test-data/restaurant_food/fake_epos.py <folder for ticket pictures>
   ```

   Requires the Pillow package. Open the register through `http://127.0.0.1:<port>`
   rather than `localhost`, so browser cookies of other local Odoo servers do not clash.
   The browser asks once to allow local network access for the printers.

## Logins (password `Test@1234`)

| Login | Rights |
| --- | --- |
| `admin` | Full administrator. Needed for Point of Sale > Configuration > Settings |
| `manager` | Point of Sale administrator, plus stock, purchase, manufacturing, accounting |
| `cashier` | Point of Sale user |
| `waiter` | Point of Sale user |

Register employees (PIN login): Waiter Ravi `1111` (Restrictive), Cashier Anita `2222`
(Cashier), Trainee Kiran `3333` (Supervised), Manager Suresh `4444` (Manager).

## Notes

- Menu items are storable products, so a sale lowers the stock of the dish, not of its
  ingredients. The recipe scenarios need bills of materials of type Kit, which are not
  in these scripts yet.
- The scripts search by name before they create, so running one twice does not make
  duplicates. Seed4 was run twice on a fresh database and made no duplicates. The other scripts were run once.
- Do not commit your own configuration file, the `.bat` helpers, or
  `odoo.local.conf`.

A fresh build from these scripts was checked: Indian chart with GST taxes active, 9 menu items with 5% GST, HSN codes, both printers on the register, order type fees, and the four employees.
