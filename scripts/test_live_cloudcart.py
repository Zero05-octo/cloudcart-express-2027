import sys, json, urllib.request
if len(sys.argv) < 2:
    print("Usage: python test_live_cloudcart.py <ALB_DNS_OR_URL>")
    sys.exit(1)
url = sys.argv[1] if sys.argv[1].startswith("http") else f"http://{sys.argv[1]}"
with urllib.request.urlopen(f"{url}/health", timeout=5) as r:
    print("Health:", json.loads(r.read().decode()))
req = urllib.request.Request(f"{url}/api/shipments", data=json.dumps({"sender_name":"LKS Bot","destination":"Surabaya, ID","weight_kg":2.0,"shipping_tier":"EXPRESS_AIR"}).encode(), headers={"Content-Type":"application/json"}, method="POST")
with urllib.request.urlopen(req, timeout=5) as r:
    print("Created:", json.loads(r.read().decode()))
