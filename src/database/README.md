# 🧱 Estrutura Inicial do Banco de Dados - Projeto Altus

Esta pasta define a modelagem base do banco de dados do **Projeto Altus**.  
O objetivo é preparar o ambiente para futuras implementações, sem criar o banco físico ainda.

---

## 📂 Estrutura de Arquivos

| Arquivo | Função |
|----------|--------|
| `schema.sql` | Define as tabelas e seus relacionamentos |
| `seeds.sql` | Contém dados fictícios para testes futuros |
| `models/` | Define modelos de entidades para o backend |
| `README.md` | Documentação da estrutura inicial |

---

## 🧩 Entidades Principais

- **Users** → guarda informações de gestores, RH e candidatos.  
- **Jobs** → representa as vagas abertas.  
- **Candidates** → armazena candidatos pré-validados pelo RH.  
- **Scores** → vincula candidatos e vagas com o score de compatibilidade técnica.

---

## 🚀 Próximos Passos

1. Escolher o SGBD (ex: PostgreSQL, MySQL, SQLite);
2. Criar o banco real e aplicar as migrações;
3. Integrar com o backend via ORM (Sequelize, Prisma, SQLAlchemy, etc.);
4. Criar endpoints de CRUD para cada entidade.
