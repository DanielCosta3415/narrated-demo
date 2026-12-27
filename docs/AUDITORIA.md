# Auditoria consultiva de Narrated Demo 1.0.0

A auditoria abaixo preserva a base 1.0.0. Para o Narrated Demo Studio atual, consulte a [auditoria documental](DOCUMENTACAO.md) e a [arquitetura](ARQUITETURA.md).

> Histórico da versão 1.0.0. Os achados, exemplos e limites abaixo descrevem a base anterior às mudanças. Consulte a [correções da versão 2.0.0](CORRECOES.md) e a [auditoria documental atual](DOCUMENTACAO.md).

[Início](../README.md) · [Arquitetura](ARQUITETURA.md) · [132 capacidades](COBERTURA.md) · [Inventário histórico](inventario-v1.csv) · [Resultados históricos](VALIDATION.md)

Base de 26/12/2026 · tag v1.0.0 e main em `224dfc6d3d0387213ebd8b486c728681b5411dbe`. O inventário cobre os 88 arquivos da árvore Git desse commit. Inclui dependências incorporadas, exemplos, integração, licenças, automação e 15 Markdown. Hash e análise de sintaxe identificam arquivos e erros de leitura. A análise semântica se concentra nos caminhos de execução e contratos abaixo. Não houve validação comportamental individual de cada arquivo.

## Decisão para quem produz tutoriais

Antes de confiar em um vídeo, compare a última ação com o resultado no MP4 e confira se roteiro, legendas e QA pertencem à mesma execução. Até corrigir A1 e A2, use fala final e pasta nova por revisão. Guarde a entrega anterior. O formulário fictício só altera texto no navegador.

A complexidade está na sincronização entre captura, voz e arquivos. A criticidade é alta para a fidelidade de instruções e para a privacidade de telas reais. O impacto financeiro não foi medido. Há maturidade em testes da jornada feliz e manutenção por geração. Faltam controles equivalentes para falhas entre etapas da produção. Priorize mudanças locais nos contratos e testes. Não há necessidade demonstrada de banco, API ou serviços separados.

## Achados por prioridade

Caminhos curtos usam [scripts](../plugins/narrated-demo/skills/narrated-demo/scripts/), [app](../plugins/narrated-demo/app/) e [instalador](../plugins/narrated-demo/installer/) da distribuição. As linhas correspondem à base. Gravidade indica impacto potencial sobre a entrega. Casos de teste propostos ainda não integram a suíte.

