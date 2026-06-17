import requests
from bs4 import BeautifulSoup
import re

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"
}

def extrair_preco_numerico(texto_preco):
    """Remove moedas, espaços e deixa apenas o número float."""
    # Mantém apenas números, pontos e vírgulas
    limpo = "".join(c for c in texto_preco if c.isdigit() or c in [',', '.'])
    # Se o preço vier no formato brasileiro (ex: 1.250,50), padroniza para o Python (1250.50)
    if ',' in limpo and '.' in limpo:
        limpo = limpo.replace('.', '').replace(',', '.')
    elif ',' in limpo:
        limpo = limpo.replace(',', '.')
    return float(limpo)

def scraping_mercado_livre(soup):
    """Extrai dados de uma página de produto do Mercado Livre."""
    # O Mercado Livre costuma usar a classe ui-pdp-title para o título
    titulo_tag = soup.find("h1", class_="ui-pdp-title")
    titulo = titulo_tag.text.strip() if titulo_tag else "Título não encontrado"
    
    # O preço atual geralmente fica dentro de uma tag meta ou classe específica
    preco_tag = soup.find("meta", itemprop="price")
    if preco_tag:
        preco = float(preco_tag["content"])
    else:
        # Alternativa caso a meta tag falhe
        preco_texto = soup.find("span", class_="andes-money-amount__fraction").text.strip()
        preco = extrair_preco_numerico(preco_texto)
        
    return titulo, preco

def scraping_amazon(soup):
    """Extrai dados de uma página da Amazon (Atenção: Amazon bloqueia requisições frequentes sem proxies)."""
    titulo_tag = soup.find("span", id="productTitle")
    titulo = titulo_tag.text.strip() if titulo_tag else "Título não encontrado"
    
    # Preço na Amazon costuma usar a classe a-price-whole
    preco_tag = soup.find("span", class_="a-price-whole")
    if preco_tag:
        centavos_tag = soup.find("span", class_="a-price-fraction")
        centavos = centavos_tag.text.strip() if centavos_tag else "00"
        preco = extrair_preco_numerico(f"{preco_tag.text.strip()}.{centavos}")
    else:
        raise Exception("Amazon bloqueou o acesso ou mudou a estrutura da página.")
        
    return titulo, preco

def processar_link(url):
    print("\nAnalisando o link e conectando ao servidor...")
    
    try:
        resposta = requests.get(url, headers=HEADERS, timeout=10)
        
        if resposta.status_code == 403:
            print("❌ Erro 403: O site bloqueou nosso script por segurança.")
            print("Grandes lojas (Shopee, Americanas, Amazon) exigem ferramentas de emulação de navegador (como Selenium) para burlar essa proteção.")
            return

        soup = BeautifulSoup(resposta.text, 'html.parser')
        
        # Identificar qual é o site pela URL usando Regex
        if "mercadolivre.com" in url:
            print("🛒 Loja identificada: Mercado Livre")
            titulo, preco = scraping_mercado_livre(soup)
        elif "amazon.com" in url:
            print("🛒 Loja identificada: Amazon Brasil")
            titulo, preco = scraping_amazon(soup)
        elif "shopee.com" in url or "americanas.com" in url:
            print("🛒 Loja identificada: Shopee / Americanas")
            print("⚠️ Esses sites rodam quase inteiramente via JavaScript interno e bloqueiam requisições diretas de robôs simples.")
            return
        else:
            print("❌ Loja não mapeada no script atual.")
            return
            
        print("\n=== PRODUTO ENCONTRADO ===")
        print(f"Nome: {titulo}")
        print(f"Preço: R$ {preco:.2f}")
        
    except Exception as e:
        print(f"Erro ao processar o link: {e}")

if __name__ == "__main__":
    print("=== SUPER SCRAPER DE PRODUTOS REAL ===\n")
    print("Lojas suportadas diretamente neste script: Mercado Livre")
    print("Nota: Links da Amazon podem funcionar dependendo do bloqueio temporário deles.\n")
    
    link_usuario = input("Cole o link (URL) do produto que deseja monitorar: ").strip()
    if link_usuario.startswith("http"):
        processar_link(link_usuario)
    else:
        print("URL inválida! Certifique-se de copiar o link completo começando com http ou https.")