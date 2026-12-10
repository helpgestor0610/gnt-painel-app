import urllib.parse
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="GNT — Track Record & Inteligência B3",
    page_icon="📊",
    layout="wide",
)

# Lê o ID da planilha guardado nos Secrets do Streamlit
SHEET_ID = st.secrets["SHEET_ID"]
TELEGRAM_USER = "palpitesuporte"


@st.cache_data(ttl=60)  # Atualiza os dados a cada 60 segundos
def carregar_dados(aba: str) -> pd.DataFrame:
    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={aba}"
    return pd.read_csv(url)


def formatar_brl(valor) -> str:
    try:
        num = float(valor)
        return f"R$ {num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        texto = str(valor).strip()
        return texto if texto else "R$ --"


def renderizar_card_sinal(desbloqueado: bool = False):
    try:
        df_sinal = carregar_dados("Sinal_Do_Dia").dropna(subset=["Ticker"])
    except Exception:
        st.warning("Não foi possível carregar o Sinal do Dia no momento.")
        return

    if df_sinal.empty:
        st.info("Nenhum sinal destaque cadastrado para hoje ainda.")
        return

    sinal = df_sinal.iloc[-1]  # Pega a última linha preenchida

    data_sinal = str(sinal.get("Data", "")).strip()
    direcao = str(sinal.get("Direcao", "")).strip()
    var_hoje = str(sinal.get("Variacao_Hoje", "")).strip()
    prob = str(sinal.get("Probabilidade", "")).strip()
    acertos = str(sinal.get("Acertos_Total", "")).strip()
    contexto = str(sinal.get("Contexto_IA", "")).strip()

    if desbloqueado:
        ticker_exibido = str(sinal.get("Ticker", "")).strip()
        fechamento_exibido = formatar_brl(sinal.get("Fechamento", ""))
        alvo_exibido = formatar_brl(sinal.get("Alvo_D1", ""))
        badge_status = "🔓 DESBLOQUEADO"
        cor_borda = "#00C853"
        estilo_blur = ""
    else:
        # Não envia os dados reais para o HTML antes do login
        ticker_exibido = "XXXX3"
        fechamento_exibido = "R$ XX,XX"
        alvo_exibido = "R$ XX,XX"
        badge_status = "🔒 ATIVO OCULTO"
        cor_borda = "#FFA000"
        estilo_blur = "filter: blur(6px); user-select: none; -webkit-user-select: none;"

    cor_direcao = "#00C853" if direcao.lower() == "compra" else "#FF5252"

    st.markdown(
        f"""
        <div style="
            border: 1px solid {cor_borda};
            border-radius: 12px;
            padding: 20px;
            background-color: rgba(255, 255, 255, 0.03);
            margin-bottom: 16px;
        ">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;">
                <span style="font-size: 0.9rem; opacity: 0.8;">📅 Pregão: <b>{data_sinal}</b></span>
                <span style="background-color: {cor_borda}22; color: {cor_borda}; padding: 4px 10px; border-radius: 20px; font-size: 0.8rem; font-weight: 700;">
                    {badge_status}
                </span>
            </div>
            <div style="margin-top: 12px; display: flex; align-items: baseline; gap: 14px; flex-wrap: wrap;">
                <span style="font-size: 2rem; font-weight: 800; letter-spacing: 1px; {estilo_blur}">
                    {ticker_exibido}
                </span>
                <span style="background-color: {cor_direcao}22; color: {cor_direcao}; padding: 4px 12px; border-radius: 6px; font-weight: 700; font-size: 0.95rem;">
                    {direcao.upper()}
                </span>
            </div>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-top: 16px;">
                <div>
                    <div style="font-size: 0.8rem; opacity: 0.7;">Taxa Histórica</div>
                    <div style="font-size: 1.2rem; font-weight: 700; color: #00C853;">{prob} <span style="font-size: 0.85rem; opacity: 0.8;">({acertos})</span></div>
                </div>
                <div>
                    <div style="font-size: 0.8rem; opacity: 0.7;">Variação Hoje</div>
                    <div style="font-size: 1.2rem; font-weight: 700;">{var_hoje}</div>
                </div>
                <div>
                    <div style="font-size: 0.8rem; opacity: 0.7;">Fechamento</div>
                    <div style="font-size: 1.2rem; font-weight: 700; {estilo_blur}">{fechamento_exibido}</div>
                </div>
                <div>
                    <div style="font-size: 0.8rem; opacity: 0.7;">Alvo Projetado (D+1)</div>
                    <div style="font-size: 1.2rem; font-weight: 700; color: #29B6F6; {estilo_blur}">{alvo_exibido}</div>
                </div>
            </div>
            <div style="margin-top: 16px; padding-top: 12px; border-top: 1px solid rgba(255,255,255,0.1); font-size: 0.92rem;">
                <b>🧠 Contexto IA:</b> {contexto}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def renderizar_banner_vip(usuario_email: str):
    msg_vip = (
        f"Olá! Já acessei o painel GNT ({usuario_email}) "
        f"e quero saber como desbloquear a lista COMPLETA dos ativos no plano VIP."
    )
    link_vip = f"https://t.me/{TELEGRAM_USER}?text={urllib.parse.quote(msg_vip)}"

    st.markdown(
        """
        <div style="
            border: 1px solid rgba(41, 182, 246, 0.45);
            border-radius: 12px;
            padding: 18px 20px;
            background: linear-gradient(90deg, rgba(41, 182, 246, 0.10), rgba(0, 200, 83, 0.08));
            margin-top: 8px;
            margin-bottom: 16px;
        ">
            <div style="font-size: 1.05rem; font-weight: 700; margin-bottom: 4px;">
                🚀 Quer receber todos os sinais do radar e o Top 10 de próximos aos critérios?
            </div>
            <div style="font-size: 0.92rem; opacity: 0.88;">
                O painel exibe o destaque do dia e o track record. A lista completa com todos os ativos selecionados é entregue direto no canal VIP para manter o app rápido e leve.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.link_button(
        "🔓 Desbloqueie o acesso para a lista COMPLETA dos ativos",
        url=link_vip,
        type="primary",
        use_container_width=True,
    )


def renderizar_inicie_jornada(usuario_email: str = "", mostrar_mentoria: bool = True):
    st.markdown("### 🧭 Inicie sua jornada — Como os sinais da GNT funcionam")
    st.caption(
        "Entenda o processo diário de leitura de mercado, definição de alvo e dimensionamento por lote."
    )

    c_etapa1, c_etapa2 = st.columns(2, gap="large")

    with c_etapa1:
        st.markdown("#### 1. Varredura e filtro diário")
        st.write(
            "Todos os dias, a GNT acompanha os preços, fechamentos e variações dos ativos na Bolsa, "
            "avaliando se houve algum catalisador/motivo forte por trás do movimento ou uma oscilação "
            "dentro da dinâmica habitual do mercado."
        )
        st.write(
            "A partir dessa leitura, o sistema destaca os ativos que aderem aos critérios definidos, "
            "organizando preço de fechamento de referência, tamanho da variação e sugestão de alvo para "
            "o próximo pregão."
        )

    with c_etapa2:
        st.markdown("#### 2. Exemplo prático e tamanho do lote")
        st.write(
            "Imagine um estudo ilustrativo com **Banco do Brasil (BBAS3)**: "
            "**Fechamento anterior em R$ 25,00** → **Alvo projetado para o pregão seguinte em R$ 26,00**."
        )
        st.write(
            "Caso o preço atinja o alvo, a diferença bruta por unidade é de **R$ 1,00**. "
            "Você ajusta o tamanho do lote conforme o seu capital e a sua gestão de risco:"
        )
        st.markdown(
            """
            * **100 unidades:** R$ 1,00 × 100 = **R$ 100,00**
            * **500 unidades:** R$ 1,00 × 500 = **R$ 500,00**
            """
        )
        st.caption(
            "Sempre dimensione sua posição de acordo com a gestão do seu capital e seu perfil de risco."
        )

    if mostrar_mentoria:
        identificacao = f" ({usuario_email})" if usuario_email else ""
        msg_mentoria = (
            f"Olá! Vi a seção 'Inicie sua jornada' no painel GNT{identificacao} "
            f"e gostaria de saber mais sobre a mentoria."
        )
        link_mentoria = f"https://t.me/{TELEGRAM_USER}?text={urllib.parse.quote(msg_mentoria)}"

        st.link_button(
            "🎓 Conheça e aplique para a Mentoria",
            url=link_mentoria,
            use_container_width=True,
        )


def renderizar_aba_vip(usuario_email: str):
    st.subheader("🎓 Área VIP — Conteúdos & Metodologia")

    st.warning(
        "⚠️ **AVISO IMPORTANTE — CONTEÚDO EXCLUSIVAMENTE EDUCACIONAL:** "
        "Todo o material, exemplos de execução, estudos estatísticos e simulações apresentados nesta aba "
        "têm caráter **estritamente educacional e informativo**. Nada aqui constitui recomendação de "
        "investimento, análise personalizada, call de compra/venda ou promessa de resultado futuro. "
        "Cada participante é responsável por suas próprias decisões e gestão de risco."
    )

    st.markdown("### 📘 Tutorial Inicial: Como Estruturar a Execução Antes da Abertura")
    st.caption("Exemplo prático de leitura e planejamento educacional para o pregão seguinte (D+1).")

    col_p1, col_p2, col_p3 = st.columns(3)

    with col_p1:
        st.markdown("#### 1. Pré-Pregão e Referência")
        st.write(
            "Antes da abertura do mercado, revise os dados do estudo do dia anterior: "
            "**direção**, **preço de referência/fechamento**, **probabilidade histórica** e **contexto**."
        )
        st.write(
            "Confirme se o tamanho do lote cabe no seu capital e na sua tolerância a oscilações."
        )

    with col_p2:
        st.markdown("#### 2. Posicionamento e Alvo")
        st.write(
            "Em um exemplo didático de **compra**, o aluno define previamente sua referência de entrada "
            "e o **alvo projetado (D+1)** com base no estudo, evitando decisões impulsivas nos primeiros minutos."
        )
        st.write(
            "Sempre verifique liquidez, spread e regras da sua corretora antes de enviar qualquer ordem."
        )

    with col_p3:
        st.markdown("#### 3. Gestão de Risco e Revisão")
        st.write(
            "Frequência histórica favorável não elimina a possibilidade de perda em operações isoladas. "
            "Defina limites claros de risco e registre seus próprios resultados para evoluir."
        )
        st.write(
            "Use este espaço como base de estudo — novos módulos e guias serão adicionados aqui aos poucos."
        )

    st.divider()
    renderizar_inicie_jornada(usuario_email=usuario_email, mostrar_mentoria=True)


def renderizar_track_record():
    st.subheader("📈 Track Record — Operações Executadas AO VIVO")
    st.info(
        "🔴 **Operações feitas AO VIVO:** os registros abaixo refletem operações acompanhadas/executadas ao vivo. "
        "Além das operações exibidas neste histórico, os **assinantes VIP** recebem a **lista completa de ativos** do radar."
    )

    df = carregar_dados("Operacoes").dropna(subset=["Ativo"])

    if df.empty:
        st.info("Nenhuma operação registrada na planilha ainda.")
        return

    # Limpeza numérica (trata vírgula decimal do formato brasileiro)
    for col in ["Qtd", "Preco_entrada", "Preco_saida"]:
        df[col] = (
            df[col]
            .astype(str)
            .str.replace("R$", "", regex=False)
            .str.replace(".", "", regex=False)
            .str.replace(",", ".", regex=False)
            .str.strip()
        )
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["Var_Decimal"] = df.apply(
        lambda r: (r["Preco_entrada"] - r["Preco_saida"]) / r["Preco_entrada"]
        if str(r["Direcao"]).strip().lower() == "venda"
        else (r["Preco_saida"] - r["Preco_entrada"]) / r["Preco_entrada"],
        axis=1,
    )
    df["Resultado_R$"] = df.apply(
        lambda r: (r["Preco_entrada"] - r["Preco_saida"]) * r["Qtd"]
        if str(r["Direcao"]).strip().lower() == "venda"
        else (r["Preco_saida"] - r["Preco_entrada"]) * r["Qtd"],
        axis=1,
    )
    df["Resultado_Tipo"] = df["Resultado_R$"].apply(
        lambda x: "Gain" if x > 0 else ("Loss" if x < 0 else "Zero")
    )

    # Filtros laterais interativos
    st.sidebar.header("Filtros & Simulador")
    direcao_filtro = st.sidebar.multiselect(
        "Direção da Operação",
        options=["Compra", "Venda"],
        default=["Compra", "Venda"],
    )
    lote_simulado = st.sidebar.number_input(
        "Simular Lote (nº de ações)",
        min_value=100,
        max_value=10000,
        value=100,
        step=100,
    )

    df_filtrado = df[df["Direcao"].isin(direcao_filtro)].copy()
    df_filtrado["Resultado_Simulado"] = df_filtrado.apply(
        lambda r: (r["Preco_entrada"] - r["Preco_saida"]) * lote_simulado
        if str(r["Direcao"]).strip().lower() == "venda"
        else (r["Preco_saida"] - r["Preco_entrada"]) * lote_simulado,
        axis=1,
    )

    # KPIs Principais
    total_ops = len(df_filtrado)
    gains = len(df_filtrado[df_filtrado["Resultado_Tipo"] == "Gain"])
    taxa_acerto = (gains / total_ops * 100) if total_ops > 0 else 0
    retorno_medio_pct = (df_filtrado["Var_Decimal"].mean() * 100) if total_ops > 0 else 0
    lucro_simulado_total = df_filtrado["Resultado_Simulado"].sum()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Operações Auditadas (AO VIVO)", f"{total_ops}")
    c2.metric("Taxa de Acerto", f"{taxa_acerto:.1f}%", f"{gains} Gains")
    c3.metric("Retorno Médio / Trade", f"{retorno_medio_pct:+.2f}%")
    c4.metric(f"Resultado ({lote_simulado} ações)", formatar_brl(lucro_simulado_total))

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
            labels={"Trade_Num": "Operação #", "Acumulado_R$": "Acumulado (R$)"},
        )
        st.plotly_chart(fig_curva, use_container_width=True)

    with col_g2:
        st.subheader("Proporção Gain vs. Loss")
        fig_pizza = px.pie(
            df_filtrado,
            names="Resultado_Tipo",
            hole=0.55,
            color="Resultado_Tipo",
            color_discrete_map={"Gain": "#00C853", "Loss": "#FF5252", "Zero": "#9E9E9E"},
        )
        st.plotly_chart(fig_pizza, use_container_width=True)

    # Tabela Detalhada
    st.subheader("Histórico Detalhado de Operações (AO VIVO)")
    tabela_exibicao = df_filtrado[
        [
            "Data",
            "Hora",
            "Ativo",
            "Direcao",
            "Preco_entrada",
            "Preco_saida",
            "Var_Decimal",
            "Resultado_Simulado",
            "Resultado_Tipo",
        ]
    ].copy()
    tabela_exibicao["Var_Decimal"] = tabela_exibicao["Var_Decimal"].map(lambda x: f"{x*100:+.2f}%")
    tabela_exibicao["Resultado_Simulado"] = tabela_exibicao["Resultado_Simulado"].map(formatar_brl)
    tabela_exibicao.columns = [
        "Data",
        "Hora",
        "Ativo",
        "Direção",
        "Entrada",
        "Saída",
        "Variação %",
        f"Resultado ({lote_simulado} un.)",
        "Status",
    ]
    st.dataframe(tabela_exibicao, use_container_width=True, hide_index=True)