| ID e impacto | Condição e evidência | Correção e prova de aceitação | Risco restante |
|---|---|---|---|
| A1 · Alta · fim da ação cortado | Cálculo reproduzido em pipeline.py 160–178 a 60 fps com texto “Oi”. Corte inferido de 245–246. Em demo com 10 s de ação e só before de 1,3 s, schedule reservou 1,70 s no total, 1,60 s de preparação. Sobram 0,10 s. | Calcular o máximo entre fim visual e fim das janelas antes da margem. Testar before isolado e during curto com marcador no último quadro. | O cálculo foi executado com voz simulada. Conferir o MP4 real. |
| A2 · Alta · mistura de revisões | pipeline.py 192–195, 276–278, 313–321 grava configuração, timeline e captions antes de aprovar o vídeo. O QA registra timeline_sha256 na linha 299. review.py 6–13 usa a timeline disponível sem comparar a assinatura. Falha de render após mudança de texto pode manter o MP4 antigo com arquivos novos. | Escrever em geração separada. Ativar o conjunto após validar hashes. Interromper após schedule e conferir a entrega anterior byte a byte. | Conferir também falta de espaço e duas execuções no mesmo destino. |
| A3 · Alta · fala final sem prova de integridade | pipeline.py 285–299 decodifica áudio e vídeo, compara duração do contêiner e intervalos de quadros. Não compara o fim da trilha de áudio com a última fala. | Medir os extremos temporais de cada trilha. Contrastar arquivo completo com áudio encurtado e volume admissível. | Possível aprovação indevida ainda sem reprodução. Pausas e atraso do codificador exigem tolerância medida. |
| A4 · Média · instrução omitida | pipeline.py 112–115 e 169–171. units aceitou tutorial com before.text_display preenchido e text_tts vazio. schedule ignora essa fase. | Exigir texto e fala após remover espaços nas fases obrigatórias. Testar cada campo vazio separadamente. | Texto presente pode ter sentido diferente da fala. |
| A5 · Média · teste negativo inconclusivo | tests/test_distribution.py 33–49 e 50–74 aceita qualquer saída diferente de zero em rejeições. Política Restricted impediu carregar Common.ps1. | Confirmar importação, verificar mensagem ou tipo esperado e incluir controle válido. Simular falha de importação que deve falhar no teste. | Repetir sob as políticas suportadas. |
| A6 · Média · evidência de interface insuficiente | app/self_test.py 27–34 solicita validationAudit. cutaway/capture/actions.mjs 359–362 admite lista vazia. test_integration.py não verifica mensagem. A fixture só escreve em #result. | Exigir mensagem de campo obrigatório e resultado inicial vazio. Remover required numa cópia e exigir falha. | Mensagens variam com idioma. Nenhuma persistência é demonstrada. |
| A7 · Média · repetição do autoteste | app/self_test.py 21–34 permite destino existente. cutaway/capture/record.mjs 43–44 cria frames sem reutilização. Repetir no mesmo diretório pode parar em EEXIST. | Criar subpasta por execução ou recusar antes de escrever plan.json. Testar duas chamadas e integridade da primeira. | Monitorar espaço acumulado. |
| A8 · Média · proveniência enganosa | audit_sources.py 7–11. Uma pasta vazia e outra inexistente, sem os originais v5, geraram cinco resultados same=true por igualdade entre valores ausentes. | Distinguir ausente e diferente. Testar ambos ausentes, unilateral, iguais e diferentes. | A igualdade dos arquivos não autentica a origem. |
| A9 · Média · contrato de entrega incompleto | pipeline.py 123–127 e 320–321. Assinaturas de estágio ficam em .cache.json sem versão. Manifesto não vincula hashes das legendas. units.example.json da base afirma uma lista que fixture.html não possui. | Documentação e exemplo ajustados nesta revisão. Adicionar hashes dos arquivos auxiliares, testar alteração de SRT isolada e versionar cache. | Consumidores antigos precisam de migração. |
| A10 · Média · planos móveis | cutaway/plan.mjs 36–41 admite device. record.mjs 93–101 e touch.mjs 42–56 podem deixar plano só com espera sem pontos. pipeline.py 94 exige points. | Delimitar desktop no contrato, testar espera e toque antes de ampliar suporte. | Cursor de mouse não representa gesto. |
| A11 · Média · manutenção concorrente | installer/Install.ps1 do plugin cria geração antes do lock na linha 17. Maintain.ps1 19–26 libera o lock antes de renomear a raiz. | Serializar desde a preparação até a troca com trava externa à pasta movida. Testar reparo e arquivamento simultâneos em fixture. | Janela observada por leitura. Corrida real não reproduzida. |
| A12 · Média · cobertura de CI | .github/workflows/test.yml 2–5 só trata despacho manual e push filtrado. Alteração isolada de Install.cmd, marketplace ou docs pode ficar sem execução. | Adicionar pull_request e validação leve de metadados e links. Testar PR só com documentação e PR com instalador. | Continuar conferindo o SHA e os artefatos. |
| A13 · Baixa · diagnósticos tardios | cutaway/plan.mjs 32–34 e 68–69 valida prefixo de URL e aceita array vazio de arquivos. record.mjs 48–69 interpreta URL depois de abrir Chromium. | Validar URL e lista não vazia antes de abrir o navegador. Contrastar URL incompleta, lista vazia e plano válido. | Confirmar fechamento em erro de inicialização. |

## Limites e acompanhamento

Coordenação A00 com Guardian 2.4.4, roteamento em audit e etapa verification. S16 examinou captura e qualidade de interface. S18 examinou contratos Python. A00 conferiu distribuição, automação, documentação e reproduções. G01 revisou evidências e lacunas. O escopo local dispensou especialistas em serviços de nuvem e transações. Sem publicação ou parecer de prontidão, G02 ficou fora do escopo.

Priorize A1–A4 com testes controlados. Depois fortaleça os controles A5–A9 e a manutenção A10–A13. Para medir progresso, registre quantas unidades preservam o último estado, quantas falhas mantêm o conjunto anterior íntegro e quantos testes negativos identificam a causa esperada. Não há linha de base de custo, latência audiovisual ou consumo de provedor.
## O que foi realmente executado?

