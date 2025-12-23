# %%
# Função para baixar e processar arquivos FIP. Dividida em pré 2023 e pós 2023 e posteriormente agregada

# Função para baixar dados trimestrais até 2023
def baixar_info_cvm_fip_trim(anos, pasta_destino="dados_cvm"):
    os.makedirs(pasta_destino, exist_ok=True)
    colunas_desejadas = [
        "CNPJ_FUNDO",
        "DENOM_SOCIAL",
        "DT_COMPTC",
        "NR_COTST_SUBSCR_INVNR",
        "PR_COTA_SUBSCR_INVNR",
        "ENTID_INVEST"
    ]
    df_total = pd.DataFrame()
    for ano in anos:
        url = f"https://dados.cvm.gov.br/dados/FIP/DOC/INF_TRIMESTRAL/DADOS/inf_trimestral_fip_{ano}.csv"
        nome_arquivo = f"inf_trimestral_fip_{ano}.csv"
        caminho_arquivo = os.path.join(pasta_destino, nome_arquivo)
        try:
            print(f"Baixando {nome_arquivo}...")
            resposta = requests.get(url)
            resposta.raise_for_status()
            with open(caminho_arquivo, "wb") as f:
                f.write(resposta.content)
            print(f"✔ Arquivo salvo em: {caminho_arquivo}")
            df_temp = pd.read_csv(caminho_arquivo, sep=';', encoding='latin1')
            df_temp.columns = [col.strip() for col in df_temp.columns]
            colunas_validas = [col for col in colunas_desejadas if col in df_temp.columns]
            df = df_temp[colunas_validas].copy()
            df_total = pd.concat([df_total, df], ignore_index=True)
        except Exception as e:
            print(f"❌ Erro ao baixar {nome_arquivo}: {e}")
    return df_total

# Função para baixar dados quadrimestrais a partir de 2024
def baixar_info_cvm_fip_quadrim(anos, pasta_destino="dados_cvm"):
    os.makedirs(pasta_destino, exist_ok=True)
    colunas_desejadas = [
        "CNPJ_FUNDO_CLASSE",
        "DENOM_SOCIAL",
        "DT_COMPTC",
        "NR_COTST_SUBSCR_INVNR",
        "PR_COTA_SUBSCR_INVNR",
        "ENTID_INVEST"
    ]
    df_total = pd.DataFrame()
    for ano in anos:
        url = f"https://dados.cvm.gov.br/dados/FIP/DOC/INF_QUADRIMESTRAL/DADOS/inf_quadrimestral_fip_{ano}.csv"
        nome_arquivo = f"inf_quadrimestral_fip_{ano}.csv"
        caminho_arquivo = os.path.join(pasta_destino, nome_arquivo)
        try:
            print(f"Baixando {nome_arquivo}...")
            resposta = requests.get(url)
            resposta.raise_for_status()
            with open(caminho_arquivo, "wb") as f:
                f.write(resposta.content)
            print(f"✔ Arquivo salvo em: {caminho_arquivo}")
            df_temp = pd.read_csv(caminho_arquivo, sep=';', encoding='latin1')
            df_temp.columns = [col.strip() for col in df_temp.columns]
            colunas_validas = [col for col in colunas_desejadas if col in df_temp.columns]
            df = df_temp[colunas_validas].copy()
            df_total = pd.concat([df_total, df], ignore_index=True)
        except Exception as e:
            print(f"❌ Erro ao baixar {nome_arquivo}: {e}")
    return df_total

# Função agregadora
def baixar_info_cvm_fip_agregado(anos, pasta_destino="dados_cvm"):
    anos_trim = [ano for ano in anos if ano <= 2023]
    anos_quad = [ano for ano in anos if ano >= 2024]
    df_trim = baixar_info_cvm_fip_trim(anos_trim, pasta_destino)
    df_quad = baixar_info_cvm_fip_quadrim(anos_quad, pasta_destino)
    df_total = pd.concat([df_trim, df_quad], ignore_index=True)

    # Padroniza coluna de CNPJ
    if "CNPJ_FUNDO_CLASSE" in df_total.columns:
        df_total["CNPJ_FUNDO_CONSOLIDADO"] = df_total["CNPJ_FUNDO_CLASSE"]
        df_total.drop("CNPJ_FUNDO_CLASSE", axis=1, inplace=True)
    if "CNPJ_FUNDO" in df_total.columns:
        df_total["CNPJ_FUNDO_CONSOLIDADO"] = df_total["CNPJ_FUNDO"]
        df_total.drop("CNPJ_FUNDO", axis=1, inplace=True)

    # Filtra registros com NR_COTST_SUBSCR_INVNR diferente de zero
    if "NR_COTST_SUBSCR_INVNR" in df_total.columns:
        df_total = df_total[df_total["NR_COTST_SUBSCR_INVNR"] != 0]

    # Reordena colunas
    colunas_ordenadas = [
        "CNPJ_FUNDO_CONSOLIDADO",
        "DENOM_SOCIAL",
        "DT_COMPTC",
        "NR_COTST_SUBSCR_INVNR",
        "PR_COTA_SUBSCR_INVNR",
        "ENTID_INVEST"
    ]
    colunas_existentes = [col for col in colunas_ordenadas if col in df_total.columns]
    df_total = df_total[colunas_existentes]

    # Remove pasta temporária
    if os.path.exists(pasta_destino):
        shutil.rmtree(pasta_destino)

    return df_total

