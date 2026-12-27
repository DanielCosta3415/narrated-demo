# Cobertura Guardian v3

Esta matriz registra a cobertura daquela auditoria. Os critérios de captura, slides e apresentador do Studio estão nos [requisitos da prévia](architecture/REQUIREMENTS.md).

> Histórico da versão 1.0.0. Os achados, exemplos e limites abaixo descrevem a base anterior às mudanças. Consulte a [correções da versão 2.0.0](CORRECOES.md) e a [auditoria documental atual](DOCUMENTACAO.md).

[Auditoria](AUDITORIA.md) · Escopo da base antes das edições. Atendido significa evidência para o uso local delimitado. Parcial indica controle incompleto. N/A exclui uma responsabilidade ausente neste produto. A00 responde pela classificação de todos os IDs. S16 e S18 contribuíram com inspeções de captura e contratos. G01 fez revisão amostral. A matriz não é uma nota de qualidade.

13 atendido · 86 parcial · 10 não verificado · 22 N/A · 1 não atendido

## Estratégia e valor

| Capacidade | Estado | Evidência ou limite |
|---|---|---|
| 1.1 Visão e propósito do produto | atendido | README delimita tutorial PT-BR, plataforma, vozes e restrições de instalação. |
| 1.2 Identificação de stakeholders | parcial | VALIDATION registra retorno humano sobre dois exemplos. Falta amostra além das vozes. |
| 1.3 Descoberta e validação do problema | parcial | VALIDATION registra retorno humano sobre dois exemplos. Falta amostra além das vozes. |
| 1.4 Validação de hipóteses | parcial | VALIDATION registra retorno humano sobre dois exemplos. Falta amostra além das vozes. |
| 1.5 Priorização e definição de escopo | parcial | README delimita o produto. Não há critérios de priorização explícitos. |
| 1.6 Indicadores de valor | não verificado | Não há dados de adoção, planejamento de produto ou validação ampla no histórico consultado. |
| 1.7 Planejamento de produto e comunicação | não verificado | Não há dados de adoção, planejamento de produto ou validação ampla no histórico consultado. |
| 1.8 Viabilidade e restrições | atendido | README delimita tutorial PT-BR, plataforma, vozes e restrições de instalação. |

## Requisitos e especificação

| Capacidade | Estado | Evidência ou limite |
|---|---|---|
| 2.1 Elicitação de requisitos | parcial | VALIDATION registra retorno humano sobre dois exemplos. Falta amostra além das vozes. |
| 2.2 Requisitos funcionais | atendido | SKILL.md descreve a jornada e RELEASE define condições verificáveis para a distribuição. |
| 2.3 Requisitos não funcionais | parcial | contracts.md e pipeline.py cobrem entradas, mas há divergências em A1, A4 e A9. |
| 2.4 Regras de negócio e invariantes | parcial | contracts.md e pipeline.py cobrem entradas, mas há divergências em A1, A4 e A9. |
| 2.5 Casos de uso e jornadas | atendido | SKILL.md descreve a jornada e RELEASE define condições verificáveis para a distribuição. |
| 2.6 Critérios de aceitação | atendido | SKILL.md descreve a jornada e RELEASE define condições verificáveis para a distribuição. |
| 2.7 Contratos de dados e integração | parcial | contracts.md e pipeline.py cobrem entradas, mas há divergências em A1, A4 e A9. |
| 2.8 Rastreabilidade e controle de mudanças | parcial | contracts.md e pipeline.py cobrem entradas, mas há divergências em A1, A4 e A9. |
| 2.9 Análise e validação de requisitos | não verificado | Não há dados de adoção, planejamento de produto ou validação ampla no histórico consultado. |

## Arquitetura e design

