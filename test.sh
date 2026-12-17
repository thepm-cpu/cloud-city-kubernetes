kubectl exec deploy/cloud-city-app -- python -c "
import urllib.request, json
for i in range(10):
    print(json.load(urllib.request.urlopen('http://cloud-city'))['message'])
"
