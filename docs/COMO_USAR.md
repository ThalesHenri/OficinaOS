# 🚀 Guia de Início Rápido - OficinaOS

## O que foi feito?

Seu projeto **OficinaOS** foi completamente estruturado do zero! 🎉

### ✅ Banco de Dados
- 3 modelos criados: **Cliente**, **Veículo**, **Ordem de Serviço**
- 2 clientes de teste
- 2 veículos de exemplo
- 2 ordens de serviço para testes

### ✅ Interface (8 Templates)
1. **Dashboard** - Visualização de OS em andamento
2. **Detalhes de OS** - Informações completas
3. **Lista de Veículos** - Com busca
4. **Lista de Clientes** - Com contatos
5. **Cadastro de OS** - Criar/editar ordens
6. **Cadastro de Veículo** - Adicionar à frota
7. **Cadastro de Cliente** - Gerenciar clientes
8. **Base Template** - Layout com tab bar mobile

### ✅ Funcionalidades
- ✓ Mobile-first design (Tailwind CSS)
- ✓ Tab bar navigation no rodapé
- ✓ Componentes de UI reutilizáveis (Cards, Badges, FAB)
- ✓ Links diretos para WhatsApp/Telefone
- ✓ Painel Admin completo
- ✓ Search/Filter em listas

---

## 🎯 Para Começar

### 1️⃣ Ativar o Ambiente Virtual
```bash
cd /home/thales/Programação/OficinaOs
source .venv/bin/activate
```

### 2️⃣ Iniciar o Servidor
```bash
cd src
python manage.py runserver 0.0.0.0:8000
```

### 3️⃣ Acessar a Aplicação
- **Frontend**: http://localhost:8000
- **Admin**: http://localhost:8000/admin

---

## 👤 Credenciais de Teste

### Admin
```
Usuário: admin
Senha: admin123
```

⚠️ **ANTES DE PRODUZIR**: Mude essa senha!

```bash
# Para trocar a senha no terminal
python manage.py changepassword admin
```

---

## 🗺️ Rotas Disponíveis

| Rota | Descrição | Status |
|------|-----------|--------|
| `/` | Dashboard principal | ✅ Pronto |
| `/os/nova/` | Criar nova OS | ✅ Pronto |
| `/os/<id>/` | Detalhes de OS | ✅ Pronto |
| `/veiculos/` | Lista de veículos | ✅ Pronto |
| `/veiculos/novo/` | Cadastrar veículo | ✅ Pronto |
| `/clientes/` | Lista de clientes | ✅ Pronto |
| `/clientes/novo/` | Cadastrar cliente | ✅ Pronto |
| `/admin/` | Painel administrativo | ✅ Pronto |

---

## 📊 Estrutura de Dados

### Cliente
```
- Nome *
- WhatsApp
- Telefone
- Email
- Status (Ativo/Inativo)
```

### Veículo
```
- Placa * (Unique)
- Marca * (Dropdown com 11 opções)
- Modelo *
- Ano *
- Cor
- Quilometragem
- Cliente * (Relacionado)
```

### Ordem de Serviço
```
- Veículo * (Relacionado)
- Cliente * (Auto-sync)
- Problema Relatado *
- Status * (5 opções)
- Prioridade * (4 opções)
- Descrição do Trabalho
- Data de Entrada (Auto)
- Data de Saída
- Data de Conclusão
- Valor Total
- Observações
```

---

## 🎨 Sistema de Design

### Paleta de Cores
- **Primária**: Blue (#2563EB)
- **Secundária**: Slate (#0F172A)
- **Fundo**: Soft Slate (#F8FAFC)

### Componentes
- Cards com sombra suave
- Status badges coloridos
- Botões com estados
- FAB button (bottom-right)

### Tipografia
- Font: Inter (Google Fonts)
- Sem peso: 300, 400, 600, 700
- Responsive sizes

---

## 🔧 Próximos Passos Recomendados

### Curto Prazo (Essencial)
1. [ ] Testar toda a navegação
2. [ ] Testhighlight dos formulários
3. [ ] Verificar responsividade no celular
4. [ ] Mudar senha do admin

### Médio Prazo (Funcionalidades)
1. [ ] Integração com API WhatsApp
2. [ ] Sistema de fotos/galeria
3. [ ] Geração de relatórios em PDF
4. [ ] Dashboard com gráficos

### Longo Prazo (Produção)
1. [ ] Sistema de autenticação de usuários
2. [ ] Permissões por papel
3. [ ] Auditoria de ações
4. [ ] Migrar para PostgreSQL
5. [ ] Deploy em servidor

---

## 🐛 Troubleshooting

### Erro: "static" não existe
```bash
mkdir -p src/static
```

### Erro de porta já em uso
```bash
python manage.py runserver 0.0.0.0:8001
```

### Resetar banco de dados
```bash
rm src/db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

### Ver logs do Django
```bash
python manage.py runserver --verbosity 3
```

---

## 📱 Teste no Celular

Sua aplicação está pronta para mobile! Para testar no seu celular:

1. Descubra o IP da sua máquina:
```bash
ifconfig | grep inet
# Copie o IP local (tipo 192.168.x.x)
```

2. No celular, acesse:
```
http://192.168.x.x:8000
```

3. Tab bar no rodapé permite navegar facilmente

---

## 💾 Dados de Teste

O banco já vem com:
- **João Silva** (Uno branco, OS em andamento)
- **Maria Santos** (Onix preto, OS pendente)

Sinta-se livre para adicionar mais dados via:
- **Interface**: Clique no botão "+" da tab bar
- **Admin**: http://localhost:8000/admin

---

## 📝 Arquivos Importantes

```
src/
├── main/
│   ├── models.py ................... Definição de dados
│   ├── admin.py .................... Painel admin customizado
│   ├── urls.py ..................... Rotas da aplicação
│   ├── views/page_views.py ......... Lógica das páginas
│   └── templates/main/
│       ├── base.html ............... Layout principal
│       ├── index.html .............. Dashboard
│       ├── detalhes_os.html ........ Detalhes de OS
│       ├── lista_veiculos.html ..... Frota
│       ├── lista_clientes.html ..... Clientes
│       ├── cadastro_os.html ........ Formulário OS
│       ├── cadastro_veiculo.html ... Formulário veículo
│       └── cadastro_cliente.html ... Formulário cliente
├── db.sqlite3 ...................... Banco de dados
├── manage.py ....................... Comando principal
└── siteDjango/
    ├── settings.py ................. Configurações Django
    └── urls.py ..................... URLs globais
```

---

## 🚨 Checklist de Segurança

Before going to production:

- [ ] Mudar `SECRET_KEY` em `settings.py`
- [ ] Ativar `HTTPS`
- [ ] Configurar `ALLOWED_HOSTS`
- [ ] Mudar senha do admin
- [ ] Revisar logging
- [ ] Configurar CORS se necessário
- [ ] Revisar permissões de banco de dados
- [ ] Backup automático

---

## 📞 Suporte

Dúvidas? Verifique:
1. **Django Docs**: https://docs.djangoproject.com
2. **Tailwind CSS**: https://tailwindcss.com/docs
3. **PROGRESSO.md**: Detalhes técnicos do projeto

---

**Status**: 🟢 Pronto para Testes e Desenvolvimento
**Data**: 20 de abril de 2026