| Capacidade | Estado | Evidência ou limite |
|---|---|---|
| 3.1 Decomposição e delimitação de responsabilidades | atendido | runtime.py separa capture, build, validate e review via processos e arquivos JSON. |
| 3.2 Estilos arquiteturais | atendido | runtime.py separa capture, build, validate e review via processos e arquivos JSON. |
| 3.3 Separação de responsabilidades | parcial | pipeline.py reúne composição, síntese e QA. APIs locais e tipos JSON são descritos parcialmente em contracts.md. |
| 3.4 Comunicação e integração | atendido | runtime.py separa capture, build, validate e review via processos e arquivos JSON. |
| 3.5 Documentação arquitetural | parcial | pipeline.py reúne composição, síntese e QA. APIs locais e tipos JSON são descritos parcialmente em contracts.md. |
| 3.6 Acoplamento, coesão e dependências | parcial | pipeline.py reúne composição, síntese e QA. APIs locais e tipos JSON são descritos parcialmente em contracts.md. |
| 3.7 Design orientado a contratos | parcial | contracts.md e pipeline.py cobrem entradas, mas há divergências em A1, A4 e A9. |
| 3.8 Consistência entre componentes | parcial | contracts.md e pipeline.py cobrem entradas, mas há divergências em A1, A4 e A9. |
| 3.9 Arquitetura orientada a riscos | parcial | Install.ps1 preserva gerações. pipeline.py não troca todo o conjunto de saída de uma vez, ver A2. |
| 3.10 Design para falhas | parcial | Install.ps1 preserva gerações. pipeline.py não troca todo o conjunto de saída de uma vez, ver A2. |
| 3.11 Arquitetura de apresentação | N/A | fixture.html é um formulário descartável sem aplicação cliente própria, roteador, API ou PWA. |
| 3.12 Evolutividade e portabilidade | parcial | pipeline.py reúne composição, síntese e QA. APIs locais e tipos JSON são descritos parcialmente em contracts.md. |

## Desenvolvimento e código

| Capacidade | Estado | Evidência ou limite |
|---|---|---|
| 4.1 Fundamentos da plataforma web | parcial | fixture.html tem idioma, rótulo e required. Falta comprovar anúncio do resultado, teclado e mensagem em A6. |
| 4.2 Linguagens e sistemas de tipos | parcial | pipeline.py reúne composição, síntese e QA. APIs locais e tipos JSON são descritos parcialmente em contracts.md. |
| 4.3 Componentização e reutilização | N/A | fixture.html é um formulário descartável sem aplicação cliente própria, roteador, API ou PWA. |
| 4.4 Gerenciamento de estado | N/A | fixture.html é um formulário descartável sem aplicação cliente própria, roteador, API ou PWA. |
| 4.5 Roteamento e navegação | N/A | fixture.html é um formulário descartável sem aplicação cliente própria, roteador, API ou PWA. |
| 4.6 Formulários e validação | parcial | fixture.html tem idioma, rótulo e required. Falta comprovar anúncio do resultado, teclado e mensagem em A6. |
| 4.7 Estratégias de renderização | parcial | screencast.mjs captura eventos e pipeline.py reconstrói a cadência. Carga e custo não medidos. |
| 4.8 Consumo de APIs e sincronização | N/A | fixture.html é um formulário descartável sem aplicação cliente própria, roteador, API ou PWA. |
| 4.9 Layouts e estilos | parcial | fixture.html tem idioma, rótulo e required. Falta comprovar anúncio do resultado, teclado e mensagem em A6. |
| 4.10 Otimização de recursos | parcial | screencast.mjs captura eventos e pipeline.py reconstrói a cadência. Carga e custo não medidos. |
| 4.11 Compatibilidade e aprimoramento progressivo | parcial | fixture.html tem idioma, rótulo e required. Falta comprovar anúncio do resultado, teclado e mensagem em A6. |
| 4.12 Funcionalidades offline e PWA | N/A | fixture.html é um formulário descartável sem aplicação cliente própria, roteador, API ou PWA. |
| 4.13 Ciclo de vida e tratamento de falhas | parcial | Install.ps1 preserva gerações. pipeline.py não troca todo o conjunto de saída de uma vez, ver A2. |
| 4.14 Plataformas e execução de serviços | atendido | test.yml usa Windows e destino temporário. app/self_test.py usa somente fixture local e dados fictícios. |
| 4.15 Modelagem e implementação do domínio | parcial | contracts.md e pipeline.py cobrem entradas, mas há divergências em A1, A4 e A9. |
| 4.16 Engenharia de endpoints e contratos | N/A | Nenhum servidor de produto, endpoint, mecanismo de login ou daemon próprio em runtime.py. |
| 4.17 Protocolos e estilos de comunicação | atendido | runtime.py separa capture, build, validate e review via processos e arquivos JSON. |
| 4.18 Aplicação de identidade e permissões | N/A | Nenhum servidor de produto, endpoint, mecanismo de login ou daemon próprio em runtime.py. |
| 4.19 Orquestração de serviços | atendido | runtime.py separa capture, build, validate e review via processos e arquivos JSON. |
| 4.20 Persistência e acesso a dados | parcial | Install.ps1 preserva gerações. pipeline.py não troca todo o conjunto de saída de uma vez, ver A2. |
| 4.21 Transações e idempotência | parcial | Install.ps1 preserva gerações. pipeline.py não troca todo o conjunto de saída de uma vez, ver A2. |
| 4.22 Processamento assíncrono e eventos | parcial | screencast.mjs captura eventos e pipeline.py reconstrói a cadência. Carga e custo não medidos. |
| 4.23 Estratégias de cache | parcial | pipeline.py confere assinatura e hash do cache. A8 e A9 limitam a rastreabilidade do conjunto. |
| 4.24 Coordenação de concorrência | parcial | Maintain.ps1 permite recuperar a geração anterior e arquivar a raiz. Concorrência pendente em A11. |
| 4.25 Processamento em segundo plano | N/A | Nenhum servidor de produto, endpoint, mecanismo de login ou daemon próprio em runtime.py. |

