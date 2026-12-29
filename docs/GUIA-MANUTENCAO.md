# Guia de manutenção e qualidade

## Responsabilidades e arquitetura

`src/portal/domain/` guarda entidades e regras; `application/` orquestra casos de uso por contratos; `infrastructure/` implementa persistência e segurança; `presentation/` adapta HTTP e páginas. Testes unitários usam fakes e relógio controlado.

## Verificação antes de enviar alterações

Execute na raiz do projeto, em um ambiente isolado. Consulte o README para a instalação e a suíte completa.

```bash
python -m pip install -r requirements-dev.txt
ruff check src tests scripts
python -m pytest tests/unit
```

A execução rápida não substitui os testes de integração/E2E definidos nos workflows. Confira o resultado e os artefatos da revisão no GitHub Actions.

## Riscos específicos

Mantenha dependências apontando para as camadas internas; preserve isolamento de usuários, datas determinísticas, SQLite temporário e diferenças entre testes de domínio e E2E.

## Checklist de revisão

- [ ] Nomes claros e funções com uma responsabilidade; preservar contratos públicos e a arquitetura existente.
- [ ] Cobrir o comportamento alterado com testes determinísticos, incluindo caso negativo ou de fronteira quando aplicável.
- [ ] Evitar código duplicado, dependências desnecessárias e dados sensíveis em código, logs ou relatórios.
- [ ] Atualizar configuração/documentação quando a execução mudar; preservar evidências históricas.
- [ ] Revisar o diff e verificar todos os checks aplicáveis antes do merge. Não tratar validação parcial como aprovação da suíte completa.
