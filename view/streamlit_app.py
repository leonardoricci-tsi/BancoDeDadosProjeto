from __future__ import annotations

from contextlib import contextmanager
from datetime import date
from typing import Any, Dict, List

import pandas as pd
import streamlit as st

try:  # Executando como parte do pacote
    from ..controller.categoria_controller import CategoriaController
    from ..controller.cliente_controller import ClienteController
    from ..controller.pagamento_controller import PagamentoController
    from ..controller.pedido_controller import PedidoController
    from ..controller.produto_controller import ProdutoController
    from ..database import initialize_database
except ImportError:  # Execução direta com streamlit run view/streamlit_app.py
    import sys
    from pathlib import Path

    BASE_DIR = Path(__file__).resolve().parents[1]
    if str(BASE_DIR) not in sys.path:
        sys.path.insert(0, str(BASE_DIR))

    from controller.categoria_controller import CategoriaController
    from controller.cliente_controller import ClienteController
    from controller.pagamento_controller import PagamentoController
    from controller.pedido_controller import PedidoController
    from controller.produto_controller import ProdutoController
    from database import initialize_database


categoria_controller = CategoriaController()
cliente_controller = ClienteController()
pedido_controller = PedidoController()
produto_controller = ProdutoController()
pagamento_controller = PagamentoController()