## Qualidade e testes

| Capacidade | Estado | Evidência ou limite |
|---|---|---|
| 5.1 Estratégia de testes | parcial | Suítes unitárias e CI presentes. A5 e A12 limitam a evidência de rejeição e a cobertura de alterações. |
| 5.2 Testes unitários | parcial | Suítes unitárias e CI presentes. A5 e A12 limitam a evidência de rejeição e a cobertura de alterações. |
| 5.3 Testes de integração | parcial | test_integration.py e workflow remoto cobrem duas vozes, sem controles de truncamento A1 e A3. |
| 5.4 Testes de contrato | parcial | contracts.md e pipeline.py cobrem entradas, mas há divergências em A1, A4 e A9. |
| 5.5 Testes end-to-end | parcial | test_integration.py e workflow remoto cobrem duas vozes, sem controles de truncamento A1 e A3. |
| 5.6 Testes de interface e acessibilidade | parcial | fixture.html tem idioma, rótulo e required. Falta comprovar anúncio do resultado, teclado e mensagem em A6. |
| 5.7 Testes não funcionais | parcial | test_integration.py e workflow remoto cobrem duas vozes, sem controles de truncamento A1 e A3. |
| 5.8 Testes de robustez e recuperação | parcial | Suítes unitárias e CI presentes. A5 e A12 limitam a evidência de rejeição e a cobertura de alterações. |
| 5.9 Engenharia de dados e ambientes de teste | atendido | test.yml usa Windows e destino temporário. app/self_test.py usa somente fixture local e dados fictícios. |
| 5.10 Garantia contínua da qualidade | parcial | Suítes unitárias e CI presentes. A5 e A12 limitam a evidência de rejeição e a cobertura de alterações. |

## Segurança e privacidade

