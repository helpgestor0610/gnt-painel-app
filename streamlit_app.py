def painel_principal():
    col_topo1, col_topo2 = st.columns([8, 1])
    with col_topo1:
        st.title("📊 GNT — Track Record & Inteligência B3")
        st.caption(f"Logado como: {st.session_state.get('usuario_email', '')} • Atualização automática")
    with col_topo2:
        if st.button("Sair"):
            st.session_state["autenticado"] = False
            st.rerun()

    st.subheader("🎯 Sinal Destaque do Dia (Desbloqueado)")
    renderizar_card_sinal(desbloqueado=True)

    # Convite para o plano VIP / lista completa após o desbloqueio do sinal do dia
    msg_vip = (
        f"Olá! Já acessei o painel GNT ({st.session_state.get('usuario_email', '')}) "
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

    st.divider()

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
    c1.metric("Operações Auditadas", f"{total_ops}")
    c2.metric("Taxa de Acerto", f"{taxa_acerto:.1f}%", f"{gains} Gains")
    c3.metric("Retorno Médio / Trade", f"{retorno_medio_pct:+.2f}%")
    c4.metric(
        f"Resultado ({lote_simulado} ações)",
        f"R$ {lucro_simulado_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
    )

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
    st.subheader("Histórico Detalhado de Operações")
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
    tabela_exibicao["Resultado_Simulado"] = tabela_exibicao["Resultado_Simulado"].map(
        lambda x: f"R$ {x:,.2f}"
    )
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