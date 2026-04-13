import json
from hunter.engine.main import hunter
from hunter.core.report import generate

with open("request.json") as f:
    request = json.load(f)

reports = generate(hunter(request))

for r in reports:
    print(r)
