import hashlib, json, re, sys
import urllib.parse, urllib.request

cfg = json.load(open("config.json"))
URL = cfg.get("login_url", "http://ypbpi.hotspot/login")

def octal_to_bytes(s):
    # ubah '\174\336' jadi bytess
    return bytes(int(m, 8) for m in re.findall(r"\\([0-7]{3})", s))

page = urllib.request.urlopen(URL, timeout=10).read().decode("latin-1")

m = re.search(r"hexMD5\('([^']*)'\s*\+\s*document\.login\.password\.value\s*\+\s*'([^']*)'\)", page)
if not m:
    print("Sudah login (atau form tidak ditemukan).")
    sys.exit(0)

chap_id = octal_to_bytes(m.group(1))
challenge = octal_to_bytes(m.group(2))
hashed = hashlib.md5(chap_id + cfg["password"].encode() + challenge).hexdigest()

data = urllib.parse.urlencode({
    "username": cfg["nim"],
    "password": hashed,
    "dst": "",
    "popup": "true",
}).encode()

res = urllib.request.urlopen(urllib.request.Request(URL, data=data), timeout=10).read().decode("latin-1")
import subprocess, time
time.sleep(2)
ok = subprocess.run(["ping", "-c", "1", "-W", "3", "8.8.8.8"],
                    capture_output=True).returncode == 0
print("Berhasil login, internet aktif." if ok else "Login gagal, cek NIM/password.")
