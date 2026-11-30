"""Generate a deterministic data-heavy fixture: 500-row orders table + order detail pages."""
import random, html, os, sys, json
out = sys.argv[1]; random.seed(20261129)
first = ["Ava","Ben","Chloe","Dan","Ema","Finn","Gia","Hugo","Iris","Jon","Kai","Lena","Milo","Nora","Omar","Pia","Quinn","Rosa","Sami","Tara"]
last = ["Adams","Brooks","Chen","Diaz","Evans","Fischer","Garcia","Hughes","Ito","Jensen","Kowalski","Lopez","Moreau","Novak","Okafor","Patel","Rossi","Silva","Tanaka","Weber"]
cities = ["Lisbon","Austin","Osaka","Leeds","Lyon","Turin","Gdansk","Porto","Denver","Malmo"]
statuses = ["Paid","Shipped","Delivered","Refunded","Pending"]
rows = []
for i in range(1, 501):
    rows.append(dict(id=f"ORD-{i:04d}", customer=f"{random.choice(first)} {random.choice(last)}",
        date=f"2026-{random.randint(1,11):02d}-{random.randint(1,28):02d}", status=random.choices(statuses,[30,25,30,6,9])[0],
        items=random.randint(1,9), amount=f"{random.randint(500,99999)/100:.2f}", city=random.choice(cities)))
os.makedirs(os.path.join(out,"orders"), exist_ok=True)
trs = "\n".join(f'<tr data-status="{r["status"]}"><td><a href="orders/{r["id"]}.html">{r["id"]}</a></td><td>{r["customer"]}</td><td>{r["date"]}</td><td>{r["status"]}</td><td>{r["items"]}</td><td>€{r["amount"]}</td></tr>' for r in rows)
opts = "".join(f"<option>{s}</option>" for s in statuses)
open(os.path.join(out,"orders.html"),"w").write(f"""<!doctype html><html><head><meta charset="utf-8"><title>Orders</title></head><body>
<nav><a href="orders.html">Orders</a></nav><h1>Orders</h1>
<label for="status">Status filter</label> <select id="status"><option value="">All</option>{opts}</select>
<p id="count" role="status">Showing {len(rows)} orders</p>
<table><thead><tr><th>Order</th><th>Customer</th><th>Date</th><th>Status</th><th>Items</th><th>Amount</th></tr></thead><tbody>
{trs}
</tbody></table>
<script>
document.getElementById('status').addEventListener('change', e => {{
  const v = e.target.value; let n = 0;
  document.querySelectorAll('tbody tr').forEach(tr => {{ const show = !v || tr.dataset.status === v; tr.hidden = !show; if (show) n++; }});
  document.getElementById('count').textContent = 'Showing ' + n + ' orders';
}});
</script></body></html>""")
for r in rows:
    open(os.path.join(out,"orders",r["id"]+".html"),"w").write(f"""<!doctype html><html><head><meta charset="utf-8"><title>{r["id"]}</title></head><body>
<nav><a href="../orders.html">Orders</a></nav><h1>Order {r["id"]}</h1>
<dl><dt>Customer</dt><dd>{r["customer"]}</dd><dt>Status</dt><dd>{r["status"]}</dd><dt>Amount</dt><dd>€{r["amount"]}</dd><dt>Shipping city</dt><dd>{r["city"]}</dd></dl></body></html>""")
by = {r["id"]: r for r in rows}
json.dump({"ORD-0457": by["ORD-0457"], "refunded_count": sum(r["status"]=="Refunded" for r in rows), "ORD-0321_city": by["ORD-0321"]["city"]},
          open(os.path.join(os.path.dirname(out.rstrip('/')),"expected.json"),"w"), indent=1)
