if __package__:
    from .view.streamlit_app import run
else:  # Executado diretamente pelo Streamlit
    from view.streamlit_app import run


if __name__ == "__main__":
    run()
