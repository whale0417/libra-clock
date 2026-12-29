import requests,json,sys,time,os,pathlib
def run(code):
 r=requests.post('http://127.0.0.1:49620/execute',json={'code':code,'timeout':100000},timeout=120).json()
 if not r.get('success'):raise RuntimeError(str(r)[:900])
 return r.get('result')
if __name__=='__main__':
 print(json.dumps(run(sys.stdin.read()),ensure_ascii=False)[:5000])