| Capacidade | Estado | Evidência ou limite |
|---|---|---|
| 6.1 Modelagem de ameaças | parcial | SECURITY delimita confiança, perfil local e dados fictícios. Aplicação desses controles em sessões reais não foi verificada. |
| 6.2 Desenvolvimento seguro por concepção | parcial | SECURITY delimita confiança, perfil local e dados fictícios. Aplicação desses controles em sessões reais não foi verificada. |
| 6.3 Identidade e autenticação | N/A | Nenhum servidor de produto, endpoint, mecanismo de login ou daemon próprio em runtime.py. |
| 6.4 Autorização e menor privilégio | parcial | SECURITY delimita confiança, perfil local e dados fictícios. Aplicação desses controles em sessões reais não foi verificada. |
| 6.5 Segurança de sessões e tokens | parcial | SECURITY delimita confiança, perfil local e dados fictícios. Aplicação desses controles em sessões reais não foi verificada. |
| 6.6 Validação e tratamento seguro de dados | parcial | SECURITY delimita confiança, perfil local e dados fictícios. Aplicação desses controles em sessões reais não foi verificada. |
| 6.7 Segurança específica de Front-End | parcial | SECURITY delimita confiança, perfil local e dados fictícios. Aplicação desses controles em sessões reais não foi verificada. |
| 6.8 Segurança de APIs e serviços | N/A | Nenhum servidor de produto, endpoint, mecanismo de login ou daemon próprio em runtime.py. |
| 6.9 Criptografia e gerenciamento de segredos | parcial | SECURITY delimita confiança, perfil local e dados fictícios. Aplicação desses controles em sessões reais não foi verificada. |
| 6.10 Segurança de infraestrutura e persistência | parcial | SECURITY delimita confiança, perfil local e dados fictícios. Aplicação desses controles em sessões reais não foi verificada. |
| 6.11 Segurança da cadeia de suprimentos | parcial | Locks e THIRD_PARTY identificam componentes. RELEASE ressalva downloads geridos. Termos externos não revalidados. |
| 6.12 Proteção de dados e segurança operacional | parcial | SECURITY delimita confiança, perfil local e dados fictícios. Aplicação desses controles em sessões reais não foi verificada. |

## Engenharia de dados e transações

| Capacidade | Estado | Evidência ou limite |
|---|---|---|
| 7.1 Arquitetura e ciclo de vida dos dados | parcial | README explica arquivo recuperável do runtime. Faltam política de retenção e teste de restauração de entregas. |
| 7.2 Modelagem relacional | N/A | Arquivos JSON e mídia locais sem banco de dados, réplicas ou nós distribuídos. |
| 7.3 Modelagem não relacional | N/A | Arquivos JSON e mídia locais sem banco de dados, réplicas ou nós distribuídos. |
| 7.4 Schemas e evolução estrutural | parcial | contracts.md e pipeline.py cobrem entradas, mas há divergências em A1, A4 e A9. |
| 7.5 Consultas e otimização | N/A | Arquivos JSON e mídia locais sem banco de dados, réplicas ou nós distribuídos. |
| 7.6 Integridade transacional | parcial | Install.ps1 preserva gerações. pipeline.py não troca todo o conjunto de saída de uma vez, ver A2. |
| 7.7 Consistência distribuída | N/A | Arquivos JSON e mídia locais sem banco de dados, réplicas ou nós distribuídos. |
| 7.8 Idempotência e eventos confiáveis | parcial | Install.ps1 preserva gerações. pipeline.py não troca todo o conjunto de saída de uma vez, ver A2. |
| 7.9 Backup e restauração | parcial | README explica arquivo recuperável do runtime. Faltam política de retenção e teste de restauração de entregas. |
| 7.10 Replicação e continuidade dos dados | N/A | Arquivos JSON e mídia locais sem banco de dados, réplicas ou nós distribuídos. |
| 7.11 Qualidade, linhagem e auditoria | parcial | pipeline.py confere assinatura e hash do cache. A8 e A9 limitam a rastreabilidade do conjunto. |
| 7.12 Governança e descarte de dados | parcial | README explica arquivo recuperável do runtime. Faltam política de retenção e teste de restauração de entregas. |

