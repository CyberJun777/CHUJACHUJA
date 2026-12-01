# 앱(v1.7 HTML)이 바뀌면: python3 앱_다시담기.py  → index.html 안에 담긴 앱을 새것으로 바꾼다. 그다음 같은 주소에 다시 게시하고 PNG를 다시 찍는다.
import re,base64,os
H=os.path.dirname(os.path.abspath(__file__));p=os.path.join(H,'index.html')
t=open(p,encoding='utf-8').read();app=open('/mnt/project-files/v1.7/신양애소리_v1.7.html','rb').read()
t,n=re.subn(r'(<script type="text/plain" id="appsrc">)[A-Za-z0-9+/=]*(</script>)',lambda m:m.group(1)+base64.b64encode(app).decode()+m.group(2),t)
assert n==1;open(p,'w',encoding='utf-8').write(t);print('ok')
