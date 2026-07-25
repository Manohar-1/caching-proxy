from flask import Flask,make_response
import requests
import argparse
import json

parser = argparse.ArgumentParser()
parser.add_argument("--origin",help="Origin Server URL")
parser.add_argument("--port",type=int,default=5000,help="Port Number")
parser.add_argument("--clear-cache",action='store_true',help="Clear Cache on Startup")
args = parser.parse_args()

with open('cache.json','r') as file:
    cache = json.load(file)

if(args.clear_cache):
    cache.clear()
    with open('cache.json','w') as file:
        json.dump(cache,file,indent=4)

    print("Cache Cleared")
    if(not args.origin):
        exit(0)

app = Flask(__name__)

@app.route('/')
def index():
    return f"Hello from local host {args.port}"

@app.route('/<path>')
def proxy(path):
    if path in cache:
        print(f"Fetching from cache - {path}")
        data = cache[path]
        status_code = 200
        cache_status = "HIT"
    else:
        origin = args.origin.rstrip('/')
        response = requests.get(f'{origin}/{path}') 
        status_code = response.status_code
        #print(f"At line 28 {response.status_code}")
        data = response.text
        if status_code != 404:
            cache[path] = data
            with open('cache.json','w') as file:
                json.dump(cache,file,indent=4)
        cache_status = "MISS"

    proxy_response = make_response(data,status_code)
    proxy_response.headers['X-cache']=cache_status
    return proxy_response

def main():
    app.run(port=args.port,debug=True)

if __name__ == '__main__':
    main()