## Desempenho, escalabilidade e confiabilidade

| Capacidade | Estado | Evidência ou limite |
|---|---|---|
| 8.1 Engenharia de desempenho | parcial | screencast.mjs captura eventos e pipeline.py reconstrói a cadência. Carga e custo não medidos. |
| 8.2 Capacidade e dimensionamento | não verificado | Sem medições de uso em vídeos longos, tempo percebido, capacidade, custos ou energia. |
| 8.3 Escalabilidade | N/A | Ferramenta local sob demanda sem serviço contínuo, frota ou infraestrutura provisionada. |
| 8.4 Disponibilidade | N/A | Ferramenta local sob demanda sem serviço contínuo, frota ou infraestrutura provisionada. |
| 8.5 Resiliência | parcial | Install.ps1 preserva gerações. pipeline.py não troca todo o conjunto de saída de uma vez, ver A2. |
| 8.6 Isolamento de falhas | parcial | Install.ps1 preserva gerações. pipeline.py não troca todo o conjunto de saída de uma vez, ver A2. |
| 8.7 Engenharia de níveis de serviço | N/A | Ferramenta local sob demanda sem serviço contínuo, frota ou infraestrutura provisionada. |
| 8.8 Verificação sob carga | não verificado | Sem medições de uso em vídeos longos, tempo percebido, capacidade, custos ou energia. |
| 8.9 Recuperabilidade operacional | parcial | Maintain.ps1 permite recuperar a geração anterior e arquivar a raiz. Concorrência pendente em A11. |
| 8.10 Segurança funcional e comportamento seguro sob falhas | parcial | Install.ps1 preserva gerações. pipeline.py não troca todo o conjunto de saída de uma vez, ver A2. |

## Entrega, infraestrutura e operações

| Capacidade | Estado | Evidência ou limite |
|---|---|---|
| 9.1 Controle de versão e colaboração | parcial | Git, CHANGELOG, RELEASE e package_release.py documentam entrega. A12 e ausência de prova local completa limitam o processo. |
| 9.2 Integração contínua | parcial | Suítes unitárias e CI presentes. A5 e A12 limitam a evidência de rejeição e a cobertura de alterações. |
| 9.3 Entrega e implantação contínuas | parcial | Git, CHANGELOG, RELEASE e package_release.py documentam entrega. A12 e ausência de prova local completa limitam o processo. |
| 9.4 Infraestrutura como código | N/A | Ferramenta local sob demanda sem serviço contínuo, frota ou infraestrutura provisionada. |
| 9.5 Engenharia de ambientes | atendido | test.yml usa Windows e destino temporário. app/self_test.py usa somente fixture local e dados fictícios. |
| 9.6 Empacotamento e implantação | parcial | Git, CHANGELOG, RELEASE e package_release.py documentam entrega. A12 e ausência de prova local completa limitam o processo. |
| 9.7 Observabilidade | parcial | qa.json, troubleshooting.md e SECURITY orientam falhas. A2 exige conciliar a revisão dos artefatos. |
| 9.8 Monitoramento e alertas | N/A | Ferramenta local sob demanda sem serviço contínuo, frota ou infraestrutura provisionada. |
| 9.9 Gerenciamento de incidentes | parcial | qa.json, troubleshooting.md e SECURITY orientam falhas. A2 exige conciliar a revisão dos artefatos. |
| 9.10 Operação e melhoria contínua | parcial | qa.json, troubleshooting.md e SECURITY orientam falhas. A2 exige conciliar a revisão dos artefatos. |

## Experiência do usuário e acessibilidade

