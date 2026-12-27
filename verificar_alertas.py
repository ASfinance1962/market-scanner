import os
import requests
from supabase import create_client

SUPABASE_URL = "https://" + "arviymkprercxnlpauax.supabase.co"
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "").strip()

TD_API_KEY = os.environ.get("TWELVE_DATA_API_KEY", "").strip()
MS_API_KEY = os.environ.get("MARKETSTACK_API_KEY", "").strip()

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def obter_preco_atual(ticker):
    sufixos_ms = (".XLIS", ".XLON", ".L", ".XPAR", ".XMAD", ".BMEX", ".XETR", ".XAMS", ".XMIL", ".XBRU", ".BVMF")
    if ticker.upper().endswith(sufixos_ms):
        if not MS_API_KEY:
            return None
        url = "http://api." + "marketstack.com" + f"/v1/eod/latest?access_key={MS_API_KEY}&symbols={ticker}"
        resp = requests.get(url, timeout=15).json()
        if "data" in resp and resp["data"]:
            return float(resp["data"][0]["close"])
        return None
    else:
        if not TD_API_KEY:
            return None
        url = "https://api." + "twelvedata.com" + f"/price?symbol={ticker}&apikey={TD_API_KEY}"
        resp = requests.get(url, timeout=15).json()
        if "price" in resp:
            return float(resp["price"])
        return None

def main():
    resp = supabase.table("alertas_preco").select("*").eq("ativo", True).execute()
    alertas = resp.data or []
    if not alertas:
        print("Sem alertas ativos.")
        return

    cache_precos = {}
    for al in alertas:
        ticker = al["ticker"]
        if ticker not in cache_precos:
            cache_precos[ticker] = obter_preco_atual(ticker)
        preco = cache_precos[ticker]
        if preco is None:
            continue

        stop = float(al.get("stop_preco") or 0)
        alvo = float(al.get("alvo_preco") or 0)
        motivo = None

        if stop > 0 and preco <= stop:
            motivo = f"🛑 *STOP ATINGIDO* em `{ticker}`!\nPreço atual: `{preco:.2f}` (Stop definido: `{stop:.2f}`)"
        elif alvo > 0 and preco >= alvo:
            motivo = f"🎯 *PREÇO ALVO ATINGIDO* em `{ticker}`!\nPreço atual: `{preco:.2f}` (Alvo definido: `{alvo:.2f}`)"

        if motivo:
            msg = f"🔔 *Alerta MarketScanner Pro*\n\n{motivo}"
            url_tg = "https://api." + "telegram.org" + f"/bot{al['telegram_token']}/sendMessage"
            resp_tg = requests.post(
                url_tg,
                data={"chat_id": al["telegram_chat_id"], "text": msg, "parse_mode": "Markdown"},
                timeout=10
            )
            print("Resposta Telegram:", resp_tg.status_code, resp_tg.text)
            if resp_tg.status_code == 200:
                supabase.table("alertas_preco").update({"ativo": False}).eq("id", al["id"]).execute()
                print(f"Alerta disparado com sucesso para {ticker} ({al['email']})")

if __name__ == "__main__":
    main()
