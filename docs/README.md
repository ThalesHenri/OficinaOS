# 🛠️ OficinaOS

**OficinaOS** é um sistema de gerenciamento de Ordens de Serviço (OS) desenvolvido com foco em **Mobile First**. O objetivo é permitir que mecânicos e gestores de oficinas gerenciem fluxos de trabalho, cadastros de veículos e comunicação com clientes diretamente de seus dispositivos móveis.

---

## 📱 Visão Geral
O sistema foi projetado para ser leve e responsivo, utilizando uma interface moderna baseada em **Cards** e navegação por **Tab Bar**, otimizando a experiência em telas touch.

- **Frontend:** HTML5, Tailwind CSS (Design Moderno/Soft UI).
- **Backend:** Django (Python) utilizando Class-Based Views (POO).
- **Banco de Dados:** SQLite (Desenvolvimento) / PostgreSQL (Produção).

---

## 🚀 Funcionalidades Principais
- [x] **Dashboard Mobile:** Visualização rápida de serviços em andamento.
- [x] **Gestão de OS:** Cadastro e atualização de status de manutenção.
- [ ] **Integração WhatsApp:** Botão direto para contato com o cliente (Em desenvolvimento).
- [ ] **Busca por Placa:** Localização rápida de veículos no pátio.
- [ ] **Sistema de Fotos:** Registro visual de avarias e peças.

---

## 🛠️ Tecnologias Utilizadas
- **Django 5.x:** Framework web robusto para o backend.
- **Tailwind CSS:** Estilização utilitária para interface rápida e moderna.
- **POO (Class-Based Views):** Arquitetura de views escalável e reutilizável.

---

## 📂 Estrutura do Projeto
O projeto segue uma arquitetura modular:
- `/main`: Gerencia a interface principal e lógica de navegação.
- `/servicos`: Gerencia o núcleo do negócio (Clientes, Veículos e OS).
- `/static & /templates`: Arquivos globais de estilo e estrutura HTML.

---

## 🔧 Como Rodar o Projeto

1. **Clone o repositório:**
   ```bash
   git clone [https://github.com/seu-usuario/oficinaos.git](https://github.com/seu-usuario/oficinaos.git)
   cd oficinaos