| Capacidade | Estado | Evidência ou limite |
|---|---|---|
| 10.1 Pesquisa e experiência do usuário | parcial | VALIDATION registra retorno humano sobre dois exemplos. Falta amostra além das vozes. |
| 10.2 Arquitetura da informação | parcial | README em português e referências em inglês. Captura usa pt-BR. Não há validação automatizada do idioma em A6. |
| 10.3 Design de interação | parcial | fixture.html tem idioma, rótulo e required. Falta comprovar anúncio do resultado, teclado e mensagem em A6. |
| 10.4 Sistemas de design | N/A | fixture.html é um formulário descartável sem aplicação cliente própria, roteador, API ou PWA. |
| 10.5 Acessibilidade digital | parcial | fixture.html tem idioma, rótulo e required. Falta comprovar anúncio do resultado, teclado e mensagem em A6. |
| 10.6 Internacionalização e localização | parcial | README em português e referências em inglês. Captura usa pt-BR. Não há validação automatizada do idioma em A6. |
| 10.7 Desempenho percebido | não verificado | Sem medições de uso em vídeos longos, tempo percebido, capacidade, custos ou energia. |
| 10.8 Avaliação contínua da experiência | parcial | VALIDATION registra retorno humano sobre dois exemplos. Falta amostra além das vozes. |

## Governança, responsabilidade e sustentabilidade

| Capacidade | Estado | Evidência ou limite |
|---|---|---|
| 11.1 Governança de engenharia | parcial | Git, CHANGELOG, RELEASE e package_release.py documentam entrega. A12 e ausência de prova local completa limitam o processo. |
| 11.2 Gestão de riscos e conformidade | parcial | SECURITY delimita confiança, perfil local e dados fictícios. Aplicação desses controles em sessões reais não foi verificada. |
| 11.3 Privacidade e responsabilidade tecnológica | parcial | SECURITY delimita confiança, perfil local e dados fictícios. Aplicação desses controles em sessões reais não foi verificada. |
| 11.4 Documentação e rastreabilidade organizacional | parcial | Git, CHANGELOG, RELEASE e package_release.py documentam entrega. A12 e ausência de prova local completa limitam o processo. |
| 11.5 Gestão econômica e FinOps | não verificado | Sem medições de uso em vídeos longos, tempo percebido, capacidade, custos ou energia. |
| 11.6 Sustentabilidade tecnológica e ambiental | não verificado | Sem medições de uso em vídeos longos, tempo percebido, capacidade, custos ou energia. |
| 11.7 Governança de IA e automação | parcial | SKILL.md exige evidências e revisão humana. A6 e A9 mostram limites do controle automático. |
| 11.8 Gestão de fornecedores e propriedade intelectual | parcial | Locks e THIRD_PARTY identificam componentes. RELEASE ressalva downloads geridos. Termos externos não revalidados. |

## Evolução, manutenção e ciclo de vida

| Capacidade | Estado | Evidência ou limite |
|---|---|---|
| 12.1 Manutenção de software | parcial | pipeline.py reúne composição, síntese e QA. APIs locais e tipos JSON são descritos parcialmente em contracts.md. |
| 12.2 Gestão de mudanças | parcial | Git, CHANGELOG, RELEASE e package_release.py documentam entrega. A12 e ausência de prova local completa limitam o processo. |
| 12.3 Compatibilidade retroativa | não verificado | README orienta preservar a beta. Migração e compatibilidade de gerações diferentes não foram exercitadas. |
| 12.4 Gestão de dívida técnica | não atendido | Na árvore base não há registro priorizado da dívida com testes de saída. AUDITORIA propõe o primeiro conjunto. |
| 12.5 Migração e modernização | não verificado | README orienta preservar a beta. Migração e compatibilidade de gerações diferentes não foram exercitadas. |
| 12.6 Atualização tecnológica | parcial | Locks e THIRD_PARTY identificam componentes. RELEASE ressalva downloads geridos. Termos externos não revalidados. |
| 12.7 Reutilização e portabilidade | parcial | pipeline.py reúne composição, síntese e QA. APIs locais e tipos JSON são descritos parcialmente em contracts.md. |
| 12.8 Descontinuação e descomissionamento | parcial | Maintain.ps1 permite recuperar a geração anterior e arquivar a raiz. Concorrência pendente em A11. |
