# Anuncia no Discord a versão que acabou de sair. O texto vem de novidades/<versão>.json e a imagem de novidades/<versão>.gif, .png ou .jpg.
# Sem esses ficheiros, usa os pontos da descrição da versão.
import json, os, re, subprocess, sys
TAG, REPO = os.environ["TAG"], os.environ["REPO"]
if not re.fullmatch(r"v\d+(\.\d+)+", TAG): sys.exit("Versão com nome inesperado: " + TAG)
LINK, N = f"https://github.com/{REPO}/releases/tag/{TAG}", TAG[1:]
BAIXAR = f"https://github.com/{REPO}/releases/latest/download/Instalar-Vidro.exe"
def bloco(x):
    return f"**{x['title']}**\n" + "\n".join("- " + i for i in x["items"][:6]) + (f"\n\n{x['ask']}" if x.get("ask") else "")
j = f"novidades/{TAG}.json"
if os.path.exists(j):
    d = json.load(open(j, encoding="utf-8")); texto = bloco(d["en"]) + "\n\n🇵🇹 " + bloco(d["pt"])
else:
    corpo = json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/releases/tags/{TAG}"]))["body"] or ""
    texto = "\n".join(l for l in corpo.replace("\r", "").split("\n") if l.startswith("- "))[:3500]
texto += f"\n\n[Download]({BAIXAR}) · [Release notes]({LINK})\n-# Already have Vidro? It updates itself. · Quem já o tem recebe sozinho."
img = next((f"novidades/{TAG}{e}" for e in (".gif", ".png", ".jpg") if os.path.exists(f"novidades/{TAG}{e}")), None)
e = {"title": f"Vidro {N}", "url": LINK, "description": texto[:4000], "color": 0x5FE39A}
if img: e["image"] = {"url": "attachment://" + os.path.basename(img)}
todos = os.environ.get("TODOS", "true") == "true"
p = {"username": "Vidro", "avatar_url": f"https://raw.githubusercontent.com/{REPO}/main/imagens/icone.png", "content": ("@everyone " if todos else "") + f"Vidro {N} is out · Já saiu o Vidro {N}", "allowed_mentions": {"parse": ["everyone"] if todos else []}, "embeds": [e]}
json.dump(p, open("/tmp/p.json", "w", encoding="utf-8"), ensure_ascii=False)
if "--ver" in sys.argv: print(json.dumps(p, ensure_ascii=False, indent=1)); sys.exit()
# O PowerShell pode juntar uma marca invisível ao colar, por isso procura-se o endereço dentro do que lá está.
segredo = os.environ.get("DISCORD_WEBHOOK", "")
if not segredo.strip(): sys.exit("Falta o segredo DISCORD_WEBHOOK nas definições do repositório.")
m = re.search(r"https://(?:\w+\.)?discord(?:app)?\.com/api/webhooks/\d+/[\w-]+", segredo.replace("\0", ""))
if not m: sys.exit(f"O segredo DISCORD_WEBHOOK não tem um endereço de webhook ({len(segredo)} letras). Abre outra vez o Ligar o Discord.cmd.")
url = m.group(0)
c = ["curl", "-sS", "--fail-with-body", "--retry", "3", "-F", "payload_json=</tmp/p.json;type=application/json"] + (["-F", f"files[0]=@{img}"] if img else []) + ["-o", "/tmp/r.json", "-K", "-"]
r = subprocess.run(c, input=f'url = "{url}?wait=true"', text=True)
if r.returncode: sys.exit("O Discord não aceitou: " + open("/tmp/r.json").read()[:300])
print("Anunciado:", N)
