import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="GNT — Track Record & Inteligência B3",
    page_icon="📊",
    layout="wide"
)

# Lê o ID da planilha guardado nos Secrets do Streamlit
SHEET_ID = st.secrets["SHEET_ID"]

@st.cache_data(ttl=60)  # Atualiza os dados a cada 60 segundos
def carregar_dados(aba: str) -> pd.DataFrame:
    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={aba}"
    return pd.read_csv(url)

def tela_login():
    st.markdown("## 📊 GNT — Área do Assinante")
    st.caption("Acesso restrito ao Track Record Auditado e Estatísticas B3")
    
    with st.form("form_login"):
        email = st.text_input("E-mail cadastrado").strip().lower()
        senha = st.text_input("Senha", type="password").strip()
        entrar = st.form_submit_button("Entrar no Painel")
        
        if entrar:
            try:
                df_users = carregar_dados("Assinantes")
                df_users["Email"] = df_users["Email"].astype(str).str.strip().str.lower()
                df_users["Senha"] = df_users["Senha"].astype(str).str.strip()
                df_users["Status"] = df_users["Status"].astype(str).str.strip().str.upper()
                
                usuario = df_users[
                    (df_users["Email"] == email) &
                    (df_users["Senha"] == senha) &
                    (df_users["Status"] == "ATIVO")
                ]
                
                if not usuario.empty:
                    st.session_state["autenticado"] = True
                    st.session_state["usuario_email"] = email
                    st.rerun()
                else:
                    st.error("E-mail/senha inválidos ou assinatura inativa.")
            except Exception as e:
                st.error(f"Erro ao validar acesso: {e}")

def painel_principal():
    col_topo1, col_topo2 = st.columns([8, 1])
    with col_topo1:
        st.title("📊 GNT — Track Record & Performance B3")
        st.caption(f"Logado como: {st.session_state.get('usuario_email', '')} • Atualização automática")
    with col_topo2:
        if st.button("Sair"):
            st.session_state["autenticado"] = False
            st.rerun()

    df = carregar_dados("Operacoes").dropna(subset=["Ativo"])
    
    if df.empty:
        st.info("Nenhuma operação registrada na planilha ainda.")
        return

    # Limpeza numérica (trata vírgula decimal do formato brasileiro)
    for col in ["Qtd", "Preco_entrada", "Preco_saida"]:
        df[col] = df[col].astype(str).str.replace("R$", "", regex=False).str.replace(".", "", regex=False).str.replace(",", ".", regex=False).str.strip()
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["Var_Decimal"] = df.apply(
        lambda r: (r["Preco_entrada"] - r["Preco_saida"]) / r["Preco_Entrada"]
        if str(r["Direcao"]).strip().lower() == "venda"
        else (r["Preco_saida"] - r["Preco_entrada"]) / r["Preco_entrada"],
        axis=1
    )
    df["Resultado_R$"] = df.apply(
        lambda r: (r["Preco_entrada"] - r["Preco_saida"]) * r["Qtd"]
        if str(r["Direcao"]).strip().lower() == "venda"
        else (r["Preco_saida"] - r["Preco_entrada"]) * r["Qtd"],
        axis=1
    )
    df["Resultado_Tipo"] = df["Resultado_R$"].apply(lambda x: "Gain" if x > 0 else ("Loss" if x < 0 else "Zero"))

    # Filtros laterais interativos
    st.sidebar.header("Filtros & Simulador")
    direcao_filtro = st.sidebar.multiselect(
        "Direção da Operação",
        options=["Compra", "Venda"],
        default=["Compra", "Venda"]
    )
    lote_simulado = st.sidebar.number_input(
        "Simular Lote (nº de ações)",
        min_value=100,
        max_value=10000,
        value=100,
        step=100
    )

    df_filtrado = df[df["Direcao"].isin(direcao_filtro)].copy()
    df_filtrado["Resultado_Simulado"] = df_filtrado.apply(
        lambda r: (r["Preco_entrada"] - r["Preco_saida"]) * lote_simulado
        if str(r["Direcao"]).strip().lower() == "venda"
        else (r["Preco_saida"] - r["Preco_entrada"]) * lote_simulado,
        axis=1
    )

    # KPIs Principais
    total_ops = len(df_filtrado)
    gains = len(df_filtrado[df_filtrado["Resultado_Tipo"] == "Gain"])
    taxa_acerto = (gains / total_ops * 100) if total_ops > 0 else 0
    retorno_medio_pct = (df_filtrado["Var_Decimal"].mean() * 100) if total_ops > 0 else 0
    lucro_simulado_total = df_filtrado["Resultado_Simulado"].sum()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Operações Auditadas", f"{total_ops}")
    c2.metric("Taxa de Acerto", f"{taxa_acerto:.1f}%", f"{gains} Gains")
    c3.metric("Retorno Médio / Trade", f"{retorno_medio_pct:+.2f}%")
    c4.metric(f"Resultado ({lote_simulado} ações)", f"R$ {lucro_simulado_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

    st.divider()

    # Gráfico de Evolução Acumulada
    col_g1, col_g2 = st.columns([2, 1])
    with col_g1:
        st.subheader("Curva de Resultado Acumulado (R$)")
        df_filtrado["Acumulado_R$"] = df_filtrado["Resultado_Simulado"].cumsum()
        df_filtrado["Trade_Num"] = range(1, len(df_filtrado) + 1)
        fig_curva = px.area(
            df_filtrado,
            x="Trade_Num",
            y="Acumulado_R$",
            markers=True,
            labels={"Trade_Num": "Operação #", "Acumulado_R$": "Acumulado (R$)"}
        )
        st.plotly_chart(fig_curva, use_container_width=True)

    with col_g2:
        st.subheader("Proporção Gain vs. Loss")
        fig_pizza = px.pie(
            df_filtrado,
            names="Resultado_Tipo",
            hole=0.55,
            color="Resultado_Tipo",
            color_discrete_map={"Gain": "#00C853", "Loss": "#FF5252", "Zero": "#9E9E9E"}
        )
        st.plotly_chart(fig_pizza, use_container_width=True)

    # Tabela Detalhada
    st.subheader("Histórico Detalhado de Operações")
    tabela_exibicao = df_filtrado[["Data", "Hora", "Ativo", "Direcao", "Preco_Entrada", "Preco_Saida", "Var_Decimal", "Resultado_Simulado", "Resultado_Tipo"]].copy()
    tabela_exibicao["Var_Decimal"] = tabela_exibicao["Var_Decimal"].map(lambda x: f"{x*100:+.2f}%")
    tabela_exibicao["Resultado_Simulado"] = tabela_exibicao["Resultado_Simulado"].map(lambda x: f"R$ {x:,.2f}")
    tabela_exibicao.columns = ["Data", "Hora", "Ativo", "Direção", "Entrada", "Saída", "Variação %", f"Resultado ({lote_simulado} un.)", "Status"]
    st.dataframe(tabela_exibicao, use_container_width=True, hide_index=True)

if "autenticado" not in st.session_state:
    st.session_state["autenticado"] = False

if st.session_state["autenticado"]:
    painel_principal()
else:
    tela_login()