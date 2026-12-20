import os,zlib,re,sys
sys.stdout.reconfigure(encoding="utf-8")
s=zlib.decompress(open(os.path.join(os.environ["APPDATA"],"Balatro","settings.jkr"),"rb").read(),-15).decode("utf-8","replace")
print("profile",re.search(r'\["profile"\]=(\d+)',s).group(1)); i=s.find('["SOUND"]'); print(s[i:i+95])
