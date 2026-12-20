import os,zlib,re,sys
sys.stdout.reconfigure(encoding="utf-8")
p=os.path.join(os.environ["APPDATA"],"Balatro","settings.jkr")
try:
    s=zlib.decompress(open(p,"rb").read(),-15).decode("utf-8","replace")
    i=s.find('["SOUND"]'); print("SOUND:", s[i:i+160])
except Exception as e: print("decode ERR",e)