def tela_publica():
    st.markdown("## 📊 GNT — Inteligência Estatística B3")
    st.caption("Estudos quantitativos diários de fechamento para abertura (D+1)")

    st.subheader("🎯 Sinal Destaque do Dia (Amostra Gratuita)")
    renderizar_card_sinal(desbloqueado=False)

    col_cadastro, col_login = st.columns(2, gap="large")

    with col_cadastro:
        st.markdown("### 🔓 Desbloquear Ativo do Dia")
        st.caption("Preencha seus dados para liberar o acesso gratuito pelo Telegram.")

        nome = st.text_input("Seu nome", placeholder="Ex.: João Silva")
        email_lead = st.text_input("Seu melhor e-mail", placeholder="joao@email.com")
        whatsapp = st.text_input("WhatsApp com DDD", placeholder="(11) 99999-9999")

        if nome.strip() and email_lead.strip() and whatsapp.strip():
            mensagem = (
                f"Olá! Quero desbloquear o Sinal do Dia no painel GNT.\n\n"
                f"• Nome: {nome.strip()}\n"
                f"• E-mail: {email_lead.strip()}\n"
                f"• WhatsApp: {whatsapp.strip()}"
            )
            texto_codificado = urllib.parse.quote(mensagem)
            link_telegram = f"https://t.me/{TELEGRAM_USER}?text={texto_codificado}"

            st.link_button(
                "📲 Solicitar Acesso no Telegram",
                url=link_telegram,
                type="primary",
                use_container_width=True,
            )
        else:
            st.button(
                "📲 Preencha os 3 campos acima para liberar o botão",
                disabled=True,
                use_container_width=True,
            )

    with col_login:
        st.markdown("### 🔐 Já tenho cadastro")
        st.caption("Entre com seu e-mail e senha liberados para ver o ativo e o painel.")

        with st.form("form_login"):
            email = st.text_input("E-mail cadastrado").strip().lower()
            senha = st.text_input("Senha", type="password").strip()
            entrar = st.form_submit_button("Entrar e Desbloquear", use_container_width=True)

            if entrar:
                try:
                    df_users = carregar_dados("Assinantes")
                    df_users["Email"] = df_users["Email"].astype(str).str.strip().str.lower()
                    df_users["Senha"] = df_users["Senha"].astype(str).str.strip()
                    df_users["Status"] = df_users["Status"].astype(str).str.strip().str.upper()

                    usuario = df_users[
                        (df_users["Email"] == email)
                        & (df_users["Senha"] == senha)
                        & (df_users["Status"] == "ATIVO")
                    ]

                    if not usuario.empty:
                        plano_val = "VIP"
                        if "Plano" in df_users.columns:
                            raw_plano = str(usuario.iloc[0].get("Plano", "VIP")).strip().upper()
                            if raw_plano in ["FREE", "VIP"]:
                                plano_val = raw_plano

                        st.session_state["autenticado"] = True
                        st.session_state["usuario_email"] = email
                        st.session_state["usuario_plano"] = plano_val
                        st.rerun()
                    else:
                        st.error("E-mail/senha inválidos ou acesso ainda não ativado.")
                except Exception as e:
                    st.error(f"Erro ao validar acesso: {e}")

    st.divider()
    renderizar_inicie_jornada(usuario_email="", mostrar_mentoria=False)