def _inject_styles() -> None:
    st.markdown(
        """
        <style>
            :root {
                --primary-500: #4f46e5;
                --primary-600: #4338ca;
                --accent-500: #a855f7;
                --surface-900: #0f172a;
                --surface-800: #111827;
                --surface-700: #1f2937;
            }
            .main .block-container {
                padding: 2.5rem 3rem;
                max-width: 1150px;
            }
            .page-header {
                background: linear-gradient(120deg, var(--primary-500), var(--accent-500));
                padding: 1.5rem 1.75rem;
                border-radius: 18px;
                color: #f8fafc;
                margin-bottom: 1.5rem;
                box-shadow: 0 18px 45px rgba(79, 70, 229, 0.25);
            }
            .page-header h1 {
                font-size: 1.9rem;
                margin: 0;
            }
            .page-header p {
                font-size: 0.95rem;
                margin: 0.35rem 0 0;
                opacity: 0.85;
            }
            .metric-card {
                background: var(--surface-900);
                border: 1px solid rgba(148, 163, 184, 0.15);
                border-radius: 16px;
                padding: 1rem 1.25rem;
                box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.03);
            }
            .metric-card h3 {
                text-transform: uppercase;
                letter-spacing: 0.08em;
                font-size: 0.7rem;
                margin: 0 0 0.25rem;
                color: #94a3b8;
            }
            .metric-card p {
                font-size: 1.7rem;
                font-weight: 600;
                color: #f1f5f9;
                margin: 0;
            }
            .metric-card span {
                display: block;
                margin-top: 0.35rem;
                font-size: 0.8rem;
                color: #64748b;
            }
            div[data-testid="column"] > div:has(.metric-card) {
                padding-right: 0.9rem;
            }
            div[data-testid="column"]:last-child > div:has(.metric-card) {
                padding-right: 0;
            }
            .metric-card {
                margin-bottom: 1.3rem;
            }
            .card-title {
                font-size: 1.05rem;
                font-weight: 600;
                color: #e2e8f0;
                margin-bottom: 0.4rem;
            }
            .card-description {
                font-size: 0.85rem;
                color: #94a3b8;
                margin-bottom: 0.75rem;
            }
            .form-card,
            .data-card {
                background: var(--surface-800);
                border: 1px solid rgba(148, 163, 184, 0.12);
                border-radius: 18px;
                padding: 1.25rem 1.4rem;
                margin-top: 0.5rem;
            }
            .data-card {
                background: var(--surface-900);
            }
            .data-card-title {
                font-size: 1rem;
                font-weight: 600;
                color: #e2e8f0;
                margin-bottom: 0.9rem;
            }
            .stTabs [role="tablist"] {
                gap: 0.6rem;
            }
            .stTabs [role="tab"] {
                padding: 0.55rem 1.25rem;
                border: 1px solid rgba(148, 163, 184, 0.16);
                border-radius: 1rem;
                background: var(--surface-800);
                transition: all 0.2s ease;
                margin-top: 0.7rem;
                margin-bottom: 0.2rem;
            }
            .stTabs [role="tab"][aria-selected="true"] {
                border-color: transparent;
                background: var(--primary-500);
                color: white;
                box-shadow: 0 12px 24px rgba(79, 70, 229, 0.25);
            }
            .stButton button,
            .stForm button {
                border-radius: 999px;
                padding: 0.45rem 1.7rem;
                font-weight: 600;
            }
            .stForm button[kind="primary"],
            .stButton button[kind="primary"] {
                background: linear-gradient(120deg, var(--primary-500), var(--primary-600));
                border: none;
            }
            .danger-button button {
                background: #dc2626 !important;
                color: white !important;
            }
            .stDataFrame [data-testid="StyledColumnSortBtn"] {
                color: var(--primary-500);
            }
            .stAlert {
                border-radius: 12px;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _queue_feedback(kind: str, message: str) -> None:
    st.session_state["pending_feedback"] = {"kind": kind, "message": message}


def _show_feedback(kind: str, message: str) -> None:
    renderers = {
        "success": st.success,
        "warning": st.warning,
        "error": st.error,
        "info": st.info,
    }
    icons = {
        "success": "✅",
        "warning": "⚠️",
        "error": "🛑",
        "info": "ℹ️",
    }
    renderers.get(kind, st.write)(message)
    toast = getattr(st, "toast", None)
    if toast:
        toast(message, icon=icons.get(kind, "ℹ️"))


def _page_header(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="page-header">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _format_number(value: float | int) -> str:
    if isinstance(value, float):
        return (
            f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        )
    return f"{int(value):,}".replace(",", ".")


def _stat_cards(cards: List[Dict[str, str]]) -> None:
    if not cards:
        return
    cols = st.columns(len(cards), gap="large")
    for col, card in zip(cols, cards):
        caption = card.get("caption", "")
        col.markdown(
            f"""
            <div class="metric-card">
                <h3>{card['title']}</h3>
                <p>{card['value']}</p>
                <span>{caption}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


@contextmanager
def _form_card(title: str, description: str | None = None):
    with st.container():
        st.markdown("<div class=\"form-card\">", unsafe_allow_html=True)
        st.markdown(f"<div class=\"card-title\">{title}</div>", unsafe_allow_html=True)
        if description:
            st.markdown(
                f"<p class=\"card-description\">{description}</p>", unsafe_allow_html=True
            )
        yield
        st.markdown("</div>", unsafe_allow_html=True)


@contextmanager
def _data_card(title: str):
    with st.container():
        st.markdown("<div class=\"data-card\">", unsafe_allow_html=True)
        st.markdown(
            f"<div class=\"data-card-title\">{title}</div>", unsafe_allow_html=True
        )
        yield
        st.markdown("</div>", unsafe_allow_html=True)


def _data_table(
    titulo: str,
    dados: list[Dict[str, Any]],
    *,
    search_fields: List[str] | None = None,
    csv_name: str | None = None,
    key: str | None = None,
    add_sequence: bool = True,
    sequence_label: str = "codigo",
) -> None:
    search_key = key or titulo
    safe_key = "".join(ch if ch.isalnum() else "_" for ch in search_key.lower())
    with _data_card(titulo):
        registros = dados
        campos_busca = list(search_fields) if search_fields else []
        if registros and add_sequence:
            registros = []
            for idx, linha in enumerate(dados, start=1):
                registro = dict(linha)
                registro[sequence_label] = idx
                registros.append(registro)
            campos_busca.append(sequence_label)
        if registros and campos_busca:
            query = st.text_input(
                "Buscar",
                key=f"{safe_key}_busca",
                placeholder="Digite para filtrar os resultados...",
            ).strip()
            if query:
                query_lower = query.lower()
                registros = [
                    linha
                    for linha in registros
                    if any(
                        query_lower in str(linha.get(campo, "")).lower()
                        for campo in campos_busca
                    )
                ]
        if registros:
            df = pd.DataFrame(registros)
            st.dataframe(df, use_container_width=True, hide_index=True)
            if csv_name:
                download_key = f"download_{safe_key}"
                st.download_button(
                    "Baixar tabela em CSV",
                    df.to_csv(index=False).encode("utf-8"),
                    file_name=csv_name,
                    mime="text/csv",
                    use_container_width=True,
                    key=download_key,
                )
        else:
            st.info("Nenhum registro encontrado.")


def _produto_label(produto: Dict[str, Any]) -> str:
    codigo = produto.get("id_produto")
    nome = produto.get("nome_produto", "Sem nome")
    categoria = produto.get("nome_categoria")
    try:
        codigo_int = int(codigo)
    except (TypeError, ValueError):
        codigo_int = 0
    categoria_suffix = f" · {categoria}" if categoria else ""
    return f"#{codigo_int:04d} · {nome}{categoria_suffix}"


def _parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


def _validate_required(campos: Dict[str, Any]) -> bool:
    faltando = [
        label
        for label, valor in campos.items()
        if valor is None
        or (isinstance(valor, str) and not valor.strip())
    ]
    if faltando:
        campos_formatados = ", ".join(faltando)
        _show_feedback("error", f"Preencha os campos obrigatórios: {campos_formatados}.")
        return False
    return True


def tela_categorias() -> None:
    categorias = categoria_controller.listar()
    _page_header("Categorias", "Organize as famílias de produtos e facilite a navegação no catálogo.")
    _stat_cards(
        [
            {
                "title": "Categorias",
                "value": str(len(categorias)),
                "caption": "Cadastradas no sistema",
            }
        ]
    )

    tab_create, tab_read, tab_update, tab_delete = st.tabs(
        ["Cadastrar", "Consultar", "Atualizar", "Remover"]
    )

    with tab_create:
        with _form_card(
            "Nova categoria",
            "CREATE - Crie agrupamentos para os produtos e mantenha o catálogo organizado.",
        ):
            with st.form("nova_categoria"):
                nome = st.text_input(
                    "Nome da Categoria", placeholder="Ex.: Bebidas, Higiene..."
                )
                submitted = st.form_submit_button(
                    "Adicionar categoria", use_container_width=True
                )
                if submitted:
                    if _validate_required({"Nome da categoria": nome}):
                        sucesso, mensagem = categoria_controller.criar(nome.strip())
                        if sucesso:
                            _queue_feedback("success", mensagem)
                            st.rerun()
                        else:
                            _show_feedback("error", mensagem)

    with tab_read:
        with _form_card("Consultar", "READ - Filtre, visualize e exporte."):
            nomes_categorias = sorted({c["nome_categoria"] for c in categorias})
            filtro_categoria = st.selectbox(
                "Filtrar por categoria",
                ["Todas"] + nomes_categorias,
                key="categorias_filtro",
            )
            categorias_filtradas = (
                [c for c in categorias if c["nome_categoria"] == filtro_categoria]
                if filtro_categoria != "Todas"
                else categorias
            )
            _data_table(
                "Categorias cadastradas",
                categorias_filtradas,
                search_fields=["nome_categoria"],
                csv_name="categorias.csv",
                key="categorias",
            )

    with tab_update:
        if not categorias:
            st.info("Cadastre categorias para atualizá-las.")
        else:
            idx = st.selectbox(
                "Passo 1 · Escolha a categoria",
                list(range(len(categorias))),
                format_func=lambda i: categorias[i]["nome_categoria"],
                key="categoria_update_select",
            )
            categoria_atual = categorias[idx]
            with _data_card("Resumo rápido"):
                st.metric("Nome", categoria_atual["nome_categoria"])
                st.caption(f"ID interno: {categoria_atual['id_categoria']}")

            with _form_card("Passo 2 · Atualize", "UPDATE - Renomeie a categoria selecionada."):
                with st.form("gestao_categoria_update"):
                    novo_nome = st.text_input("Novo nome", value=categoria_atual["nome_categoria"])
                    atualizar = st.form_submit_button(
                        "Salvar alterações", use_container_width=True
                    )
                    if atualizar:
                        if _validate_required({"Novo nome": novo_nome}):
                            sucesso, mensagem = categoria_controller.atualizar(
                                categoria_atual["id_categoria"], novo_nome.strip()
                            )
                            if sucesso:
                                _queue_feedback("success", mensagem)
                                st.rerun()
                            else:
                                _show_feedback("error", mensagem)

    with tab_delete:
        if not categorias:
            st.info("Cadastre categorias para removê-las.")
        else:
            opcoes = [c["nome_categoria"] for c in categorias]
            with _form_card(
                "Remover",
                "DELETE - Elimine categorias que não são mais utilizadas.",
            ):
                with st.form("gestao_categoria_delete"):
                    idx = st.selectbox(
                        "Categoria",
                        list(range(len(opcoes))),
                        format_func=lambda i: opcoes[i],
                        key="categoria_delete_select",
                    )
                    remover = st.form_submit_button(
                        "Excluir categoria", use_container_width=True
                    )
                    if remover:
                        sucesso, mensagem = categoria_controller.excluir(
                            categorias[idx]["id_categoria"]
                        )
                        if sucesso:
                            _queue_feedback("warning", mensagem)
                            st.rerun()
                        else:
                            _show_feedback("error", mensagem)


def tela_produtos() -> None:
    produtos = produto_controller.listar(incluir_categoria=True)
    produtos_por_id = {p["id_produto"]: p for p in produtos}
    categorias = categoria_controller.listar()
    estoque_total = sum(int(produto.get("estoque", 0)) for produto in produtos)
    valor_potencial = sum(
        float(produto.get("preco", 0.0)) * int(produto.get("estoque", 0)) for produto in produtos
    )

    _page_header("Produtos", "Controle o catálogo, acompanhe preços e cuide do nível de estoque.")
    _stat_cards(
        [
            {
                "title": "Produtos",
                "value": str(len(produtos)),
                "caption": "Itens cadastrados",
            },
            {
                "title": "Estoque",
                "value": _format_number(estoque_total),
                "caption": "Quantidade disponível",
            },
            {
                "title": "Valor potencial",
                "value": f"R$ {_format_number(valor_potencial)}",
                "caption": "Estoque x preço",
            },
        ]
    )

    tab_create, tab_read, tab_update, tab_delete = st.tabs(
        ["Cadastrar", "Consultar", "Atualizar", "Remover"]
    )

    with tab_create:
        if not categorias:
            st.warning("Cadastre categorias antes de incluir produtos.")
        else:
            categoria_opcoes = {c["nome_categoria"]: c["id_categoria"] for c in categorias}
            with _form_card(
                "Novo produto",
                "CREATE - Informe os detalhes do item e relacione-o a uma categoria.",
            ):
                with st.form("novo_produto"):
                    nome = st.text_input("Nome do Produto")
                    descricao = st.text_area("Descrição")
                    preco = st.number_input("Preço", min_value=0.0, step=0.1, format="%.2f")
                    estoque = st.number_input("Estoque", min_value=0, step=1)
                    categoria_nome = st.selectbox("Categoria", list(categoria_opcoes.keys()))
                    submitted = st.form_submit_button(
                        "Salvar produto", use_container_width=True
                    )
                    if submitted:
                        if _validate_required({"Nome do produto": nome}):
                            dados = {
                                "nome_produto": nome.strip(),
                                "descricao": descricao.strip(),
                                "preco": preco,
                                "estoque": estoque,
                                "id_categoria": categoria_opcoes[categoria_nome],
                            }
                            sucesso, mensagem = produto_controller.criar(dados)
                            if sucesso:
                                _queue_feedback("success", mensagem)
                                st.rerun()
                            else:
                                _show_feedback("error", mensagem)

    with tab_read:
        with _form_card(
            "Consultar",
            "READ - Visualize, filtre e exporte o catálogo de produtos.",
        ):
            categorias_nomes = sorted({p["nome_categoria"] for p in produtos})
            col_filtro, _ = st.columns((1, 1))
            categoria_selecionada = col_filtro.selectbox(
                "Filtrar por categoria",
                ["Todas"] + categorias_nomes,
                key="produto_consulta_categoria",
            )
            produtos_filtrados = (
                [
                    produto
                    for produto in produtos
                    if produto.get("nome_categoria") == categoria_selecionada
                ]
                if categoria_selecionada != "Todas"
                else produtos
            )
            _data_table(
                "Catálogo de produtos",
                produtos_filtrados,
                search_fields=["nome_produto", "nome_categoria", "descricao"],
                csv_name="produtos.csv",
                key="produtos",
            )

    with tab_update:
        if not produtos or not categorias:
            st.info("Cadastre produtos e categorias para atualizá-los.")
        else:
            categoria_opcoes = {c["nome_categoria"]: c["id_categoria"] for c in categorias}
            produto_ids = [p["id_produto"] for p in produtos]

            selecionado_id = st.selectbox(
                "Passo 1 · Escolha o produto",
                produto_ids,
                key="produto_update_select",
                format_func=lambda pid: _produto_label(produtos_por_id[pid]),
            )
            registro = produtos_por_id[selecionado_id]

            with _data_card("Resumo rápido"):
                col_a, col_b, col_c = st.columns(3)
                col_a.metric("Nome", registro.get("nome_produto", "-"))
                col_b.metric("Categoria", next(
                    (nome for nome, cid in categoria_opcoes.items() if cid == registro.get("id_categoria")),
                    "-",
                ))
                col_c.metric("Preço", f"R$ {_format_number(float(registro.get('preco', 0.0)))}")
                st.caption(f"Estoque atual: {registro.get('estoque', 0)} unidades")

            with _form_card(
                "Passo 2 · Atualize dados",
                "UPDATE - Ajuste preços, estoque e vínculos de categoria.",
            ):
                with st.form("editar_produto"):
                    novo_nome = st.text_input("Nome", value=registro["nome_produto"])
                    nova_desc = st.text_area("Descrição", value=registro.get("descricao", ""))
                    novo_preco = st.number_input(
                        "Preço",
                        min_value=0.0,
                        step=0.1,
                        format="%.2f",
                        value=float(registro.get("preco", 0.0)),
                    )
                    novo_estoque = st.number_input(
                        "Estoque",
                        min_value=0,
                        step=1,
                        value=int(registro.get("estoque", 0)),
                    )
                    categoria_valores = list(categoria_opcoes.values())
                    try:
                        categoria_idx = categoria_valores.index(registro["id_categoria"])
                    except ValueError:
                        categoria_idx = 0
                    nova_categoria = st.selectbox(
                        "Categoria",
                        list(categoria_opcoes.keys()),
                        index=categoria_idx,
                    )
                    atualizar = st.form_submit_button(
                        "Salvar alterações", use_container_width=True
                    )
                    if atualizar:
                        if _validate_required({"Nome": novo_nome}):
                            dados_atualizados = {
                                "nome_produto": novo_nome.strip(),
                                "descricao": nova_desc.strip(),
                                "preco": novo_preco,
                                "estoque": novo_estoque,
                                "id_categoria": categoria_opcoes[nova_categoria],
                            }
                            sucesso, mensagem = produto_controller.atualizar(
                                registro["id_produto"], dados_atualizados
                            )
                            if sucesso:
                                _queue_feedback("success", mensagem)
                                st.rerun()
                            else:
                                _show_feedback("error", mensagem)

    with tab_delete:
        if not produtos:
            st.info("Cadastre produtos para removê-los.")
        else:
            with _form_card("Remover", "DELETE - Exclua um item do catálogo."):
                with st.form("remover_produto"):
                    produto_ids = [p["id_produto"] for p in produtos]
                    selecionado_id = st.selectbox(
                        "Produto",
                        produto_ids,
                        key="produto_delete_select",
                        format_func=lambda pid: _produto_label(produtos_por_id[pid]),
                    )
                    remover = st.form_submit_button(
                        "Excluir produto", use_container_width=True
                    )
                    if remover:
                        sucesso, mensagem = produto_controller.excluir(
                            selecionado_id
                        )
                        if sucesso:
                            _queue_feedback("warning", mensagem)
                            st.rerun()
                        else:
                            _show_feedback("error", mensagem)


def tela_clientes() -> None:
    clientes = cliente_controller.listar()
    hoje = date.today()
    novos_mes = 0
    for cliente in clientes:
        cadastro = _parse_date(cliente.get("data_cadastro"))
        if cadastro and cadastro.year == hoje.year and cadastro.month == hoje.month:
            novos_mes += 1

    contatos = sum(1 for cliente in clientes if cliente.get("telefone"))

    _page_header("Clientes", "Centralize cadastros, acompanhe contatos e mantenha o relacionamento ativo.")
    _stat_cards(
        [
            {
                "title": "Clientes",
                "value": str(len(clientes)),
                "caption": "Registros ativos",
            },
            {
                "title": "Novos no mês",
                "value": str(novos_mes),
                "caption": hoje.strftime("%m/%Y"),
            },
            {
                "title": "Com telefone",
                "value": str(contatos),
                "caption": "Contato direto",
            },
        ]
    )

    aba_create, aba_read, aba_update, aba_delete = st.tabs(
        ["Cadastrar", "Consultar", "Atualizar", "Remover"]
    )

    with aba_create:
        with _form_card("Cadastrar", "CREATE - Adicione novos clientes."):
            with st.form("novo_cliente"):
                nome = st.text_input("Nome", placeholder="Nome completo")
                email = st.text_input("Email", placeholder="email@exemplo.com")
                cpf = st.text_input("CPF")
                telefone = st.text_input("Telefone")
                endereco = st.text_area("Endereço")
                data_cadastro = st.date_input("Data de cadastro", value=date.today())
                submitted = st.form_submit_button(
                    "Salvar cliente", use_container_width=True
                )
                if submitted:
                    if _validate_required({"Nome": nome, "Email": email, "CPF": cpf}):
                        dados = {
                            "nome": nome.strip(),
                            "email": email.strip(),
                            "cpf": cpf.strip(),
                            "telefone": telefone.strip(),
                            "endereco": endereco.strip(),
                            "data_cadastro": data_cadastro.isoformat(),
                        }
                        sucesso, mensagem = cliente_controller.criar(dados)
                        if sucesso:
                            _queue_feedback("success", mensagem)
                            st.rerun()
                        else:
                            _show_feedback("error", mensagem)

    with aba_read:
        with _form_card("Consultar", "READ - Filtre, visualize e exporte."):
            filtro_contato = st.selectbox(
                "Filtrar por contato",
                ["Todos", "Com telefone", "Sem telefone"],
                key="clientes_filtro",
            )
            clientes_filtrados = clientes
            if filtro_contato == "Com telefone":
                clientes_filtrados = [c for c in clientes if c.get("telefone")]
            elif filtro_contato == "Sem telefone":
                clientes_filtrados = [c for c in clientes if not c.get("telefone")]
            _data_table(
                "Listagem completa",
                clientes_filtrados,
                search_fields=["nome", "email", "cpf", "telefone"],
                csv_name="clientes.csv",
                key="clientes",
            )

    with aba_update:
        if not clientes:
            st.info("Cadastre clientes para atualizá-los.")
        else:
            opcoes = {f"{c['nome']} ({c['email']})": c for c in clientes}
            selecionado = st.selectbox(
                "Passo 1 · Escolha o cliente",
                list(opcoes.keys()),
                key="cliente_edicao_select",
            )
            registro = opcoes[selecionado]
            with _data_card("Resumo rápido"):
                col_a, col_b, col_c = st.columns(3)
                col_a.metric("Nome", registro.get("nome", "-"))
                col_b.metric("Email", registro.get("email", "-"))
                col_c.metric("Telefone", registro.get("telefone", "-"))
                st.caption(
                    f"Cadastro em: {registro.get('data_cadastro', '-')[:10]} · CPF: {registro.get('cpf')}"
                )

            with _form_card("Passo 2 · Atualize dados", "UPDATE - Ajuste as informações necessárias."):
                with st.form("editar_cliente"):
                    novo_nome = st.text_input("Nome", value=registro["nome"])
                    novo_email = st.text_input("Email", value=registro["email"])
                    novo_cpf = st.text_input("CPF", value=registro["cpf"])
                    col_tel, col_data = st.columns(2)
                    novo_telefone = col_tel.text_input(
                        "Telefone", value=registro.get("telefone", "")
                    )
                    data_atual = _parse_date(registro.get("data_cadastro")) or date.today()
                    nova_data = col_data.date_input("Data de cadastro", value=data_atual)
                    novo_endereco = st.text_area(
                        "Endereço", value=registro.get("endereco", "")
                    )
                    atualizar = st.form_submit_button(
                        "Salvar alterações", use_container_width=True
                    )
                    if atualizar:
                        if _validate_required(
                            {"Nome": novo_nome, "Email": novo_email, "CPF": novo_cpf}
                        ):
                            dados_atualizados = {
                                "nome": novo_nome.strip(),
                                "email": novo_email.strip(),
                                "cpf": novo_cpf.strip(),
                                "telefone": novo_telefone.strip(),
                                "endereco": novo_endereco.strip(),
                                "data_cadastro": nova_data.isoformat(),
                            }
                            sucesso, mensagem = cliente_controller.atualizar(
                                registro["id_cliente"], dados_atualizados
                            )
                            if sucesso:
                                _queue_feedback("success", mensagem)
                                st.rerun()
                            else:
                                _show_feedback("error", mensagem)

    with aba_delete:
        if not clientes:
            st.info("Cadastre clientes para removê-los.")
        else:
            opcoes = {f"{c['nome']} ({c['email']})": c for c in clientes}
            with _form_card("Remover", "DELETE - Exclua um cliente do cadastro."):
                with st.form("remover_cliente"):
                    selecionado_rm = st.selectbox(
                        "Cliente para remover",
                        list(opcoes.keys()),
                        key="cliente_remove_select",
                    )
                    confirmar_nome = st.text_input(
                        "Digite o nome para confirmar",
                        placeholder=opcoes[selecionado_rm]["nome"],
                    )
                    remover = st.form_submit_button(
                        "Excluir cliente", use_container_width=True
                    )
                    if remover:
                        alvo = opcoes[selecionado_rm]
                        if confirmar_nome.strip().lower() != alvo["nome"].lower():
                            _show_feedback(
                                "warning",
                                "Confirme o nome exatamente como cadastrado antes de remover.",
                            )
                        else:
                            sucesso, mensagem = cliente_controller.excluir(
                                alvo["id_cliente"]
                            )
                            if sucesso:
                                _queue_feedback("warning", mensagem)
                                st.rerun()
                            else:
                                _show_feedback("error", mensagem)


def tela_pedidos() -> None:
    pedidos = pedido_controller.listar()
    pendentes = sum(
        1
        for pedido in pedidos
        if any(token in str(pedido.get("status", "")).lower() for token in ("abert", "pend"))
    )
    ultima_data = max((_parse_date(p.get("data_pedido")) for p in pedidos), default=None)
    totais_cache = pedido_controller.totais_por_pedido()

    _page_header("Pedidos", "Registre vendas, acompanhe o andamento e administre os itens de cada pedido.")
    _stat_cards(
        [
            {
                "title": "Pedidos",
                "value": str(len(pedidos)),
                "caption": "Total cadastrados",
            },
            {
                "title": "Pendentes",
                "value": str(pendentes),
                "caption": "Aguardando conclusão",
            },
            {
                "title": "Última venda",
                "value": ultima_data.strftime("%d/%m/%Y") if ultima_data else "-",
                "caption": "Data do pedido mais recente",
            },
        ]
    )

    tab_options = ["Cadastrar", "Consultar", "Itens", "Status/Remover"]
    tab_create, tab_read, tab_items, tab_status = st.tabs(tab_options)

    with tab_create:
        clientes = cliente_controller.listar()
        with _form_card(
            "Registrar pedido",
            "CREATE - Associe o cliente, defina a data e o status inicial.",
        ):
            if not clientes:
                st.warning("Cadastre clientes antes de criar pedidos.")
            else:
                opcoes_clientes = {c["nome"]: c["id_cliente"] for c in clientes}
                with st.form("novo_pedido"):
                    cliente_nome = st.selectbox(
                        "Cliente",
                        list(opcoes_clientes.keys()),
                        key="pedido_novo_cliente",
                    )
                    col_data, col_status = st.columns(2)
                    data_pedido = col_data.date_input(
                        "Data do pedido", value=date.today()
                    )
                    status = col_status.selectbox(
                        "Status inicial",
                        [
                            "Em aberto",
                            "Em preparação",
                            "Em transporte",
                            "Concluído",
                            "Cancelado",
                            "Pendente",
                        ],
                    )
                    observacoes = st.text_area(
                        "Observações (opcional)",
                        placeholder="Notas internas, preferências do cliente, etc.",
                    )
                    submit = st.form_submit_button(
                        "Criar pedido", use_container_width=True
                    )
                    if submit:
                        dados = {
                            "id_cliente": opcoes_clientes[cliente_nome],
                            "data_pedido": data_pedido.isoformat(),
                            "status": status,
                        }
                        sucesso, mensagem, pedido_id = pedido_controller.criar(dados)
                        if sucesso:
                            st.session_state["pedido_observacoes"] = observacoes or ""
                            _queue_feedback("success", f"{mensagem} ID: {pedido_id}")
                            st.rerun()
                        else:
                            _show_feedback("error", mensagem)

    with tab_read:
        with _form_card(
            "Pedidos cadastrados",
            "READ - Visualize, filtre e exporte os pedidos.",
        ):
            opcoes_status = sorted({p["status"] for p in pedidos})
            filtro_status = st.selectbox(
                "Filtrar por status",
                ["Todos"] + opcoes_status,
                key="pedidos_filtro_status",
            )
            pedidos_filtrados = (
                [p for p in pedidos if p["status"] == filtro_status]
                if filtro_status != "Todos"
                else pedidos
            )
            _data_table(
                "Pedidos cadastrados",
                pedidos_filtrados,
                search_fields=["id_pedido", "nome_cliente", "status", "data_pedido"],
                csv_name="pedidos.csv",
                key="pedidos_itens",
            )
        pedidos_disponiveis = pedidos_filtrados
        with _form_card("Resumo geral", "Visão rápida dos pedidos cadastrados."):
            total_clientes = len({p["id_cliente"] for p in pedidos_disponiveis})
            valor_estimado = sum(
                totais_cache.get(p["id_pedido"], {}).get("total_valor", 0.0)
                for p in pedidos_disponiveis
            )
            col_total, col_clientes, col_valor = st.columns(3)
            col_total.metric("Pedidos", str(len(pedidos_disponiveis)))
            col_clientes.metric("Clientes atendidos", str(total_clientes))
            col_valor.metric("Valor estimado", f"R$ {_format_number(valor_estimado)}")

    with tab_items:
        if not pedidos:
            st.info("Cadastre um pedido para gerenciar itens.")
        else:
            produtos = produto_controller.listar()
            if not produtos:
                st.warning("Cadastre produtos para adicionar aos pedidos.")
            else:
                opcoes_pedidos = {
                    f"Pedido {p['id_pedido']} · {p['nome_cliente']}": p for p in pedidos
                }

                with _form_card(
                    "Passo 1 · Escolha o pedido",
                    "Selecione o pedido que receberá os itens",
                ):
                    pedido_label = st.selectbox(
                        "Pedido",
                        list(opcoes_pedidos.keys()),
                        key="pedido_itens_select",
                    )

                pedido_atual = opcoes_pedidos[pedido_label]
                pedido_id = pedido_atual["id_pedido"]
                itens = pedido_controller.listar_itens(pedido_id)
                total_pedido = totais_cache.get(pedido_id, {}).get("total_valor", 0.0)
                total_itens = int(totais_cache.get(pedido_id, {}).get("total_itens", 0))

                with _data_card("Passo 2 · Resumo do pedido"):
                    col_a, col_b, col_c = st.columns(3)
                    col_a.metric("Cliente", pedido_atual.get("nome_cliente", "-"))
                    col_b.metric("Itens", str(total_itens))
                    col_c.metric("Total estimado", f"R$ {_format_number(total_pedido)}")
                    st.caption(
                        f"Status atual: :blue[{pedido_atual.get('status', 'Sem status')}]"
                    )

                with _form_card(
                    "Passo 3 · Itens atuais",
                    "Leia e exporte a lista de itens",
                ):
                    _data_table(
                        "Itens do pedido",
                        itens,
                        search_fields=["nome_produto"],
                        csv_name=f"pedido_{pedido_id}_itens.csv",
                        key=f"itens_{pedido_id}",
                    )

                col_add, col_remove = st.columns(2)

                with col_add:
                    with _form_card(
                        "Passo 4 · Adicionar item",
                        "Selecione o produto e informe a quantidade (o preço segue o catálogo).",
                    ):
                        produtos_por_id_local = {p["id_produto"]: p for p in produtos}
                        lista_produto_ids = [p["id_produto"] for p in produtos]
                        with st.form("novo_item"):
                            produto_id = st.selectbox(
                                "Produto",
                                lista_produto_ids,
                                key="pedido_item_produto",
                                format_func=lambda pid: _produto_label(produtos_por_id_local[pid]),
                            )
                            quantidade = st.number_input(
                                "Quantidade",
                                min_value=1,
                                step=1,
                                key="pedido_item_quantidade",
                            )
                            produto = produtos_por_id_local[produto_id]
                            preco_catalogo = float(produto["preco"])
                            st.caption(
                                f"Preço unitário (catálogo): R$ {_format_number(preco_catalogo)}"
                            )
                            adicionar = st.form_submit_button(
                                "Adicionar item", use_container_width=True
                            )
                            if adicionar:
                                sucesso, mensagem = pedido_controller.adicionar_item(
                                    pedido_id=pedido_id,
                                    id_produto=produto_id,
                                    quantidade=int(quantidade),
                                    preco_unitario=preco_catalogo,
                                )
                                if sucesso:
                                    _queue_feedback("success", mensagem)
                                    st.rerun()
                                else:
                                    _show_feedback("error", mensagem)

                with col_remove:
                    if itens:
                        with _form_card(
                            "Passo 5 · Remover item",
                            "Selecione o item que deseja desfazer.",
                        ):
                            opcoes_itens = {
                                f"Item {item['id_item']} · {item['nome_produto']}": item
                                for item in itens
                            }
                            with st.form("remover_item"):
                                item_label = st.selectbox(
                                    "Item",
                                    list(opcoes_itens.keys()),
                                    key="pedido_item_remover",
                                )
                                remover_item = st.form_submit_button(
                                    "Remover do pedido", use_container_width=True
                                )
                                if remover_item:
                                    sucesso, mensagem = pedido_controller.remover_item(
                                        opcoes_itens[item_label]["id_item"]
                                    )
                                    if sucesso:
                                        _queue_feedback("warning", mensagem)
                                        st.rerun()
                                    else:
                                        _show_feedback("error", mensagem)
                    else:
                        st.info("Adicione itens para habilitar a remoção.")

    with tab_status:
        if not pedidos:
            st.info("Cadastre pedidos para alterar status ou removê-los.")
        else:
            opcoes_status_pedidos = {
                f"Pedido {p['id_pedido']} · {p['nome_cliente']}": p for p in pedidos
            }
            pedido_label_status = st.selectbox(
                "Selecione o pedido",
                list(opcoes_status_pedidos.keys()),
                key="pedido_status_select",
            )
            pedido_status = opcoes_status_pedidos[pedido_label_status]
            pedido_id_status = pedido_status["id_pedido"]
            status_atual = str(pedido_status.get("status", ""))
            opcoes_status = [
                "Em aberto",
                "Em preparação",
                "Em transporte",
                "Concluído",
                "Cancelado",
                "Pendente",
            ]
            if status_atual and status_atual not in opcoes_status:
                opcoes_status.insert(0, status_atual)
            with _form_card(
                "Atualizar status", "UPDATE - Mantenha o andamento do pedido em dia."
            ):
                with st.form("status_pedido_abas"):
                    novo_status = st.selectbox(
                        "Status do pedido",
                        opcoes_status,
                        index=opcoes_status.index(status_atual)
                        if status_atual in opcoes_status
                        else 0,
                    )
                    salvar_status = st.form_submit_button(
                        "Salvar status", use_container_width=True
                    )
                    if salvar_status:
                        sucesso, mensagem = pedido_controller.atualizar_status(
                            pedido_id_status, novo_status
                        )
                        if sucesso:
                            _queue_feedback("success", mensagem)
                            st.rerun()
                        else:
                            _show_feedback("error", mensagem)
            with _form_card("Remover pedido", "DELETE - Exclua o pedido selecionado."):
                remover_pedido = st.button(
                    "Excluir pedido",
                    key="pedido_status_delete",
                    use_container_width=True,
                )
                if remover_pedido:
                    sucesso, mensagem = pedido_controller.excluir(pedido_id_status)
                    if sucesso:
                        _queue_feedback("warning", mensagem)
                        st.rerun()
                    else:
                        _show_feedback("error", mensagem)


def tela_pagamentos() -> None:
    pagamentos = pagamento_controller.listar()
    total_pago = sum(float(pg.get("valor_pago", 0.0)) for pg in pagamentos)

    _page_header("Pagamentos", "Registre recebimentos, acompanhe formas de pagamento e status.")
    _stat_cards(
        [
            {
                "title": "Pagamentos",
                "value": str(len(pagamentos)),
                "caption": "Registros totais",
            },
            {
                "title": "Valor recebido",
                "value": f"R$ {_format_number(total_pago)}",
                "caption": "Somatório de pagamentos",
            },
        ]
    )

    tab_options = ["Registrar", "Consultar", "Atualizar", "Remover"]
    tab_create, tab_read, tab_update, tab_delete = st.tabs(tab_options)
    pedidos = pedido_controller.listar()
    if not pedidos:
        with tab_create:
            st.warning("Cadastre pedidos antes de gerenciar pagamentos.")
        with tab_read:
            st.info("Sem pedidos cadastrados para vincular pagamentos.")
        with tab_update:
            st.info("Sem pedidos cadastrados.")
        with tab_delete:
            st.info("Sem pedidos cadastrados.")
        return

    opcoes_pedidos = {
        f"Pedido {p['id_pedido']} · {p['nome_cliente']}": p["id_pedido"] for p in pedidos
    }
    pagamentos_por_pedido = {pg["id_pedido"]: pg for pg in pagamentos}

    with tab_create:
        with _form_card(
            "Novo pagamento",
            "CREATE - Registre valores, forma de pagamento e situação do recebimento.",
        ):
            pedido_label = st.selectbox(
                "Pedido",
                list(opcoes_pedidos.keys()),
                key="pagamento_pedido_select",
            )
            pedido_selecionado = opcoes_pedidos[pedido_label]
            total_sugerido = pedido_controller.calcular_total_pedido(pedido_selecionado)
            pagamento_existente = pagamentos_por_pedido.get(pedido_selecionado)

            valor_default = (
                float(pagamento_existente.get("valor_pago", 0.0))
                if pagamento_existente
                else float(total_sugerido)
            )
            forma_opcoes = ["Dinheiro", "Cartão", "Pix", "Boleto", "Outro"]
            forma_padrao = (
                pagamento_existente.get("forma_pagamento")
                if pagamento_existente
                else "Dinheiro"
            )
            forma_index = (
                forma_opcoes.index(forma_padrao)
                if forma_padrao in forma_opcoes
                else forma_opcoes.index("Outro")
            )

            data_padrao = (
                _parse_date(pagamento_existente.get("data_pagamento"))
                if pagamento_existente
                else None
            ) or date.today()
            status_opcoes = ["Pago", "Pendente", "Cancelado"]
            status_padrao = (
                pagamento_existente.get("status_pagamento")
                if pagamento_existente
                else "Pago"
            )
            status_index = (
                status_opcoes.index(status_padrao)
                if status_padrao in status_opcoes
                else 0
            )

            if pagamento_existente:
                st.info(
                    f"Pagamento atual: R$ {_format_number(valor_default)} · "
                    f"{forma_padrao} · {status_padrao} em {data_padrao.strftime('%d/%m/%Y')}"
                )

            state_prefix = "novo_pagamento"
            valor_key = f"{state_prefix}_valor"
            forma_key = f"{state_prefix}_forma"
            data_key = f"{state_prefix}_data"
            status_key = f"{state_prefix}_status"
            pedido_state_key = f"{state_prefix}_pedido"

            if st.session_state.get(pedido_state_key) != pedido_selecionado:
                st.session_state[pedido_state_key] = pedido_selecionado
                st.session_state[valor_key] = valor_default
                st.session_state[forma_key] = forma_padrao
                st.session_state[data_key] = data_padrao
                st.session_state[status_key] = status_padrao

            st.session_state.setdefault(valor_key, valor_default)
            st.session_state.setdefault(forma_key, forma_padrao)
            st.session_state.setdefault(data_key, data_padrao)
            st.session_state.setdefault(status_key, status_padrao)

            with st.form("novo_pagamento"):
                valor = st.number_input(
                    "Valor pago",
                    min_value=0.0,
                    step=0.1,
                    format="%.2f",
                    value=st.session_state[valor_key],
                    key=valor_key,
                )
                forma_atual = st.session_state.get(forma_key, forma_padrao)
                forma_index = (
                    forma_opcoes.index(forma_atual)
                    if forma_atual in forma_opcoes
                    else forma_opcoes.index("Outro")
                )
                forma = st.selectbox(
                    "Forma de pagamento",
                    forma_opcoes,
                    index=forma_index,
                    key=forma_key,
                )
                data_pagamento = st.date_input(
                    "Data do pagamento",
                    value=st.session_state[data_key],
                    key=data_key,
                )
                status_atual = st.session_state.get(status_key, status_padrao)
                status_index = (
                    status_opcoes.index(status_atual)
                    if status_atual in status_opcoes
                    else 0
                )
                status = st.selectbox(
                    "Status do pagamento",
                    status_opcoes,
                    index=status_index,
                    key=status_key,
                )
                registrar = st.form_submit_button(
                    "Registrar pagamento", use_container_width=True
                )
                if registrar:
                    if valor <= 0:
                        _show_feedback("warning", "Informe um valor de pagamento maior que zero.")
                    else:
                        dados = {
                            "id_pedido": pedido_selecionado,
                            "valor_pago": valor,
                            "forma_pagamento": forma,
                            "data_pagamento": data_pagamento.isoformat(),
                            "status_pagamento": status,
                        }
                        sucesso, mensagem = pagamento_controller.criar(dados)
                        if sucesso:
                            for key in (
                                valor_key,
                                forma_key,
                                data_key,
                                status_key,
                                pedido_state_key,
                            ):
                                st.session_state.pop(key, None)
                            _queue_feedback("success", mensagem)
                            st.rerun()
                        else:
                            _show_feedback("error", mensagem)

    with tab_read:
        with _form_card(
            "Pagamentos registrados",
            "READ - Visualize, filtre e exporte os recebimentos.",
        ):
            opcoes_status_pag = sorted({pg["status_pagamento"] for pg in pagamentos})
            filtro_pagamento = st.selectbox(
                "Filtrar por status",
                ["Todos"] + opcoes_status_pag,
                key="pagamentos_filtro_status",
            )
            pagamentos_filtrados = (
                [pg for pg in pagamentos if pg["status_pagamento"] == filtro_pagamento]
                if filtro_pagamento != "Todos"
                else pagamentos
            )
            _data_table(
                "Pagamentos registrados",
                pagamentos_filtrados,
                search_fields=[
                    "id_pagamento",
                    "id_pedido",
                    "nome_cliente",
                    "forma_pagamento",
                    "status_pagamento",
                ],
                csv_name="pagamentos.csv",
                key="pagamentos",
            )

    mapa_pagamentos = {
        f"Pagamento {pg['id_pagamento']} · Pedido {pg['id_pedido']}": pg
        for pg in pagamentos
    }

    with tab_update:
        if not pagamentos:
            st.info("Cadastre pagamentos para atualizá-los.")
        else:
            with _form_card(
                "Atualizar pagamento",
                "UPDATE - Ajuste valores, datas e status de recebimento.",
            ):
                selecionado = st.selectbox(
                    "Pagamento",
                    list(mapa_pagamentos.keys()),
                    key="pagamento_update_select",
                )
                registro = mapa_pagamentos[selecionado]
                valor_original = float(registro.get("valor_pago") or 0.0)
                valor_padrao = float(
                    pedido_controller.calcular_total_pedido(registro["id_pedido"]) or 0.0
                )
                forma_padrao = registro.get("forma_pagamento", "Outro")
                data_padrao = _parse_date(registro.get("data_pagamento")) or date.today()
                status_padrao = registro.get("status_pagamento", "Pago")

                with st.form("editar_pagamento"):
                    if valor_original and valor_original != valor_padrao:
                        st.caption(
                            f"Valor registrado atualmente: R$ {_format_number(valor_original)} · "
                            f"total do pedido sugerido: R$ {_format_number(valor_padrao)}"
                        )

                    novo_valor = st.number_input(
                        "Valor pago",
                        min_value=0.0,
                        step=0.1,
                        format="%.2f",
                        value=valor_padrao,
                    )
                    forma_opcoes = ["Dinheiro", "Cartão", "Pix", "Boleto", "Outro"]
                    forma_index = (
                        forma_opcoes.index(forma_padrao)
                        if forma_padrao in forma_opcoes
                        else forma_opcoes.index("Outro")
                    )
                    nova_forma = st.selectbox(
                        "Forma de pagamento",
                        forma_opcoes,
                        index=forma_index,
                    )
                    nova_data = st.date_input(
                        "Data do pagamento",
                        value=data_padrao,
                    )
                    status_opcoes = ["Pago", "Pendente", "Cancelado"]
                    status_index = (
                        status_opcoes.index(status_padrao)
                        if status_padrao in status_opcoes
                        else 0
                    )
                    novo_status = st.selectbox(
                        "Status do pagamento",
                        status_opcoes,
                        index=status_index,
                    )
                    atualizar = st.form_submit_button(
                        "Salvar alterações", use_container_width=True
                    )
                    if atualizar:
                        if novo_valor <= 0:
                            _show_feedback(
                                "warning", "Informe um valor de pagamento maior que zero."
                            )
                        else:
                            dados_atualizados = {
                                "valor_pago": novo_valor,
                                "forma_pagamento": nova_forma,
                                "data_pagamento": nova_data.isoformat(),
                                "status_pagamento": novo_status,
                            }
                            sucesso, mensagem = pagamento_controller.atualizar(
                                registro["id_pagamento"], dados_atualizados
                            )
                            if sucesso:
                                _queue_feedback("success", mensagem)
                                st.rerun()
                            else:
                                _show_feedback("error", mensagem)

    with tab_delete:
        if not pagamentos:
            st.info("Cadastre pagamentos para removê-los.")
        else:
            with _form_card(
                "Remover pagamento",
                "DELETE - Selecione e exclua um pagamento.",
            ):
                selecionado = st.selectbox(
                    "Pagamento", list(mapa_pagamentos.keys()), key="pagamento_remove_select"
                )
                remover = st.button(
                    "Excluir pagamento",
                    key="pagamento_delete_btn",
                    use_container_width=True,
                )
                if remover:
                    sucesso, mensagem = pagamento_controller.excluir(
                        mapa_pagamentos[selecionado]["id_pagamento"]
                    )
                    if sucesso:
                        _queue_feedback("warning", mensagem)
                        st.rerun()
                    else:
                        _show_feedback("error", mensagem)


def tela_relatorios() -> None:
    total_clientes = pedido_controller.relatorio_total_por_cliente()
    produtos_mais_vendidos = pedido_controller.relatorio_produtos_mais_vendidos()
    total_pagamentos = pagamento_controller.relatorio_total_por_forma()

    faturamento = sum(float(linha.get("total_vendas", 0.0)) for linha in total_clientes)

    _page_header("Relatórios", "Acompanhe desempenho de vendas, pagamentos e saúde do estoque.")
    _stat_cards(
        [
            {
                "title": "Faturamento",
                "value": f"R$ {_format_number(faturamento)}",
                "caption": "Total acumulado por cliente",
            },
            {
                "title": "Clientes compradores",
                "value": str(len(total_clientes)),
                "caption": "Geraram pelo menos uma venda",
            },
            {
                "title": "Formas de pagamento",
                "value": str(len(total_pagamentos)),
                "caption": "Com movimentações registradas",
            },
        ]
    )

    tab_clientes, tab_produtos, tab_estoque, tab_pagamentos = st.tabs(
        [
            "Vendas por cliente",
            "Produtos mais vendidos",
            "Estoque crítico",
            "Pagamentos por forma",
        ]
    )

    with tab_clientes:
        _data_table(
            "Total de vendas por cliente",
            total_clientes,
            search_fields=["nome", "email"],
            csv_name="relatorio_clientes.csv",
            key="relatorio_clientes",
        )

    with tab_produtos:
        _data_table(
            "Produtos mais vendidos",
            produtos_mais_vendidos,
            search_fields=["nome_produto"],
            csv_name="relatorio_produtos.csv",
            key="relatorio_produtos",
        )

    with tab_estoque:
        limite = st.number_input("Limite máximo de estoque", min_value=0, step=1, value=5)
        estoque_baixo = produto_controller.estoque_abaixo_de(int(limite))
        if estoque_baixo:
            _data_table(
                "Produtos com estoque crítico",
                estoque_baixo,
                search_fields=["nome_produto"],
                csv_name="relatorio_estoque.csv",
                key="relatorio_estoque",
            )
        else:
            st.success("Nenhum produto com estoque abaixo do limite informado.")

    with tab_pagamentos:
        _data_table(
            "Total pago por forma de pagamento",
            total_pagamentos,
            search_fields=["forma_pagamento"],
            csv_name="relatorio_pagamentos.csv",
            key="relatorio_pagamentos",
        )


def run() -> None:
    initialize_database()
    st.set_page_config(page_title="Gestão de Loja", layout="wide")
    _inject_styles()

    st.sidebar.markdown("### Menu")
    st.sidebar.caption("Selecione a área que deseja gerenciar.")

    pending = st.session_state.pop("pending_feedback", None)
    if pending:
        _show_feedback(pending["kind"], pending["message"])

    menu = st.sidebar.selectbox(
        "Navegação",
        (
            "Gerenciar Clientes",
            "Gerenciar Produtos",
            "Gerenciar Categorias",
            "Registrar Pedidos",
            "Registrar Pagamentos",
            "Relatórios",
        ),
    )

    if menu == "Gerenciar Clientes":
        tela_clientes()
    elif menu == "Gerenciar Produtos":
        tela_produtos()
    elif menu == "Gerenciar Categorias":
        tela_categorias()
    elif menu == "Registrar Pedidos":
        tela_pedidos()
    elif menu == "Registrar Pagamentos":
        tela_pagamentos()
    elif menu == "Relatórios":
        tela_relatorios()


if __name__ == "__main__":
    run()