| Evidência | Resultado observado e alcance |
|---|---|
| Origem | Git identificou main e v1.0.0 no mesmo SHA. Guardian 2.4.4 coincidiu com a maior tag consultada. Archify 3.4.0 em 61a8366. |
| Pacote original | Antes das edições, `python tools/package_release.py --output ../baseline` produziu um ZIP de 88 entradas com SHA-256 `2c1e1f83667e52815d1d0969bc1b5eab32ddfdf227992d6e2c1a2f83ac6a8df1`. Os 88 hashes de conteúdo coincidiram com o manifesto local. Não foi comparado com um binário publicado. |
| Estrutura | Leitura UTF-8 das 88 entradas. Python 3.14.11 analisou a sintaxe de 13 fontes. Node 24.22.3 executou `node --check` em 38 módulos. O parser PowerShell aceitou 5 scripts. Esses ambientes não substituem o runtime fixado em Python 3.12.10 e Node 24.11.0. |
| Contratos | JSON válido, YAML de workflow e agente lido com PyYAML, cabeçalhos das duas skills conferidos. As versões diretas do requirements.txt aparecem no lock e a declaração npm corresponde à raiz do package-lock. Cópias de Install.ps1 idênticas. Não houve reinstalação. |
| Pipeline | `python plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py` passou 9/9 na base e ao final. Uma alteração intermediária do exemplo para três passos quebrou test_demo_tutorial_contract. O exemplo final mantém o passo 0 e mostra a validação da descrição. Os três passos estão em recording.md. |
| Distribuição | `python tests/test_distribution.py` rodou duas vezes, dentro e fora do sandbox, com o mesmo resultado. Dos 9 testes, 3 falharam no carregamento PowerShell, 4 negativos ficaram inconclusivos e 2 verificações Python passaram. O shell usado pela suíte retornou Restricted. Nenhuma política foi alterada. |
| CI | Duas execuções de push com sucesso para a base, vinculadas em VALIDATION.md. Os logs completos e a árvore editada no runner ficaram sem verificação. |
| Documentação | Os 15 Markdown originais foram revisados e editados. Quatro guias novos completam 19. Os dois mapas passaram por validate e render, cada um com 9 verificações do Archify, sem erro ou aviso de composição. SVG e mensagens conferidos no HTML gerado. Navegação visual interativa não exercitada. |

### Como repetir as três verificações isoladas?

Em uma cópia de trabalho, use o Python a partir da raiz. O código abaixo só escreve em um diretório temporário e simula a duração da voz. As asserções descrevem o comportamento problemático da base e devem mudar após as correções.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import subprocess
import sys

scripts = Path("plugins/narrated-demo/skills/narrated-demo/scripts")
sys.path.insert(0, str(scripts))
import pipeline as p

with TemporaryDirectory() as tmp:
    out = Path(tmp)
    config = {"mode": "tutorial", "fps": 60, "units": out / "units.json"}
    capture = {"steps": [{"start": 0, "expectationEnd": 10}]}
    unit = p.read(scripts.parent / "assets/units.example.json")["units"][0]
    unit["before"]["text_tts"] = ""
    p.write(config["units"], {"schema_version": 1, "units": [unit]})
    assert len(p.units(config, capture)) == 1  # A4

    config["mode"] = "demo"
    unit["before"] = {"text_display": "Oi", "text_tts": "Oi"}
    for phase in ("during", "after"):
        unit[phase] = {"text_display": "", "text_tts": ""}
    with patch.object(p, "synthesize", return_value={"duration": 1.3}):
        part = p.schedule(config, capture, [unit], out, {})["parts"][0]
    assert part["duration"] < part["lead"] + part["visual_duration"]  # A1

    empty = out / "empty"
    empty.mkdir()
    report = out / "report.json"
    subprocess.run([sys.executable, scripts / "audit_sources.py",
                    empty, out / "missing", report], check=True)
    assert sum(row["same"] for row in p.read(report)) == 5  # A8
```

### Parecer independente e pendências

G01 confrontou os 13 achados com o código e contou 132 capacidades. A00 incorporou os ajustes de A1, A2 e A8, atribuiu responsabilidade pela matriz e reclassificou 1.5 como parcial. A ausência de gestão de dívida em 12.4 limita-se à árvore versionada. A revisão foi estática. O teste do exemplo no pipeline foi repetido por A00.

**NOT VERIFIED** para nova instalação e reparo, rollback, gravação no Chromium, síntese real das duas vozes, renderização e audição integral, qualidade sob carga, aplicativos de clientes, suporte móvel, termos externos e permissões efetivas de outros ambientes. O runtime padrão não estava presente. Permanecem abertas as correções de código. Os critérios de verificação cobertos são execução dos testes disponíveis, registro das decisões da revisão e delimitação das lacunas. A aprovação audiovisual continua com quem revisa a mídia.

Na segunda revisão, G01 apontou uma afirmação antecipada no exemplo A9. A frase final agora pede que o leitor confira a mensagem. O estado permanece unverified até a observação. A conferência final resolveu 74 referências locais em 19 arquivos Markdown. Links externos não foram validados em lote.
