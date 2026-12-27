import streamlit as st
import pandas as pd
import plotly.express as px
import ta
import requests
import time
from datetime import datetime, timezone
from supabase import create_client


# Configuração da página
st.set_page_config(
    page_title="MarketScanner Pro",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown(
    """
    <style>
     [data-testid="stToolbarActions"], .stAppDeployButton, #MainMenu {
        display: none !important;
        visibility: hidden !important;
    }
    [data-testid="stAppToolbar"] {
        background: transparent !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
# Ocultar o botão "Gerenciar aplicativo" e o rodapé padrão do Streamlit
st.markdown(
    """
    <style>
    [data-testid="manage-app-button"],
    [data-testid="stAppDeployButton"],
    [data-testid="stHeaderActionElements"],
    [data-testid="stElementToolbar"],
    button[title="View fullscreen"],
    [data-testid="stDecoration"],
    .stAppDeployButton,
    footer,
    #MainMenu {
        display: none !important;
        visibility: hidden !important;
    }
    [data-testid="stSidebarCollapsedControl"] {
        display: block !important;
        visibility: visible !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# Aviso Legal (Compliance e Transparência - CMVM / ESMA)
st.warning(
    "⚠️ **AVISO LEGAL:** Esta plataforma é uma ferramenta exclusivamente tecnológica e educacional de triagem estatística. "
    "Os filtros são configurados livremente pelo próprio usuário. Nenhuma informação exibida constitui recomendação, "
    "indicação ou consultoria de compra ou venda de valores mobiliários ou criptoativos."
)

st.title("📊 MarketScanner Pro — Rastreador Quantitativo Multi-Ativos")
st.markdown("Analise rapidamente ações globais e criptomoedas com base em indicadores técnicos objetivos (dados diários para fins exclusivamente educacionais).")
with st.expander("📜 Termos de Utilização e Política de Privacidade (RGPD)"):
    st.markdown("""
    ### Parte I — Termos e Condições de Utilização
    **1. Objeto e Natureza Educacional:** O **MarketScanner Pro** é uma ferramenta tecnológica de triagem estatística e visualização de indicadores técnicos. Não presta consultoria financeira, gestão de carteiras nem recomendações de investimento (nos termos da CMVM e da Diretiva MiFID II).  
    **2. Período Experimental e Subscrição:** Novos utilizadores usufruem de **7 dias de acesso gratuito** a contar da data de registo. Após esse período, o acesso contínuo requer a subscrição de um plano pago, cancelável a qualquer momento sem fidelização.  
    **3. Limitação de Responsabilidade:** Os dados de mercado são fornecidos por terceiros (*Twelve Data* e *Marketstack*) "tal como estão". O titular da plataforma não se responsabiliza por eventuais atrasos de cotação, interrupções técnicas ou decisões financeiras tomadas pelo utilizador.

    ---

    ### Parte II — Política de Privacidade e Proteção de Dados (RGPD)
    **1. Responsável pelo Tratamento:** A plataforma **MarketScanner Pro** é gerida por **António Antunes**, com contacto através do e-mail **ascamell007@gmail.com**.  
    **2. Dados Recolhidos e Finalidade:**  
    * **E-mail e Data de Registo:** Recolhidos exclusivamente para criar a sua conta de acesso, contabilizar o período experimental gratuito de 7 dias e gerir o estado da assinatura.  
    * **Alertas Automáticos e Credenciais Telegram (Opcional):** Caso o utilizador opte por guardar alertas automáticos de preço, o ticker, os valores de Stop/Alvo, o Token do Bot e o Chat ID do Telegram são armazenados na nossa base de dados exclusivamente para verificar as cotações em segundo plano e enviar as notificações solicitadas. O utilizador pode apagar os seus alertas a qualquer momento diretamente na plataforma.  
    * **Dados de Pagamento:** Caso subscreva um plano pago, o pagamento é processado diretamente pela **Stripe**; não armazenamos dados de cartões bancários.  
    **3. Localização dos Servidores e Subcontratantes (RGPD):**  
    * **CDN/DNS:** **Cloudflare, Inc.** (pontos de presença na UE, incluindo Lisboa, Portugal).  
    * **Aplicação Web:** **Streamlit Community Cloud / Google Cloud Platform** (EUA, salvaguardado pelo *EU-U.S. Data Privacy Framework* e Cláusulas Contratuais-Tipo da UE).  
    * **Base de Dados e Autenticação:** **Supabase / AWS** (União Europeia — Irlanda, com encriptação em trânsito e em repouso).  
    * **Processamento de Alertas Agendados:** **GitHub Actions (GitHub, Inc. / Microsoft)** e **cron-job.org** (União Europeia — Alemanha), utilizados exclusivamente para executar a verificação periódica de alertas ativos.  
    **4. Direitos do Utilizador (RGPD):** Nos termos do Regulamento (UE) 2016/679, pode solicitar a consulta, retificação ou eliminação definitiva da sua conta e respetivos dados a qualquer momento para **ascamell007@gmail.com**.
    """)


# --- CONFIGURAÇÃO SUPABASE (7 DIAS GRÁTIS POR UTILIZADOR) ---

# --- CONFIGURAÇÃO SUPABASE (7 DIAS GRÁTIS POR UTILIZADOR) ---
SUPABASE_URL = "https://arviymkprercxnlpauax.supabase.co"
SUPABASE_KEY = "sb_publishable_8oB1oixZbqZnW7fPobAVwA_XcadD2Cy"
LINK_STRIPE_MENSAL = "https://stripe.com"
LINK_STRIPE_TRIMESTRAL = "https://stripe.com"
LINK_STRIPE_ANUAL = "https://stripe.com"


try:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception as e:
    supabase = None
    st.error(f"Erro Supabase: {e}")

if "utilizador" not in st.session_state:
    st.session_state["utilizador"] = None

if not st.session_state["utilizador"]:
    st.info("👋 **Bem-vindo ao MarketScanner Pro!** Inicie sessão ou crie a sua conta gratuita abaixo para aceder aos **Gráficos, Médias Móveis e Bandas de Bollinger** (7 dias grátis).")

    col_login1, col_login2, col_login3 = st.columns([1, 2, 1])
    with col_login2:
        aba = st.radio("Escolha uma opção:", ["Entrar na Minha Conta", "Criar Conta (7 Dias Grátis)"], horizontal=True)
        email = st.text_input("E-mail:", key="login_email_centro")
        password = st.text_input("Palavra-passe (mín. 6 caracteres):", type="password", key="login_pass_centro")

        if aba == "Criar Conta (7 Dias Grátis)":
            aceito_termos = st.checkbox(
                "Concordo com os Termos e Condições, o Aviso Legal e a Política de Privacidade."
            )
            if st.button("🚀 Entrar e Aceder aos Gráficos (7 Dias Grátis)", type="primary", use_container_width=True):
                if not aceito_termos:
                    st.warning("⚠️ Assinale a caixa acima para aceitar os Termos e Condições e a Política de Privacidade.")
                else:
                    try:
                        res = supabase.auth.sign_up({"email": email, "password": password})
                        if res.user:
                            if res.session:
                                supabase.auth.set_session(res.session.access_token, res.session.refresh_token)
                            supabase.table("perfis").insert({"id": res.user.id, "email": email}).execute()
                            st.session_state["utilizador"] = res.user
                            st.session_state["session"] = res.session
                            st.rerun()

                    except Exception as e:
                        st.error(f"Erro ao criar conta: {e}")
        else:
            if st.button("📈 Entrar e Ver Gráficos / Bollinger", type="primary", use_container_width=True):
                try:
                    res = supabase.auth.sign_in_with_password({"email": email, "password": password})
                    if res.user:
                        st.session_state["utilizador"] = res.user
                        st.session_state["session"] = res.session
                        st.rerun()
                except Exception:
                    st.error("E-mail ou palavra-passe incorretos.")

    st.stop()

if "session" in st.session_state and st.session_state["session"]:
    supabase.auth.set_session(st.session_state["session"].access_token, st.session_state["session"].refresh_token)

user_id = st.session_state["utilizador"].id
dados_perfil = supabase.table("perfis").select("*").eq("id", user_id).execute()

if not dados_perfil.data:
    try:
        email_atual = st.session_state["utilizador"].email
        supabase.table("perfis").upsert({"id": user_id, "email": email_atual}).execute()
        dados_perfil = supabase.table("perfis").select("*").eq("id", user_id).execute()
    except Exception:
        pass


perfil = dados_perfil.data[0]
data_criacao = datetime.fromisoformat(perfil["criado_em"].replace("Z", "+00:00"))
dias_passados = (datetime.now(timezone.utc) - data_criacao).days
dias_restantes = max(0, 7 - dias_passados)
e_assinante = perfil["assinante"]
st.sidebar.success(f"👤 {perfil['email']}")
if st.sidebar.button("Terminar Sessão"):
    st.session_state["utilizador"] = None
    st.rerun()

if not e_assinante and dias_passados >= 7:
    st.error("🔒 **O seu período experimental gratuito de 7 dias terminou.**")
    st.markdown("Escolha um dos planos abaixo para continuar a utilizar o **MarketScanner Pro** sem limites (cancelamento livre a qualquer momento):")

    col_p1, col_p2, col_p3 = st.columns(3)
    with col_p1:
        st.info("📅 **Plano Mensal**")
        st.link_button("👉 Subscrever Mensal", f"{LINK_STRIPE_MENSAL}?prefilled_email={perfil['email']}", use_container_width=True)
    with col_p2:
        st.success("⭐ **Plano Trimestral**")
        st.link_button("👉 Subscrever Trimestral", f"{LINK_STRIPE_TRIMESTRAL}?prefilled_email={perfil['email']}", use_container_width=True)
    with col_p3:
        st.warning("🏆 **Plano Anual (Melhor Valor)**")
        st.link_button("👉 Subscrever Anual", f"{LINK_STRIPE_ANUAL}?prefilled_email={perfil['email']}", use_container_width=True)

    st.stop()
elif not e_assinante:
    st.info(f"⏳ **Período Experimental:** Restam **{dias_restantes} dia(s)** de acesso gratuito.")


st.sidebar.markdown("---")
api_key = st.secrets.get("TWELVE_DATA_API_KEY", "")
api_key_ms = st.secrets.get("MARKETSTACK_API_KEY", "")
if not api_key:
    st.warning("🔑 Cole a sua **API Key gratuita da Twelve Data** na barra lateral para carregar os dados de mercado.")
    st.stop()
# Barra Lateral (Configurações do Usuário)
st.sidebar.header("⚙️ Configurações da Triagem")


mercados = {
    "EUA (NASDAQ Tech)": ["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "META", "TSLA", "AMD"],
    "EUA (NYSE Blue Chips)": ["JPM", "V", "MA", "JNJ", "WMT", "PG", "DIS", "KO"],
    "ETFs & Índices EUA": ["SPY", "QQQ", "DIA", "IWM", "EEM", "GLD"],
    "Criptomoedas": ["BTC/USD", "ETH/USD", "SOL/USD", "BNB/USD", "XRP/USD", "ADA/USD"],
    "Portugal (PSI — Euronext Lisboa)": ["EDP.XLIS", "GALP.XLIS", "JMT.XLIS", "BCP.XLIS", "NOS.XLIS", "SON.XLIS", "RENE.XLIS", "ALTR.XLIS"],
    "França (CAC 40)": ["MC.XPAR", "OR.XPAR", "TTE.XPAR", "AIR.XPAR", "SAN.XPAR", "BNP.XPAR"],
    "Espanha (IBEX 35)": ["SAN.BMEX", "ITX.BMEX", "IBE.BMEX", "BBVA.BMEX", "TEF.BMEX", "REP.BMEX"],
    "Alemanha (DAX 40)": ["SAP.XETR", "SIE.XETR", "ALV.XETR", "DTE.XETR", "MBG.XETR", "BMW.XETR"],
    "Brasil (B3)": ["VALE3.BVMF", "BBAS3.BVMF", "WEGE3.BVMF", "ABEV3.BVMF", "RENT3.BVMF", "B3SA3.BVMF"],
    "Lista Personalizada": []
}


@st.cache_data(ttl=300, show_spinner=False)
def _consultar_api_td(ticker, chave_api):
    url = "https://api.twelvedata.com" + f"/time_series?symbol={ticker}&interval=1day&outputsize=400&apikey={chave_api}"
    return requests.get(url, timeout=15).json()

def obter_dados_twelvedata(ticker, chave_api):
    dados = _consultar_api_td(ticker, chave_api.strip())
    if "values" not in dados:
        _consultar_api_td.clear()
        if "message" in dados:
            st.warning(f"⚠️ API ({ticker}): {dados['message']}")
        return pd.DataFrame()
    df = pd.DataFrame(dados["values"])
    df = df.iloc[::-1].reset_index(drop=True)
    for col in ["open", "high", "low", "close"]:
        df[col] = df[col].astype(float)
    df.rename(columns={"open": "Open", "high": "High", "low": "Low", "close": "Close", "datetime": "Date"}, inplace=True)
    df["Date"] = pd.to_datetime(df["Date"])
    df.set_index("Date", inplace=True)
    time.sleep(8)
    return df
@st.cache_data(ttl=14400, show_spinner=False)
def _consultar_api_ms(ticker, chave_ms):
    url = "http://api." + "marketstack.com" + f"/v1/eod?access_key={chave_ms}&symbols={ticker}&limit=300"
    return requests.get(url, timeout=15).json()


def obter_dados_marketstack(ticker, chave_ms):
    if not chave_ms:
        st.warning("⚠️ Chave MARKETSTACK_API_KEY não configurada nos Secrets.")
        return pd.DataFrame()
    dados = _consultar_api_ms(ticker, chave_ms.strip())
    if "data" not in dados or not dados["data"]:
        _consultar_api_ms.clear()
        if "error" in dados:
            st.warning(f"⚠️ Marketstack ({ticker}): {dados['error'].get('message', 'Erro na API')}")
        return pd.DataFrame()
    df = pd.DataFrame(dados["data"])
    df = df.iloc[::-1].reset_index(drop=True)
    df.rename(columns={"open": "Open", "high": "High", "low": "Low", "close": "Close", "date": "Date"}, inplace=True)
    for col in ["Open", "High", "Low", "Close"]:
        df[col] = df[col].astype(float)
    df["Date"] = pd.to_datetime(df["Date"]).dt.tz_localize(None)
    df.set_index("Date", inplace=True)
    return df

def obter_dados_ativo(ticker, chave_td, chave_ms):
    sufixos_europa = (".XLIS", ".XLON", ".L", ".XPAR", ".XMAD", ".BMEX", ".XETR", ".XAMS", ".XMIL", ".XBRU", ".BVMF")
    if ticker.upper().endswith(sufixos_europa):
        return obter_dados_marketstack(ticker, chave_ms)
    return obter_dados_twelvedata(ticker, chave_td) 

mercado_escolhido = st.sidebar.selectbox("Selecione o Mercado:", list(mercados.keys()))

if mercado_escolhido == "Lista Personalizada":
    ativos_texto = st.sidebar.text_area(
        "Digite os códigos (tickers) separados por vírgula:",
        value="EDP:ELI, AAPL, PETR4:BVMF, BTC/USD"
    )
    lista_ativos = [x.strip().upper() for x in ativos_texto.split(",") if x.strip()]
else:
    lista_ativos = mercados[mercado_escolhido]

st.sidebar.subheader("📐 Parâmetros Técnicos")
rsi_sobrevenda = st.sidebar.slider("Limite RSI Sobre-venda:", 15, 45, 35)
rsi_sobrecompra = st.sidebar.slider("Limite RSI Sobre-compra:", 55, 85, 70)

st.sidebar.subheader("🛡️ Gestão de Risco (ATR)")
mult_stop = st.sidebar.slider("Multiplicador Stop (x ATR):", 0.5, 5.0, 1.5, step=0.1)
mult_alvo = st.sidebar.slider("Multiplicador Alvo (x ATR):", 1.0, 10.0, 3.0, step=0.5)

st.sidebar.markdown("---")
st.sidebar.subheader("📲 Alertas via Telegram (Opcional)")
tg_token = st.sidebar.text_input("Token do Bot Telegram:", type="password")
tg_chat_id = st.sidebar.text_input("Seu Chat ID Telegram:")
st.sidebar.caption("Crie o seu bot grátis no **@BotFather** e veja o seu ID no **@userinfobot**.")

# Função de análise técnica
def analisar_ativos(tickers):
    resultados = []
    barra_progresso = st.progress(0)
    total = len(tickers)

    for i, ticker in enumerate(tickers):
        try:
            df = obter_dados_ativo(ticker, api_key, api_key_ms)

            if df.empty or len(df) < 200:
                barra_progresso.progress((i + 1) / total)
                continue

            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            close = df["Close"].squeeze()
            high = df["High"].squeeze()
            low = df["Low"].squeeze()

            # Indicadores Técnicos
            rsi = ta.momentum.RSIIndicator(close=close, window=14).rsi().iloc[-1]
            mme20 = ta.trend.EMAIndicator(close=close, window=20).ema_indicator().iloc[-1]
            mme50 = ta.trend.EMAIndicator(close=close, window=50).ema_indicator().iloc[-1]
            atr = ta.volatility.AverageTrueRange(high=high, low=low, close=close, window=14).average_true_range().iloc[-1]

            preco_atual = float(close.iloc[-1])
            preco_anterior = float(close.iloc[-2])
            variacao_pct = ((preco_atual - preco_anterior) / preco_anterior) * 100
            mme200 = ta.trend.EMAIndicator(close=close, window=200).ema_indicator().iloc[-1]
            macd_val = ta.trend.MACD(close=close).macd_diff().iloc[-1]
            macd_str = "Positivo" if macd_val > 0 else "Negativo"
            bb = ta.volatility.BollingerBands(close=close, window=20, window_dev=2)
            bb_sup = bb.bollinger_hband().iloc[-1]
            bb_inf = bb.bollinger_lband().iloc[-1]
            bb_str = "Banda Sup." if preco_atual >= bb_sup else ("Banda Inf." if preco_atual <= bb_inf else "Centro")

            # Classificação estatística neutra
            if rsi <= rsi_sobrevenda and preco_atual > mme50:
                status = "🟢 Confluência Alta (Pullback)"
                stop = preco_atual - (atr * mult_stop)
                alvo = preco_atual + (atr * mult_alvo)
            elif rsi <= rsi_sobrevenda:
                status = "🟡 RSI em Sobre-venda"
                stop = preco_atual - (atr * mult_stop)
                alvo = preco_atual + (atr * mult_alvo)
            elif rsi >= rsi_sobrecompra:
                status = "🔴 RSI em Sobre-compra"
                stop = preco_atual + (atr * mult_stop)
                alvo = preco_atual - (atr * mult_alvo)
            elif preco_atual > mme20 and mme20 > mme50:
                status = "🔵 Tendência de Alta Ativa"
                stop = preco_atual - (atr * mult_stop)
                alvo = preco_atual + (atr * mult_alvo)
            else:
                status = "⚪ Neutro / Consolidação"
                stop = preco_atual - (atr * mult_stop)
                alvo = preco_atual + (atr * mult_alvo)

            resultados.append({
                "Ativo": ticker,
                "Preço Ref.": round(preco_atual, 2),
                "Var. (%)": round(variacao_pct, 2),
                "RSI (14)": round(float(rsi), 1),
                "MME 20": round(float(mme20), 2),
                "MME 50": round(float(mme50), 2),
                "MME 200": round(float(mme200), 2),
                "MACD (Hist.)": macd_str,
                "Bollinger": bb_str,
                "Leitura Estatística": status,
                "Ref. Stop (ATR)": round(float(stop), 2),
                "Ref. Alvo (ATR)": round(float(alvo), 2)
            })
        except Exception:
            pass

        barra_progresso.progress((i + 1) / total)

    barra_progresso.empty()
    return pd.DataFrame(resultados)

# Guardar estado na sessão para manter tabela ao trocar o gráfico
if "df_resultados" not in st.session_state:
    st.session_state["df_resultados"] = pd.DataFrame()

if st.button("🔍 Executar Triagem Completa", type="primary"):
    if not lista_ativos:
        st.warning("Adicione pelo menos um código de ativo na barra lateral.")
    else:
        with st.spinner("A processar dados e indicadores técnicos..."):
            st.session_state["df_resultados"] = analisar_ativos(lista_ativos)

df_res = st.session_state["df_resultados"]

if not df_res.empty:
    st.subheader(f"📋 Resultados da Triagem — {mercado_escolhido}")

    # Cartões de Resumo (KPIs)
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Analisado", f"{len(df_res)} ativos")
    em_alta = len(df_res[df_res["Leitura Estatística"].str.contains("Alta|Confluência")])
    col2.metric("Em Alta / Confluência", f"{em_alta} ativos")
    em_sobrevenda = len(df_res[df_res["Leitura Estatística"].str.contains("Sobre-venda")])
    col3.metric("Em Sobre-venda (RSI)", f"{em_sobrevenda} ativos")

    st.dataframe(df_res, width="stretch", hide_index=True)

    # Botão para descarregar CSV
    csv = df_res.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Descarregar Tabela (CSV / Excel)",
        data=csv,
             file_name=f"triagem_{mercado_escolhido.split()[0].lower()}.csv",

        mime="text/csv"
    )

    # Gráfico de Barras de Variação Diária
    st.markdown("---")
    st.subheader("📊 Comparação de Variação Diária (%)")
    agora_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    st.caption(f"🕒 Referência de cotação: **{agora_str}**")
    fig_bar = px.bar(
        df_res,
        x="Ativo",
        y="Var. (%)",
        color="Var. (%)",
        color_continuous_scale=["#ef4444", "#94a3b8", "#10b981"],
        color_continuous_midpoint=0,
        text_auto=".2f"
    )
    fig_bar.update_traces(
        width=0.4,
        hovertemplate="<b>%{x}</b><br>Variação: %{y:.2f}%<br>Data/Hora: " + agora_str + "<extra></extra>"
    )


    fig_bar.update_layout(
        template="plotly_dark",
        showlegend=False,
        coloraxis_showscale=False,
        xaxis_title="Ativo",
        yaxis_title="Variação (%)",
        height=380,
        margin=dict(l=10, r=10, t=20, b=40)
    )
    st.plotly_chart(fig_bar, use_container_width=True, theme=None)



    # Secção de Gráfico Visual
    st.markdown("---")
    st.subheader("📈 Visualização Gráfica do Ativo (1 Ano)")


    ativo_escolhido = st.selectbox(
        "Selecione um ativo da tabela acima para visualizar o preço e as médias móveis:",
        df_res["Ativo"].tolist()
    )
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        stop_manual = st.number_input("🛑 Stop Manual (use ponto, ex: 12.50):", min_value=0.0, value=0.0, step=0.01, format="%.2f", key="stop_manual_input")
    with col_s2:
        alvo_manual = st.number_input("🎯 Preço Alvo Manual (use ponto, ex: 18.00):", min_value=0.0, value=0.0, step=0.01, format="%.2f", key="alvo_manual_input")

    if stop_manual > 0 or alvo_manual > 0:
        if st.button(f"🔔 Guardar Alerta Automático no Telegram ({ativo_escolhido})"):
            if not tg_token or not tg_chat_id:
                st.warning("⚠️ Preencha primeiro o **Token do Bot** e o **Chat ID do Telegram** na barra lateral.")
            else:
                try:
                    supabase.table("alertas_preco").insert({
                        "email": st.session_state["utilizador"].email,
                        "ticker": ativo_escolhido,
                        "stop_preco": float(stop_manual),
                        "alvo_preco": float(alvo_manual),
                        "telegram_token": tg_token.strip(),
                        "telegram_chat_id": tg_chat_id.strip(),
                        "ativo": True
                    }).execute()
                    st.success(f"✅ Alerta guardado para **{ativo_escolhido}**! Será notificado no Telegram assim que o preço tocar no Stop ou Alvo.")
                except Exception as e:
                    st.error(f"Erro ao guardar alerta: {e}")

    with st.expander("📋 Os Meus Alertas Automáticos Ativos (Telegram)"):
        try:
            resp_alertas = supabase.table("alertas_preco").select("*").eq("email", st.session_state["utilizador"].email).eq("ativo", True).execute()
            if resp_alertas.data:         
                for al in resp_alertas.data:
                    col_al1, col_al2 = st.columns([4, 1])
                    with col_al1:
                        st.write(f"🔔 **{al['ticker']}** | Stop: `{al['stop_preco']}` | Alvo: `{al['alvo_preco']}`")
                    with col_al2:
                        if st.button("🗑️ Apagar", key=f"del_{al['id']}"):
                            supabase.table("alertas_preco").delete().eq("id", al["id"]).execute()
                            st.rerun()
            else:
                st.info("Ainda não tem alertas automáticos ativos. Defina um Stop ou Alvo acima e clique em Guardar.")
        except Exception as e:
            st.caption(f"Não foi possível carregar os alertas: {e}")

    if ativo_escolhido:
        dados_grafico = obter_dados_ativo(ativo_escolhido, api_key, api_key_ms)

        if not dados_grafico.empty:
            dados_grafico["Preço Fecho"] = dados_grafico["Close"]
            dados_grafico["MME 20"] = dados_grafico["Close"].ewm(span=20, adjust=False).mean()
            dados_grafico["MME 50"] = dados_grafico["Close"].ewm(span=50, adjust=False).mean()
            dados_grafico["MME 200"] = dados_grafico["Close"].ewm(span=200, adjust=False).mean()
            bb_graf = ta.volatility.BollingerBands(close=dados_grafico["Close"], window=20, window_dev=2)
            dados_grafico["Bollinger Sup."] = bb_graf.bollinger_hband()
            dados_grafico["Bollinger Inf."] = bb_graf.bollinger_lband()

            # Remove os primeiros 200 dias de aquecimento para que todas as linhas comecem já alinhadas
            dados_plot = dados_grafico.iloc[200:] if len(dados_grafico) > 200 else dados_grafico.dropna()
            ultima_data = dados_plot.index[-1].strftime("%d/%m/%Y")
            st.caption(f"📅 **Última vela disponível no gráfico:** {ultima_data}")

            fig_preco = px.line(
                dados_plot,
                y=["Preço Fecho", "MME 20", "MME 50", "MME 200", "Bollinger Sup.", "Bollinger Inf."],
                color_discrete_sequence=["#00FFAA", "#FFA500", "#FF4B4B", "#3399FF", "#888888", "#888888"]
            )
            fig_preco.update_traces(hovertemplate="%{y:.2f}")
            fig_preco.update_layout(
                title=f"Evolução Técnica — {ativo_escolhido}",
                template="plotly_dark",
                height=550,
                xaxis_title="Data",
                yaxis_title="Preço",
                legend_title="",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, itemclick=False, itemdoubleclick=False),


                hovermode="x unified"
            )
            datas_eixo = [dados_plot.index[i] for i in [0, len(dados_plot)//4, len(dados_plot)//2, (3*len(dados_plot))//4, -1]]
            fig_preco.update_xaxes(tickmode="array", tickvals=datas_eixo, ticktext=[d.strftime("%d/%m/%Y") for d in datas_eixo])

            if stop_manual > 0:
                fig_preco.add_hline(y=stop_manual, line_dash="dash", line_color="#ef4444", annotation_text=f"Stop: {stop_manual:.2f}", annotation_position="bottom right")
            if alvo_manual > 0:
                fig_preco.add_hline(y=alvo_manual, line_dash="dash", line_color="#10b981", annotation_text=f"Alvo: {alvo_manual:.2f}", annotation_position="top right")

            st.plotly_chart(fig_preco, use_container_width=True, theme=None)





else:
    st.info("Clique em **Executar Triagem Completa** acima para carregar os dados do mercado selecionado.")

# Área de Feedback para Testadores
st.markdown("---")
with st.expander("💬 Enviar Opinião ou Sugestão (Versão Beta)"):
    st.write("A sua opinião ajuda a melhorar esta ferramenta:")
    with st.form("form_feedback_beta_v2"):
        preco_justo = st.selectbox(
            "Quanto consideraria justo pagar por mês por um software de triagem destes com dados em tempo real licenciados?",
            ["Prefiro não responder", "Até 9€ / mês", "Entre 10€ e 19€ / mês", "Entre 20€ e 39€ / mês", "Mais de 40€ / mês"],
            key="fb_preco_justo"
        )
        sugestao = st.text_area(
            "O que achou da clareza dos indicadores ou que ativo gostaria de ver incluído?",
            key="fb_sugestao_texto"
        )
        email_testador = st.text_input(
            "O seu e-mail (opcional, caso queira receber novidades ou acesso antecipado):",
            key="fb_email_contacto"
        )
        
        btn_enviar = st.form_submit_button("Enviar Feedback", type="primary")
        
        if btn_enviar:
            if sugestao.strip() or preco_justo != "Prefiro não responder":
                try:
                    resposta = requests.post(
                      "https://formspree.io/f/mppddkkw",
                        data={
                            "Preco_Considerado_Justo": preco_justo,
                            "Opiniao_Sugestao": sugestao,
                            "Email_Testador": email_testador
                        },
                        headers={"Accept": "application/json"}
                    )
                    if resposta.status_code == 200:
                        st.success("✅ Obrigado! A sua resposta foi enviada com sucesso.")
                    else:
                        st.error(f"❌ Erro {resposta.status_code}: {resposta.text}")
                except Exception:
                    st.error("❌ Erro de ligação ao enviar o formulário.")
            else:
                st.warning("⚠️ Por favor, selecione um valor ou escreva uma sugestão antes de enviar.") 
           

