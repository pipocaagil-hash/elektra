# Testando o App no Device Físico (Samsung Galaxy A32)

> Pré-requisito: Android Studio instalado e projeto Elektra aberto.

---

## 1. Habilitar Opções do Desenvolvedor no celular

1. Vá em **Configurações → Sobre o telefone → Informações do software**
2. Toque **7 vezes** em **Número da versão**
3. O sistema vai pedir o PIN/senha do celular
4. Você verá a mensagem: *"Você agora é um desenvolvedor!"*

---

## 2. Habilitar Depuração USB

1. Volte para **Configurações → Opções do desenvolvedor**
   (aparece no menu principal de Configurações após o passo anterior)
2. Ative o toggle **Depuração USB** → confirme no popup

---

## 3. Conectar o celular ao computador

1. Use o cabo USB do A32 (USB-C)
2. Na notificação que aparecer no celular, toque em **"Transferência de arquivos / Android Auto"**
   — não deixe em "Somente carregar", senão o ADB não enxerga o device
3. Um popup vai aparecer no celular perguntando:
   *"Permitir depuração USB neste computador?"*
   → Marque **"Sempre permitir deste computador"** e toque **OK**

---

## 4. Verificar se o Android Studio reconhece o device

Na barra superior do Android Studio, o seletor de device (ao lado do botão ▶) deve
mostrar o **Samsung Galaxy A32** na lista.

Se não aparecer, abra um terminal e rode:
```
adb devices
```
O A32 deve aparecer com status `device`. Se mostrar `unauthorized`, repita o passo 3.

---

## 5. Rodar o app no device

1. Selecione o **Samsung Galaxy A32** no seletor de device
2. Clique em **Run ▶** (ou `Shift+F10`)
3. O Android Studio vai compilar, instalar e abrir o app automaticamente no celular

O build na primeira vez demora mais (Gradle baixa dependências). As seguintes são rápidas.

---

## 6. Ver logs em tempo real (Logcat)

Durante o teste, você pode acompanhar os logs do app:

- Menu **View → Tool Windows → Logcat** (ou `Alt+6`)
- Filtre por **package name**: `com.pipocaagil.elektra`
- Útil para ver erros, exceções e mensagens de debug sem precisar de breakpoint

---

## 7. Depuração com breakpoint

1. Clique na margem esquerda do código para adicionar um breakpoint (círculo vermelho)
2. Use **Debug ▶** (ícone de bug, ou `Shift+F9`) em vez de Run
3. O app vai pausar na linha marcada — você inspeciona variáveis no painel de debug

---

## 8. Vantagens do A32 vs Emulador

| | Emulador | A32 físico |
|---|---|---|
| GPS / Localização | Simulado (coordenadas manuais) | Real |
| Câmera | Simulada | Real |
| Performance | Mais lento (depende do PC) | Representativo do usuário real |
| Bateria / sensores | Simulados | Reais |
| Notificações push | Funciona | Funciona melhor |
| Rede Wi-Fi / dados | Via PC | Real |

Para o Elektra (que usa mapa e localização), testar no device físico dá resultados
muito mais confiáveis.

---

## 9. Solução de problemas comuns

**Device não aparece no Android Studio:**
- Troque o cabo USB (cabos de "só carga" não transferem dados)
- Desative e reative a Depuração USB
- Rode `adb kill-server && adb start-server` no terminal

**App instala mas crasha imediatamente:**
- Abra o Logcat e filtre por `E` (Error) — a stack trace vai indicar a causa
- Verifique se o backend Flask está rodando e acessível na rede local

**"INSTALL_FAILED_UPDATE_INCOMPATIBLE":**
- Desinstale a versão anterior do app no celular e tente instalar de novo

**Build falha com erro de compilação:**
- Menu **Build → Clean Project** e depois **Build → Rebuild Project**

---

## 10. Desconectar com segurança

Não há procedimento especial — pode desconectar o USB a qualquer momento.
Para desativar a Depuração USB quando não estiver desenvolvendo:
**Configurações → Opções do desenvolvedor → Depuração USB → OFF**

Isso é boa prática de segurança quando usar o celular fora de casa.