def painel_principal():
    email_logado = st.session_state.get("usuario_email", "")
    plano_logado = st.session_state.get("usuario_plano", "VIP")

    col_topo1, col_topo2 = st.columns([8, 1])
    with col_topo1:
        st.title("📊 GNT — Track Record & Inteligência B3")
        st.caption(f"Logado como: {email_logado} • Plano: {plano_logado} • Atualização automática")
    with col_topo2:
        if st.button("Sair"):
            st.session_state["autenticado"] = False
            st.session_state["usuario_plano"] = "VIP"
            st.rerun()

    if plano_logado == "VIP":
        aba_sinal, aba_vip, aba_track = st.tabs(
            ["🎯 Sinal do Dia", "🎓 VIP (Educacional)", "📈 Track Record"]
        )

        with aba_sinal:
            st.subheader("🎯 Sinal Destaque do Dia (Desbloqueado)")
            renderizar_card_sinal(desbloqueado=True)
            renderizar_banner_vip(email_logado)
            st.divider()
            renderizar_inicie_jornada(usuario_email=email_logado, mostrar_mentoria=True)

        with aba_vip:
            renderizar_aba_vip(usuario_email=email_logado)

        with aba_track:
            renderizar_track_record()
    else:
        st.subheader("🎯 Sinal Destaque do Dia (Desbloqueado)")
        renderizar_card_sinal(desbloqueado=True)
        renderizar_banner_vip(email_logado)
        st.divider()
        renderizar_inicie_jornada(usuario_email=email_logado, mostrar_mentoria=True)
        st.divider()
        renderizar_track_record()


if "autenticado" not in st.session_state:
    st.session_state["autenticado"] = False

if st.session_state["autenticado"]:
    painel_principal()
else:
    tela_publica()