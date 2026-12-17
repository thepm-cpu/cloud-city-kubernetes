kubectl exec deploy/cloud-city-app -- python -c "
import urllib.request, json
for i in range(6):
    r = json.load(urllib.request.urlopen('http://cloud-city/visits'))
    print(r['total_visits'], r['served_by'])
"
