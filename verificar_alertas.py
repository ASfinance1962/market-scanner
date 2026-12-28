import os
import time
import requests
from supabase import create_client

SUPABASE_URL = "https://" + "arviymkprercxnlpauax.supabase.co"
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "").strip()

TD_API_KEY = os.environ.get("TWELVE_DATA_API_KEY", "").strip()
MS_API_KEY = os.environ.get("MARKETSTACK_API_KEY", "").strip()

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


def pedido_seguro_json(url, tentativas=3):
    for i in range(tentativas):
        try:
            resp = requests.get(url, timeout=15)
            return resp.json()
        except Exception as e:
            if i == tentativas - 1:
                print(f"Aviso de rede ao aceder a {url[:45]}...: {e}")
                return {}
            time.sleep(2)


def obter_preco_atual(ticker):
    sufixos_ms = (".XLIS", ".XLON", ".L", ".XPAR", ".XMAD", ".BMEX", ".XETR", ".XAMS", ".XMIL", ".XBRU", ".BVMF")
    if ticker.upper().endswith(sufixos_ms):
        if not MS_API_KEY:
            return None
        url = "http://api." + "marketstack.com" + f"/v1/eod/latest?access_key={MS_API_KEY}&symbols={ticker}"
        resp = pedido_seguro_json(url)
        if "data" in resp and resp["data"]:
            return float(resp["data"][0]["close"])
        return None
    else:
        if not TD_API_KEY:
            return None
        url = "https://api." + "twelvedata.com" + f"/price?symbol={ticker}&apikey={TD_API_KEY}"
        resp = pedido_seguro_json(url)
        if "price" in resp:
            return float(resp["price"])
        return None


def main():
    alertas = []
    for i in range(3):
        try:
            resp = supabase.table("alertas_preco").select("*").eq("ativo", True).execute()
            alertas = resp.data or []
            break
        except Exception as e:
            if i == 2:
                print(f"Aviso temporário ao ligar ao Supabase: {e}")
                return
            time.sleep(2)

    if not alertas:
        print("Sem alertas ativos.")
        return

    cache_precos = {}
    for al in alertas:
        try:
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
        except Exception as e:
            print(f"Erro ao processar alerta {al.get('ticker', '')}: {e}")


if __name__ == "__main__":
    main()

