#!/usr/bin/env python3
"""
Script para gerar certificado auto-assinado para HTTPS
"""

import os
import subprocess
import sys

def generate_certificate():
    """Gera certificado auto-assinado usando OpenSSL"""
    
    cert_dir = os.path.join(os.path.dirname(__file__), 'data', 'certificates')
    os.makedirs(cert_dir, exist_ok=True)
    
    cert_file = os.path.join(cert_dir, 'cert.pem')
    key_file = os.path.join(cert_dir, 'key.pem')
    
    # Verificar se certificado já existe
    if os.path.exists(cert_file) and os.path.exists(key_file):
        print(f"✅ Certificado já existe em {cert_dir}")
        return True
    
    print("🔐 Gerando certificado auto-assinado...")
    
    try:
        # Comando OpenSSL para gerar certificado
        cmd = [
            'openssl', 'req', '-x509', '-newkey', 'rsa:4096',
            '-nodes', '-out', cert_file, '-keyout', key_file,
            '-days', '365',
            '-subj', '/C=BR/ST=SP/L=Sao Paulo/O=Charging App/CN=localhost'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ Certificado gerado com sucesso!")
            print(f"   Certificado: {cert_file}")
            print(f"   Chave privada: {key_file}")
            return True
        else:
            print(f"❌ Erro ao gerar certificado:")
            print(result.stderr)
            return False
            
    except FileNotFoundError:
        print("❌ OpenSSL não encontrado. Instale OpenSSL e tente novamente.")
        print("   Windows: https://slproweb.com/products/Win32OpenSSL.html")
        print("   macOS: brew install openssl")
        print("   Linux: sudo apt-get install openssl")
        return False
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

if __name__ == '__main__':
    success = generate_certificate()
    sys.exit(0 if success else 1)
